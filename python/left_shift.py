"""Check a direct obstruction to a left three-part shift in a metabelian group.

Use Python 3.10+ with assertions, without any additional packages.
Each line of left-shift.xz specifies a triangle or square, the seven
coordinates at its start, and an integer coefficient. The checker uses
no lists of covers and no records of how the coefficients were found.
See group-counters.md.
"""
import argparse
import lzma
from collections import Counter
from functools import cache
from itertools import permutations
from pathlib import Path

from metabelian import reduce

LETTERS = '1234567'
SHIFT = str.maketrans(LETTERS, '2315647')
PAIRS = ('12', '14', '15', '16', '17', '45', '47')
LOOPS = ('123', '132', '456', '465')
ZERO = (0,)*7


@cache
def orbit(s):
    t = s.translate(SHIFT)
    u = t.translate(SHIFT)
    assert u.translate(SHIFT) == s
    return min(s, t, u)


def pair(a, b):
    x, y = orbit(a+b), orbit(b+a)
    assert (x in PAIRS) != (y in PAIRS)
    return tuple((q == x)-(q == y) for q in PAIRS)


def plus(u, v):
    return tuple(i+j for i, j in zip(u, v, strict=True))


@cache
def weight(s):
    a, b, c = s
    return plus(pair(c, a), pair(c, b))


@cache
def walk(s):
    """The labels of the directed steps, always in forward order."""
    assert len(set(s)) == len(s) and set(s) <= set(LETTERS)
    if len(s) == 3:
        a, b, c = s
        w = (a+b+c, b+c+a, c+a+b)
    else:
        a, b, c, d = s
        w = (a+b+c, c+d+b, c+d+a, a+b+d)
    return tuple(map(orbit, w))


def abelianization():
    triples = [''.join(p) for p in permutations(LETTERS, 3)]
    names = sorted(set(map(orbit, triples)))
    assert len(names) == 70
    assert all(weight(x) == weight(orbit(x)) for x in triples)
    assert {s for s in names if weight(s) == ZERO} == set(LOOPS)
    words = [walk(''.join(p)) for k in (3, 4) for p in permutations(LETTERS, k)]
    assert all((x, x, x) in words for x in LOOPS)
    for w in words:
        v = ZERO
        for x in w:
            v = plus(v, weight(x))
        assert v == ZERO
    # Triangular integral pivots of absolute value one exhibit a
    # primitive lattice of relations. The weights have complementary rank.
    col = {s: i for i, s in enumerate(reversed(names))}
    basis = reduce([Counter(col[x] for x in w) for w in words])
    image = reduce([dict(enumerate(weight(x))) for x in names])
    assert len(image) == 7 and len(basis) == 63
    assert all(abs(row[k]) == 1 for k, row in basis.items())
    print('Generators', len(names), 'unit pivots', len(basis), 'weight rank', len(image))


def verify(path):
    edges = Counter()
    number = Counter()
    with lzma.open(path, 'rt', encoding='ascii') as stream:
        for line in stream:
            name, *values = line.split()
            *start, multiplier = map(int, values)
            assert len(start) == 7 and multiplier
            start = tuple(start)
            v = start
            for x in walk(name):
                edges[x, v] += multiplier
                v = plus(v, weight(x))
            assert v == start
            number[len(name)] += 1
    # First check every ordinary edge over the integers. Only a loop
    # spelling one of the four cubes [abc]^3 = 1 has period three here.
    assert all(not n for (x, v), n in edges.items() if x not in LOOPS)
    left = {(x, v): n % 3 for (x, v), n in edges.items() if n % 3}
    assert left == {('123', ZERO): 1}
    print('Triangles', number[3], 'squares', number[4], 'edge labels', len(edges))
    print('Only [123] at the origin remains, with coefficient one modulo three.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('certificate', type=Path, nargs='?',
                   default=(Path(__file__).resolve().parents[1] / 'data' / 'left-shift.xz'))
    abelianization()
    verify(p.parse_args().certificate)
