"""An integer check for all joins and omissions at 5,002. See combined-path.md.

Requires the joined_groups.py group inequalities and NumPy.
joint_prices.cpp proposes prices. Only the exact integer checks here certify them.
"""
import argparse
from functools import cache
from itertools import product
from pathlib import Path
from subprocess import run as execute

import numpy as np

from joined_groups import GROUPS, N, SCALE, ALPHA, EPS, weights, detail, costs
from check_kinds import BACK as REVERSE
from near_bobs import BACK, Y, short_lists
from near_extent import short_cases
from plain_weights import B, P, PREVIOUS, ROOT, SUFFIXES, run
from square_bound import E, INDEX, group

SLOTS = sorted(SUFFIXES)
SI = {s: i for i, s in enumerate(SLOTS)}
LENGTH = range(1, 8)
RUNS = [(x, i) for x in E for i in LENGTH]
REL = [str.maketrans(r, ROOT) for r in E]


def vertex(x, i):
    return INDEX[x] * 7 + i-1


def joins():
    """All disjoint first and last runs after removing the two strings at the jump."""
    assert REVERSE[ROOT].translate(str.maketrans(REVERSE[Y], ROOT)) == Y
    for i, t in product(LENGTH, range(7)):
        if i-1 > t:
            continue
        left = run(Y, i)
        first = B[left[-1]]
        end = ROOT
        right = []
        for _ in range(t):
            end = BACK[end]
            right.append(end)
        dropped = [r[3:] for r in (*left, *right)]
        for a, b in product(LENGTH, repeat=2):
            if min(i, a) > 3 or min(t+1, b) > 3:
                continue
            last = PREVIOUS[end]
            for _ in range(b-1):
                last = BACK[last]
            fringe = [r[3:] for r in run(first, a) + run(last, b)]
            if len(set(dropped+fringe)) != i+t+a+b:
                continue
            assert (PREVIOUS[first][3:] == end[3:]) == (t == 0)
            yield f'{i}{t}{a}{b}', dropped, fringe, vertex(first, a), vertex(last, b)


@cache
def relative(s):
    return np.array([SI[s.translate(t)] for t in REL], dtype=np.int32)


@cache
def relative_run(v):
    r, i = RUNS[v]
    return np.array([vertex(r.translate(t), i) for t in REL], dtype=np.int32)


def slots(rows):
    return np.array([SI[s] for s in rows], dtype=np.int64)


