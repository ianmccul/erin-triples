"""What would two disagreements between the halves of an Erin peal require?

See two-departures.md. With --solver also test the four-letter case
using the finite path search in two_departures.cpp.
"""
import argparse
from collections import Counter, defaultdict
import subprocess

from almost_parts import BELLS, EVEN, cycles, move, orbits
from check_parts import SLOW, ring, wins

ROWS = sorted(EVEN)
RI = {s: i for i, s in enumerate(ROWS)}
SIXES = sorted({s[3:] for s in ROWS})
SI = {s: i for i, s in enumerate(SIXES)}
C = '1234675'
CALL = {x: tuple(list(ring(x, SLOW + c))[-1] for c in '75') for x in ROWS}
PREV = [{v[b]: x for x, v in CALL.items()} for b in (0, 1)]
TRIPLES = {r for r in EVEN if cycles(r) == (3,)}
CENTRAL = [s for s in ROWS if move(C, s) == move(s, C)]
A4 = ('1235476', '1236457')
A5 = ('1256347', '1267345')


def inverse(x):
    return BELLS.translate(str.maketrans(x, BELLS))


def conjugate(s, x):
    return move(s, move(x, inverse(s)))


def canonical(g, h):
    return min((conjugate(s, g), conjugate(s, h))
               for s in ROWS if conjugate(s, move(h, g)) == C)


def transpositions(q):
    return {x+y for x, y in zip(BELLS, q) if x < y and move(q, y) == x}


def classify(verbose=True):
    # All candidates with the second alteration at the last call.
    size = Counter()
    for g in ROWS:
        h = move(C, inverse(g))
        if move(inverse(g), h) in TRIPLES:
            size[min((conjugate(s, g), conjugate(s, h)) for s in CENTRAL)] += 1
    assert len(size) == 15 and sum(size.values()) == 274
    keep = Counter()
    counts = Counter()
    for (g, h), n in size.items():
        if BELLS in (g, h):
            why = 'repeat'
        elif transpositions(g) & transpositions(h):
            why = 'common pair'
        elif any(len(q) % 2 for q in orbits(SIXES, g, h)):
            why = 'odd orbit'
        else:
            if cycles(g) != (2, 2):
                # Start at the other mismatch. The new maps are h and g^-1.
                g, h = canonical(h, inverse(g))
            assert (g, h) in (A4, A5)
            keep[g, h] += 1
            why = 'four letters' if (g, h) == A4 else 'five letters'
        counts[why] += 1
    assert keep == {A4: 2, A5: 2}
    if verbose:
        print('Labelled pairs', sum(size.values()), 'orbits', len(size), dict(counts))
    return counts


def endpoints(g, h):
    a = move(inverse(g), h)
    assert move(h, g) == C and cycles(a) == (3,)
    support = {x for x, y in zip(BELLS, a) if x != y}
    return [x for x in ROWS if set(x[4:]) == support]


def boundary(g, h, x):
    """Before a, X uses call k. Before d, Y uses the opposite call."""
    a = move(inverse(g), h)
    k = int(move(a, x) != move(x, C))
    q = PREV[k][x]
    assert CALL[move(g, q)][1-k] == move(h, x)
    t = PREV[1-k][x]
    assert CALL[move(h, t)][k] == move(g, x)
    return q, 1-k


def half_orbits(g, h, part):
    """All choices of the first Y suffixes on one <g,h>-orbit."""
    n = len(part)
    perm = {s: 1 << j for j, s in enumerate(part)}
    hs = [perm[move(h, s)] for s in part]
    gs = [perm[move(g, s)] for s in part]

    def extend(j, y, covered):
        if j == n:
            if all(bool(covered & gs[k]) == bool(covered >> k & 1) for k in range(n)):
                yield y
            return
        yield from extend(j+1, y, covered)
        bits = (1 << j) | hs[j]
        if bits.bit_count() == 2 and not bits & covered:
            yield from extend(j+1, y | (1 << j), covered | bits)
    return list(extend(0, 0, 0))


def joints():
    src = defaultdict(list)
    for x in ROWS:
        src[CALL[x][0][:4]].append(x)
    for key in sorted(src):
        sources = src[key]
        targets = [x[2]+x[0]+x[4]+x[1]+x[5:]+x[3] for x in sources]
        assert len(set(targets)) == 3 and all(x[:4] == key for x in targets)
        assert all(set(CALL[r]) == set(targets)-{x} for r, x in zip(sources, targets))
        yield sources, targets


