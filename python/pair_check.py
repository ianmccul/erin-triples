"""Check the second count of all close pairs against the first one.

Usage: python3 pair_check.py db [pair-cross-check.txt ...]
Each log is output from verify_pairs.cpp. The order is immaterial.
"""
import argparse
from collections import Counter
from pathlib import Path

from calling_pairs import N, db, results, display, letters, verify
from move46 import MIDS, pair

HERE = Path(__file__).resolve().parents[1]


def read(lines):
    parts, near = {}, []
    for line in lines:
        tag, *values = line.split()
        if tag == 'done':
            part, count, rev, tried, passed = map(int, values)
            assert 0 <= part < count <= N and rev in [0, 1]
            assert (rev, part) not in parts
            n = len(range(part, N, count))
            assert tried == (N*n if rev else part*n+count*(n*(n-1)//2))
            assert 0 <= passed <= tried
            parts[rev, part] = count
        else:
            assert tag == 'near'
            rev, diff, a, i, b, j, x, y = map(int, values)
            assert rev in [0, 1] and 0 <= x < N and 0 <= y < N and (rev or y < x)
            assert diff <= (92 if rev else 32)
            near.append((rev, diff, a, i, b, j, x, y))
    count, = set(parts.values())
    assert len(parts) == 2*count and len(set(near)) == len(near)
    return near


def check(file, logs):
    sizes, first = results((HERE / 'data' / 'calling-distances.txt').read_text(), N)
    assert display(sizes, first) == (HERE / 'data' / 'calling-distances.tsv').read_text()
    near = read(s for p in logs for s in p.read_text().splitlines())
    requested = {idx for row in near for idx in row[-2:]}
    ranks = Counter()
    words = {}
    for ix, (bobs, bits) in enumerate(db(file)):
        if ix in requested:
            words[ix] = bobs, ranks[bobs], letters(bits)
        ranks[bobs] += 1
    assert ranks == sizes and requested == words.keys()
    example = set()
    observed = Counter()
    for rev, diff, a, i, b, j, x, y in near:
        assert words[x][:2] == (a, i) and words[y][:2] == (b, j)
        u, v = words[x][-1], words[y][-1]
        if rev:
            v = v[::-1]
            example.add((u, v))
        assert sum(p != q for p, q in zip(u, v, strict=True)) == diff
        verify(u, False)
        verify(v, bool(rev))
        if (a, i) > (b, j):
            a, i, b, j = b, j, a, i
        observed[rev, diff, a, b, (a, i) == (b, j)] += 1
    expected = Counter()
    for group in first.values():
        for r in group:
            threshold = 92 if r.reverse else 32
            assert r.distance >= threshold
            if r.distance == threshold:
                same = (r.left, r.i) == (r.right, r.j)
                factor = 2 if r.reverse and not same else 1
                expected[r.reverse, threshold, r.left, r.right, same] = factor*r.ties
    assert observed == expected and len(near) == 7
    assert example == {(a, b) for k in MIDS for u, v in [pair(k)]
                       for a, b in [(u, v), (v[::-1], u[::-1])]}
    print(f'Cross-checked {N*N:,} comparisons between families and {N*(N-1)//2:,} within A')
    print('All six pairs at distance 92 and the single pair in A at 32 agree')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('logs', type=Path, nargs='*')
    args = parser.parse_args()
    check(args.binary, args.logs or [HERE / 'data' / 'pair-cross-check.txt'])
