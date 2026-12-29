"""Three local parity tests at the rear of Erin Triples. See rear-pairs.md.

Run without an argument for the dimension proof and the 19 witnesses.
Add the pinned kinds60.txt for the calculation on the known patterns.
With --all also check the unrestricted pair space on balanced selections.
"""
import argparse
from array import array
from functools import reduce
from operator import xor
from pathlib import Path

from boundary_space import N, combine, indices, insert, kernel, mask, reduce_by
from check_balances import ROW
from check_fields import canonical, components, counts
from check_kinds import BACK, SRC, TR, count, matchings, read_kinds
from check_parts import BELLS, EVEN
from face_form import EQUATIONS
from heptagon import FACTOR, requirements, single_courses
from local_sign import COURSES, TRIPLES, bob_complete, cyclic, cyclic_terms, forced_plain, tables
from pair_minimum import MIRROR, inverse, key, probes, product
from pair_sign import P_ORDER, POS, WORDS

ROTATE = '1325674'
SAME = '1234675'
TWO = ('1326754', '2317654')
ALL = sorted({key(g) for g in EVEN})


def sides(r):
    """Outgoing and incoming tables of a start, indexed by cyclic rear triple."""
    return cyclic(r[3]+r[5:]), cyclic(r[4:])


def rear(g):
    return not set(sides(BELLS)).isdisjoint(sides(g))


def same_side(g):
    return any(a == b for a, b in zip(sides(BELLS), sides(g)))


def joint(g):
    def ends(r):
        return {r[:4], r[2]+r[0]+r[4]+r[1]}
    return not ends(BELLS).isdisjoint(ends(g))


LOCAL = [g for g in ALL if rear(g)]
assert len(LOCAL) == 74 and len(ALL) == 1313
assert all(rear(product(MIRROR, product(g, MIRROR))) for g in LOCAL)