def four_input():
    """Generate the necessary constraints for Y in the four-letter case."""
    g, h = A4
    ends = endpoints(g, h)
    central = [s for s in ROWS if conjugate(s, g) == g and conjugate(s, h) == h]
    heads = [v for v in ends if min(move(s, v) for s in central) == v]
    assert len(ends) == 72 and len(heads) == 24
    # Variables 0..2519 are starts of Y, 2520..3359 are their suffixes.
    n = 3360
    rules, tables = {}, []

    def constraint(bits, patterns):
        assert len(bits) == len(set(bits))
        key = len(bits), tuple(sorted(patterns))
        which = rules.setdefault(key, len(rules))
        tables.append((which, *bits))

    def y(s):
        return 2520 + SI[s]

    rot = defaultdict(list)
    for x in ROWS:
        rot[x[3:]].append(RI[x])
    for s in SIXES:
        constraint([*rot[s], y(s)], [0, 9, 10, 12])

    hist = Counter()
    for part in sorted(sorted(t) for t in orbits(SIXES, g, h)):
        patterns = half_orbits(g, h, part)
        hist[len(part), len(patterns)] += 1
        constraint([y(s) for s in part], patterns)
    assert hist == {(4, 2): 24, (12, 8): 62}

    # A target at the final endpoint can be the end of Y without
    # belonging to Y. Its suffix is on the X side.
    finish = {t: n+j for j, t in enumerate(ends)}
    receive = {t: n+72+j for j, t in enumerate(ends)}
    n += 144
    for t in ends:
        s = t[3:]
        constraint([finish[t], y(s), y(move(inverse(h), s))], [0, 1, 2, 4])
    # A legal local matching has 0, 1, 2 or 3 sources. At a singleton
    # the corresponding target in the forbidden order is excluded.
    valid = []
    for u in range(8):
        for v in range(8):
            if u.bit_count() == v.bit_count() and not (u == v and u.bit_count() == 1):
                valid.append(u + 8*v)
    assert len(valid) == 17
    for left, right in joints():
        constraint([RI[t] for t in left]+[receive.get(t, RI[t]) for t in right], valid)
    # Select exactly one of the 72 possible finishes.
    options = list(finish.values())
    for k in (6, 6, 2):
        new = []
        for i in range(0, len(options), k):
            constraint(options[i:i+k]+[n], [0]+[(1<<k)+(1<<j) for j in range(k)])
            new.append(n)
            n += 1
        options = new
    root, = options

    # The wire for the head a is changed in the solver. The head is
    # a source only. At d the incoming target is present, source absent.
    wires = {}
    for t in ends:
        wires[t] = len(tables)
        constraint([RI[t], finish[t], receive[t]], [0, 5, 6])
    head_rule = rules.setdefault((3, (1,)), len(rules))

    def output():
        yield n, len(rules), len(tables), root, head_rule, len(ends), len(heads)
        for k, patterns in rules:
            yield k, len(patterns), *patterns
        yield from tables
        for t in ends:
            q, b = boundary(g, h, t)
            yield RI[t], finish[t], wires[t], RI[q], b
        for v in heads:
            yield RI[v],
        for x in ROWS:
            s = x[3:]
            yield *map(RI.__getitem__, CALL[x]), y(s), y(move(inverse(h), s))
    return ''.join(' '.join(map(str, line))+'\n' for line in output())


def check_polyhedron(g, h, part):
    """Collapse the h-cycles. Retain each g-pair as an undirected edge."""
    vertices = list(orbits(part, h))
    ring = {}
    for v in vertices:
        r = v[0]
        for x in v:
            assert x == r
            ring[x] = v[0]
            r = move(h, x)
        assert r == v[0]

    graph = {v[0]: [ring[move(g, x)] for x in v] for v in vertices}
    degree = len(vertices[0])
    assert all(len(set(n)) == len(n) == degree and v not in n
               for v, n in graph.items())
    for v, n in graph.items():
        assert all(v in graph[x] and n[j-1] in graph[x] for j, x in enumerate(n))
    if degree == 3:
        assert len(graph) == 4                         # tetrahedron
        return
    assert degree == 5 and len(graph) == 12
    top = min(graph)
    upper = graph[top]
    lower = []
    for i in range(5):
        z, = set(graph[upper[i-1]]).intersection(graph[upper[i]]) - {top}
        lower.append(z)
    bottom, = set(graph) - {top, *upper, *lower}
    assert set(graph[bottom]) == set(lower)
    for i in range(5):
        j = (i+1) % 5
        assert set(graph[upper[i]]) == {top, upper[i-1], upper[j], lower[i], lower[j]}
        assert set(graph[lower[i]]) == {bottom, lower[i-1], lower[j], upper[i-1], upper[i]}


