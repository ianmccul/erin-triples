"""Optional case split for zero-period signed symmetries.

A first nonconstant column can be found in one of a few orbits of
vertices. Check the rank bound, then cover the specified cases.
"""
import argparse
from collections import Counter
from time import monotonic

from check_parts import BELLS, ROWS
from signed_reflection import perm, SUFFIX
from signed_cycles import EDGES, POS, Rotation, Formula, TYPES

TESTS = {'double': [378,369,362,19,411,506,382],
         'five': [437,360,77,74,0],
         'seven': [2,373,368,364,362]}


def normalizer(g):
    """All renamings sending the generator to a nonzero power."""
    t = str.maketrans(BELLS,g.name)
    x = g.name
    powers = set()
    while x != BELLS:
        powers.add(x)
        x = x.translate(t)
    assert len(powers) == g.p-1
    group = []
    for name in sorted(ROWS):
        a = str.maketrans(BELLS,name)
        if name.translate(t) in {h.translate(a) for h in powers}:
            group.append(perm(name))
    return group


def relations(g):
    for u in g.blocks:
        yield {i:1 for i in u}
    for tri in SUFFIX.values():
        v = Counter(EDGES[POS[r]][0] for r in tri)
        v.subtract(EDGES[POS[r]][1] for r in tri)
        yield v


def eliminate(rows, a, p=11):
    for row in rows:
        v = {i:x%p for i,x in row.items() if x%p}
        while v:
            j = max(v)
            if j not in a:
                inv = pow(v[j],-1,p)
                a[j] = {k:x*inv%p for k,x in v.items()}
                break
            m = v[j]
            for i,x in a[j].items():
                t = (v.get(i,0)-m*x)%p
                if t:
                    v[i] = t
                else:
                    v.pop(i,None)
    return 864-len(a)


def cases(g, order):
    sym = normalizer(g)
    matrix = {}
    print('Order',len(sym),'dimension bound',eliminate(relations(g),matrix))
    earlier = set()
    out = {}
    for i in order:
        cells = {f[i] for f in sym}
        assert not cells & earlier and i in cells
        assert {g.step[j] for j in cells} == cells
        dim = eliminate(({j:1} for j in sorted(cells)),matrix)
        print(i,len(cells),dim)
        out[i] = sorted(earlier)
        earlier.update(cells)
    assert len(matrix) == 864
    return out


def conditions(form,i,earlier,triples,level):
    g = form.g
    if triples:
        assert level == 0
        n,t = g.location[i]
        c = [[v for h,v in form.V[n].items() if h[t] > 0]]
        for j in earlier:
            m,_ = g.location[j]
            if g.blocks[m][0] == j:
                c.append([form.V[m][(0,0,0)]])
    else:
        c = [[form.T[i][1]],[-form.T[g.step[i]][1]]]
        c.extend([-form.T[j][1]] for j in earlier)
        if level:
            assert 0 < level <= g.range[i]
            c.append([form.T[i][level]])
            if level < g.range[i]:
                c.append([-form.T[i][level+1]])
    return c


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('test',choices=TESTS)
    p.add_argument('--cases',nargs='*',type=int)
    p.add_argument('--solver',default='kissat404')
    p.add_argument('--triples',action='store_true')
    p.add_argument('--level',type=int,default=0)
    p.add_argument('--arrows',action='store_true')
    p.add_argument('--no-match',action='store_true',
                   help='omit the local matching test on the auxiliary selection')
    args = p.parse_args()
    if not __debug__:
        p.error('Use Python without -O')
    g = Rotation(TYPES[args.test])
    tests = cases(g, TESTS[args.test])
    if args.cases == []:
        return
    f = Formula(g,args.arrows)
    if args.triples:
        f.triples(0)
    else:
        f.minimum(match=not args.no_match)
    f.without_known()
    from pysat.solvers import Solver
    for i in (args.cases or tests):
        extra = conditions(f,i,tests[i],args.triples,args.level)
        t = monotonic()
        print('Solving',i,flush=True)
        with Solver(name=args.solver,bootstrap_with=f.c+extra) as s:
            result = s.solve()
            if result:
                from signed_cycles import Y, P_ORDER
                model = set(s.get_model())
                print('Candidate',' '.join(r for r in P_ORDER if Y[r] in model),flush=True)
            assert result is False
        print('UNSAT',i,round(monotonic()-t,3),flush=True)


if __name__ == '__main__':
    main()
