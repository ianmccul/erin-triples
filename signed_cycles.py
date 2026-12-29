"""Signed rectangle symmetry under cycles of odd prime order.

Use Python 3.10+ with python-sat. Symmetry is imposed on the alternating
rectangle sums. Only the comparison with the disjoint union of whole
cycles uses an example, constructed here without any data files.
"""
from argparse import ArgumentParser
from collections import deque
from itertools import combinations, product
from time import monotonic

from boundary import P, JOINTS
from check_kinds import TR
from check_parts import BELLS, EVEN
from orbit_classes import Y, cover_clauses, impossible
from orbit_rectangles import example
from signed_reflection import EDGES, FACES, P_ORDER, POS, perm


TYPES = {'single':'2314567', 'double':'2315647', 'five':'1245673', 'seven':'2345671'}


def orbits(p):
    done = set()
    for i in range(len(p)):
        if i in done:
            continue
        o = []
        while i not in done:
            o.append(i)
            done.add(i)
            i = p[i]
        assert o[0] == i
        yield tuple(o)


def distances(adj, starts):
    todo = deque(starts)
    d = {v:0 for v in todo}
    while todo:
        v = todo.popleft()
        for w in adj[v]:
            if w not in d:
                d[w] = d[v]+1
                todo.append(w)
    return d


