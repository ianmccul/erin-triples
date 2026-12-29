"""Recover known counts and block parity from the names of singleton plains.

See singleton-sets.md. Without an example file, verify families A and B.
Use --solver with a compiled copy of singleton_support.cpp to check the
implications for arbitrary covers.
"""

import argparse
from collections import Counter, defaultdict
from functools import cache, reduce
from itertools import combinations
from math import prod
from operator import or_
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

from boundary import P
from boundary_weights import group
from break_sets import images
from check_fields import ARROWS, arrows, arrow_parity, canonical, components, counts, cube, parity_counts
from check_kinds import SRC, count, read_kinds
from check_parts import BELLS
from local_sign import OUTSIDE, TRIPLES, bob_complete
from product_tests import A, BASIC, ROWS, check
from singleton_plains import PAIRS, digits, ports, profiles, rear

REQUIRED = {
    14: "1456 1465 1475 1476",
    33: "1234 1236 1246 1247 1253 1254 1257 1276 1375 1423 1426 1432 1437 1532 4126 4127 4136 4137",
}
VARIABLE = {
    14: "",
    33: "1245 1264 1265 1325 1347 1354 1365 1372 1376 1452 1453 1523 1524 1527 1534 1542 1543 4125 4135",
}

# Two names for each tail. The final three numbers are the head if only
# the first, only the second or both names are ABSENT from the list.
QUERIES = (("1265", "3517", (1, 2, 3)), ("5261", "6372", (2, 3, 0)),
           ("2736", "3157", (3, 1, 0)), ("1625", "2376", (0, 1, 2)))


def locations():
    result = {}
    for r, *_ in ROWS[:840]:
        t = rear(r)
        a = OUTSIDE[t]
        result[P[r][:4]] = TRIPLES.index(t), 4*a.index(r[4]) + a.index(r[1])
    assert len(set(result.values())) == len(result) == 840 and set(result) == set(SRC)
    return result


LOCATION = locations()


def singleton_names(s, n):
    return frozenset(P[r][:4] for r in s if n[P[r][:4]] == 1 and P[r] in s)


def diagram(names):
    result = set()
    for i, (a, b, targets) in enumerate(QUERIES):
        j = (a not in names) + 2*(b not in names)
        if j:
            result.add((i, targets[j-1]))
    return frozenset(result)


def queries(colourings):
    """Classify all different questions, then solve the adaptive problem."""
    assert set(colourings) == set(arrows())
    base = colourings[frozenset()]
    flips = {next(iter(a)): v ^ base for a, v in colourings.items() if len(a) == 1}
    assert len(flips) == 12
    assert all((len(v - base), len(v & base), hit_mask(v).bit_count()) == (4, 9, 7)
               for v in flips.values())
    functions = defaultdict(list)
    for q in sorted(set.union(set(), *flips.values())):
        subset = frozenset(a for a, diff in flips.items() if q in diff)
        functions[subset].append(q)
    assert Counter((len(a), len(q)) for a, q in functions.items()) == {
        (1, 9): 12, (2, 1): 12, (2, 2): 6}
    for pair, names in functions.items():
        if len(pair) == 2:
            (i, j), (x, y) = pair
            assert (i == x) if len(names) == 1 else (i == y and j == x)
    for a, v in colourings.items():
        difference = frozenset()
        for arrow in a:
            difference ^= flips[arrow]
        assert v ^ base == difference and len(v) == 360-5*len(a)
        assert diagram(v) == a
    sizes = Counter((len(v), arrow_parity(a)) for a, v in colourings.items())
    assert [tuple(sizes[h, k] for k in (0, 1)) for h in range(360, 339, -5)] == [
        (1, 0), (12, 0), (36, 12), (32, 40), (6, 24)]

    # On these 163 settings the other components are held fixed. Their
    # changing names are disjoint, so varying them cannot lower a distance.
    distances = Counter()
    for a, v in colourings.items():
        if not arrow_parity(a):
            continue
        diff = [v ^ w for b, w in colourings.items() if not arrow_parity(b)]
        d = min(map(len, diff)), min(hit_mask(w).bit_count() for w in diff)
        triple = 3 in Counter(j for i, j in a).values()
        assert d == ((26, 13) if triple else (13, 7))
        assert sum(len(w) == 13 for w in diff) == (0 if triple else 2)
        assert any((len(w), hit_mask(w).bit_count()) == d for w in diff)
        distances[d] += 1
    assert distances == {(13, 7): 72, (26, 13): 4}
    print("In B, nearest even list by names and by triples", dict(distances), flush=True)

    # Check the separation argument for fixed questions. Every column
    # must be nonzero, and any two directed columns must differ.
    def witness(change):
        return any(a ^ change in colourings and arrow_parity(a) != arrow_parity(a ^ change)
                   for a in colourings)

    assert all(witness(frozenset(h)) for k in (1, 2) for h in combinations(flips, k))

    rows = list(colourings)
    odd = sum(1 << i for i, a in enumerate(rows) if arrow_parity(a))
    questions = [sum(1 << i for i, a in enumerate(rows) if len(h & a) % 2)
                 for h in functions]
    assert len(questions) == 30
    full = (1 << len(rows))-1

    @cache
    def success(scope, depth):
        if (scope & odd) in (0, scope):
            return True
        if depth == 0:
            return False
        for q in questions:
            yes = q & scope
            if yes and yes != scope and success(yes, depth-1) and success(scope ^ yes, depth-1):
                return True
        return False

    assert not success(full, 5) and success(full, 6)
    print("163 diagrams, 30 different questions up to complementation."
          " Adaptive minimum 6.", flush=True)


