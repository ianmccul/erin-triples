"""Test signed rectangles fixed by involutions and elements of order four.

The order-four test only needs to consider starts fixed by the square
of the specified symmetry. See signed-cycles.md.
"""
import argparse
from time import monotonic
from signed_cycles import orbits, distances, Formula, Y, P_ORDER, EDGES, FACES, POS
from signed_cases import eliminate, relations
from signed_reflection import change, perm
from check_parts import BELLS, ROWS

CASES = {'2134567':[436,72,360],
         '2143567':[390,450,364,436,76],
         '2341567':[364,393,365,376,390,4],
         '2341657':[360,363,364,365,367,368,370,376,377,393,371,380,390,394,395]}


class Action:
    def __init__(self,name):
        self.name = name
        self.step = perm(name)
        self.rows = [POS[change(name,r)] for r in P_ORDER]
        self.blocks = list(orbits(self.step))
        self.p = len(self.blocks[0])
        assert self.p in [2,4]
        assert all(len(w)==self.p for w in self.blocks)
        assert all(len(w)==self.p for w in orbits(self.rows))
        adj = [set() for _ in FACES]
        for i,j in EDGES:
            adj[i].add(j)
            adj[j].add(i)
        self.dist = [distances(adj,[i])[j] for i,j in enumerate(self.step)]
        assert set(self.dist) <= {2,4,6,8}
        # For order four, only g and its inverse normalize the
        # cyclic action as choices of its generator.
        inv = BELLS.translate(str.maketrans(name,BELLS))
        images = []
        for q in sorted(ROWS):
            conj = q.translate(str.maketrans(BELLS,name)).translate(str.maketrans(q,BELLS))
            if conj in {name,inv}:
                images.append(perm(q))
        print('Order',len(images))
        matrix = {}
        self.earlier = {}
        old = set()
        pairs = ({i:1,t:1} for i,t in enumerate(self.step))
        eliminate(pairs,matrix)
        # For order four the orbit sum is redundant.
        print('Dimension bound',eliminate(relations(self),matrix))
        for i in CASES[name]:
            s = {p[i] for p in images}
            assert not s & old and {self.step[j] for j in s} == s
            self.earlier[i] = sorted(old)
            old.update(s)
            print(i,len(s),eliminate(({j:1} for j in sorted(s)),matrix))
        assert len(matrix) == 864


def formula(g,k,arrows):
    # v_i+v_gi=k. Store a variable for each threshold at one vertex
    # per orbit. The same threshold applies at g^2 i and its negation
    # gives the threshold at k+1-t on the other vertices.
    f = Formula(g,arrows)
    ge = {}
    for w in g.blocks:
        u = w[0]
        lo,hi = -((g.dist[u]-k)//2),(g.dist[u]+k)//2
        assert all(g.dist[i]==g.dist[u] for i in w)
        last = 1
        for j in range(-6,8):
            t = 1 if j<=lo else -1 if j>hi else f.var()
            for i in w[::2]:
                ge[i,j] = t
            for i in w[1::2]:
                ge[i,k+1-j] = -t
            f.add(-t,last)
            last = t
    labels = [{j+4:ge[i,j] for j in range(-4,6)} for i in range(864)]
    for (s,t),r,q in zip(EDGES,P_ORDER,g.rows):
        f.difference(labels[s],labels[t],Y[r],Y[P_ORDER[q]])
        if g.p==4:
            f.add(-Y[r],Y[P_ORDER[g.rows[q]]])
    if not k:
        f.without_known()
    return f,ge


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name',choices=CASES)
    parser.add_argument('period',type=int,choices=[0,1])
    parser.add_argument('--cases',type=int,nargs='*')
    parser.add_argument('--height',type=int)
    parser.add_argument('--arrows',action='store_true')
    parser.add_argument('--solver',default='kissat404')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Use Python without -O')
    g = Action(args.name)
    k = args.period
    tests = CASES[g.name][:1] if k else CASES[g.name]
    if args.cases is not None:
        if not set(args.cases)<=set(tests):
            parser.error('Unknown case')
        tests = args.cases
    if not tests:
        return
    from pysat.solvers import Solver
    f,ge = formula(g,k,args.arrows)
    for i in tests:
        extra = [] if k else [[-ge[j,1]] for j in g.earlier[i]]
        if args.height is not None:
            m = args.height
            assert 0<m<=(g.dist[i]+k)//2
            extra.extend([[ge[i,m]],[-ge[i,m+1]]])
        else:
            extra.append([ge[i,1]])
        print('Solving',i,f.top,len(f.c)+len(extra),flush=True)
        start = monotonic()
        with Solver(name=args.solver,bootstrap_with=f.c+extra) as solver:
            result = solver.solve()
            if result:
                model = set(solver.get_model())
                print('Candidate',' '.join(r for r in P_ORDER if Y[r] in model),flush=True)
            assert result is False
        print('UNSAT',i,round(monotonic()-start,3),flush=True)


if __name__=='__main__':
    main()
