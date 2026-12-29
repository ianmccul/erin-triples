"""Short pair formulas and the importance of each singleton constraint.

Requires only Python 3.10+ for the independent tests. The last test,
on the known count families, uses the optional kinds60.txt.
"""
import argparse
from array import array
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from boundary_space import basis, combine, indices, insert, mask, reduce_by
from check_balances import ROW
from check_fields import canonical, components, counts, cube, fillings
from check_kinds import DST, SRC, count, matchings, read_kinds
from check_parts import BELLS, EVEN
from face_form import q
from local_sign import COURSES, TRIPLES, bob_complete, cyclic_terms, tables
from pair_sign import F, P_ORDER, POS, WORDS, pair_counts

MIRROR = '1325476'


def product(g, h):
    return h.translate(str.maketrans(BELLS, g))


def inverse(g):
    return ''.join(str(g.index(i)+1) for i in BELLS)


def key(g):
    return min(g, inverse(g))


def probes():
    """Four balanced selections, only the third of which is a cover."""
    data = (Path(__file__).resolve().parents[1] / 'data' / 'pair-probes.txt').read_text()
    for block in data.strip().split('\n\n'):
        codes = list(map(int, block.split()))
        assert len(codes) == 70 and all(0 <= a < 3**12 for a in codes)
        s = {r for r, (i, j) in ROW.items() if (codes[i] // 3**(j//3)) % 3 == j % 3}
        assert len(s) == len({r[3:] for r in s}) == 840
        counts(s)  # equality of source and target counts as integers
        yield s


def check_probes():
    for i, s in enumerate(probes()):
        out, inc = tables(s)
        alpha = sum(cyclic_terms(t, out[t], inc[t])[0] for t in TRIPLES)
        bad = {j for j in SRC if not matchings(s, j)}
        full = sum(c <= s for c in COURSES)
        assert (alpha, len(bad), full) == [(29, 31, 39), (60, 1, 0),
                                           (42, 0, 3), (27, 242, 0)][i]
        assert sum(pair_counts(s)) % 2 == q(mask(s))
        if i == 1:
            assert bad == {'4516'} and s & SRC['4516'] == {'5647123'}
            assert s & DST['4516'] == {'4516237'} and F['5647123'] == '4516237'
            assert pair_counts(s) == (299, 320, 320, 196, 364)
            h = bob_complete(s)
            h['5647123'] = '4516237'
            assert set(h.values()) == s and count(h) == 20
            assert {product(g, '5647123') for g in EVEN} == EVEN
        print("Selection", i+1, "asymmetry", alpha, "illegal singletons", len(bad),
              "complete courses", full, "pairs", pair_counts(s), flush=True)


class PairFunctions:
    def __init__(self):
        # Column zero is a free constant. All other columns count unordered
        # pairs, including the involutions exactly once.
        self.names = sorted({key(g) for g in EVEN})
        assert len(self.names) == 1313 and self.names[0] == BELLS
        pos = {g: i for i, g in enumerate(self.names)}
        code = {g: pos[key(g)] for g in EVEN}
        self.bits = [1 << j if j else 0 for j in range(len(self.names))]
        self.action = []
        for r in P_ORDER:
            tr = str.maketrans(BELLS, inverse(r))
            self.action.append(array('H', (code[s.translate(tr)] for s in P_ORDER)))
        self.target = sum(1 << code[w] for w in WORDS)
        self.flip = [1 << code[product(MIRROR, product(g, MIRROR))] for g in self.names]
        self.forbidden = code[WORDS[0]]
        self.rows = {}

    def diagonal(self, x):
        z = 0
        for i, j in combinations(x, 2):
            z ^= self.bits[self.action[i][j]]
        return z

    def polar(self, x, y):
        z = 0
        for i in x:
            row = self.action[i]
            for j in y:
                z ^= self.bits[row[j]]
        return z

    def add(self, s, groups, *, span):
        """Use differences in one component and mixed differences between two."""
        base = [POS[r] for r in s]
        z = self.diagonal(base) | 1
        assert (z & self.target).bit_count() % 2 == q(mask(s))
        insert(self.rows, z)
        previous = []
        for group in groups:
            pivots = {}
            for change in group:
                x = mask(change)
                if not x:
                    continue
                # For a lower bound any subset of tests is enough. In the
                # census test retain every setting even when linearly dependent.
                if span and not reduce_by(x, pivots):
                    continue
                insert(pivots, x)
                v = list(indices(x))
                insert(self.rows, self.diagonal(v) ^ self.polar(v, base))
                for w in previous:
                    insert(self.rows, self.polar(v, w))
            previous.extend(list(indices(v)) for v in pivots.values())

    def columns(self):
        a = [sum(((w >> j) & 1) << i for i, w in enumerate(self.rows.values()))
             for j in range(len(self.names))]
        return a, combine(self.target, a)

    def balanced(self):
        self.rows.clear()
        for s in probes():
            by_cube = defaultdict(set)
            for r in s:
                by_cube[cube(r)].add(r)
            groups = [[sample ^ c for c in fillings(sample)]
                      for sample in by_cube.values()]
            self.add(s, groups, span=True)
        a, goal = self.columns()
        single = set(a[1:]) | {0}
        halves = {x ^ y for x, y in combinations(single, 2)} | {0}
        for target in (goal, goal ^ a[0]):
            assert not any(target ^ x in halves for x in halves)
        print("Balanced selections require five pair types even with a free constant.",
              "Test rank", len(self.rows), flush=True)

    def actual(self, data):
        self.rows.clear()
        seen = set()
        for _, s, _ in read_kinds(data):
            n = canonical(s)[0]
            if n not in seen:
                seen.add(n)
                self.add(s, components(s), span=False)
        assert len(seen) == 34
        # Odd relabelling together with reversal conjugates the place word.
        for w in list(self.rows.values()):
            insert(self.rows, combine(w, self.flip))
        a, goal = self.columns()
        assert len(basis(a[1:])) == 126
        single = set(a[1:]) | {0}
        pairs = {x ^ y for x, y in combinations(single, 2)} | {0}
        assert all(t not in pairs for t in (goal, goal ^ a[0]))
        solutions = {tuple(sorted((x, y, x ^ y ^ goal))) for x, y in combinations(single, 2)
                     if x ^ y ^ goal in single}
        assert len(solutions) == 4 and all(a[self.forbidden] in v for v in solutions)
        assert a[self.forbidden] not in (0, goal)
        assert a[self.forbidden] ^ goal in pairs
        print("Known families require at least three pair types, even with a free constant.")
        print("Triples without a constant, identifying equal functions on the families")
        for v in sorted(solutions):
            print(*sorted(self.names[a.index(x)] for x in v))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", help="optional pinned kinds60.txt")
    parser.add_argument("--probes-only", action="store_true", help="skip the minimum tests")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    check_probes()
    if args.probes_only:
        return
    pairs = PairFunctions()
    pairs.balanced()
    if args.data:
        pairs.actual(args.data)


if __name__ == "__main__":
    main()
