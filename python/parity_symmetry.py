"""Exhaust joint-count parities invariant under specified groups of bells.

See parity-symmetry.md. Use parity_search.cpp compiled with assertions.
Run parity_groups.py separately to verify coverage of subgroup classes.
"""

import argparse
from dataclasses import dataclass
from functools import cache
from operator import itemgetter
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

from boundary_space import basis, combine, kernel
from check_fields import canonical, counts
from check_kinds import read_kinds
from check_parity import INDEX, JOINT, ONES, binary, decode, geometry, pack, relabellings
from check_parts import BELLS, EVEN
from face_parity import equations, move
from parity_groups import (GROUP, INVERSE, TESTS, TRANSLATE, generated,
                           INDEX as PERM_INDEX)

LINKS, SLOTS = geometry()
BASIC, FACE = equations(SLOTS)
TO_PARITY = bytes(i % 2 for i in range(256))


def action(g):
    """Action on names. An odd permutation is accompanied by reversal."""
    t = str.maketrans(BELLS, g)
    return tuple(INDEX[(q if g in EVEN else q[1]+q[0]+q[3]+q[2]).translate(t)]
                 for q in JOINT)


@cache
def labelled(path):
    """All labelled count vectors. Index them by their (distinct) parities."""
    starts, visited = [], set()
    for (k, *_), s, _ in read_kinds(path):
        key, _ = canonical(s)
        if key in visited:
            continue
        visited.add(key)
        n = counts(s)
        starts.append((k, bytes(n[q] for q in JOINT)))
    assert len(starts) == 34
    out = {}
    for g, (_, perm) in zip(GROUP, relabellings(), strict=True):
        assert tuple(perm) == action(g)
        read = itemgetter(*perm)
        for k, n in starts:
            x = bytes(read(n))
            parity = x.translate(TO_PARITY)
            assert out.setdefault(parity, (x, k)) == (x, k)
    assert len(out) == 8301
    # Even the observed examples have the full affine span of joint parities.
    base = binary(next(iter(out)))
    assert len(basis(binary(k) ^ base for k in out)) == 840 - len(basis(BASIC)) == 231
    return out


def normalizer(gens, order):
    """One element per coset of H in its normalizer in S7."""
    generators = [PERM_INDEX[g] for g in gens]
    h = generated(generators)
    assert len(h) == order
    eligible = set()
    for i, t in enumerate(TRANSLATE):
        inverse = GROUP[INVERSE[i]]
        if all(PERM_INDEX[inverse.translate(TRANSLATE[j]).translate(t)] in h
               for j in generators):
            eligible.add(i)
    size = len(eligible)
    answers = []
    while eligible:
        i = min(eligible)
        answers.append(GROUP[i])
        coset = {PERM_INDEX[GROUP[i].translate(TRANSLATE[j])] for j in h}
        assert len(coset) == order and coset <= eligible
        eligible.difference_update(coset)
    assert len(answers)*order == size and answers[0] == BELLS
    return answers


def section_coordinates(words, encode, pair):
    """Put the directions invisible on 50 front cubes first."""
    visible = [row for row in SLOTS if set(pair) & set(row[0][:2]+row[0][3])]
    assert len(visible) == 50
    n = len(words)
    eq = [binary(w >> INDEX[q] for w in words) for row in visible for q in row]
    pivots = sorted(basis(eq))
    free = [i for i in range(n) if i not in pivots]
    small = kernel(eq, n)
    assert len(small) == len(free) and len(free) in (4, 5)
    new = [combine(x, words) for x in small] + [words[i] for i in pivots]
    assert len(basis(new)) == n and all(not any(pack(w, visible, True))
                                        for w in new[:len(free)])

    def number(x):
        original = encode(x)
        lo = binary(original >> i for i in free)
        rest = original ^ combine(lo, small)
        u = lo | (binary(rest >> i for i in pivots) << len(free))
        assert combine(u, new) == x
        return u

    return new, number


def coordinates(gens):
    actions = [action(g) for g in gens]
    eq = BASIC + [(1 << i) ^ (1 << j) for g in actions for i, j in enumerate(g)]
    pivots = basis(eq)
    free = [i for i in range(840) if i not in pivots]
    words = kernel(eq, 840)

    def encode(x):
        bits = binary(x >> j for j in free)
        assert combine(bits, words) == x
        return bits

    assert all(encode(w) == 1 << j for j, w in enumerate(words))
    return words, encode, actions


