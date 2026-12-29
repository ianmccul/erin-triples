"""Second check of the word tallies and five-bob exclusions.

Compute the full truth table locally at each suffix and transform by
finite differences. All 60 kinds, including those with no mixed cover.
"""
from collections import Counter, defaultdict
from sys import argv

from boundary_space import indices
from call_words import FIVE, form, polynomial, project
from check_kinds import read_kinds
from mixed_census import Family


def check(case, histogram):
    base = case.base
    changes = {h: (1 << j, v) for j, t in enumerate(case.changes) for h, v in t.items()}
    assert len(changes) == sum(map(len, case.changes))
    coefficients = defaultdict(int)
    prohibited = []
    for head in base:
        frontier, involved = {head}, 0
        for _ in range(5):
            following = set()
            for h in frontier:
                following.add(base[h])
                if h in changes:
                    bit, v = changes[h]
                    involved |= bit
                    following.add(v)
            frontier = following
        histogram[involved.bit_count()] += 1
        variables = [1 << i for i in indices(involved)]
        settings = [0]
        for v in variables:
            settings.extend([t | v for t in settings])
        values, returning = [], defaultdict(list)
        for mask in settings:
            h, code = head, 0
            path = []
            for _ in range(5):
                v = base[h]
                if h in changes and changes[h][0] & mask:
                    v = changes[h][1]
                d, e, f, g = h
                assert v[1:] in (g+d+f, d+f+g)
                code = 2*code + (v[1:] == d+f+g)
                path.append(v)
                h = v
            values.append(1 << code)
            if code == 31:
                assert h == head
                returning[tuple(path)].append(mask)
        for masks in returning.values():
            on = off = involved
            for mask in masks:
                on &= mask
                off &= ~mask
            assert len(masks) == 1 << (involved ^ on ^ off).bit_count()
            prohibited.append((on, off))
        for j in range(len(variables)):
            step = 1 << j
            for x in range(len(values)):
                if x & step:
                    values[x] ^= values[x ^ step]
        for x, v in zip(settings, values):
            coefficients[x] ^= v
    assert Counter(prohibited) == Counter(case.bob_blocks * 5)
    assert FIVE[0] == 'PPPPP' and FIVE[-1] == 'BBBBB'
    unpack = list(map(form, FIVE))
    want = {x: project(v, unpack) for x, v in polynomial(case).items()}
    assert want == {x: v for x, v in coefficients.items() if v}


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    histogram = Counter()
    for data in read_kinds(argv[1]):
        check(Family(*data), histogram)
    assert sum(histogram.values()) == 60*840
    print('Covering switches per suffix', sorted(histogram.items()))
    print('Checked', sum((1 << k)*v for k, v in histogram.items()), 'local assignments.')


if __name__ == '__main__':
    main()
