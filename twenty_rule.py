"""How much of the twenty passages determines an open extent?

Verify both tables separately, without the catalogue. Write the input for
twenty_rule.cpp and audit its proof by cases. See twenty-open.md.
"""
import argparse
from collections import Counter, defaultdict, deque
from functools import cache
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
import subprocess
import sys

from check_kinds import BACK, DST, NEXT, SRC, SWAP, matchings
from check_parts import BELLS, EVEN, ROWS
from twenty_open import WORD, family, target

ROWS6 = sorted(EVEN)
INDEX = {r:i for i,r in enumerate(ROWS6)}
FRONTS = sorted(SRC)
# The 84 entries on representatives for the ten forward relabellings.
# This is a proposed table. The checks below establish its properties.
FOUR = ('201112010121201111111021210102111021111102'
        '111201112020020202012121011102020220202020')
# Use even six starts, like those of a calling begun at rounds.
TO_EVEN = str.maketrans('6142357',BELLS)
GROUPS = [tuple(r.translate(TO_EVEN) for r in seq[::6])
          for p,seq in sorted(target().items())]
GIVEN = set().union(*map(set,GROUPS))
assert len(GIVEN) == 320 and GIVEN <= EVEN


def image(r,p):
    """Even permutations act forwards, odd ones read the six backwards."""
    return (r if p in EVEN else BACK[r].translate(SWAP)).translate(
        str.maketrans(BELLS,p))


@cache
def group():
    ids = {frozenset(t):i for i,t in enumerate(GROUPS)}
    good = {}
    for p in sorted(ROWS):
        if not all(image(r,p) in GIVEN for r in GROUPS[0]):
            continue
        q = [frozenset(image(r,p) for r in t) for t in GROUPS]
        if all(z in ids for z in q):
            good[p] = tuple(ids[z] for z in q)
    assert len(good) == len(set(good.values())) == 20
    assert len(set(good) & EVEN) == 10
    # Check the action on all legal arrows and on the third possibility.
    for p in good:
        t = {x:image(x,p) for x in EVEN}
        assert set(t.values()) == EVEN
        for x in EVEN:
            for y in DST[NEXT[x][0][:4]]:
                a,b = (t[x],t[y]) if p in EVEN else (t[y],t[x])
                assert b[:4] == NEXT[a][0][:4]
                assert (y in NEXT[x]) == (b in NEXT[a])
    return good


@cache
def tables():
    six = Counter(q[:4] for q in family(None).starts)
    tr = [str.maketrans(BELLS,p) for p in group() if p in EVEN]
    rep = {q:min(q.translate(t) for t in tr) for q in FRONTS}
    names = sorted(set(rep.values()))
    assert len(names) == len(FOUR) == 84
    record = dict(zip(names,map(int,FOUR)))
    four = Counter({q:record[rep[q]] for q in FRONTS})
    for n in (six,four):
        assert sum(n.values()) == 840
        for p in group():
            for key in FRONTS:
                q, = {image(x,p)[:4] for x in (DST if p in EVEN else SRC)[key]}
                assert n[q] == n[key]
    return six,four


def masks(k):
    """Keep one subset of k groups per orbit. Verify the full orbit sizes."""
    perm = list(group().values())
    visited = set()
    all_bits = (1<<20)-1
    for omit in combinations(range(20),20-k):
        selected = all_bits - sum(1<<i for i in omit)
        if selected in visited:
            continue
        orbit = {all_bits - sum(1<<g[i] for i in omit) for g in perm}
        assert selected in orbit and not visited & orbit
        visited.update(orbit)
        yield selected
    assert len(visited) == comb(20,k)


def header():
    six,four = tables()
    assert len(FRONTS) == 840
    for key in FRONTS:
        src = sorted(SRC[key])
        dst = []
        for r in src:
            z, = DST[key] - set(NEXT[r])
            dst.append(z)
        assert set(dst) == DST[key] and len(src) == len(dst) == 3
        yield ' '.join(map(str,[*(INDEX[r] for r in src+dst),six[key],four[key]]))
    suffix = defaultdict(list)
    for x in ROWS6:
        suffix[x[3:]].append(INDEX[x])
    assert len(suffix) == 840
    for t in suffix.values():
        assert len(t) == 3
        yield ' '.join(map(str,t))+' '
    for v in GROUPS:
        yield ' '.join(str(INDEX[x]) for x in v)


def triple(r):
    return min(r[:3],r[1:3]+r[0],r[2]+r[:2])


def fillings(n):
    """All choices on the 12 suffixes of each oriented triple.

    Group the 12 suffixes according to their second bell e. Assign the
    three cyclic orders to each group with prescribed multiplicities,
    then check the counts on the other side.
    """
    ordered = defaultdict(list)
    for x in ROWS6:
        ordered[triple(x)].append(x)
    assert len(ordered)==70
    out = {}
    for tri,rows in sorted(ordered.items()):
        colours = [tri[i:]+tri[:i] for i in range(3)]
        offers = []
        for e in sorted(set(BELLS)-set(tri)):
            ends = sorted({r[3:] for r in rows if r[4]==e})
            assert len(ends)==3
            bag = [s for s in colours for _ in range(n[s[2]+s[0]+e+s[1]])]
            assert len(bag)==3
            offers.append([tuple(t+y for t,y in zip(p,ends))
                           for p in sorted(set(permutations(bag)))])
        wanted = Counter({r[:4]:n[r[:4]] for r in rows})
        choices = []
        for parts in product(*offers):
            z = frozenset(sum(parts,()))
            if Counter(r[:4] for r in z) == wanted:
                assert len(z)==12 and z <= EVEN
                assert len({r[3:] for r in z})==12
                choices.append(z)
        assert 1 <= len(choices) <= 2
        out[tri]=choices
    return out