def hit_mask(names):
    return reduce(or_, (1 << LOCATION[q][0] for q in names), 0)


def minimum_hits(common, pieces, mask):
    """Minimise the number of triples hit, forgetting a bit at its last use."""
    hit = hit_mask(common) & mask
    choices = []
    for part in pieces:
        values = {hit_mask(v) & mask for v in part}
        hit |= reduce(int.__and__, values)
        choices.append(values)
    left = []
    for values in choices:
        a = {w & ~hit for w in values}
        if a != {0}:
            left.append((reduce(or_, a), a))
    best = {0: hit.bit_count()}
    seen = 0
    while left:
        # Choose a component that keeps the next table small.
        def score(i):
            remaining = reduce(or_, (v for j, (v, _) in enumerate(left) if i != j), 0)
            return ((seen | left[i][0]) & remaining).bit_count(), remaining, i
        _, more, i = min(map(score, range(len(left))))
        scope, words = left.pop(i)
        seen |= scope
        table = {}
        for old, cost in best.items():
            for word in words:
                new = old | word
                j = new & more
                table[j] = min(table.get(j, 71), cost+(new & ~more).bit_count())
        best = table
    assert set(best) == {0}
    return best[0]


def family(s, kind):
    """Exact Cartesian description of the lists at fixed integer counts."""
    n = counts(s)
    original = singleton_names(s, n)
    groups = list(components(s))
    total = prod(map(len, groups))
    even, odd = parity_counts(s, groups)
    assert even+odd == total
    assert odd == {14: 1, 33: 311296}.get(kind, 0)
    common = possible = original
    pieces = []
    used = set()
    colourings = {}
    for g in groups:
        # Each singleton joint can see at most one component of changes.
        active = set().union(*g)
        touches = {q for r in active for q in (P[r][:4], r[:4]) if n[q] == 1}
        assert not used & touches
        used.update(touches)
        values = []
        for delta in g:
            u = s ^ delta
            v = singleton_names(u, n)
            assert (v ^ original) <= touches
            common &= v
            possible |= v
            values.append(v)
            if kind == 33:
                p = count(bob_complete(u)) % 2
                assert p == arrow_parity(diagram(v))
                if len(g) == 163:
                    affected = diagram(v) ^ diagram(original)
                    assert {cube(r) for r in delta} == {c for a in affected for c in ARROWS[a]}
                    assert diagram(v) not in colourings
                    colourings[diagram(v)] = v
                else:
                    assert len(v) == len(original) and diagram(v) == diagram(original)
                    assert not (v ^ original) & {q for a, b, _ in QUERIES for q in (a, b)}
        changed = set().union(*(v ^ original for v in values))
        piece = frozenset(v & changed for v in values)
        assert len(piece) == len(g)
        pieces.append(piece)
    assert prod(map(len, pieces)) == total
    assert len(set(pieces)) == len(pieces)
    if kind == 33:
        assert len(colourings) == 163
        queries(colourings)
    if kind in (14, 33):
        action = group((A if kind == 14 else BASIC)[0])
        assert common == images(REQUIRED[kind].split(), action)
        assert possible-common == images(VARIABLE[kind].split(), action)
    least = len(common) + sum(min(map(len, part)) for part in pieces)
    by_bell = [minimum_hits(common, pieces,
                           sum(1 << j for j, t in enumerate(TRIPLES) if b in t)) for b in BELLS]
    assert least >= 84 and min(by_bell) >= 12 and sum(by_bell) >= 3*36
    if kind == 28:
        assert min(by_bell) == 12 and minimum_hits(common, pieces, (1 << 70)-1) == 36
    if kind == 14:
        assert least == 84
    print("Pattern", kind, "names", len(common), "to", len(possible),
          "minimum", least, "minimum triples at a bell", min(by_bell),
          "lists", total, flush=True)
    return common, possible, frozenset(pieces), total


