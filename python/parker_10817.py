"""Check the first-four counts in Joseph W Parker's Erin Triples.

The course layout is at https://complib.org/composition/10817
No external data or solver is needed. Python 3.10 or later.
"""
from collections import Counter
from itertools import combinations, permutations

from check_394 import BELLS, START, CALLING, nxt, parity, ring

# The first calling position is at rounds. Within a course there are seven
# calling positions. The first stands in column 1, the last in column 7.
SINGLE = 'SPBBBBP'
PLAIN = 'PPBBPPP'
A = SINGLE + 'SPBBPPP'
B = SINGLE + 'PPBBBBP' + 'SPBBPPP'
C = PLAIN + A*4 + B
WORD = C*4 + PLAIN + A*2 + B*2 + C*4 + PLAIN + A*3 + PLAIN + A + B


def parker():
    assert len(WORD) == 840 and Counter(WORD) == {'B': 360, 'S': 98, 'P': 382}
    r = BELLS
    starts, seen, heads = set(), set(), []
    for j, c in enumerate(WORD, 1):
        assert r not in seen
        seen.add(r)
        # First swap 12 and 34. Then P swaps 56, B swaps 67,
        # and a single leaves the back three where they were.
        a, b, d, e, x, y, z = r
        u = b+a+e+d+{'P': y+x+z, 'B': x+z+y, 'S': x+y+z}[c]
        rows = ring(u, '-')
        for t in rows[:-1]:
            assert t not in seen
            seen.add(t)
        r = rows[-1]
        starts.add(u if not parity(u) else r)
        if j % 7 == 0:
            heads.append(r)
    assert r == BELLS and len(seen) == 5040
    assert len(starts) == len({x[3:] for x in starts}) == 840
    assert heads[:3] == ['5324167', '4136527', '2316457']
    assert heads[8:12] == ['6351247', '1234657', '4526137', '3256417']
    assert heads[47] == '6215347' and heads[106] == '6243517'
    c = Counter(r[:4] for r in starts)
    assert c == Counter(nxt(r)[0][:4] for r in starts)
    return c


def fronts(rim):
    """A front can be read round a pentagon with either orientation."""
    for i, corner in enumerate(rim):
        near = [rim[(i+j)%5] for j in (1, -1)]
        far = [rim[(i+j)%5] for j in (2, -2)]
        for a, c in permutations(far):
            for b, d in permutations(near):
                yield a+b+c+d


def pentagons(counts):
    out = {}
    for group in combinations(BELLS, 5):
        for rest in permutations(group[1:]):
            if rest[0] > rest[-1]:
                continue
            rim = group[0]+''.join(rest)
            group_fronts = frozenset(fronts(rim))
            assert len(group_fronts) == 20
            if all(counts[q] == 3 for q in group_fronts):
                key = ''.join(sorted(set(BELLS) - set(group)))
                assert key not in out
                out[key] = (rim, group_fronts)
    return out


def aligned():
    tr = str.maketrans(BELLS, '1243765')
    return Counter({q.translate(tr): n for q, n in parker().items()})


def main():
    c = parker()
    assert Counter(c.values()) == {3: 60, 2: 180, 1: 300}
    group = pentagons(c)
    rims = {k: p for k, (p, _) in group.items()}
    assert rims == {'17': '24635', '27': '14365', '37': '15426',
                    '47': '12356', '57': '12643', '67': '13254'}
    print('Parker. The two bells omitted and the five in order')
    for k in sorted(rims):
        print(k, rims[k])
    hits = Counter(x for _, g in group.values() for x in g)
    assert len(hits) == 60 and set(hits.values()) == {2}
    assert all(len(a & b) == 4 for (p, a), (q, b) in combinations(group.values(), 2))
    print('Each of the 60 full fronts occurs in two such pentagons.')
    a = aligned()
    b = Counter(r[:4] for r in ring(START, ''.join(CALLING.split()))[5::6])
    assert {k: p for k, (p, _) in pentagons(b).items()} == {'57': '12634'}
    print('394. The sole pentagon omits 57 and runs 12634.')
    for q in fronts('12634'):
        x, y, z, w = q
        assert a[q] == b[q] == 3
        assert a[y+x+w+z] == b[x+y+w+z] == 1
        assert b[y+x+w+z] == a[x+y+w+z] == 2
    print('All twenty triples agree. All twenty pairs of 1 and 2 are interchanged.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    main()