def read_rows(filename):
    """The same base-three format as pair-probes.txt, one test per line."""
    for line in (Path(__file__).resolve().parents[1] / 'data' / filename).read_text().splitlines():
        code = list(map(int, line.split()))
        assert len(code) == 70 and all(0 <= a < 3**12 for a in code)
        s = {r for r, (i, j) in ROW.items() if code[i] // (3**(j//3)) % 3 == j % 3}
        assert len(s) == len({r[3:] for r in s}) == 840
        counts(s)  # Check integer equality at every joint.
        yield s


def changes():
    """Generators of the homogeneous space under even relabelling and a basis."""
    pivots, generators, vectors = {}, [], []
    for v in sorted(kernel(EQUATIONS, 2520), key=int.bit_count):
        if not reduce_by(v, pivots):
            continue
        generators.append(v)
        rows = [P_ORDER[i] for i in indices(v)]
        for tr in TR:
            z = mask(r.translate(tr) for r in rows)
            n = len(pivots)
            insert(pivots, z)
            if len(pivots) > n:
                vectors.append(z)
    assert len(vectors) == 931
    assert all((v & f).bit_count() % 2 == 0 for v in vectors for f in EQUATIONS)
    return generators, vectors


def rank(rows):
    pivots = {}
    for r in rows:
        insert(pivots, r)
    return len(pivots)


class Domain:
    """Column zero is a constant. Column j counts unordered pairs of shape j."""
    def __init__(self, names):
        self.names = names
        self.codes = {w: 1 << j for j, w in enumerate(names)}
        self.flip = [self.codes[key(product(MIRROR, product(w, MIRROR)))] for w in names]
        self.actions = []
        for w in names[1:]:
            # Relabelling a fixed place word by r gives r after that place change.
            self.actions.append(array('H', (POS[product(r, w)] for r in P_ORDER)))
        self.div = [1+int(inverse(w) == w) for w in names[1:]]
        assert all(d == 1 or all(p[p[i]] == i for i in range(2520))
                   for p, d in zip(self.actions, self.div))

    def code(self, *words):
        return sum(self.codes[key(w)] for w in words)

    def signature(self, s):
        chosen = [POS[x] for x in s]
        marked = bytearray(2520)
        for i in chosen:
            marked[i] = 1
        sig = 1
        for j, (p, d) in enumerate(zip(self.actions, self.div), 1):
            total = sum(marked[p[i]] for i in chosen)
            assert total % d == 0
            sig |= ((total // d) % 2) << j
        return sig

    def formal(self, gens, vectors):
        """Evaluate quadratic differences and their polars on a spanning set."""
        space = {0: 1}
        for v in gens:
            insert(space, self.signature({P_ORDER[i] for i in indices(v)}))
            ids = list(indices(v))
            rows = [0]*len(vectors)
            for j, (p, d) in enumerate(zip(self.actions, self.div), 1):
                neigh = sum(1 << p[i] for i in ids)
                if d == 1:
                    neigh ^= sum(1 << i for i, r in enumerate(p) if (v >> r) & 1)
                for k, x in enumerate(vectors):
                    rows[k] |= ((neigh & x).bit_count() % 2) << j
            for row in rows:
                insert(space, row)
        return space

    def examples(self, filename, complete=False):
        data = list(read_rows(filename))
        for i, s in enumerate(data):
            if complete:
                assert all(matchings(s, q) for q in SRC)
                if i < 17:
                    assert not forced_plain(s)
            else:
                assert not any(c <= s for c in COURSES)
            sig = self.signature(s)
            yield sig
            yield combine(sig, self.flip)


def value(x, y):
    return (x & y).bit_count() % 2


def triple(domain):
    z, u, v, l, m = map(domain.code, WORDS)
    rot, same = map(domain.code, (ROTATE, SAME))
    return l ^ m, u ^ v ^ same ^ rot, z ^ same ^ rot


def direct(s):
    """Read the three bits using the tables, independently of the pair formula."""
    out, inc = tables(s)
    vals = [cyclic_terms(t, out[t], inc[t]) for t in TRIPLES]
    a, c, m = (sum(v) % 2 for v in zip(*vals))
    start = {r[3:]: r[0] for r in s}
    rot = sum(b == start[t[1:]+t[:1]] for t, b in start.items())
    return a, c ^ (rot % 2), m ^ (rot % 2)


def local_test(gens, vectors):
    d = Domain(LOCAL)
    a, u, v = triple(d)
    formal = d.formal(gens, vectors)
    print('Rear formal rank', len(formal))
    column = d.code('2314567')
    assert any(value(r, column) for r in formal.values())
    # The one-per-six condition sets the rotation count to zero.
    pivot = next(r for r in formal.values() if value(r, column))
    restricted = [r ^ pivot if value(r, column) else r for r in formal.values()]
    assert rank(restricted) == 25
    # Reversing each six with the compensating odd relabelling.
    for w in (a, u, v):
        assert all(not value(r, w ^ combine(w, d.flip)) for r in formal.values())

    rows = list(d.examples('rear-witnesses.txt', True))
    assert len(rows) == 38
    tests = list(read_rows('rear-witnesses.txt'))
    for r, s in zip(rows[::2], tests):
        t = tuple(value(r, z) for z in (a, u, v))
        assert t == direct(s) == direct({BACK[x] for x in s})
        assert sum(t) % 2 == count(bob_complete(s)) % 2
    assert all(not value(r, w) for r in rows[:34] for w in (a, u, v))
    assert [direct(s) for s in tests[-2:]] == [(0, 1, 0), (0, 0, 1)]
    example = next(probes())
    row = d.signature(example)
    assert value(row, a) == direct(example)[0] == 1
    rows.append(row)
    assert all(not value(r, column) and not reduce_by(r, formal) for r in rows)
    groups = [
        (same_side, (38, 13, 12, 12)),
        (lambda w: same_side(w) or joint(w), (41, 15, 14, 13)),
        (rear, (74, 25, 24, 22)),
    ]
    assert all(not joint(g) or rear(g) for g in ALL)
    for keep, result in groups:
        bits = sum(d.codes[g] for g in LOCAL if keep(g))
        got = (bits.bit_count(), rank(r & bits for r in restricted),
               rank(r & bits for r in rows[:38]), rank(r & bits for r in rows[:34]))
        assert got == result
        print('Columns, formal, legal witnesses, unforced witnesses', *got)
    assert rank(rows) == rank(restricted)
    print('All three bits independent. Tested 19 legal selections and one illegal.')


def all_shapes(gens, vectors):
    d = Domain(ALL)
    formal = d.formal(gens, vectors)
    assert len(formal) == 205
    column = d.code('2314567')
    assert any(value(r, column) for r in formal.values())
    rows = list(d.examples('pair-witnesses.txt'))
    assert len(rows) == 232
    assert all(not value(r, column) and not reduce_by(r, formal) for r in rows)
    assert rank(rows) == 204
    print('All 1,312 shapes with constant, ranks 205 and 204. Checked 116 selections.')


def reference(words):
    """One directed representative per unordered pair, even for involutions."""
    result = [0]*N
    for word in words:
        involution = inverse(word) == word
        for i, r in enumerate(P_ORDER):
            j = POS[product(r, word)]
            if not involution or i < j:
                result[i] ^= 1 << j
    return result


def total(*cols):
    return [reduce(xor, a) for a in zip(*cols)]


def quadratic(x, mat):
    return value(x, combine(x, mat))


def polar(mat):
    a = mat.copy()
    for i, row in enumerate(mat):
        while row:
            bit = row & -row
            a[bit.bit_length()-1] ^= 1 << i
            row ^= bit
    return a


def known(path):
    d = Domain(LOCAL)
    forms = triple(d)
    asym = reference(WORDS[3:])
    first = reference((*WORDS[1:3], SAME, ROTATE))
    second = reference((WORDS[0], SAME, ROTATE))
    diff = total(first, reference(TWO))

    seen, totals = set(), [0, 0, 0]
    for (kind, *_), s, _ in read_kinds(path):
        key_n = canonical(s)[0]
        if key_n in seen:
            continue
        seen.add(key_n)
        groups = list(components(s))
        n = counts(s)
        fixed, _, possible = requirements(s, groups)
        courses = {c for c in COURSES if all(n[r[:4]] == 1 for r in c) and possible(c)}
        assert all(c <= fixed for c in courses)
        assert courses == set(single_courses(s))
        assert len(courses) == {14: 3, 32: 12, 33: 12}.get(kind, 0)
        edges = [0]*N
        for course in courses:
            for r in course:
                p, q = FACTOR[r]
                edges[POS[p]] ^= 1 << POS[q]
        matrices = (asym, first, total(second, edges), diff)
        derivatives = tuple(map(polar, matrices))
        base = mask(s)
        sig = d.signature(s)
        assert direct(s) == tuple(value(sig, w) for w in forms)
        t = len(courses) % 2
        assert tuple(quadratic(base, a) for a in matrices) == (0, t, t, 0)
        totals[0] += 1
        previous = []
        for group in groups:
            new = [mask(y) for y in group if y]
            for x in new:
                mixed = [combine(x, a) for a in derivatives]
                # Q(base+x)+Q(base) = Q(x)+b(x,base).
                assert all(quadratic(x, a) == value(m, base)
                           for a, m in zip(matrices, mixed))
                totals[1] += 1
                for y in previous:
                    # This is the mixed difference on the four corners.
                    assert all(not value(m, y) for m in mixed)
                    totals[2] += 1
            previous.extend(new)
    assert len(seen) == 34
    print('Patterns, changes in one component, changes in two components', *totals)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', nargs='?')
    cli.add_argument('--all', action='store_true')
    args = cli.parse_args()
    generators, vectors = changes()
    local_test(generators, vectors)
    if args.all:
        all_shapes(generators, vectors)
    if args.data:
        known(args.data)