@dataclass
class Case:
    key: int
    words: list
    transforms: list
    known: dict
    orbits: int

    @property
    def limit(self):
        return 1 << len(self.words)

    def header(self, f):
        print(self.key, len(self.words), len(self.transforms), len(self.known), file=f)
        for t in self.transforms:
            print(*t, file=f)
        for x in self.words:
            print(*pack(x, SLOTS, delta=True), file=f)
        for code, (n, _) in sorted(self.known.items()):
            assert binary(n[INDEX[q]] for q in JOINT) == ONES ^ combine(code, self.words)
            print(code, file=f)
            for row in SLOTS:
                print(*(n[INDEX[q]] for q in row[:12]), file=f)

    def verify(self, lines):
        """Require disjoint adjacent intervals, orbit count and labelled total."""
        z = [0]*4
        current = 0
        for start, end, *tally in sorted(lines):
            assert start == current and start < end <= self.limit and len(tally) == 4
            current = end
            z = [x+y for x, y in zip(z, tally)]
        assert current == self.limit and z[:2] == [self.orbits, self.limit]
        assert z[-1] == len(self.known)
        print("complete", self.key, *z, flush=True)
        return z


def make_case(k, references):
    order, dim, gen = TESTS[k]
    gens = gen.split()
    words, encode, perms = coordinates(gens)
    assert len(words) == dim
    if order == 8:
        words, encode = section_coordinates(words, encode, '23' if k in (67, 69, 71) else '67')
    maps = []
    for name in normalizer(gens, order):
        g = action(name)
        maps.append([encode(move(w, g)) for w in words])
    identity = [1 << j for j in range(dim)]
    assert maps[0] == identity
    assert all(len(basis(m)) == dim for m in maps)
    # Burnside count, independent of the subsequent orbit traversal.
    fixed = sum(1 << (dim-len(basis(a ^ b for a, b in zip(m, identity)))) for m in maps)
    assert fixed % len(maps) == 0
    possible = {}
    for y, value in references.items():
        if all(y[i] == y[j] for a in perms for i, j in enumerate(a)):
            possible[encode(binary(y) ^ ONES)] = value
    known = {}
    for code, value in possible.items():
        copies = {combine(code, m) for m in maps}
        assert copies <= possible.keys()
        if min(copies) == code:
            known[code] = value
    print("group", k, "order", order, "dim", dim, "normalizer index", len(maps),
          "orbits", fixed//len(maps), "known", len(possible),
          "kinds", sorted({v[1] for v in known.values()}), flush=True)
    return Case(k, words, maps, known, fixed//len(maps))


def write_links(f):
    for c in range(70):
        for j in range(24):
            print(*LINKS[c, j], file=f)


def record(line, key):
    a = line.split()
    if a and a[0] == "witness":
        s = decode(line)
        print("New counts in case", key, *sorted(s), flush=True)
        raise RuntimeError("The list of known counts was incomplete.")
    assert a and a[0] == "interval" and len(a) == 8 and int(a[1]) == key, line
    return tuple(map(int, a[2:]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", help="the pinned kinds60.txt")
    parser.add_argument("--solver", type=Path, help="compiled parity_search.cpp")
    parser.add_argument("--cases", type=int, nargs="+", help="test numbers to include")
    parser.add_argument("--verify", type=Path, nargs="+", help="check interval logs")
    parser.add_argument("--slice", nargs=2, type=int, metavar=("PART", "TOTAL"),
                        help="write just one part, numbered from zero")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    if args.slice and (not args.solver or not 0 <= args.slice[0] < args.slice[1]):
        parser.error("Use --solver and a valid slice index.")
    if args.verify and args.solver:
        parser.error("Choose verification or running the solver.")
    keys = args.cases or sorted(TESTS)
    if not set(keys) <= TESTS.keys() or len(set(keys)) != len(keys):
        parser.error(f"Choose distinct case numbers among {sorted(TESTS)}")
    cases = {k: make_case(k, labelled(args.data)) for k in keys}
    results = {k: [] for k in keys}
    if args.verify:
        for p in args.verify:
            for line in p.read_text().splitlines():
                if line.startswith("witness"):
                    raise RuntimeError("Witness in log")
                if line.startswith("interval "):
                    k = int(line.split()[1])
                    if k in cases:
                        results[k].append(record(line, k))
    elif args.solver:
        tasks = []
        with TemporaryFile(mode="w+") as f:
            write_links(f)
            for k, data in cases.items():
                data.header(f)
                step = 1 << 18
                part, total = args.slice or (0, 1)
                for start in range(step*part, data.limit, step*total):
                    end = min(data.limit, start+step)
                    print(start, end, file=f)
                    tasks.append((k, start, end))
                print(0, 0, file=f)
            print(-1, file=f)
            f.seek(0)
            with Popen([args.solver.resolve(), "--subspace"], stdin=f, stdout=PIPE,
                       text=True) as proc:
                for k, start, end in tasks:
                    line = proc.stdout.readline()
                    row = record(line, k)
                    assert row[:2] == (start, end)
                    print(line.strip(), flush=True)
                    results[k].append(row)
                assert not proc.stdout.read() and proc.wait() == 0
        if args.slice:
            return
    else:
        return
    for k, data in cases.items():
        data.verify(results[k])


if __name__ == "__main__":
    main()
