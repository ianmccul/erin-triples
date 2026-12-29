"""Reflecting the signed rectangle sums. See signed-reflection.md.

Python 3.10+ with python-sat. Only the test of the 120 possible new
answers uses any examples, constructed here as unions of whole orbits.
"""
import argparse
from collections import Counter, defaultdict, deque
from itertools import combinations, product
from time import monotonic

from boundary import B, JOINTS, P, P_ORDER, POS
from check_kinds import BACK, SWAP, TR
from check_parts import BELLS, EVEN, ROWS
from orbit_classes import F, H, FACES, Y, cover_clauses
from orbit_rectangles import example

SIGMA = '1325476'
G = str.maketrans(BELLS, SIGMA)


def reverse(r):
    return BACK[r].translate(SWAP)


def change(g, r):
    return (r if g in EVEN else reverse(r)).translate(str.maketrans(BELLS,g))


REF = {r: change(SIGMA,r) for r in EVEN}
NAMES = [g for g in sorted(ROWS) if g.translate(G) == SIGMA.translate(str.maketrans(BELLS,g))]
SUFFIX = defaultdict(list)
for r in P_ORDER:
    SUFFIX[r[3:]].append(r)
EDGES = [(H[r]-1,F[r]-1) for r in P_ORDER]


def perm(g):
    out = []
    for i,c in enumerate(FACES):
        loc = H if i < 360 else F
        ids = {loc[change(g,r)]-1 for r in c}
        assert len(ids) == 1
        out.append(ids.pop())
    assert sorted(out) == list(range(864))
    return out


def distance():
    adj = [set() for _ in FACES]
    for a,b in EDGES:
        adj[a].add(b)
        adj[b].add(a)
    q = deque(i for i,j in enumerate(SHADOW) if i == j)
    d = {i:0 for i in q}
    while q:
        i = q.popleft()
        for j in sorted(adj[i]):
            if j not in d:
                d[j] = d[i]+1
                q.append(j)
    assert len(d) == 864 and all(d[i] == d[j] for i,j in enumerate(SHADOW))
    return [d[i] for i in range(864)]


SHADOW = perm(SIGMA)
D = distance()
BASE = [i for i,j in enumerate(SHADOW) if i < j]
ORD = [13,16,14,17,20,1]


def orbit_checks():
    assert len(NAMES) == 48 and len(BASE) == 408
    sym = [perm(g) for g in NAMES]
    for g in NAMES:
        def f(r):
            return change(g,r)
        for r in P_ORDER:
            assert f(REF[r]) == REF[f(r)]
            for step in [P,B]:
                if g in EVEN:
                    assert f(step[r]) == step[f(r)]
                else:
                    assert step[f(step[r])] == f(r)
        assert all(len({f(r)[3:] for r in c}) == 1 for c in SUFFIX.values())
    return [[p[i] for p in sym] for i in ORD]


def dimension(vanish, prime=11):
    """Rank modulo a prime gives an upper bound for rational dimension."""
    a = {}
    for i,j in enumerate(SHADOW):
        if j < i:
            continue
        v = Counter([i,j])
        if i in vanish or j in vanish:
            v = Counter([i])
            if i != j:
                a[j] = {j:1}
        a[max(v)] = {k:1 for k in v}
    for c in SUFFIX.values():
        v = Counter(H[r]-1 for r in c)
        v.subtract(F[r]-1 for r in c)
        v = {k:w % prime for k,w in v.items() if w % prime}
        while v:
            j = max(v)
            if j not in a:
                t = pow(v[j],-1,prime)
                a[j] = {k:x*t % prime for k,x in v.items()}
                break
            m = v[j]
            for k,x in a[j].items():
                y = (v.get(k,0)-m*x) % prime
                if y:
                    v[k] = y
                else:
                    v.pop(k,None)
    return len(FACES)-len(a)