def conflicts(n,choices):
    bad=[]
    for q in FRONTS:
        if n[q]!=1:
            continue
        a, = {triple(r) for r in SRC[q]}
        b, = {triple(r) for r in DST[q]}
        assert a!=b
        for i,A in enumerate(choices[a]):
            u, = A & SRC[q]
            for j,B in enumerate(choices[b]):
                v, = B & DST[q]
                if v not in NEXT[u]:
                    bad.append((q,a,i,b,j))
    return bad


def propagate(choices,bad):
    """Force every possible exception in turn. Keep all other restrictions."""
    inv = defaultdict(list)
    for q,a,i,b,j in bad:
        inv[a,i].append((q,b,j))
        inv[b,j].append((q,a,i))
    def attempt(only=None,test=None):
        allow = {x:set(range(len(y))) for x,y in choices.items()}
        todo = deque((x,0) for x in allow if len(allow[x])==1)
        if test:
            a,i=test
            allow[a]={i}
            todo.append((a,i))
        if only:
            q,a,i,b,j=only
            allow[a]={i}
            allow[b]={j}
            todo.extend([(a,i),(b,j)])
        while todo:
            x,i=todo.popleft()
            for q,y,j in inv[x,i]:
                if only and q==only[0]:
                    continue
                if j in allow[y]:
                    allow[y].remove(j)
                    if not allow[y]:
                        return None
                    k, = allow[y]
                    todo.append((y,k))
        return allow
    for t in bad:
        assert attempt(t) is None, t
    # An unsupported value must also fail when the other end has two
    # choices, each in conflict with it. Test each value on its own.
    allow = {x:{j for j in range(len(v)) if attempt(test=(x,j)) is not None}
             for x,v in choices.items()}
    assert all(allow.values()) and all(i not in allow[a] or j not in allow[b] for _,a,i,b,j in bad)
    return {x:[choices[x][j] for j in sorted(s)] for x,s in allow.items()}


def check_four(options):
    """Verify twenty immovable 162-change circuits, joint by joint."""
    assert Counter(map(len,options.values()))=={1:40,2:30}
    cycle=WORD+'BPBPBBBBPBPB'
    assert len(cycle)==27
    seen=set()
    for seq in GROUPS:
        x=seq[0]
        for j,c in enumerate(cycle):
            if j<16:
                assert x==seq[j]
            assert x not in seen
            seen.add(x)
            y=NEXT[x]['PB'.index(c)]
            q=y[:4]
            assert all(x in z for z in options[triple(x)])
            assert all(y in z for z in options[triple(y)])
            for a in options[triple(x)]:
                for b in options[triple(y)]:
                    only, = matchings(a|b,q)
                    assert only[x[3:]]==y[3:]
            x=y
        assert x==seq[0]
    assert len(seen)==20*27
    print('Twenty fixed circuits, each 162 changes',cycle)


def check_six(options):
    """Compare the ten free choices with those in the open-extent count."""
    assert Counter(map(len,options.values()))=={1:60,2:10}
    a=family(None)
    assert all(a.starts & set().union(*choices) in choices for choices in options.values())
    free = {frozenset((x-y,y-x)) for x,y in (c for c in options.values() if len(c)==2)}
    assert len(free)==10 and all(len(t)==4 for f in free for t in f)
    assert free=={frozenset((x,y)) for x,y in a.free}
    print('Exactly the ten exchanges of the two-block count.')


def verify_tables():
    for k,n in zip((6,4),tables()):
        d=fillings(n)
        bad=conflicts(n,d)
        p=propagate(d,bad)
        print('Table',k,'choices before and after',Counter(map(len,d.values())),
              Counter(map(len,p.values())),'singletons',sum(n[x]==1 for x in FRONTS),
              'bad pairs tested',len(bad))
        base=set().union(*(z[0] for z in p.values()))
        assert len(base)==len({r[3:] for r in base})==840
        assert Counter(x[:4] for x in base)==Counter(NEXT[x][0][:4] for x in base)==n
        assert all(matchings(base,j) for j in FRONTS)
        (check_six if k==6 else check_four)(p)


def audit(k,lines):
    expected=set(masks(k))
    count=nodes=probes=deepest=0
    for line in lines:
        if not line.startswith('end '):
            raise ValueError(line)
        end,mask,status,used,depth,trials,seconds,*more=line.split()
        assert end=='end' and status=='0',line
        assert float(seconds)>=0 and len(more)<=1
        assert not more or int(more[0])>=0
        expected.remove(int(mask))
        nodes+=int(used)
        probes+=int(trials)
        deepest=max(deepest,int(depth))
        count+=1
    assert not expected,len(expected)
    print('Kept',k,'of twenty. All',comb(20,k),'subsets,',count,'representatives,',
          nodes,'nodes,',probes,'probes, depth',deepest)


def main():
    if not __debug__:
        raise RuntimeError('Assertions needed.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('k',nargs='?',type=int,choices=range(21),default=17)
    p.add_argument('--solver',type=Path)
    p.add_argument('--probes',type=int,default=1000)
    p.add_argument('--verify',type=Path,nargs='+')
    p.add_argument('--input',action='store_true')
    args=p.parse_args()
    if args.input:
        print(*header(),*masks(args.k),sep='\n')
        return
    verify_tables()
    if args.verify:
        audit(args.k,(s for f in args.verify for s in f.read_text().splitlines()))
    elif args.solver:
        text='\n'.join(header())+'\n'+''.join(str(n)+'\n' for n in masks(args.k))
        r=subprocess.run([args.solver.resolve(strict=True),str(args.probes)],
                         input=text,text=True,stdout=subprocess.PIPE,check=True)
        audit(args.k,r.stdout.splitlines())


if __name__=='__main__':
    main()
