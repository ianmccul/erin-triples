"""Check an integer sum of squares with a group for the missing sixes.

See omission-bound.md. Use Python 3.10+ without -O.
"""

import argparse
import lzma
from heapq import heapreplace
from pathlib import Path

from adjacent_bound import N, PAIRS, detail
from near_extent import omissions, representatives
from plain_weights import ROOT, SUFFIXES, consistent
from square_bound import E, products

TABLE = (Path(__file__).resolve().parents[1] / 'data' / 'omission-weights.xz')


def weights(path, size):
    with (lzma.open(path, 'rt') if path.suffix == '.xz' else path.open()) as f:
        unit, divisor, *constants = map(int, next(f).split())
        assert unit > 0 and divisor > 0 and len(constants) == size
        scale = unit**2
        factor, rem = divmod(scale, divisor)
        assert rem == 0
        h = [v*factor for v in constants]
        w, u, a = {}, {}, []
        for s in sorted(SUFFIXES):
            key, *v = next(f).split()
            assert key == s and len(v) == size
            w[s] = tuple(int(x)*factor for x in v)
        assert all(sum(w[s][i] for s in w) == 0 for i in range(size))
        for x in E:
            key, *v = next(f).split()
            assert key == x and len(v) == 11*size
            row = tuple(map(int, v))
            u[x] = [tuple(z*factor for z in row[7*i:7*i+7]) for i in range(size)]
            a.append([row[k:k+4] for k in range(7*size, len(row), 4)])
        assert not f.read().strip()
    return scale, h, w, u, a


def check(path=TABLE, standard=False):
    b = 195
    missing = [set(s) for s, _ in representatives(omissions(6, 0))]
    assert N == 33 and len(missing) == 2
    size = N + len(missing)
    scale, h, w, u, a = weights(path, size)
    root = [detail(ROOT, pair) for pair in PAIRS]
    diag, last = [], []
    top = [[0]*(b-1) for _ in PAIRS]
    tests = count = 0
    delta = 0

    def score(i, data):
        slots, _, (x, first), (y, second) = data
        return h[i] + sum(w[s][i] for s in slots) + u[x][i][first] - u[y][i][second]

    def fill(i, holes, tr):
        return -b*h[i] + 2*sum(w[s.translate(tr)][i] for s in holes)

    for y, dots in products(a, standard):
        tr = str.maketrans(y, ROOT)
        inv = ROOT.translate(tr)
        other = [detail(y, pair) for pair in PAIRS]
        back = [detail(inv, pair) for pair in PAIRS]
        for i, (_, need, _, _) in enumerate(root):
            heap = top[i]
            for j, (_, req, _, _) in enumerate(other):
                if not consistent(need, req):
                    continue
                value = dots[i][j] + score(i, other[j]) + score(j, back[i])
                if i == j and y == ROOT:
                    diag.append(value)
                else:
                    tests += 1
                    if value > heap[0]:
                        heapreplace(heap, value)

        # Put the single group of missing suffixes at rounds.
        for i, holes in enumerate(missing, N):
            if y == ROOT:
                last.append(dots[i][i] + 2*fill(i, holes, tr))
            for j, (_, req, _, _) in enumerate(other):
                if not holes.isdisjoint(req):
                    continue
                count += 1
                value = dots[i][j] + score(i, other[j]) + fill(j, holes, tr)
                delta = max(delta, value)

    assert tests == 2_568_627 and len(diag) == N and len(last) == 2
    upper = max(2*(d+sum(t)) + scale*sum(pair) for d, t, pair in zip(diag, top, PAIRS))
    total = b*(upper + 4*delta) + 2*max(last)
    print('Ordinary comparisons', tests, 'omission comparisons', count)
    print('Scaled bounds', upper, delta, last, 'scale', scale)
    print('Twice the total bound', total, '<', 2*834*scale)
    assert total < 2*834*scale
    print('195 bobs excluded at 5,004. The next possible count is 198.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--standard', action='store_true', help='use only the Python standard library')
    parser.add_argument('--table', type=Path, default=TABLE)
    args = parser.parse_args()
    check(args.table, args.standard)