def known():
    """All 126 labelled unions of whole orbits, made without a file."""
    u = example()
    sets = {frozenset(r.translate(t) for r in u) for t in TR}
    assert len(sets) == 126
    for s in sorted(sets, key=sorted):
        shadow = {REF[r] for r in s}
        assert frozenset(shadow) in sets
        if s != shadow:
            yield s


def height(s):
    # Each start in a kind 10 design lies in exactly one of its
    # disjoint whole orbits. Give a plain course 1 and a bob orbit -1.
    t = [(1 if i < 360 else -1) if set(c) <= s else 0 for i,c in enumerate(FACES)]
    assert all(t[a]-t[b] == (r in s) for (a,b),r in zip(EDGES,P_ORDER))
    return tuple(t[i]-t[j] for i,j in enumerate(SHADOW))


def local_rules():
    for c in SUFFIX.values():
        yield tuple(map(POS.get,c)), [1,2,4]
    for c in JOINTS:
        row = list(c)+[P[r] for r in c]
        matches = set()
        for pattern in product((None,P,B),repeat=3):
            starts = [r for r,t in zip(c,pattern) if t]
            ends = {t[r] for r,t in zip(c,pattern) if t}
            assert ends <= set(row[3:])
            if len(ends) == len(starts):
                chosen = ends | set(starts)
                matches.add(sum(1 << j for j,r in enumerate(row) if r in chosen))
        assert len(matches) == 17
        yield tuple(map(POS.get,row)), sorted(matches)


def force_known(examples):
    """Check that a listed height fixes the entire selection by propagation."""
    rules = list(local_rules())
    rules.extend(((POS[r],POS[REF[r]]),[0,3]) for r in EVEN if r < REF[r])
    cnt = Counter()
    for h,s in examples.items():
        z = [h[i]-h[j] for i,j in EDGES]
        assert all(t == (r in s)-(REF[r] in s) for r,t in zip(P_ORDER,z))
        assert all(h[i] == -h[j] and abs(h[i]) <= D[i] for i,j in enumerate(SHADOW))
        # Equalities between reflected starts apply only off the support of z.
        decided = {i:int(t > 0) for i,t in enumerate(z) if t}
        cnt[len(decided)] += 1
        todo = [(v,w) for v,w in rules if len(v) != 2 or not z[v[0]]]
        while todo:
            n = len(decided)
            left = []
            for vs,ws in todo:
                limits = [(k,decided[i]) for k,i in enumerate(vs) if i in decided]
                keep = [w for w in ws if all((w >> k & 1) == t for k,t in limits)]
                assert keep
                for k,i in enumerate(vs):
                    if i not in decided and all((w ^ keep[0]) >> k & 1 == 0 for w in keep):
                        decided[i] = keep[0] >> k & 1
                if len(keep) > 1:
                    left.append((vs,keep))
            assert not left or len(decided) > n
            todo = left
        assert len(decided) == 2520
        assert {P_ORDER[i] for i,t in decided.items() if t} == set(s)
    print('Forced',sorted(cnt.items()))


def threshold(known, bounds):
    # Variable 1 is true. A term ge(i,t) says that height i is at least t.
    table = {}
    k = 10000
    clauses = [[1]]

    def ge(i,t):
        if t <= -bounds[i]:
            return 1
        if t > bounds[i]:
            return -1
        if i > SHADOW[i]:
            return -table[SHADOW[i],1-t]
        return table[i,t]

    for i in BASE:
        for t in range(1-bounds[i],bounds[i]+1):
            k += 1
            table[i,t] = k
            if t > 1-bounds[i]:
                clauses.append([-k,k-1])

    def add(*xs):
        if 1 not in xs:
            clauses.append([x for x in xs if x != -1])

    for r, (a,b) in zip(P_ORDER,EDGES):
        if r >= REF[r]:
            continue
        x,y = Y[r],Y[REF[r]]
        # h_a >= t implies h_b >= t-1. If h_a > h_b then x and not y.
        # Conversely x and not y implies h_a >= h_b+1. Use both directions.
        for i,j,u,v in [(a,b,x,y),(b,a,y,x)]:
            for t in range(-max(bounds[i],bounds[j]),max(bounds[i],bounds[j])+1):
                add(-ge(i,t),ge(j,t-1))
                add(-ge(i,t),ge(j,t),u)
                add(-ge(i,t),ge(j,t),-v)
                add(-u,v,-ge(j,t),ge(i,t+1))
    for h in known:
        clauses.append([x for i in BASE for x in (-ge(i,h[i]),ge(i,h[i]+1)) if x != -1])
    return clauses,ge


