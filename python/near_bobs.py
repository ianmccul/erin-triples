"""Certify lower bounds on bobs at 5,002, 5,004 and 5,010 changes.

No catalogue input. All checks are by integer arithmetic. See near-bobs.md.
"""

import argparse
from itertools import chain
from pathlib import Path

import square_bound as sq
from near_extent import ends, omissions, rename, representatives, short_cases
from square_bound import B, E, GROUPS, P, PREVIOUS, ROOT, SCALE, SUFFIXES, TYPES, group

TABLE = (Path(__file__).resolve().parents[1] / 'data' / 'near-prices.txt')
L = 10**6
SLACK = 20
BACK = {v: r for r, v in P.items()}
Y = '3124567'
assert ends(ROOT, 2) == (P[Y], B[Y])
INVERSE = {r: str.maketrans(r, ROOT) for r in E}
SLOTS = sorted(SUFFIXES)


def short_lists():
    """Classify just the missing list, forgetting the labels on the short group."""
    todo = set(omissions(6, 2))
    assert len(todo) == 192
    assert set(short_cases()) == {m for m in todo if ROOT[3:] not in m}
    groups = []
    while todo:
        first = min(todo)
        orbit = {rename(first, r) for r in E}
        assert len(todo & orbit) == 24
        todo -= orbit
        groups.append(first)
    assert len(groups) == 8
    return groups


def bridge(i, t, h, j):
    """Drop the first run, the trailing plains and possibly one more run."""
    slots = set()
    r = Y
    for length in [i, j]:
        for k in range(length):
            if r[3:] in slots:
                return None
            slots.add(r[3:])
            r = (B if k == length-1 else P)[r]
    start = r
    r = ROOT
    for c in 'P'*t + ('B'+'P'*(h-1) if h else ''):
        r = (PREVIOUS if c == 'B' else BACK)[r]
        if r[3:] in slots:
            return None
        slots.add(r[3:])
    end = r
    if len(slots | {start[3:], PREVIOUS[end][3:]}) != len(slots)+2:
        return None
    assert len(slots) == i+j+t+h and end != start
    assert PREVIOUS[start][3:] in slots and end[3:] in slots
    # A pair of surviving groups cannot see different starts on the short six.
    assert PREVIOUS[start][3:] != end[3:]
    return tuple(sorted(slots)), start, end, 1+int(j > 0)+int(h > 0)


def bridges():
    results = {}
    # Reverse the whole touch if necessary so i-1 <= t.
    for t in range(7):
        for i in range(1, t+2):
            for h in ([0, 4, 5, 6, 7] if t < 3 else [0]):
                for j in (range(1, 8) if (i, t, h) == (1, 0, 0) else [0]):
                    result = bridge(i, t, h, j)
                    if result:
                        results[f'{i}{t}{h}{j}'] = result
    assert len(results) == 54
    return results


def prices():
    with TABLE.open() as f:
        assert next(f).split() == ['scale', str(L)]
        entries = {}
        for line in f:
            key, a, *nums = line.split()
            assert key not in entries and len(nums) == 3360
            values = list(map(int, nums))
            entries[key] = (int(a), dict(zip(SLOTS, values[:840])), dict(zip(E, values[840:])))
    return entries


def path_possible(x, end, slots, dropped, start, stop):
    """Necessary conditions for an ordinary group in the remaining path."""
    if not dropped.isdisjoint(slots):
        return False
    before = PREVIOUS[x][3:]
    if before in dropped and x != start:
        return False
    if end[3:] in dropped and end != stop:
        return False
    if start[3:] in slots and x != start:
        return False
    if PREVIOUS[stop][3:] in slots and end != stop:
        return False
    if end[3:] == start[3:] or (end[3:] == stop[3:] and end != stop):
        return False
    return True


def verify(diag, largest):
    w, u, _ = sq.weights()
    entries = prices()
    tests = 0
    all_groups = [(x, j, *group(x, GROUPS[j])) for x in E for j in TYPES]
    assert len(all_groups) == 37800
    for j, c in enumerate(GROUPS):
        assert 25*diag[j] <= (107*len(c)-25*sum(c))*SCALE

    def test(key, missing, start=None, stop=None):
        """Check every allowed group and certify the telescoped total."""
        nonlocal tests
        rho, p, v = entries.pop(key)
        closed = key.startswith('c')
        assert (rho > 0 if closed else rho == 0 and min(p.values()) >= 0)
        bad = set(missing)
        charges = {}
        for x, tr in INVERSE.items():
            a = [w[s.translate(tr)] for s in missing]
            if start is not None:
                a.append(u[stop.translate(tr)])
                a.append(tuple(-y for y in u[start.translate(tr)]))
            charges[x] = [2*sum(vv) for vv in zip(*a)]
        for x, j, slots, need, end in all_groups:
            if start is None:
                if not bad.isdisjoint(need):
                    continue
            elif not path_possible(x, end, slots, bad, start, stop):
                continue
            tests += 1
            cost = sum(p[s] for s in slots) + v[x]-v[end]
            d = charges[x][j]
            if closed:
                assert (cost-SLACK)*SCALE + rho*(diag[j]+d) <= L*len(GROUPS[j])*SCALE
            else:
                assert (cost+SLACK)*SCALE >= L*d
        if closed:
            value = sum(p[s] for s in SLOTS if s not in bad)
            return (value-195*SLACK)*SCALE - rho*195*194*largest
        ends_charge = (max(v.values())-min(v.values()) if start is None
                       else v[start]-v[stop])
        return sum(p.values())+ends_charge+189*SLACK

    for j, (m, _) in enumerate(chain(representatives(omissions(5, 0)),
                                     representatives(omissions(6, 0)))):
        total = test(f'c{j}', m)
        lower = -(-total//(L*SCALE))
        print(5040-6*len(m), *m, 'bobs at least', lower, 'before congruence')
        assert lower == (193, 193, 193, 194, 193, 194)[j]
    lists = short_lists()
    hole_cost = max(test(f's{j}', m) for j, m in enumerate(lists))
    assert hole_cost <= 11*L
    patches = bridges()
    worst = max(test(key, m, a, b)*25 + (25*len(m)-107*c)*L
                for key, (m, a, b, c) in patches.items())
    assert worst <= 12*25*L
    assert not entries and tests == 2_407_649
    assert (107*189-25*(834-11-12))*SCALE + 25*189*188*largest < 0
    print(len(lists), 'omission orbits,', len(patches), 'end configurations,', tests, 'prices')
    print('Maximum charges', hole_cost, '/', L, 'and', worst, '/', 25*L)
    print('Lower bounds at 5,002, 5,004 and 5,010 are 192, 195 and 193 bobs.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--standard', action='store_true', help='use the standard library only')
    args = ap.parse_args()
    verify(*sq.check(args.standard))
