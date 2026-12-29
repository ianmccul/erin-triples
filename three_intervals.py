"""Two changes to three copies of an arbitrary plan. See three-intervals.md.

The small checks use Python alone. Give the compiled three_intervals.cpp
as an argument for the remaining six cases. Use Python 3.10+ without -O.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from additive_counters import basis_values, cyclic, wins
from almost_parts import BELLS, EVEN, cycles, move, orbits, power
from two_departures import CALL, RI, ROWS, SI, SIXES, TRIPLES, conjugate, inverse, joints

C = '1234756'
CENTRAL = [x for x in ROWS if move(x, C) == move(C, x)]
assert len(CENTRAL) == 36


def classify():
    # The cut is after the second difference. D g^3 = C.
    possible = Counter()
    for g in ROWS:
        d = move(C, power(inverse(g), 3))
        if d not in TRIPLES:
            continue
        key = min(conjugate(h, g) for h in CENTRAL)
        possible[key] += 1
    keep = {}
    for g, n in possible.items():
        hh = sorted(sorted(s) for s in orbits(SIXES, g, C))
        if all(len(s) % 3 == 0 for s in hh):
            keep[g] = hh
    print('Closure', sum(possible.values()), 'classes', len(possible),
          'after orbit test', len(keep), Counter(map(cycles, keep)), flush=True)
    assert Counter(map(cycles, keep)) == {(3,): 2, (3, 3): 14, (2, 2, 3): 2}
    return keep


def tiles(part, xx, yy):
    """Every partition of this orbit by the two sorts of columns."""
    ways = defaultdict(list)
    for second, maps in enumerate((xx, yy)):
        for s in part:
            block = {move(g, s) for g in maps}
            if len(block) != 3:
                continue
            for x in block:
                ways[x].append((block, s, second))

    def visit(left):
        if not left:
            yield ()
            return
        x = min(left, key=lambda r: (sum(b <= left for b, _, _ in ways[r]), r))
        for block, s, flag in ways[x]:
            if block <= left:
                for others in visit(left-block):
                    yield ((s, flag), *others)

    return visit(set(part))


def order_six():
    # Both classes can use these labels if rows of both parities are tested.
    h = '2315476'
    d = move(C, power(inverse(h), 3))
    tau = move(C, inverse(h))
    a = conjugate(inverse(h), d)
    assert (d, tau, a) == ('1237465', '3127465', '1235647')
    blocks = sorted(sorted(s) for s in orbits(SIXES, h, C))
    rear = next(s for s in blocks if '4567' in s)
    y = (BELLS, move(d, h), tau)
    assert not list(tiles(rear, y, (d, move(d, h), tau)))

    def scores(r):
        k = wins(r, '1', '3') + wins(r, '2', '3')
        t = cyclic(r[4:])

        def b(j):
            return int(t == '12'+j) - int(t == '13'+j) + int(t == '1'+j+'2') - int(t == '23'+j)

        return k-b('4')+b('5')-b('7'), k+b('4')-b('5')-b('7')

    # The counter has no dependence on the parity chosen for the rows.
    delta = {}
    for r in ROWS:
        for x in (r, r[1]+r[0]+r[2:]):
            u, v = scores(x)
            if set(x[4:]) in (set('567'), set('456'), set('467')):
                assert u == v == wins(x, '1', '3') + wins(x, '2', '3')
            if set(x[4:]) == set('567'):
                assert (u-scores(move(h, x))[1]) % 3
            for code in ('3152746', '3152467'):
                step = tuple((j-i) % 3 for i, j in zip((u, v), scores(move(x, code))))
                assert delta.setdefault(x[3:], step) == step
    assert len(delta) == 840
    hist = Counter()
    for s in blocks:
        ct = 0
        for cover in tiles(s, (BELLS, h, tau), y):
            for flag in (0, 1):
                assert sum(delta[x][flag] for x, b in cover if b == flag) % 3 == 0
            ct += 1
        hist[len(s), ct] += 1
    print('Order six, orbit size and tilings', dict(hist))
    assert hist == {(12, 6): 2, (12, 24): 8, (36, 120): 20}


def g_orbits(g, part):
    return [(s, move(g, s), move(g, move(g, s))) for s in sorted(part)
            if s == min(s, move(g, s), move(g, move(g, s)))]


def incidence(triples):
    """At each vertex and each of its three suffixes record Cs and C^2s."""
    idx = {s: i for i, t in enumerate(triples) for s in t}
    assert len(idx) == 3*len(triples)
    return [[(idx[move(C, s)], idx[move(C, move(C, s))]) for s in t] for t in triples]


def kernel(star, extra=()):
    """All coordinates of v are in {-1,0,1}. First find the binary support."""
    pivots = {}

    def add(x):
        while x:
            j = x.bit_length()-1
            if j not in pivots:
                pivots[j] = x
                return
            x ^= pivots[j]

    for i, row in enumerate(star):
        for j, k in row:
            add((1 << i) ^ (1 << j) ^ (1 << k))
    for row in extra:
        add(sum((e % 2) << j for j, e in enumerate(row)))
    for i in range(len(star)):
        if i not in pivots:
            x = 1 << i
            for j, p in sorted(pivots.items()):
                x |= ((x & p).bit_count() % 2) << j
            assert all((x & p).bit_count() % 2 == 0 for p in pivots.values())
            yield x


def small_case(g, part):
    """Return False for a large component. Prove v=0 on every small one."""
    if len(part) > 36:
        return False
    star = incidence(g_orbits(g, part))
    masks = [0]
    for x in kernel(star):
        masks += [m ^ x for m in masks]
    assert len(masks) <= 16
    for mask in masks[1:]:
        active = [i for i in range(len(star)) if (mask >> i) & 1]
        for signs in product((-1, 1), repeat=len(active)):
            v = [0]*len(star)
            for i, val in zip(active, signs):
                v[i] = val
            if any(v[i]+v[j]+v[k] for i, row in enumerate(star) for j, k in row):
                continue
            # At v=0, the three values of lambda cannot all agree.
            assert any(not v[i] and abs(sum(v[j] for j, k in row)) == 3
                       for i, row in enumerate(star))
    return True


def increments():
    tails = sorted({cyclic(r[4:]) for r in ROWS})

    def counter(r):
        t = cyclic(r[4:])
        return tuple(int(s == t) for s in tails) + basis_values(r)[1:]

    scores = {r: counter(r) for r in ROWS}
    delta = {}
    for r in ROWS:
        for q in CALL[r]:
            v = tuple(b-a for a, b in zip(scores[r], scores[q]))
            assert len(v) == 91 and delta.setdefault(r[3:], v) == v
    assert all(sum(col) == 0 for col in zip(*delta.values()))
    return delta


class Tables:
    def __init__(self):
        self.keys = {}
        self.rules = {}
        self.tables = []
        self.patches = []

    def var(self, key):
        return self.keys.setdefault(key, len(self.keys))

    def table(self, keys, options, index=None):
        ids = tuple(map(self.var, keys))
        assert len(set(ids)) == len(ids) and 0 < len(ids) <= 12
        variants = []
        for words in (options,) if index is None else options:
            rule = (len(keys), tuple(sorted(words)))
            assert len(rule[1]) == len(set(words)) <= 17 and max(words) < 1 << len(keys)
            variants.append(self.rules.setdefault(rule, len(self.rules)))
        if index is not None:
            assert len(variants) == 3
            self.patches.append((index, len(self.tables), *variants))
        self.tables.append((variants[0], *ids))

    def one(self, keys):
        # The output of a group is the OR of its mutually exclusive inputs.
        while len(keys) > 6:
            level = []
            for j in range(0, len(keys), 6):
                a = keys[j:j+6]
                out = len(self.tables)
                self.table(a+[out], [0]+[(1 << len(a)) + (1 << i) for i in range(len(a))])
                level.append(out)
            keys = level
        self.table(keys, [1 << i for i in range(len(keys))])

    def paths(self, g):
        rot = defaultdict(list)
        for r in ROWS:
            rot[r[3:]].append(r)
        for p in 'xy':
            for s in SIXES:
                self.table([p+r for r in rot[s]]+[p+s], [0, 9, 10, 12])
        # One planned path X from H to A and one Y from A to gH.
        self.heads = [r for r in ROWS if set(r[4:]) == set('567')]
        self.cuts = [move(inverse(g), r) for r in self.heads]
        ends = [move(g, r) for r in self.heads]
        assert len(set(self.heads+self.cuts+ends)) == 216
        incoming = {}
        for p, other, choices, flag, targets in [
                ('x', 'y', self.heads, 'H', ends), ('y', 'x', self.cuts, 'A', self.cuts)]:
            self.one([flag+r for r in choices])
            for r, t in zip(choices, targets):
                self.table([p+r, flag+r, p+'i'+r], [0, 5, 3])
                self.table([other+t, flag+r, other+'i'+t], [0, 5, 6])
                incoming[p, r] = p+'i'+r
                incoming[other, t] = other+'i'+t
                if p == 'x':
                    self.table(['H'+r, 'x'+t[3:]], [0, 1, 2])
        valid = [x+8*y for x in range(8) for y in range(8)
                 if x.bit_count() == y.bit_count() and not (x == y and x.bit_count() == 1)]
        assert len(valid) == 17
        for left, right in joints():
            for p in 'xy':
                self.table([p+r for r in left]+[incoming.get((p, r), p+r) for r in right], valid)

    def discrepancy(self, triples):
        # Three alternatives per rule, indexed by v+1.
        zero = [(1 << i) + ((1 << i) + (1 << ((i+1) % 3)))*64 for i in range(3)]
        zero += [(1 << (3+i)) + (1 << (6+i)) for i in range(3)]
        positive = [(1 << i) + (1 << (3+(i+2) % 3)) + (7 << 6) for i in range(3)]
        for j, t in enumerate(triples):
            self.table([p+s for p in 'xyL' for s in t], [[0], zero, positive], j)
            for s in t:
                if s != move(C, s):
                    self.table(['L'+s, 'L'+move(C, s)], [[2], [0, 3], [1]], j)

    def output(self, g):
        yield len(self.keys), len(self.rules), len(self.tables), len(self.patches), len(self.heads)
        for width, options in self.rules:
            yield width, len(options), *options
        yield from self.tables
        yield from self.patches
        for r, t in zip(self.heads, self.cuts):
            yield RI[r], self.keys['H'+r], RI[t], self.keys['A'+t], RI[move(g, r)]
        for r in ROWS:
            yield *[RI[t] for t in CALL[r]], self.keys['x'+r], self.keys['y'+r], SI[r[3:]]


def large_case(g, delta, solver):
    triples = g_orbits(g, SIXES)
    assert len(triples) == 280
    star = incidence(triples)
    extra = [[sum(delta[s][j] for s in t) for t in triples] for j in range(91)]
    basis = list(kernel(star, extra))
    print('Checking', g, 'binary dimension', len(basis), flush=True)
    assert len(basis) in (16, 22)
    if not solver:
        return
    constraints = Tables()
    constraints.paths(g)
    constraints.discrepancy(triples)
    with TemporaryFile(mode='w+') as f:
        print(len(basis), file=f)
        for v in basis:
            print(format(v, '0280b')[::-1], file=f)
        for row in star:
            print(*(v for edge in row for v in edge), file=f)
        for row in extra:
            print(*row, file=f)
        for line in constraints.output(g):
            print(*line, file=f)
        f.seek(0)
        p = run([solver], stdin=f, text=True, capture_output=True, check=True)
    print(p.stdout.strip(), flush=True)
    n, base, heads, nodes, longest = map(int, p.stdout.split())
    assert n == (5324 if len(basis) == 16 else 506)
    assert 0 < heads <= base <= n and nodes > 0 and longest < 280


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('solver', nargs='?', type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error('Keep assertions enabled')
    solver = args.solver.resolve() if args.solver else None
    delta = increments()
    order_six()
    count = Counter()
    for g, parts in sorted(classify().items()):
        if cycles(g) == (3,):
            assert move(g, C) == move(C, g)
            count['fixed suffix'] += 1
        elif cycles(g) == (2, 2, 3):
            assert any(conjugate(h, g) == '2315476' for h in
                       CENTRAL + [move('2134567', x) for x in CENTRAL])
            count['order six'] += 1
        elif all(small_case(g, part) for part in parts):
            count['zero discrepancy'] += 1
        else:
            large_case(g, delta, solver)
            count['large'] += 1
    assert count == {'fixed suffix': 2, 'order six': 2, 'zero discrepancy': 8, 'large': 6}
    print('Classes', dict(count))
    if not solver:
        print('Supply three_intervals.cpp compiled to complete the six large cases.')


if __name__ == '__main__':
    main()
