"""Count different pairings at a six boundary of a bobs-only 5,039.

A path is given a final formal connection which might be the forbidden
pair at its joint. Thus we allow one exceptional joint. This is a
necessary test, including full covers with a number of separate blocks.
Python-SAT is needed. See sixth-place.md.
"""
import argparse
from collections import defaultdict
from itertools import combinations
from time import process_time

from five_pairings import ID, ROWS, pairs
from pairing_supports import MATCH, orbits


def joints():
    incoming, outgoing = defaultdict(set), defaultdict(list)
    for r in ROWS:
        a,b,c,d,e,f,g=r
        incoming[r[:4]].add(r)
        q=c+a+e+b
        outgoing[q].append(r)
    assert len(incoming)==len(outgoing)==840
    for q in sorted(outgoing):
        left=outgoing[q]
        right=[]
        for a,b,c,d,e,f,g in left:
            # P and B can take us to q+gdf and q+dfg. The third
            # destination cannot occur except over the missing change.
            right.append(q+f+g+d)
        assert len(left)==len(right)==3 and set(right)==incoming[q]
        yield [1+ID[x] for x in left],[1+ID[x] for x in right]


def problem():
    from pysat.card import CardEnc, EncType
    from pysat.formula import CNF
    f=CNF()
    exceptions=[]
    for j,(src,dst) in enumerate(joints()):
        exception=2521+j
        exceptions.append(exception)
        for x,y in ((src,dst),(dst,src)):
            for i in range(3):
                # At least as many on side y as on side x. A lone
                # diagonal connection uses up the one exception.
                f.append([-x[i],*y])
                f.append([-x[i],y[(i+1)%3],y[(i+2)%3],exception])
                for a,c in combinations(y,2):
                    f.append([-x[(i+1)%3],-x[(i+2)%3],a,c])
                f.append([-z for z in x]+[y[i]])
    f.extend(CardEnc.atmost(lits=exceptions,bound=1,top_id=f.nv,
                            encoding=EncType.seqcounter).clauses)
    slots=defaultdict(list)
    for x in ROWS:
        slots[x[3:]].append(1+ID[x])
    assert len(slots)==840
    for v in slots.values():
        assert len(v)==3
        f.append(v)
        for x,y in combinations(v,2):
            f.append([-x,-y])
    keys=[]
    for m in MATCH:
        v=[1+ID[x] for x in ROWS if x[5]=='7' and pairs(x)==m]
        assert len(v)==24
        z=f.nv+1
        keys.append(z)
        f.append([-z]+v)
        for x in v:
            f.append([-x,z])
    return f,keys


def test(k,f,keys,args):
    from pysat.solvers import Solver
    a,b=args.slice
    assert 0<=a<b
    with Solver(name=args.solver,bootstrap_with=f.clauses) as sat:
        for i,(n,w) in enumerate(orbits(k)):
            if i%b!=a:
                continue
            now=process_time()
            base=sat.accum_stats()['conflicts']
            choice=[z if n>>j&1 else -z for j,z in enumerate(keys)]
            if args.limit:
                sat.conf_budget(args.limit)
                ans=sat.solve_limited(assumptions=choice)
            else:
                ans=sat.solve(assumptions=choice)
            if ans:
                model=set(sat.get_model())
                assert set(choice)<=model
                word=''.join('1' if j in model else '0' for j in range(1,2521))
                assert word.count('1')==840
                print('rows',k,n,word)
            print('test',k,n,w,ans,sat.accum_stats()['conflicts']-base,
                  round(process_time()-now,5),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('sizes',nargs='+',type=int,choices=range(5,16))
    p.add_argument('--solver',default='cadical195')
    p.add_argument('--slice',nargs=2,type=int,default=(0,1))
    p.add_argument('--limit',type=int,default=0)
    a=p.parse_args()
    f,keys=problem()
    for k in a.sizes:
        test(k,f,keys,a)
