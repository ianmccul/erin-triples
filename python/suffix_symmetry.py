"""Symmetries of the rows of a true block. See suffix-symmetry.md.

Uses only the standard library. --quick checks the examples and the
5- and 7-cycle argument without enumerating the subgroups of S7.
"""
import argparse
from collections import Counter
from functools import cache
from itertools import combinations, product
from pathlib import Path

from check_kinds import NEXT
from check_parts import BELLS, EVEN, ROWS, wins
from four_quarters import closed, part_end, subgroup
from parity_groups import classes

SUFFIXES = {r[3:] for r in EVEN}
TRANSLATIONS = {u: str.maketrans(BELLS, u) for u in ROWS}


def mul(x, y):
    return y.translate(TRANSLATIONS[x])


def inverse(x):
    return BELLS.translate(str.maketrans(x, BELLS))


def conjugate(x, g):
    return mul(x, mul(g, inverse(x)))


def group(generators):
    seen, todo = {BELLS}, [BELLS]
    for u in todo:
        for g in generators:
            v = mul(g, u)
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


def action(g, s):
    if g not in EVEN:
        s = s[1]+s[0]+s[3]+s[2]
    return mul(g, s)


def orbits(elements):
    remaining = SUFFIXES.copy()
    while remaining:
        s = min(remaining)
        w = {action(g, s) for g in elements}
        assert w <= remaining
        remaining -= w
        yield sorted(w)


def check_odd():
    """Check independently that any larger even group has a multiplier."""
    for p, g in [(5, '2345167'), (7, '2345671')]:
        h = set(subgroup(g))
        assert len(h) == p
        multipliers = {x for x in EVEN if conjugate(x, g) in h-{g}}
        outside = EVEN-h
        tally = Counter()
        while outside:
            x = min(outside)
            k = group([g, x])
            assert not k.isdisjoint(multipliers)
            tally[len(k)] += 1
            # All these replacements of x generate the very same subgroup with g.
            outside -= {mul(a, mul(v, b)) for a, b, v in product(h, h, [x, inverse(x)])}
        print('Prime', p, 'extensions checked', sum(tally.values()), dict(sorted(tally.items())))
        assert sum(tally.values()) == {5: 62, 7: 34}[p]


@cache
def increments(pair):
    a, b = pair
    out = {}
    for r, ends in NEXT.items():
        for t in ends:
            delta = int(wins(t, a, b))-int(wins(r, a, b))
            assert out.setdefault(r[3:], delta) == delta
    assert len(out) == 840
    return out


# Each tuple gives an integer linear combination of signed increments
# and a divisor. For unlisted groups the half-turn test vanishes directly.
CERTIFICATES = {
    12: ([(1, '12')], 1),
    14: ([(1, '14')], 1),
    16: ([(1, '12'), (1, '13'), (1, '23')], 4),
    25: ([(1, '12'), (4, '14')], 4),
}


def check_orbits(j, w, g):
    pair = next(a+b for a, b in combinations(BELLS, 2) if mul(g, a+b) == b+a)
    terms, divisor = CERTIFICATES.get(j, ([], 1))
    bit_count = 0
    for o in w:
        flips = sum(abs(increments(pair)[s]) for s in o)
        assert flips % 2 == 0
        bit = (flips//2) % 2
        bit_count += bit
        signed = sum(c*sum(increments(q)[s] for s in o) for c, q in terms)
        assert (signed - divisor*bit) % (2*divisor) == 0
    assert bool(bit_count) == (j in CERTIFICATES)
    return bit_count


def upper():
    tests = classes()
    tried = Counter()
    for j, (size, _, gen) in enumerate(tests):
        if size < 36:
            break
        k = group(gen)
        assert len(k) == size
        possible = {x for x in k & EVEN if x != BELLS and mul(x, x) == BELLS}
        if not possible:
            assert j == 20
            continue
        if j in (23, 24):
            assert size == 36
            continue
        groups = list(orbits(k))
        tried['over' if size > 36 else 'equal'] += 1
        while possible:
            g = min(possible)
            cls = {conjugate(x, g) for x in k}
            assert cls <= possible
            possible -= cls
            count = check_orbits(j, groups, g)
            print(j, size, g, 'class size', len(cls), 'odd orbits', count, 'of', len(groups))
    assert tried == {'over': 21, 'equal': 2}


def examples():
    path = (Path(__file__).resolve().parents[1] / 'callings' / 'suffix-examples.txt')
    records = path.read_text().strip().split('\n\n')[1:]
    assert len(records) == 2
    for data in records:
        n, bobs, r, g, label, *letters = data.split()
        w = ''.join(letters)
        assert set(w) == {'B', 'P'} and all(w[i:]+w[:i] != w for i in range(1, len(w)))
        rows = closed(r, w*2)
        assert (len(rows), 2*w.count('B')) == (int(n), int(bobs))
        assert part_end(r, rows[len(rows)//2]) == g and len(subgroup(g)) == 2
        # Test all 5,040 images of the actual set of rows, ignoring the order.
        support = set(rows)
        actual = {x for x in ROWS if all(mul(x, u) in support for u in rows)}
        gen = {'23': ['1235476', '1346752'], '24': ['1234675', '1567243']}[label]
        assert len(actual) == 36 and g in actual and actual == group(gen)
        suffixes = {u[3:] for u in rows[::6]}
        assert all({action(x, s) for s in suffixes} == suffixes for x in actual)
        print(n, 'bobs', bobs, 'half-turn', g, 'row symmetries', len(actual),
              'even', len(actual & EVEN), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quick', action='store_true')
    opts = parser.parse_args()
    examples()
    check_odd()
    if not opts.quick:
        upper()