class Rotation:
    def __init__(self, g):
        self.name = g
        assert g in EVEN
        self.step = perm(g)
        self.blocks = list(orbits(self.step))
        self.location = {i:(n,t) for n,u in enumerate(self.blocks) for t,i in enumerate(u)}
        self.rows = [POS[r.translate(str.maketrans(BELLS,g))] for r in P_ORDER]
        self.groups = list(orbits(self.rows))
        self.p = len(self.groups[0])
        assert self.p in [3,5,7] and all(len(l) == self.p for l in self.groups)
        assert all(len(l) in [1,self.p] for l in self.blocks)
        for i,(s,t) in enumerate(EDGES):
            assert EDGES[self.rows[i]] == (self.step[s],self.step[t])
        neighbors = [set() for _ in FACES]
        for i,j in EDGES:
            neighbors[i].add(j)
            neighbors[j].add(i)
        self.fixed = {u[0] for u in self.blocks if len(u) == 1}
        d = distances(neighbors, self.fixed)
        self.profile = []
        self.range = [0]*864
        for u in self.blocks:
            dist = distances(neighbors,[u[0]])
            v = tuple(dist[i] for i in u)
            self.profile.append(v)
            for i in u:
                self.range[i] = min(d.get(i,864),sum(v)//self.p)


def shift(t, i):
    return t[i:]+t[:i]


class Formula:
    def __init__(self, rotation, arrows):
        self.g = rotation
        self.top = 10000
        self.c = list(cover_clauses(arrows))
        self.c.append([1])
        # Exactly one of the three rotations at suffix 4567 must be
        # selected. Applying a power of (123) puts that one at rounds.
        if rotation.name == TYPES['single']:
            self.c.append([Y[BELLS]])

    def without_known(self):
        original = example()
        self.known = {frozenset(r.translate(t) for r in original) for t in TR}
        assert len(self.known) == 126
        for s in sorted(self.known, key=sorted):
            self.c.append([-Y[r] for r in sorted(s)])

    def var(self):
        self.top += 1
        return self.top

    def add(self,*xs):
        if 1 not in xs:
            self.c.append([v for v in xs if v != -1])

    def heights(self, threshold, count):
        """T_i is between 0 and count. Its t-th bit tests T_i >= t."""
        threshold[0] = 1
        for k in range(1,count+1):
            threshold[k] = self.var()
            self.add(-threshold[k], threshold[k-1])

    def difference(self, a,b,x,y):
        """Enforce two nonnegative integers A-B = x-y for bits x,y."""
        for i,j,u,v in [(a,b,x,y),(b,a,y,x)]:
            for k in range(max(len(i),len(j))):
                s,t = i.get(k,-1), j.get(k,-1)
                if k:
                    self.add(-s,j.get(k-1,-1))
                    self.add(-s,t,u)
                    self.add(-s,t,-v)
                self.add(-u,v,-t,i.get(k+1,-1))

    def minimum(self, *, match=True):
        """Zero period. Minimize the height to zero on each vertex orbit."""
        self.T = [{} for _ in FACES]
        for h,m in zip(self.T,self.g.range):
            self.heights(h,m)
        for u in self.g.blocks:
            self.add(*[-self.T[i].get(1,-1) for i in u])
        self.W = {}
        for u in self.g.groups:
            v = self.var()
            for i in u:
                self.W[P_ORDER[i]] = v
        for (i,j),r in zip(EDGES,P_ORDER):
            self.difference(self.T[i],self.T[j],Y[r],self.W[r])
        if match:
            # Matching on the auxiliary selection. No suffix restrictions
            # are imposed on W, even on suffixes fixed by the relabelling.
            words = impossible()
            seen = set()
            for s in JOINTS:
                q = [self.W[r] for r in s]+[self.W[P[r]] for r in s]
                for pattern in words:
                    c = tuple(sorted(-q[i] if b else q[i] for i,b in pattern))
                    if c not in seen:
                        self.c.append(list(c))
                        seen.add(c)
        self.c.append([t[1] for t in self.T if 1 in t])

    def exactly(self, values):
        """One Boolean variable for each value. Select exactly one."""
        labels = {v:self.var() for v in values}
        a = list(labels.values())
        self.c.append(a)
        if len(a) <= 10:
            self.c.extend([-u,-v] for u,v in combinations(a,2))
        else:
            seen = -1
            for i,x in enumerate(a):
                self.add(-seen,-x)
                if i+1 < len(a):
                    b = self.var()
                    self.add(-x,b)
                    self.add(-seen,b)
                    seen = b
        return labels

    def triples(self, k):
        """Direct vectors of differences, with sum k at each orbit."""
        assert self.g.p == 3 and k in [-1,0,1]
        assert not self.g.fixed
        self.V = []
        for _,a,b in self.g.profile:
            assert a == b
            lo = -((2*a-k)//3)
            hi = (2*a+k)//3
            values = [(i,j,k-i-j) for i in range(lo,hi+1) for j in range(lo,hi+1)
                      if max(i,j,k-i-j)-min(i,j,k-i-j) <= a]
            self.V.append(self.exactly(values))
        for u in self.g.groups:
            # The two endpoint labels can be read starting at any position
            # of their respective triples. Read them starting at edge u[0].
            d = []
            for i in EDGES[u[0]]:
                m,n = self.g.location[i]
                d.append({shift(v,n):y for v,y in self.V[m].items()})
            group = [P_ORDER[i] for i in u]
            same = group[0][3:] == group[1][3:]
            words = self.exactly(w for w in product([0,1],repeat=3)
                                 if not same or sum(w)==1)
            for w,p in words.items():
                literals = [Y[r] if bit else -Y[r] for r,bit in zip(group,w)]
                self.c.extend([-p,x] for x in literals)
                self.c.append([p]+[-x for x in literals])
            for sign,first,last in [(1,*d),(-1,*d[::-1])]:
                for vector,literal in first.items():
                    dest = {}
                    for w,p in words.items():
                        need = tuple(v-sign*(w[t]-w[(t+1)%3]) for t,v in enumerate(vector))
                        if need not in last:
                            self.c.append([-literal,-p])
                        else:
                            target = last[need]
                            dest.setdefault(target,[]).append(p)
                            self.c.append([-literal,-p,target])
                    self.c.append([-literal,*dest])
                    if sign > 0:
                        for target,options in dest.items():
                            self.c.append([-literal,-target,*options])
        if k == 0:
            self.c.append([v for group in self.V for h,v in group.items() if any(h)])


def main():
    from pysat.solvers import Solver
    p = ArgumentParser(description=__doc__)
    p.add_argument('test', choices=TYPES)
    p.add_argument('--solver', default='kissat404')
    p.add_argument('--triples', choices=[-1,0,1], type=int)
    p.add_argument('--no-match', action='store_true')
    p.add_argument('--arrows', action='store_true')
    args = p.parse_args()
    if not __debug__:
        p.error('use Python without -O')
    g = Rotation(TYPES[args.test])
    problem = Formula(g,args.arrows)
    if args.triples is None:
        problem.minimum(match=not args.no_match)
    else:
        problem.triples(args.triples)
    problem.without_known()
    print(args.test,'vertex orbits',len(g.blocks),'edge orbits',len(g.groups),
          'variables',problem.top,'clauses',len(problem.c),flush=True)
    t = monotonic()
    with Solver(name=args.solver,bootstrap_with=problem.c) as s:
        result = s.solve()
        if result:
            model = set(s.get_model())
            print('Candidate',' '.join(r for r in P_ORDER if Y[r] in model),flush=True)
        assert result is False
    print('UNSAT',round(monotonic()-t,3))


if __name__ == '__main__':
    main()
