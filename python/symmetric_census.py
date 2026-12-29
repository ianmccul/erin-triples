"""Count starts and choices including calls, classified by symmetry.

Run with kinds60.txt as described in start-symmetry.md. The calculation
here uses the families only. start_symmetry.py independently checks
coverage in the stated cases. A labelled answer has even six starts.
"""
import argparse
from collections import Counter
from pathlib import Path

from check_fields import counts
from check_kinds import BELLS, EVEN, canonical, read_kinds, switches, symmetry
from parity_groups import GROUP, INDEX, classes, conjugates, generated
from two_blocks import stabilizer


def types():
    """All 11,300 subgroups, including their class number and class size."""
    result = []
    for j, (order, size, gens) in enumerate(classes()):
        h = generated([INDEX[g] for g in gens])
        orbit = conjugates(h)
        assert len(h) == order and len(orbit) == size
        e = sum(GROUP[i] in EVEN for i in h)
        assert order in (e, 2*e)
        for s in sorted(orbit, key=sorted):
            result.append((s, j, size, e))
    assert len({s for s, *_ in result}) == len(result) == 11300
    return result


def moved(q, g):
    if g not in EVEN:
        q = q[1]+q[0]+q[3]+q[2]
    return q.translate(str.maketrans(BELLS, g))


def character(action, complete):
    """Fixed exchange positions, obstructions and fixed Q-sets for each element."""
    answer = {}
    for g, a in action.items():
        fixed = [v for i, (j, v) in enumerate(a) if i == j]
        names = [moved(q, g) for q in complete]
        assert set(names) == set(complete)
        answer[INDEX[g]] = (len(fixed), any(fixed), sum(q == t for q, t in zip(complete, names)))
    return answer


def fixed(char, h):
    """An exchange reversed by an element fixing its position prevents invariance."""
    if any(char[g][1] for g in h):
        return 0, 0
    a = sum(char[g][0] for g in h)
    b = sum(char[g][2] for g in h)
    assert a % len(h) == b % len(h) == 0
    return 1 << (a//len(h)), 1 << ((a+b)//len(h))


def compute(path, verbose=False):
    groups = types()
    unions = set()
    details = Counter()
    found = [Counter(), Counter()]
    by_class = [Counter(), Counter()]
    maximum = {}
    for header, starts, base in read_kinds(path):
        k, _, q, e, limit = header
        free, union, changes = switches(starts, base)
        key = canonical(union)
        assert key not in unions
        unions.add(key)
        assert len(free) == e and len(changes) == e+q
        complete = sorted(s for s, n in counts(starts).items() if n == 3)
        assert len(complete) == q
        action = stabilizer(starts, free, union)
        assert symmetry(starts, free, union) == limit
        char = character(action, complete)
        g = frozenset(char)
        assert len(g) in (limit, 2*limit)
        copies = 5040//len(g)
        exact = {}
        available = set()
        for h, j, size, even in groups:
            if not h <= g:
                continue
            m = fixed(char, h)
            for i in range(2):
                by_class[i][j] += copies*m[i]
            # A setting fixed by h has exactly one stabilizer containing h.
            bigger = [v for a, v in exact.items() if h < a]
            u, v = [m[i]-sum(pair[i] for pair in bigger) for i in range(2)]
            assert u >= 0 and v >= 0
            if u or v:
                exact[h] = u, v
            if v:
                available.add((even, len(h)))
            for i, n in enumerate((u, v)):
                found[i][even, len(h), j] += copies*n
        assert sum(u for u, _ in exact.values()) == 1 << e
        assert sum(v for _, v in exact.values()) == 1 << (e+q)
        assert max(a for a, _ in available) == limit
        maximum[k] = max(available)
        if verbose:
            print(k, limit, len(g), sorted(available), flush=True)
    assert len(unions) == 60
    group_types = {j: (len(h), size, even) for h, j, size, even in groups}
    for j, (order, size, even) in group_types.items():
        for i in range(2):
            n = by_class[i][j]
            assert n % size == 0
            by_class[i][j] = n//size
        if by_class[0][j]:
            print('fixed', j, order, even, by_class[0][j], by_class[1][j])
    assert sum(found[0].values()) == 28_658_395_895_718
    totals = Counter()
    for key in sorted(found[0]):
        even, order, j = key
        pair = [c[key] for c in found]
        if not any(pair):
            continue
        assert all(n*order % 5040 == 0 for n in pair)
        for i, n in enumerate(pair):
            totals[even, order, i] += n*order//5040
        if verbose:
            print('exact', j, order, even, *pair)
    for even, order in sorted({(a, b) for a, b, _ in totals}):
        print('orbits', even, order, totals[even, order, 0], totals[even, order, 1])
    for lim in (1, 2, 3, 4, 5):
        numbers = [sum(x for (e, _, j), x in totals.items() if e >= lim and j == i)
                   for i in range(2)]
        print('at least', lim, 'kinds', sum(e >= lim for e, _ in maximum.values()), *numbers)
    extended = [sum(x for (e, order, j), x in totals.items() if order >= 3 and j == i)
                for i in range(2)]
    assert extended == [14_529, 283_069_644]
    print('At least three symmetries including reversals', *extended)
    print('all labelled', *(sum(c.values()) for c in found))
    return by_class, totals, maximum


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    compute(args.data, args.verbose)
