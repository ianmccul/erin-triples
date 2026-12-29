"""Check an integer sum of squares on adjacent pairs of runs in Erin.

A cover with no all-plain block needs at least 201 bobs. See adjacent-runs.md.
"""

import argparse
import lzma
from pathlib import Path

from near_extent import omissions, representatives
from plain_weights import B, ROOT, SUFFIXES, consistent, run
from square_bound import E, group, products

PAIRS = [(i, j) for i in range(1, 8) for j in range(1, 8) if min(i, j) <= 3]
N = len(PAIRS)
TABLE = (Path(__file__).resolve().parents[1] / 'data' / 'adjacent-weights.xz')


def weights(path=TABLE):
    with (lzma.open(path, 'rt') if path.suffix == '.xz' else path.open()) as f:
        unit = int(next(f))
        assert unit > 0
        w, u, a = {}, {}, []
        for s in sorted(SUFFIXES):
            key, *v = next(f).split()
            assert key == s and len(v) == N
            w[s] = tuple(map(int, v))
        assert all(sum(w[s][i] for s in w) == 0 for i in range(N))
        for x in E:
            key, *v = next(f).split()
            assert key == x and len(v) == (7+N)*N
            row = tuple(map(int, v))
            u[x] = [row[7*i:7*i+7] for i in range(N)]
            a.append([row[k:k+N] for k in range(7*N, len(row), N)])
        assert not f.read().strip()
    return unit**2, w, u, a


def detail(x, pair):
    i, j = pair
    slots, req, _ = group(x, pair)
    second = B[run(x, i)[-1]]
    assert req[second[3:]][:2] == (second, 'B')
    return slots, req, (x, i-1), (second, j-1)


def missing_prices(scale, w):
    """Allow any five missing sixes that pass the omission equations."""
    lines = TABLE.with_name('adjacent-prices.txt').read_text().splitlines()
    unit = int(lines[0])
    cases = list(representatives(omissions(5, 0)))
    assert unit == 10**6 and len(lines) == 5 and len(cases) == 4
    tests = 0
    for (missing, _), line in zip(cases, lines[1:]):
        prices = dict(zip(sorted(SUFFIXES), map(int, line.split()), strict=True))
        assert min(prices.values()) >= 0 and 5*sum(prices.values()) <= 81*unit
        print('Missing', *missing, 'total price', sum(prices.values()), '/', unit)
        bad = set(missing)
        for x in E:
            tr = str.maketrans(x, ROOT)
            rows = [w[s.translate(tr)] for s in missing]
            for i, pair in enumerate(PAIRS):
                slots, req, _ = group(x, pair)
                if not bad.isdisjoint(req):
                    continue
                tests += 1
                price = sum(prices[s] for s in slots)
                assert scale*price >= 8*unit*sum(r[i] for r in rows)
    print('Price inequalities checked', tests)
    assert 193*(4_237_000 + 192*12) + 16_200_000 < 835_000_000
    print('More than 193 bobs at 5,010. The residue is one, giving at least 196.')


def check(standard=False, path=TABLE):
    scale, w, u, a = weights(path)
    root = [detail(ROOT, pair) for pair in PAIRS]
    largest, tested, diag = 0, 0, []

    def score(i, data):
        slots, _, (x, first), (y, second) = data
        return sum(w[s][i] for s in slots) + u[x][i][first] - u[y][i][second]

    for y, dots in products(a, standard):
        inv = ROOT.translate(str.maketrans(y, ROOT))
        other = [detail(y, pair) for pair in PAIRS]
        back = [detail(inv, pair) for pair in PAIRS]
        for i, (_, need, _, _) in enumerate(root):
            for j, (_, req, _, _) in enumerate(other):
                if not consistent(need, req):
                    continue
                value = dots[i][j] + score(i, other[j]) + score(j, back[i])
                if i == j and y == ROOT:
                    diag.append(value)
                else:
                    tested += 1
                    largest = max(largest, value)

    assert len(diag) == N == 33
    upper = max(2*x + scale*sum(pair) for x, pair in zip(diag, PAIRS))
    print('Pairs of runs', N, 'distinct comparisons', tested)
    print('Largest corrected diagonal, doubled', upper, 'scale', scale)
    print('Maximum for distinct groups', largest)
    assert tested == 2_568_627 and 0 < 1000*upper <= 2*4237*scale
    assert largest == 41_078 and 10**6*largest <= 12*scale
    assert 198*(4_237_000 + 197*12) < 840_000_000
    print('More than 198 bobs. Divisibility by three gives at least 201.')
    missing_prices(scale, w)
    return diag, largest


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--standard', action='store_true',
                        help='use only the Python standard library, considerably slower')
    check(parser.parse_args().standard)