class Prices:
    def __init__(self, solver):
        self.solver = solver
        w, u, vectors = weights()
        assert max(abs(v) for z in w.values() for v in z) < SCALE
        assert max(abs(v) for z in u.values() for t in z for v in t) < SCALE
        self.w = np.array([w[s] for s in SLOTS], dtype=np.int64)
        self.u = np.array([[u[x][j][i-1] for j in range(N)] for x, i in RUNS], dtype=np.int64)
        self.extra = self.end_pair(vectors,w,u)
        self.sl = np.full((len(RUNS), 7), 840, dtype=np.int64)
        for k, (x, i) in enumerate(RUNS):
            self.sl[k, :i] = slots(r[3:] for r in run(x, i))
        self.binary = self.sl.tobytes()
        starts, outside, factors = [], [], []
        for x in E:
            for lengths in GROUPS:
                v = []
                z = x
                for i in lengths:
                    v.append(vertex(z,i))
                    z = B[run(z,i)[-1]]
                factors.append(len(v)-1)
                starts.append([v[0],v[-1]]+v[1:-1]+[-1]*(5-len(v)))
                outside.append((SI[PREVIOUS[x][3:]], SI[z[3:]]))
        self.a, self.b, *self.mid = np.asarray(starts).T
        self.factor = np.array(factors,dtype=np.int64)
        self.pre, self.post = np.asarray(outside).T
        self.comparisons = self.direct = self.extra_tests = 0

    def end_pair(self, vectors, w, u):
        # At i=1, t=0 the two outer records may refer to different
        # starts with the same suffix. Charge both orders explicitly.
        norm = np.sum(vectors*vectors,axis=(0,2))

        def last_group(j):
            r = ROOT
            for length in reversed(GROUPS[j]):
                r = PREVIOUS[r]
                for _ in range(length-1):
                    r = BACK[r]
            return r,j

        def score(left, right):
            x, i = left
            y, k = right
            return costs(w,u,i,detail(y.translate(REL[INDEX[x]]),GROUPS[k]))

        # Twice the dot product is at most the sum of squared norms.
        worst = 0
        for i in range(N):
            for j in range(N):
                x,y = (B[Y],i),last_group(j)
                value = int(norm[i]+norm[j])+2*(score(x,y)+score(y,x))
                worst = max(worst,value)
        print('End-pair allowance', worst)
        return worst

    def hit(self, subset):
        mask = np.zeros(841, dtype=bool)
        mask[slots(subset)] = True
        contains = mask[self.sl].any(axis=1)
        part = contains[self.a] | contains[self.b]
        aux = np.append(contains,False)
        for k in self.mid:
            part |= aux[k]
        return part, mask[self.pre], mask[self.post]

    def charge(self, missing):
        return sum(self.w[relative(s)] for s in missing)

    def prices(self, charge, allowed, fee, cost, endpoints, steps, radius):
        a, b = self.a[allowed], self.b[allowed]
        rhs = charge.ravel()[allowed] - fee*self.factor[allowed]
        assert 0 < len(a) == len(rhs)
        flow = np.zeros(len(RUNS), dtype=np.int64)
        if endpoints:
            x, y = endpoints
            flow[x], flow[y] = 1, -1
        header = np.array([len(a), steps, SCALE, -SCALE, radius, 50], dtype=np.int64)
        middle = [k[allowed] for k in self.mid]
        rows = np.column_stack((a, b, *middle, rhs))
        data = b''.join((header.tobytes(), self.binary, cost.tobytes(),
                         flow.tobytes(), rows.tobytes()))
        out = execute([self.solver], input=data, capture_output=True, check=True)
        answer = np.frombuffer(out.stdout, dtype=np.int64)
        assert len(answer) == 840+len(RUNS)
        # Absolute values below 100 D suffice for every int64 sum and product
        # here. A score uses at most 840 suffixes, each with multiplicity <= 2.
        assert np.all((-100*SCALE < answer) & (answer < 100*SCALE))
        p, v = answer[:840].copy(), answer[840:]
        # Eight units of 1/D per suffix absorb the helper's rounding.
        p += 8
        run_price = np.append(p, 0)[self.sl].sum(axis=1)
        lhs = run_price[a] + run_price[b] + 2*(v[a] - v[b])
        padded = np.append(run_price,np.int64(0))
        for k in middle:
            lhs += 2*padded[k]
        assert np.all(lhs >= 2*rhs)
        self.comparisons += len(a)
        return p, v

    def omissions(self):
        fee = 7*SCALE//100
        stores = {}
        for m in short_lists():
            inner, pre, post = self.hit(m)
            cost = np.full(840, 2, dtype=np.int64)
            cost[slots(m)] = 0
            stores[m] = self.prices(4*self.charge(m), ~(inner | pre | post),
                                    fee, cost, None, 2400, 3*SCALE//10)
        ps, vs, holes = [], [], []
        for m in sorted(short_cases()):
            t = next(t for t in REL if tuple(sorted(s.translate(t) for s in m)) in stores)
            p, v = stores[tuple(sorted(s.translate(t) for s in m))]
            # Transport the prices back to the labels of the short join.
            ps.append(p[slots(s.translate(t) for s in SLOTS)])
            ids = [INDEX[x.translate(t)] for x in E]
            vs.append(v.reshape(-1, 7)[ids].ravel())
            holes.append(slots(m))
        assert len(ps) == 184 and len(stores) == 8
        self.omitted = np.asarray(holes)
        self.p, self.v = np.asarray(ps), np.asarray(vs)
        self.price_sum = self.p.sum(axis=1) - np.take_along_axis(
            self.p, self.omitted, axis=1).sum(axis=1)
        self.fee = fee
        print('Omission inequalities', self.comparisons)

    def join(self, code, dropped, fringe, x, y, steps=450, refine=False):
        a, b = self.a, self.b
        inner, pre, post = self.hit(dropped)
        initial = a == x
        final = b == y
        ok = ~(inner | (pre & ~initial) | (post & ~final))
        r, i = RUNS[x]
        s, j = RUNS[y]
        ok &= (~self.hit([u[3:] for u in run(r, i)])[0] | initial)
        ok &= (~self.hit([u[3:] for u in run(s, j)])[0] | final)
        f = (4*self.charge(dropped) + 2*self.charge(fringe) +
             2*(self.u[relative_run(y)] - self.u[relative_run(x)]))
        d, h = slots(dropped), slots(fringe)
        cost = np.full(840, 2, dtype=np.int64)
        cost[d], cost[h] = 0, 1
        fee = 3*SCALE//100
        p, v = self.prices(f, ok, fee, cost, (x, y), steps, 6*SCALE)
        # Each run occurs twice except the first and last. All prices
        # here can be signed. Account for every absent suffix exactly.
        pay_m = (2*(self.price_sum - self.p[:, d].sum(axis=1) + self.v[:, x] -
                    self.v[:, y]) - self.p[:, h].sum(axis=1))
        pay_j = int(p @ cost) + 2*(v[x]-v[y]) - 2*p[self.omitted].sum(axis=1)
        usable = ~np.isin(self.omitted, np.concatenate((d, h))).any(axis=1)
        assert usable.any()
        # Twice D times the RHS from combined-path.md.
        g = 193
        bound = (2*g*(ALPHA + fee + self.fee + (g-1)*EPS)
                 - (2*(834-len(d)) - len(h))*SCALE)
        if code[1] == '0':
            bound += 2*self.extra
        upper = pay_m+pay_j+bound
        if refine:
            # When adding separate bounds is wasteful, price both
            # sets of absent suffixes at once for that combination.
            holes = sorted(short_cases())
            for k in np.flatnonzero(usable & (upper>=0)):
                m = holes[k]
                assert (slots(m)==self.omitted[k]).all()
                inner1, pre1, post1 = self.hit(m)
                allow = ok & ~(inner1 | pre1 | post1)
                ff = f + 4*self.charge(m)
                cc = cost.copy()
                cc[self.omitted[k]] = 0
                joint = 7*SCALE//100
                self.direct += 1
                for num in (300, 1100, 5000):
                    self.extra_tests += 1
                    q, w = self.prices(ff, allow, joint, cc, (x, y), num, 6*SCALE)
                    upper[k] = (bound - 2*g*(fee+self.fee-joint)
                                + int(q@cc) + 2*int(w[x]-w[y]))
                    if upper[k]<0:
                        break
                assert upper[k] < 0, (code, m, upper[k])
        return int(upper[usable].max()), int(usable.sum())


def check(solver, verbose=False):
    p = Prices(solver)
    p.omissions()
    worst, count, n = None, 0, 0
    for case in sorted(joins(), reverse=True):
        result, allowed = p.join(*case)
        if result >= 0:
            result, allowed = p.join(*case, steps=1300, refine=True)
        if verbose or result >= 0:
            print(case[0], result, allowed, p.direct, p.extra_tests, flush=True)
        assert result < 0, (case[0], result)
        count += allowed
        n += 1
        worst = max(worst, (result, case[0])) if worst else (result, case[0])
    print('Checked', n, 'joins and', count, 'combinations,', p.comparisons, 'inequalities')
    print('Joint pricings',p.direct,'trials',p.extra_tests)
    print('Largest upper bound times 2D', worst)
    assert (n, count) == (579, 102086) and worst[0] < 0
    print('At least 198 bobs in any true round 5,002.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solver', type=Path)
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    check(args.solver.resolve(), args.verbose)