def contents(w):
    """Singleton-plain mask and base-four counts for a local profile."""
    outgoing, incoming = [0]*16, [0]*16
    for d, word in enumerate(w):
        a = digits(word)
        for j in range(4):
            b = a[j]
            e = a[j+4]
            outgoing[4*j+b+(b >= j)] |= 1 << d
            incoming[4*(e+(e >= j))+j] |= 1 << d
    mask = n = 0
    for h, (a, b) in enumerate(zip(outgoing, incoming)):
        k = a.bit_count()
        assert k == b.bit_count()
        n |= k << (2*h)
        if k == 1 and a != b:
            assert b == (a >> 1) | ((a & 1) << 2)
            mask |= 1 << h
    return mask, n


def encode(a, bits):
    table = [0]*70
    for q in a:
        t, j = LOCATION[q]
        value = 1 if bits == 1 else a[q]
        table[t] |= value << (bits*j)
    return table


def write_local(stream):
    data = profiles()
    print(len(data), file=stream)
    for w, k in data.items():
        mask, n = contents(w)
        assert mask.bit_count() == k
        print(*w, mask, n, file=stream)
    for p in PAIRS:
        for t, k, table in ports(p):
            print(t, k, *(v for col in table for v in col), file=stream)


def check_intervals(solver, samples, data):
    with TemporaryFile(mode="w+") as stream:
        write_local(stream)
        for k, (low, high, _, _) in data.items():
            alternatives = [2, 3] if k in (2, 3) else [k]
            refs = [encode(counts(samples[j]), 2) for j in alternatives]
            print(k, len(refs), file=stream)
            for row in zip(encode(low, 1), encode(high, 1), *refs):
                print(*row, file=stream)
        print(0, file=stream)
        stream.seek(0)
        totals = [0]*3
        with Popen([solver], stdin=stream, stdout=PIPE, text=True) as proc:
            for k in samples:
                row = proc.stdout.readline().split()
                assert row[:2] == ["checked", str(k)] and len(row) == 5, (k, row)
                stats = list(map(int, row[2:]))
                assert stats[2] >= 1
                totals = [a+b for a, b in zip(totals, stats)]
                print("Interval", k, "nodes, attempts, settled", *stats, flush=True)
            assert not proc.stdout.read() and proc.wait() == 0
        print("Total nodes, attempts, settled", *totals)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", help="optional kinds60.txt")
    parser.add_argument("--solver", type=Path, help="compiled singleton_support.cpp")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    if args.data:
        samples, seen, weights = {}, set(), {}
        for (k, *_), s, _ in read_kinds(args.data):
            key, stabilizer = canonical(s)
            if key not in seen:
                seen.add(key)
                samples[k] = s
                weights[k] = 5040//stabilizer
        assert len(samples) == 34
    else:
        samples = {14: check(A, 14), 33: check(BASIC, 33)}
    data = {k: family(s, k) for k, s in samples.items()}
    if args.data:
        assert data[2] == data[3] and weights[2] == weights[3] == 42
        total = sum(weights[k]*v[3] for k, v in data.items())
        twice = weights[2]*data[2][3]
        assert total == 28_658_395_895_718 and twice == 45_097_156_608
        print("Labelled starts", total, "overlap of 2 and 3", twice)
    if args.solver:
        check_intervals(args.solver.resolve(), samples, data)
        if args.data:
            print("Distinct labelled lists", total-twice, "unique starts", total-2*twice)


if __name__ == "__main__":
    main()
