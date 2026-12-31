"""The 360 candidate sets of eight pairings from six systems and 60 circles.

Pure combinations of the bell names. The tests of actual Erin joins are
separate. Compare this construction with the direct choice of eight.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from eight_pairings import BELLS, MATCH, FIVE, EIGHT, WREN, pairing, classify, multiplicities

ALL = frozenset(range(15))


def circles():
    for y in permutations(BELLS[1:]):
        if y[0] < y[-1]:
            w = BELLS[0]+''.join(y)
            yield w, frozenset(MATCH.index(pairing(v)) for v in (w, w[1:]+w[0]))


def edges(ids):
    return frozenset(p for i in ids for p in MATCH[i])


def disjoint(x, y):
    return not set(MATCH[x]).intersection(MATCH[y])


def eight(f, ring):
    k = f & ring
    if not k:
        return 'C', ALL-f-ring
    if len(k) == 1:
        i, = k
        rest = {x for x in ALL-f-ring if disjoint(x, i)}
        return 'A', f | rest
    p, q = ring
    rest = {x for x in ALL-f if not disjoint(x, p) and not disjoint(x, q)}
    return 'B', f | rest


def triangles(w):
    return frozenset(''.join(sorted(p)) for half in (w[::2], w[1::2])
                     for p in combinations(half, 2))


def signature(f, lines):
    return tuple(len(lines.intersection(MATCH[i])) for i in sorted(f))


def main():
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    rings = list(circles())
    assert len(rings) == len({r for w, r in rings}) == 60
    assert all(len(r) == 2 and len(edges(r)) == 6 for w, r in rings)
    assert all(sum(r <= f for f in FIVE) == 1 for w, r in rings)
    graphs = {edges(r) for w, r in rings} | {triangles(w) for w, r in rings}
    assert len(graphs) == 70
    seen = set()
    by_graph = defaultdict(Counter)
    for f in FIVE:
        vectors = {signature(f, lines) for lines in graphs}
        assert len(vectors) == 70
        assert Counter(tuple(sorted(v, reverse=True)) for v in vectors) == {
            (3, 3, 0, 0, 0): 10, (3, 1, 1, 1, 0): 20,
            (2, 2, 1, 1, 0): 30, (2, 2, 2, 0, 0): 10}
        by_shape = Counter()
        for w, ring in rings:
            shape, t = eight(f, ring)
            assert len(t) == 8 and classify(t) == shape
            assert t not in seen
            seen.add(t)
            counts = multiplicities(t)
            singles = frozenset(x for x in counts if counts[x] == 1)
            assert singles == (triangles(w) if shape == 'B' else edges(ring))
            by_shape[shape] += 1
            by_graph[singles][shape] += 1
        assert by_shape == Counter(A=20, B=10, C=30)
        if f == WREN:
            print('For Wren’s five', dict(sorted(by_shape.items())))
    direct = {frozenset(t) for t in EIGHT if max(multiplicities(t).values()) == 2}
    assert seen == direct and len(seen) == 360
    assert all(by_graph[edges(r)] == Counter(A=2, C=3) and
               by_graph[triangles(w)] == Counter(B=6) for w, r in rings)
    print('All 360 sets occur once. All 70 drawings have distinct five counts.')
    print('Each circle occurs on its own as 2 A and 3 C. Each pair of triangles occurs as 6 B.')


if __name__ == '__main__':
    main()
