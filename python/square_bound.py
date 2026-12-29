"""A sum of integer squares certifies a lower bound of 198 bobs.

This concerns any cover without an all-plain block. See square-bound.md.
NumPy speeds up the integer dot products if available.
"""

import argparse
from pathlib import Path

from plain_weights import B, EVEN, P, PREVIOUS, ROOT, SUFFIXES, consistent

E = sorted(EVEN)
INDEX = {x: i for i, x in enumerate(E)}
GROUPS = ([(i,) for i in range(1, 4)] +
          [(i, j) for i in range(4, 8) for j in range(1, 4)])
N = len(GROUPS)
TYPES = range(N)
UNIT = 20_000
SCALE = UNIT**2
TABLE = (Path(__file__).resolve().parents[1] / 'data' / 'square-weights.txt')


def weights():
    with TABLE.open() as f:
        assert int(next(f)) == UNIT
        w, u, a = {}, {}, []
        for s in sorted(SUFFIXES):
            key, *values = next(f).split()
            assert key == s and len(values) == N
            w[s] = tuple(map(int, values))
        assert all(sum(w[s][i] for s in w) == 0 for i in TYPES)
        for x in E:
            key, *values = next(f).split()
            assert key == x and len(values) == N+N*N
            t = tuple(map(int, values))
            u[x] = t[:N]
            a.append([t[N+N*i:2*N+N*i] for i in TYPES])
        assert not f.read().strip()
    return w, u, a


def products(a, standard):
    """For each y, sum a_i(y t) . a_j(t) over all even t."""
    size = len(a[0])
    width = len(a[0][0])
    assert len(a) == len(E) and all(len(t) == size and all(len(r) == width for r in t) for t in a)
    if not standard:
        try:
            import numpy as np
        except ImportError:
            standard = True
    if not standard:
        bound = max(abs(v) for m in a for r in m for v in r)
        assert width*len(a)*bound**2 < 2**63
        matrix = np.array(a, dtype=np.int64)
    else:
        # Python 3.12 and later have a faster integer dot product.
        try:
            from math import sumprod
        except ImportError:
            def sumprod(x, y):
                return sum(p*q for p, q in zip(x, y))

        def flatten(perm):
            return [[v for t in perm for v in a[t][i]] for i in range(size)]
        fixed = flatten(range(len(E)))
    for y in E:
        tr = str.maketrans(ROOT, y)
        perm = [INDEX[t.translate(tr)] for t in E]
        if standard:
            yield y, [[sumprod(u, v) for v in fixed] for u in flatten(perm)]
        else:
            yield y, np.einsum('til,tjl->ij', matrix[perm], matrix).tolist()


def group(x, lengths):
    """Each run has its final bob. Record the neighbouring starts too."""
    r = x
    prescribed = {}
    for size in lengths:
        for i in range(size):
            first = i == 0
            last = i == size-1
            prescribed[r[3:]] = (r, 'B' if first else 'P', 'B' if last else 'P')
            r = B[r] if last else P[r]
    used = set(prescribed)
    t = PREVIOUS[x]
    prescribed[t[3:]] = (t, '-', 'B')
    prescribed[r[3:]] = (r, 'B', '-')
    assert len(prescribed) == sum(lengths)+2
    return used, prescribed, r


def check(standard=False):
    w, u, a = weights()
    root = [group(ROOT, c) for c in GROUPS]
    largest, trials, diag = -10**30, 0, []

    def score(i, y, detail):
        slots, _, end = detail
        return sum(w[s][i] for s in slots) + u[y][i] - u[end][i]

    for y, dots in products(a, standard):
        inv = ROOT.translate(str.maketrans(y, ROOT))
        other = [group(y, c) for c in GROUPS]
        back = [group(inv, c) for c in GROUPS]
        for i, (used, need, _) in enumerate(root):
            for j, (slots, req, _) in enumerate(other):
                same = i == j and y == ROOT
                if not same and (not used.isdisjoint(slots) or not consistent(need, req)):
                    continue
                value = dots[i][j] + score(i, y, other[j]) + score(j, inv, back[i])
                if same:
                    c = GROUPS[i]
                    assert 7*value < (30*len(c)-7*sum(c))*SCALE
                    diag.append(value)
                else:
                    assert value <= UNIT, (i, j, y, value)
                    trials += 1
                    largest = max(largest, value)
    assert len(diag) == N and trials == 532433 and largest == 16684
    assert 7*195**2*UNIT + (30*195-7*840)*SCALE < 0
    print('Self scores', *diag)
    print('Distinct pairs', trials, 'maximum', largest)
    print('More than 195 bobs. Divisibility by three gives at least 198.')
    return diag, largest


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--standard', action='store_true',
                        help='use only the Python standard library, slower')
    check(parser.parse_args().standard)
