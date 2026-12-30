"""Compare the rows immediately before calling positions at 5,002 and 5,039.

For 5,039 include the final row at the gap. Count its contribution
separately for the check that uses only the 839 actual calls.
See decision-sets.md.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product
from pathlib import Path

from five_pairings import BELLS, ID, ROWS, solve, step
from pairing_check import END, nextrow, starting_rows
from twenty_open import RENAMES, family, ours
from saddleton_pair import ring, notation

HERE=Path(__file__).resolve().parents[1]
DROP=frozenset('7415326 4573126 5341726 3152467 3127546 1734265'.split())
SHORT=1
FULL=2


def rename(s,p):
    t=str.maketrans(BELLS,p)
    return frozenset(x.translate(t) for x in s)


def end(x):
    a,b,c,d,e,f,g=x
    return a+c+b+e+d+g+f


def reverse(s):
    """At a calling position in the other direction read the old row after the
    call. From the next pre-call row undo five internal changes, or
    just three at rounds, then rename 3215476 to rounds."""
    assert BELLS in s
    u=rename({end(x) for x in s if x!=BELLS},'3215476')|{BELLS}
    assert len(u)==834
    return u


@cache
def bank():
    c=family(None)
    def convert(s):
        return rename({end(x) for x in s},'6142357')
    pairs=[tuple(convert(z) for z in u) for u in c.free]
    core=convert(c.starts-set().union(*(a for a,b in c.free)))
    assert len(core)==800
    total=core.union(*(a|b for a,b in pairs))
    assert len(total)==880 and total<=ID.keys()
    assert len(pairs)==10 and all(len(a)==len(b)==4 for a,b in pairs)
    assert DROP<=core
    choices={core.union(*v):i for i,v in enumerate(product(*pairs[::-1]))}
    assert len(choices)==1024 and all(len(x)==840 for x in choices)
    small={s-DROP:i for s,i in choices.items() if '4572316' in s}
    assert len(small)==512 and all(len(x)==834 for x in small)
    return core,total,pairs,choices,small


def arrangement(s,mode):
    """Recover all permissible assignments from the actual rows."""
    arrivals=defaultdict(list)
    departures=defaultdict(list)
    for r in sorted(s):
        departures[r[:4]].append(r)
        y=END if mode==SHORT and r==BELLS else r
        arrivals[y[2]+y[0]+y[4]+y[1]].append(r)
    assert arrivals.keys()==departures.keys()
    edges={}
    fixed={}
    qs=[]
    candidate=[]
    for q,src in sorted(departures.items()):
        assert len(src)==len(arrivals[q])
        left=sorted(src)
        if mode==FULL:
            edges.update({x:tuple(step(x,c) for c in 'PB') for x in left})
        else:
            edges.update({x:tuple(nextrow(x,c) for c in 'PB') for x in left})
        ways=[p for p in permutations(arrivals[q])
              if all(t in edges[x] for x,t in zip(left,p))]
        assert len(ways)==1+(len(left)==3)
        select=-1
        if len(ways)==1:
            target=ways[0]
            fixed.update(zip(left,target))
        else:
            select=len(qs)
            qs.append(left)
            target=tuple(edges[x][0] for x in left)
            assert {target,tuple(edges[x][1] for x in left)}==set(ways)
        if mode==SHORT:
            continue
        # Exchange destinations. Exactly one new link must be illegal,
        # namely the missing change. At a triple take the all-plain
        # route just once. The all-bob route gives the same three gaps.
        for i,j in permutations(range(len(left)),2):
            x,y=left[i],left[j]
            if target[j] in edges[x] or target[i] not in edges[y]:
                continue
            cost=edges[y].index(target[i])-edges[x].index(target[i])-edges[y].index(target[j])
            assert cost in (-2,1)
            candidate.append((x,y,cost,select))
    assert len(qs)==20 and len(fixed)==len(s)-60
    return qs,edges,fixed,candidate


def compress(s,mode):
    qs,edges,fixed,cuts=arrangement(s,mode)
    stops=[r for q in qs for r in q]
    slot={x:j for j,x in enumerate(stops)}
    at=slot.copy()
    for x in fixed:
        y=x
        while y not in at:
            y=fixed[y]
            assert y!=x
        at[x]=at[y]
    assert at.keys()==s
    dest=[[at[edges[r][b]] for r in stops] for b in range(2)]
    assert all(sorted(v)==list(range(60)) for v in dest)
    cost=sum(edges[x].index(y) for x,y in fixed.items())
    return cost,dest,[(at[x],at[y],k,ID[x],q) for x,y,k,q in cuts if at[x]!=at[y]]


def emit(path):
    core,total,pairs,choices,small=bank()
    with path.open('w') as f:
        print(len(choices)+len(small),file=f)
        for mode,table in ((SHORT,small),(FULL,choices)):
            for s,i in table.items():
                cost,dest,cuts=compress(s,mode)
                print(mode,i,cost,file=f)
                for row in dest:
                    print(*row,file=f)
                print(len(cuts),file=f)
                for c in cuts:
                    print(*c,file=f)
    print('Generated',len(small),len(choices),flush=True)


def calling(s,pattern):
    qs,edges,fixed,_=arrangement(s,SHORT)
    follow={x:('PB'[edges[x].index(y)],y) for x,y in fixed.items()}
    for j,q in enumerate(qs):
        b=pattern>>j&1
        for x in q:
            follow[x]=('PB'[b],edges[x][b])
    w=''
    x=BELLS
    while len(w)<834:
        c,x=follow[x]
        w+=c
    assert x==BELLS and starting_rows(w)==s
    assert starting_rows(w[::-1])==reverse(s)
    r=ring(BELLS,''.join('75'[c=='B']+'31313' for c in w)[:-2])
    assert len(r)==5003 and len(set(r))==5002 and r[0]==r[-1]==BELLS
    return w


def read(path):
    core,total,pairs,choices,small=bank()
    fset={i:s for s,i in choices.items()}
    sset={i:s for s,i in small.items()}
    covers=words=0
    shorts={}
    gaps={}
    counts=Counter()
    for line in path.read_text().splitlines():
        m,i,c,w,l,k,x,*r=map(int,line.split())
        assert m in (SHORT,FULL) and c>=0 and w>=0 and 0<=k<=w
        assert 0<=x<1<<20 and ((l==999 and not k) if not w else 0<k and 0<=l<840)
        if m==SHORT:
            assert i not in shorts and c==w and w and not r
            short=calling(sset[i],x)
            assert short.count('B')==l
            shorts[i]=(w,l,k,short)
        else:
            assert i not in gaps and len(r)%2==0
            g=Counter()
            for row,num in zip(r[::2],r[1::2]):
                assert 0<=row<len(ROWS) and ROWS[row] in fset[i] and num>0
                g[ROWS[row]]+=num
            assert sum(g.values())==w
            covers+=c
            words+=w
            gaps[i]=g
        counts[m,l]+=k
    assert shorts.keys()==sset.keys() and gaps.keys()==fset.keys()
    assert sum(v[0] for v in shorts.values())==2670882
    assert min(v[1] for v in shorts.values())==393 and counts[SHORT,393]==40
    assert covers==37655176 and words==973745480
    assert min(l for m,l in counts if m==FULL)==391 and counts[FULL,391]==15200
    assert {i for i,t in gaps.items() if not t}=={1023}
    print('5,002',len(shorts),'sets, 2,670,882 callings,',
          'range per set',min(v[0] for v in shorts.values()),max(v[0] for v in shorts.values()))
    print('5,039',len(gaps),'sets,',covers,'two-circuit covers,',words,'labelled paths')
    return shorts,gaps


def placements():
    """For each set in the full family return every way to miss at most
    two of the 834 rows. Index the short word in its original direction.
    A row in absent is used only in the full family."""
    core,total,pairs,choices,small=bank()
    matches=[defaultdict(list) for _ in range(2)]
    locks=[]
    for rev in (0,1):
        given={reverse(s) if rev else s:i for s,i in small.items()}
        common=frozenset.intersection(*given)
        assert len(common)==798
        lost={g:len(rename(common,g)-total) for g in ROWS}
        assert min(lost.values())==rev and min(x for x in lost.values() if x>rev)==170+rev
        found=Counter()
        for g,a in lost.items():
            if a!=rev:
                continue
            fixed=rename(common,g)
            extra=fixed-total
            assert extra==({g} if rev else set())
            absent=core-fixed
            assert len(absent)==6+rev
            if not rev:
                assert absent==rename(DROP,g) and rename(total,g)==total
            # The fixed rows impose one side of one switch. All 512
            # completions keep that side, independently of the rest.
            block=fixed-core-extra
            t,=[j for j,(old,new) in enumerate(pairs) if old==block]
            found[t]+=1
            seen=set()
            for s,i in given.items():
                a=rename(s,g)
                e=(a-extra)|absent
                assert len(e)==840 and e in choices
                j=choices[e]
                assert not (j>>t&1) and j not in seen
                seen.add(j)
                matches[rev][j].append((g,i,absent))
            assert len(seen)==512
        assert len(found)==5 and set(found.values())=={2}
        print('Reverse' if rev else 'Forward','locks',sorted(found))
        locks+=list(found)
    assert sorted(locks)==list(range(10))
    return matches


def count(matches,gaps):
    full=Counter()
    actual=Counter()
    table=Counter()
    for i,g in gaps.items():
        if not g:
            continue
        ways=[d[i] for d in matches]
        top=834 if ways[0] else 833
        assert any(ways)
        omit=set().union(*(z for _,_,z in ways[834-top]))
        for y,n in g.items():
            full[top]+=n
            actual[top,top-(y not in omit)]+=n
            table[len(ways[0]),len(ways[1])]+=n
    assert full=={834:971960700,833:1784780}
    assert all(t%10==0 for t in [*full.values(),*actual.values(),*table.values()])
    assert all(table[a,b]==table[b,a] for a,b in list(table))
    print('Full and actual',[(k,n//10) for k,n in sorted(actual.items())])
    print('At actual calls',[(k,sum(n for (i,t),n in actual.items() if t==k)//10)
                                for k in range(832,835)])
    print('Forward placements',[(k,sum(n for (a,b),n in table.items() if a==k)//10)
                                for k in range(0,11,2)])
    print('Both ways',sum(n for (a,b),n in table.items() if a and b)//10)
    return actual


def long_rows(b):
    word,_=ours(b)
    name='6135274' if b==469 else RENAMES[b]
    raw=ring(name,notation(word)+'31313')
    assert len(raw)==len(set(raw))==5040 and len(word)==839
    return name,word,raw[5::6]


def short_rows(w,g):
    raw=ring(g,''.join('75'[c=='B']+'31313' for c in w)[:-2])
    assert len(raw)==5003 and len(set(raw))==5002 and raw[0]==raw[-1]==g
    assert len(w)==834
    return raw[0:-1:6]


def examples(matches,shorts):
    core,total,pairs,choices,small=bank()
    for b in (391,394,406,424,469):
        name,word,long=long_rows(b)
        rows=frozenset(long)
        j=choices[rows]
        gap=long[-1]
        options=[]
        for z,h in enumerate(matches):
            for g,i,omit in h[j]:
                n,k,c,w=shorts[i]
                if z:
                    w=w[::-1]
                a=short_rows(w,g)
                assert rows-set(a)==omit
                assert set(a)-rows==({g} if z else set())
                agree=len(set(zip(a,w))&set(zip(long,word)))
                options.append((834-z-(gap not in omit),834-z,-k,agree,g,i,w))
        top,all_rows,k,same,g,i,w=max(options)
        print('Example',b,name,j,'gap',gap,'placements',len(matches[0][j]),len(matches[1][j]),
              'best',all_rows,top,'least bobs',-k,'same letters on witness',same,g,i)
        print('  short only',sorted(set(short_rows(w,g))-rows))
        print('  long only',sorted(rows-set(short_rows(w,g))))


def radius(solver,limit=14,reduce=False):
    """Recover Weeks's design without the census near this particular
    union. All ordinary six starts except at most limit must be inside."""
    from near_families import prepare, run_all, weeks_family
    from check_kinds import NEXT
    from two_blocks import setting
    c=family(None)
    starts,fixed=setting(c,0)
    base={r[3:]:v[3:] for r,v in fixed.items()}
    base.update({r[3:]:NEXT[r][0][3:] for r in c.sources})
    assert len(base)==len(set(base.values()))==840
    job=prepare(starts,base)
    assert rename({end(x) for x in job[3]},'6142357')==bank()[1]
    t=run_all({6:job},solver.resolve(),limit,reduce)
    assert t[5002,'unresolved']==(1 if reduce else 20)
    if not reduce:
        assert all(t[h,'weeks']==10 for h in weeks_family())
    print('Near this family',limit,'outside ordinary starts at most',t)


def generate_at_five(allow_names):
    """Get the short sets from the elementary pairing equations too."""
    got=solve(allow_names)
    small=bank()[-1]
    assert {frozenset(ROWS[i] for i in s) for s in got}==small.keys()
    print('Same 512 sets in the independent pairing search.')


def main():
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,help='write data for decision_sets.cpp')
    parser.add_argument('--audit',type=Path,help='read results from decision_sets.cpp')
    parser.add_argument('--near',type=Path,help='executable built from near_families.cpp')
    parser.add_argument('--limit',type=int,choices=range(1,25),default=14)
    parser.add_argument('--reduce',action='store_true',help='use symmetry in the near-family test')
    parser.add_argument('--all-names',action='store_true',help='also run the five-pairing check')
    args=parser.parse_args()
    if args.input:
        emit(args.input)
    if args.audit:
        shorts,gaps=read(args.audit)
        mat=placements()
        a=count(mat,gaps)
        assert a=={(833,832):1518860,(833,833):265920,
                   (834,833):921534040,(834,834):50426660}
        print('Example witnesses use the first minimum-bob word found per setting.')
        examples(mat,shorts)
    if args.near:
        radius(args.near,args.limit,args.reduce)
    if args.all_names:
        generate_at_five(True)
    if not (args.input or args.audit or args.near or args.all_names):
        parser.print_help()


if __name__=='__main__':
    main()