def direct(examples):
    """Use separate Boolean variables for all allowed height values.

    This version blocks whole selections using the 840 marked starts.
    It does not need the propagation argument for a fixed difference.
    """
    tables = [None]*864
    v = 10000
    clauses = []
    for i,j in enumerate(SHADOW):
        if i > j:
            tables[i] = {-a:x for a,x in tables[j].items()}
            continue
        vals = {}
        for t in range(-D[i],D[i]+1):
            v += 1
            vals[t] = v
        tables[i] = vals
        clauses.append(list(vals.values()))
        for u,w in combinations(vals.values(),2):
            clauses.append([-u,-w])
    for r,(i,j) in zip(P_ORDER,EDGES):
        if r > REF[r]:
            continue
        for (a,u),(b,v) in product(tables[i].items(),tables[j].items()):
            if abs(a-b) > 1:
                clauses.append([-u,-v])
                continue
            x,y = Y[r],Y[REF[r]]
            if a == b:
                clauses.extend([[-u,-v,x,-y],[-u,-v,-x,y]])
            else:
                clauses.extend([[-u,-v,x if a>b else -x],[-u,-v,y if a<b else -y]])
    for s in examples.values():
        clauses.append([-Y[r] for r in sorted(s)])
    return clauses,tables


def run_case(solver, clauses, arcs, selection):
    from pysat.solvers import Solver
    start = monotonic()
    with Solver(name=solver,bootstrap_with=[*cover_clauses(arcs), *clauses, *selection]) as s:
        result = s.solve()
        if result:
            sol = set(s.get_model())
            print('Candidate',' '.join(r for r in P_ORDER if Y[r] in sol))
        assert result is False
    return round(monotonic()-start,3)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--solver', default='kissat404')
    ap.add_argument('--direct', action='store_true', help='independent height and matching clauses')
    ap.add_argument('--cases', nargs='*', type=int, default=ORD)
    args = ap.parse_args()
    if not __debug__:
        ap.error('use Python without -O')
    if not set(args.cases) <= set(ORD):
        ap.error('unknown case')
    orbits = orbit_checks()
    examples = {height(s):s for s in known()}
    assert len(examples) == 120
    force_known(examples)
    print('Distances',sorted(Counter(D).items()),'labels',len(examples))
    bits = set()
    for o in orbits:
        assert set(o) == {SHADOW[j] for j in o}
        bits.update(o)
        print(o[0],len(bits),dimension(bits))
    assert dimension(bits) == 0
    if args.direct:
        clauses,tables = direct(examples)
    else:
        clauses,ge = threshold(examples,D)
    print('Height clauses',len(clauses))
    earlier = set()
    for i,o in zip(ORD, orbits):
        if i in args.cases:
            if args.direct:
                choice = [[x for t,x in tables[i].items() if t>0]]
                choice += [[tables[j][0]] for j in sorted(earlier)]
            else:
                choice = [[ge(i,1)]]+[[-ge(j,1)] for j in sorted(earlier)]
            t = run_case(args.solver,clauses,args.direct,choice)
            print(i,'UNSAT',t,flush=True)
        earlier.update(o)


if __name__ == '__main__':
    main()
