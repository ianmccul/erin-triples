"""Check the exclusion at distance less than 48 for a bobs-only 5,040.

See peal-bounds.md. SciPy is only a source of suggested prices. Acceptance
uses the separate integer check below, on every allowed edge individually.
"""

import argparse
from collections import defaultdict
from pathlib import Path
from warnings import catch_warnings, simplefilter

from check_kinds import BELLS, EVEN, NEXT
from near_families import ROWS, SUFFIXES, RI, SI
from parity_groups import GROUP
from start_bounds import certified, components
from two_blocks import reversed_start

EDGES = [(r, t) for r in ROWS for t in NEXT[r]]
EDGE = {e: i for i, e in enumerate(EDGES)}
assert len(EDGE) == 5040
SCALE = 10**7
LIMIT = 48
JOINED = (8, 9, 21, 22)
# For these cases force an exit from the indicated suffix component.
# For the others force an exit from the list of permitted rows itself.
CUT = {12: '1276', 23: '1365', 24: '1264', 28: '1367', 39: '1247',
       40: '1247', 41: '1276', 43: '1247', 44: '1247', 45: '1247',
       46: '1247', 48: '1247'}


def transform(g):
    tr = str.maketrans(BELLS, g)
    if g in EVEN:
        return lambda r: r.translate(tr)
    return lambda r: reversed_start(r).translate(tr)


def common(jobs):
    # Two copies of family 8, the second with reversal and interchange of 4,5.
    u = jobs[8][3]
    w = set(u) | set(map(transform('1235467'), u))
    assert len(w) == 1000 and all(jobs[k][3] <= w for k in JOINED)
    return w


def exits(u, area):
    """Partition the required edges into orbits under the stabilizer of u."""
    maps = []
    for g in GROUP:
        f = transform(g)
        if all(f(r) in u for r in u):
            maps.append((g in EVEN, f))
    out = {}
    seen = set()
    for i, (r, t) in enumerate(EDGES):
        if i in seen:
            continue
        orbit = {EDGE[f(r), f(t)] if even else EDGE[f(t), f(r)] for even, f in maps}
        assert min(orbit) == i and not seen & orbit
        seen.update(orbit)
        if any(EDGES[j][0] in area and EDGES[j][1] not in area for j in orbit):
            out[i] = orbit
    assert len(seen) == 5040 and out
    return out


