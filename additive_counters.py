"""Check additive-counters.md by the place notation and finite-field ranks."""
import argparse
from itertools import combinations, product
from math import comb

from check_parts import BELLS, EVEN, SLOW, ring, wins

STARTS = sorted(EVEN)
INDEX = {r: i for i, r in enumerate(STARTS)}
NEXT = {r: tuple(list(ring(r, SLOW+c))[-1] for c in '75') for r in STARTS}
PAIRS = list(combinations(BELLS, 2))
SUFFIX = sorted({r[3:] for r in EVEN})
G = str.maketrans(BELLS, '2315647')
SPECIAL = ('123', '456', '132', '465')


def rotate(x):
    return x[1:]+x[0]


def cyclic(x):
    return min(x, rotate(x), rotate(rotate(x)))


def basis_values(r):
    x = tuple(int(wins(r, a, b)) for a, b in PAIRS)
    assert sum(x) % 2 == 1
    return (*x, (sum(x)-1)//2)


def difference(v, w):
    return tuple(a-b for a, b in zip(v, w))


def equations(call):
    """Rows on the 2,520 values of an arbitrary counter."""
    for r in STARTS:
        s = rotate(r[:3])+r[3:]
        t = rotate(s[:3])+s[3:]
        if r > min(s, t):
            continue
        a, b = NEXT[r]
        for y in (s, t):
            for z, w in zip((a, b), NEXT[y]):
                yield [(INDEX[r], 1), (INDEX[y], -1), (INDEX[z], -1), (INDEX[w], 1)]
        if not call:
            for y in (r, s, t):
                v, w = NEXT[y]
                yield [(INDEX[v], 1), (INDEX[w], -1)]


def rank(rows, p):
    pivots = {}
    for row in rows:
        a = {}
        for i, t in row:
            a[i] = (a.get(i, 0)+t) % p
            if not a[i]:
                del a[i]
        while a:
            j = min(a)
            if j not in pivots:
                u = pow(a[j], -1, p)
                pivots[j] = {k: v*u % p for k, v in a.items()}
                break
            f = a[j]
            for k, v in pivots[j].items():
                a[k] = (a.get(k, 0)-f*v) % p
                if not a[k]:
                    del a[k]
    return len(pivots)


def comparison_check():
    values = {r: basis_values(r) for r in STARTS}
    increments = {}
    for r in STARTS:
        a, b, c, d, e, f, g = r
        y = b+c+a+d+e+f+g
        w = difference(values[r], values[y])
        h = tuple(int(c == j and i in a+b) - int(c == i and j in a+b)
                  for i, j in PAIRS)
        assert w == (*h, sum(h)//2)
        for u, v in zip(NEXT[r], NEXT[y]):
            assert difference(values[u], values[v]) == w
            z = difference(values[u], values[r])
            assert increments.setdefault(r[3:], z) == z
    assert len(increments) == 840
    assert all(sum(z) == 0 for z in zip(*increments.values()))
    # Independence of the 21 chosen comparisons modulo tail functions.
    for p in (2, 3):
        rows = []
        for r in STARTS:
            v = values[rotate(r[:3])+r[3:]]
            rows.append(list(enumerate(difference(values[r], v)[1:])))
        assert rank(rows, p) == 21
    print('All 2,520 even starts pass the comparison identities.')


def clock_check():
    triples = {cyclic(s[1:]) for s in SUFFIX}
    assert len(triples) == 70
    phase = {b: i for word in ('123', '456') for i, b in enumerate(word)}
    base = {}
    for t in sorted(triples):
        if t in SPECIAL:
            assert cyclic(t.translate(G)) == t
        elif t not in base:
            for j in range(3):
                assert t not in base
                base[t] = j
                t = cyclic(t.translate(G))
    assert len(base) == 66

    def clock(t):
        q = cyclic(t)
        return base[q] if q in base else phase[t[0]]

    def rep(s):
        return min(s, s.translate(G), s.translate(G).translate(G))

    increments = {}
    for r in STARTS:
        d, e, f, g = r[3:]
        k = cyclic(d+f+g)
        delta = (clock(d+f+g)-clock(e+f+g)) % 3
        assert (clock(r[4:].translate(G))-clock(r[4:])) % 3 == 1
        assert rep(r[3:]) != rep(e+d+f+g)
        for i, t in enumerate(NEXT[r]):
            assert t[4:] == (g+d+f, d+f+g)[i]
            inc = (clock(t[4:])-clock(e+f+g)) % 3
            given = int(k in SPECIAL[2:])-int(k in SPECIAL[:2])
            assert inc == (delta + (i == 0)*given) % 3
            assert increments.setdefault((rep(r[3:]), i), inc) == inc
    assert len(increments) == 560
    assert sum(n for (_, call), n in increments.items() if call) % 3 == 0
    for p in product(range(5), repeat=4):
        b = [4-x for x in p]
        assert (-p[0]-p[1]+p[2]+p[3]) % 3 == (b[0]+b[1]-b[2]-b[3]) % 3
    assert sum(comb(4, j)**3 for j in range(5)) == 346
    print('Checked the four-count shift on all 280 orbits of suffixes, both calls.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--primes', type=int, nargs='+', default=(2, 3))
    args = parser.parse_args()
    comparison_check()
    clock_check()
    for prime in args.primes:
        assert prime >= 2 and all(prime % d for d in range(2, prime))
        dims = [2520-rank(equations(call), prime) for call in (False, True)]
        assert dims == [91, 231]
        print('Modulus', prime, 'counter dimensions', *dims, flush=True)
