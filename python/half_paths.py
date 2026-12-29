"""Open extents at which either a plain or a bob would repeat the halfway row.

Check the cheaper examples by ringing open_5039.py --bobs 406. For
the enumeration use the same partition file as half_choices.py.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from boundary import B, P
from check_parts import BELLS
from half_choices import routes
from long_repeat import F, play
from open_5039 import formatted
from row_partitions import SUFFIXES, partitions, setup


def cuts(first, second):
    """Generate each crossing once. Put first the half entered by F."""
    by_joint = defaultdict(list)
    (r, u), (s, v) = first, second
    a, x = play(r, u)
    b, y = play(s, v)
    assert x == r and y == s
    for i, w in enumerate(a):
        by_joint[P[w][:4]].append((i, w))
    for j, z in enumerate(b):
        for i, w in by_joint.get(P[z][:4], []):
            if u[i] != v[j]:
                assert F[w] == b[(j+1) % 420] and F[z] == a[(i+1) % 420]
                continue
            before, after = (P, B) if u[i] == 'P' else (B, P)
            if before[z] == F[w]:
                assert before[w] == after[z]
                yield second, j, first, i
            else:
                assert before[z] == after[w] and before[w] == F[z]
                yield first, i, second, j


def calling(first, i, second, j):
    (_, u), (_, v) = first, second
    assert u[i] == v[j] and len(u) == len(v) == 420
    z = u[i+1:]+u[:i]+('P' if u[i] == 'B' else 'B')+v[j+1:]+v[:j]
    starts, end = play(BELLS, z+'F')
    assert end == BELLS and len({r[3:] for r in starts}) == 840
    assert starts[420][:4] == BELLS[:4]
    return z


def score(w):
    # 59 complete lines of 14 and the 13 calls of the last line.
    return len({w[i:i+14] for i in range(0, 840, 14)})


def check(case, data):
    pairs, paths, cheap = Counter(), Counter(), set()
    for row, side in partitions(case, data, halves=True):
        _, x, _ = routes(side)
        _, y, _ = routes(set(SUFFIXES)-side)
        assert len(x)*len(y) == row[3]
        for a, b in product(x, y):
            cost = (a[1]+b[1]).count('B')
            pairs[cost] += 5040//row[2]
            if cost == 408:
                assert sorted((a[1].count('B'), b[1].count('B'))) == [183, 225]
                assert row[2] == 1
            for u, i, v, j in cuts(a, b):
                total = cost+(-2 if u[1][i] == 'B' else 1)
                paths[total] += 5040//row[2]
                if total == 406:
                    w = calling(u, i, v, j)
                    assert w.count('B') == 406
                    assert w not in cheap and w[::-1] not in cheap
                    cheap.update((w, w[::-1]))
    assert min(pairs) == 408 and pairs[408] == 15120 and sum(pairs.values()) == 8_835_120
    assert min(paths) == 406 and all(k % 2520 == 0 for k in paths.values())
    words = {i: k//2520 for i, k in paths.items()}
    assert len(cheap) == words[406] == 312 and sum(words.values()) == 361218
    assert sum(w[:419].count('B') == 182 for w in cheap) == 156
    assert all(w[419] == 'P' and w[:419].count('B') in (182, 224) for w in cheap)
    other = Counter()
    for z in cheap:
        rows, end = play(BELLS, z+'F')
        assert end == BELLS and rows[420] == '1234756'
        other[6*rows.index('1234675') if '1234675' in rows else None] += 1
    assert other == {None: 240, 4848: 36, 192: 36}
    best, = [w for w in cheap if score(w) <= 39]
    assert formatted(best) == (Path(__file__).resolve().parents[1] / 'callings' / 'open-5039-406.txt').read_text()
    print('Labelled closed pairs', sorted(pairs.items()))
    print('Open words from rounds', sorted(words.items()))
    print('Cheapest words', len(cheap), 'second cut', other)
    print('Verified the unique 406 with 39 distinct lines')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    p.add_argument('records', type=Path)
    args = p.parse_args()
    data = [tuple(map(int, line.split())) for line in args.records.read_text().splitlines()]
    check(setup(args.data), data)