def check(u, parts, forced, banned, prices):
    """Return the lower bound rounded up. Use only Python integers here."""
    pot = dict(zip(ROWS, map(int, prices[:2520]), strict=True))
    w = list(map(int, prices[2520:]))
    assert len(w) == 2*len(parts) and all(x >= 0 for x in w)
    assert forced not in banned
    given = EDGES[forced][0][3:]
    part = {s: k for k, c in enumerate(parts) for s in c}
    best = {}
    for i, (r, t) in enumerate(EDGES):
        s = r[3:]
        if i in banned or (s == given and i != forced):
            continue
        p = SCALE * (r not in u) + pot[r] - pot[t]
        if parts:
            k = part[s]
            out = part[t[3:]] != k
            if out:
                p -= w[2*k]
            if r in u:
                p += w[2*k+1] * (1 - len(parts[k]) * (out or t not in u))
        if s not in best or p < best[s]:
            best[s] = p
    if len(best) < 840:
        return 840  # No possible departure from some required suffix.
    return -(-(sum(best.values()) + sum(w[::2])) // SCALE)


def suggest(u, parts, whole_list):
    """Supply candidate integral prices for check(). No solver bound is used."""
    import numpy as np
    from scipy.optimize import OptimizeWarning, linprog
    from scipy.sparse import coo_matrix

    def matrix(rows):
        i, j, a = [], [], []
        for h, row in enumerate(rows):
            for col, v in row:
                i.append(h)
                j.append(col)
                a.append(v)
        return coo_matrix((a, (i, j)), shape=(len(rows), 5040)).tocsr()

    flow = [[] for r in ROWS]
    slots = [[] for s in SUFFIXES]
    outgoing = defaultdict(list)
    cost = []
    for i, (r, t) in enumerate(EDGES):
        flow[RI[r]].append((i, 1))
        flow[RI[t]].append((i, -1))
        slots[SI[r[3:]]].append((i, 1))
        outgoing[r].append(i)
        cost.append(int(r not in u))
    rhs = [0]*len(flow)
    if whole_list:
        assert not parts
        flow.extend(slots)
        rhs.extend([1]*840)
        inequalities = bounds = None
    else:
        tests = slots + [[], [(i, -1) for i in range(5040)]]
        bounds = [1]*840+[0, -840]
        for c in parts:
            all_rows = {r for r in ROWS if r[3:] in c}
            for a in (all_rows, all_rows & u):
                leaving = [(i, -1) for r in a for i in outgoing[r] if EDGES[i][1] not in a]
                if a is all_rows:
                    tests.append(leaving)
                    bounds.append(-1)
                else:
                    tests.append([(i, -len(c)) for i, _ in leaving]
                                 + [(i, 1) for r in a for i in outgoing[r]])
                    bounds.append(0)
        inequalities = matrix(tests)
    equality = matrix(flow)

    def fit(i, banned):
        # A large penalty helps find prices, even for inconsistent conditions.
        # The exact checker simply discards all prohibited edges.
        c = cost.copy()
        for j, _ in slots[SI[EDGES[i][0][3:]]]:
            c[j] = 1000
        c[i] = cost[i]
        for j in banned:
            c[j] = 1000
        with catch_warnings():
            simplefilter('ignore', OptimizeWarning)
            for method in ('highs-ipm', 'highs-ds'):
                res = linprog(c, inequalities, bounds, equality, rhs, method=method,
                              options={'threads': 1})
                if res.success:
                    break
            else:
                raise RuntimeError(res.message)
        p = -np.rint(res.eqlin.marginals[:2520]*SCALE).astype(np.int64)
        w = [] if whole_list else -np.rint(res.ineqlin.marginals[842:]*SCALE).astype(np.int64)
        return [*p, *w]

    return fit


def test(k, u, parts, prices=suggest):
    area = u
    if k in CUT:
        c = next(c for c in parts if CUT[k] in c)
        area = {r for r in ROWS if r[3:] in c}
        assert 0 < len(area) < len(ROWS)
    todo = exits(u, area)
    count = len(todo)
    fit = prices(u, parts, k == 0)
    banned = set()
    rounds = []
    while todo:
        rem = {}
        for i, orbit in todo.items():
            if check(u, parts, i, banned, fit(i, banned)) >= LIMIT:
                banned.update(orbit)
            else:
                rem[i] = orbit
        rounds.append(len(todo) - len(rem))
        if not rounds[-1]:
            raise ValueError(f'Unresolved orbits for {k} {list(rem)}')
        todo = rem
    print(k or JOINED, 'orbits', count, 'removed per pass', *rounds,
          'edges', len(banned), flush=True)


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--cases', type=int, nargs='+',
                        help='limit to these family numbers, using 0 for the four together')
    args = parser.parse_args()
    direct, jobs = set(), {}
    for k, job, _, bound in certified(args.data):
        if bound >= LIMIT:
            direct.add(k)
        else:
            jobs[k] = job
    assert len(direct) == 39 and direct | jobs.keys() == set(range(1, 61))
    print('Already checked by start-weights.txt', len(direct), flush=True)
    w = common(jobs)
    cases = [0, *sorted(jobs.keys()-set(JOINED))]
    for k in args.cases or cases:
        assert k in cases
        if not k:
            test(0, w, [])
        else:
            test(k, jobs[k][3], list(components(jobs[k])))
    if not args.cases:
        print('Verified all 60 families at', LIMIT)


if __name__ == '__main__':
    main()