def matching_sizes(g, h, part):
    """Enumerate all perfect matchings, distinguishing parallel edges."""
    index = {x: j for j, x in enumerate(part)}
    edges = []
    for i, s in enumerate(part):
        edges.append([(index[move(q, s)], int(q != g)) for q in (g, h, inverse(h))
                      if move(q, s) != s])

    def extend(todo, n):
        if not todo:
            yield n
            return
        i = (todo & -todo).bit_length()-1
        for j, inc in edges[i]:
            if todo >> j & 1:
                yield from extend(todo ^ (1 << i) ^ (1 << j), n+inc)

    return Counter(extend((1 << len(part))-1, 0))


def polyhedra():
    for g, h in (A4, A5):
        order = 12 if g == A4[0] else 60
        parts = list(orbits(SIXES, g, h))
        hist = Counter(map(len, parts))
        assert hist == ({12: 62, 4: 24} if order == 12 else {60: 10, 20: 12})
        need = {4: (2, 1), 12: (8, 4), 20: (50, 8), 60: (12500, 24)}
        group = list(orbits(ROWS, g, h))
        assert all(len(x) == order for x in group)
        # Orbits of the same size are equivariantly isomorphic.
        # In a non-free orbit the stabilizer has order three.
        # Find a point fixed by the same stabilizer as a model point.
        for n, multiplicity in sorted(hist.items()):
            same = [t for t in parts if len(t) == n]
            model = same[0][0]
            stabilizer = [q for q in next(t for t in group if BELLS in t)
                          if move(q, model) == model]
            assert len(stabilizer)*n == order
            for t in same:
                assert any(all(move(q, s) == s for q in stabilizer) for s in t)
                if n == order:
                    check_polyhedron(g, h, t)
            scores = matching_sizes(g, h, same[0])
            assert (sum(scores.values()), max(scores)) == need[n]
            print('Orbit size', n, 'multiplicity', multiplicity, 'matchings',
                  sum(scores.values()), 'maximum Y', max(scores))


def five_input():
    """Supply the two labelled graphs, rows, and comparisons for the interval tests."""
    g, h = A5
    swaps = sorted(transpositions(g))
    assert swaps == ['35', '46']
    j = '1265437'
    assert j in ROWS and conjugate(j, g) == g and conjugate(j, h) == inverse(h)
    jd, ja = move(j, g), move(j, h)
    ends = endpoints(g, h)
    for z in jd, ja:
        assert move(z, z) == BELLS and z != BELLS
        assert {move(z, s) for s in ends} == set(ends)
    by_suffix = defaultdict(set)

    def bits(x):
        return sum(int(wins(x, *pair)) << i for i, pair in enumerate(swaps))

    def records():
        for r in ROWS:
            for t in CALL[r]:
                by_suffix[r[3:]].add(bits(r) ^ bits(t))
            q = call = -1
            if r in ends:
                u, call = boundary(g, h, r)
                q = SI[u[3:]]
            yield (RI[CALL[r][0]], RI[CALL[r][1]], RI[PREV[0][r]], RI[PREV[1][r]],
                   SI[r[3:]], bits(r), bits(move(g, r)), q, call,
                   int(r < move(jd, r)), int(r < move(ja, r)))
        for s in SIXES:
            ds, = by_suffix[s]
            assert by_suffix[move(g, s)] == {ds}
            yield SI[move(g, s)], SI[move(h, s)], ds
        group = next(t for t in orbits(ROWS, g, h) if BELLS in t)
        number = 0
        index = {}
        for n in (20, 60):
            parts = sorted(sorted(t) for t in orbits(SIXES, g, h) if len(t) == n)
            base = parts[0]
            for s in base:
                yield base.index(move(g, s)), base.index(move(h, s))
            stab = [q for q in group if move(q, base[0]) == base[0]]
            for part in parts:
                pivot = next(s for s in part if all(move(q, s) == s for q in stab))
                labels = {move(q, pivot): base.index(move(q, base[0])) for q in group}
                assert set(labels) == set(part) and set(labels.values()) == set(range(n))
                for s, t in labels.items():
                    for u in (g, h):
                        assert labels[move(u, s)] == base.index(move(u, base[t]))
                    index[s] = number, t
                number += 1
        assert number == 22
        for s in SIXES:
            yield index[s]

    return ''.join(' '.join(map(str, line))+'\n' for line in records())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--solver')
    cli.add_argument('--input', action='store_true')
    cli.add_argument('--five-input', action='store_true')
    args = cli.parse_args()
    if args.five_input:
        print(five_input(), end='')
        return
    classify(not args.input)
    if not args.input:
        polyhedra()
    if args.input:
        print(four_input(), end='')
    if args.solver:
        p = subprocess.run([args.solver], input=four_input(), text=True, check=True,
                           stdout=subprocess.PIPE)
        assert p.stdout.splitlines()[-1] == 'Total 19170275 endings 134512 depth 108'
        print(p.stdout, end='')


if __name__ == '__main__':
    main()
