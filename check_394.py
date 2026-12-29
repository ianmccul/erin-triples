"""Recount the open extents with the same first-four counts as the 394.

The only composition data are the letters below. Use Python 3.10+ and
the standard library. No catalogue, lookup tables or SAT library.
    python3 -B check_394.py
    c++ -O3 -std=c++20 check_394.cpp -o count
    python3 -B check_394.py --solver ./count
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
import subprocess

CALLING="""
PBBBBPBPBP BBBBPPPBBB BPBPBPBBBB PBPBPBPBPP BPBPBBBBPB PBPBBBBPPP
BBBBPBPBPB BBBPBPBPBB PPPPBPPBPB PBPPPBPPBP PPPBBPPPPP BPPBPBPBPB
PBBBBPBPBP BBBBPPPBBB BPBPBPBBBB PBPBPPBPBP BPPPBPPBPP PPBBPPPBPB
PPBPPPPBBP PPPPBPPBPB PBPBPBBBBP BPBPBBBBPP PBBBBPBPBP BBBBPBPBPP
BPBPBPBPBB BBPBPBPBBB BPPPBBBBPB PBPBBBBPBP BPPBPBPBPP PBPPBPPPPB
BPPPPPBPPB PBPBPBPBBB BPBPBPBBBB PPPBBBBPBP BPBBBBPBPB PPBPBPBPPP
BPPBPPPPBB PPPBPBPPBP PPPBBPPPPP BPPBPBPBPB PBBBBPBPBP BBBBPPPBBB
BPBPBPBBBB PBPBPPBPBP BPPPBPPBPP PPBBPPPBPB BBBPPPPBPB BPPBPPPPPB
BPPPPBPPBP BPPPBBPPPP BPPBPPPBPB PBPPBPBPBB BBPBPBPBBB BPPPBBBBPB
PBPBBBBPBP BPBPBPPBPP PPPBBPPPPB PPBPPPBPBP BPPBPPPPPB BPPPPBPPBP
BPPPBBPPPP BPPBPPPBPB PBPPBPBPBB BBPBPBPBBB BPPPBBBBPB PBPBBBBPBP
BPBBPPBPBP PBPPPPBBPP PBPBBBBPPP PBPBBPPBPP PPPBBPPPPB PPBPBPPPBB
PPPPBPPBPP PBPBPBPPBP BPBBBBPBPB PBBBBPPPBB BBPBPBPBBB BPBPBPBPBP
PBPPPPPBBP PPPBPPBPPP BPBPBPPBPP PPPBBPPPPB PPBPBPPPBB PPPPBPPBP-
"""
BELLS='1234567'
START='6314527'
PN={'3':'2135476','1':'1325476','P':'2143657','B':'2143576'}
U='PBBBBPBPBPBBBBP'


def change(row,c):
    return ''.join(row[int(x)-1] for x in PN[c])


def ring(x,w):
    out=[x]
    for c in w:
        for p in '31313'+('' if c=='-' else c):
            x=change(x,p)
            out.append(x)
    return out


def nxt(row):
    a,b,c,d,e,f,g=row
    return c+a+e+b+g+d+f,c+a+e+b+d+f+g


def tri(r):
    return min(r[:3],r[1:3]+r[0],r[2]+r[:2])


def parity(r):
    return sum(x>y for i,x in enumerate(r)for y in r[i+1:])%2


def printed():
    """Read the 394, check its nine Q-sets and derive the printed 391."""
    w=''.join(CALLING.split())
    assert len(w)==840 and w[-1]=='-' and set(w[:-1])=={'P','B'}
    assert w.count('B')==394
    r=ring(START,w)
    assert len(set(r))==len(r)==5040
    assert r[-1].translate(str.maketrans(START,BELLS))=='2143765'
    heads=r[::6]
    for i,x in enumerate(heads):
        assert nxt(x)==tuple(ring(x,c)[-1] for c in 'PB')
        y=heads[(i+1)%840]
        assert nxt(x)[0][:4]==y[:4]
        if i<839:
            assert nxt(x)['PB'.index(w[i])]==y
        else:
            assert y not in nxt(x)
    before=r[5::6]
    bobs=Counter(x[:4] for x,c in zip(before,w) if c=='B')
    print('394, fully bobbed Q-sets',' '.join(sorted(q for q,n in bobs.items() if n==3)))
    assert [i+1 for i,x in enumerate(before) if x[:4]=='1243']==[741,773,825]
    assert bobs['1243']==3 and sum(n==3 for n in bobs.values())==9
    assert [before[j-1] for j in (741,773,825)]==['1243576','1243657','1243765']
    a,b,c,d=w[:6],w[7:31],w[32:84],w[85:-1]
    assert w=='B'.join([a,b,c,d])+'-'
    v='P'.join([b,a,d,c])+'-'
    y=ring('5126374',v)
    assert y==r[42:192]+r[:42]+r[510:]+r[192:510]
    assert v.count('B')==391
    cheaper=Counter(x[:4] for x,c in zip(y[5::6],v) if c=='B')
    assert sum(n==3 for n in cheaper.values())==9
    assert y[-1].translate(str.maketrans(y[0],BELLS))=='2143765'
    print('Remove bobs 7, 32, 85 and reorder X W Z Y with plains to get 391')
    count=Counter(x[:4] for x in heads)
    return count,{heads[i] for i in range(825) if w.startswith(U,i)},set(heads)


def fillings(count):
    """For each cyclic front three choose one row per back four.
    Group by the fourth bell. Try the required multiplicities of
    the front three, then check the other end of every six as well."""
    suffix=defaultdict(list)
    for r in map(''.join,permutations(BELLS)):
        if parity(r)==parity(START):
            suffix[tri(r),r[3]].append(r[3:])
    assert len(suffix)==280
    opts={}
    for t in sorted({j for j,d in suffix}):
        rotations=[t[i:]+t[:i] for i in range(3)]
        parts=[]
        for d in sorted(set(BELLS)-set(t)):
            backs=sorted(set(suffix[t,d]))
            bag=[x for x in rotations for _ in range(count[x+d])]
            assert len(backs)==len(bag)==3
            parts.append([tuple(a+b for a,b in zip(u,backs))
                          for u in sorted(set(permutations(bag)))])
        expect=Counter({a[:2]+e+a[2]:count[a[:2]+e+a[2]]
                        for a in rotations for e in set(BELLS)-set(t)})
        good=[]
        for v in product(*parts):
            s=frozenset(sum(v,()))
            if Counter(nxt(x)[0][:4] for x in s)==expect:
                good.append(s)
        assert good and all(len(a)==12 for a in good)
        opts[t]=good
    return opts


def all_sets(count):
    """At a singleton allow even the forbidden pairing once, at the gap.
    Sum the violations when the second of the two groups is assigned."""
    opts=fillings(count)
    one=defaultdict(list)
    after=defaultdict(list)
    for t,choices in opts.items():
        for i,s in enumerate(choices):
            for x in s:
                q=nxt(x)[0][:4]
                if count[x[:4]]==1:
                    one[x[:4]].append((t,i,x))
                if count[q]==1:
                    after[q].append((t,i,x))
    assert one.keys()==after.keys()
    bad=defaultdict(list)
    for q in one:
        for a,i,x in one[q]:
            for b,j,y in after[q]:
                assert a!=b
                if x not in nxt(y):
                    bad[a,i].append((b,j))
                    bad[b,j].append((a,i))
    order=sorted(opts,key=lambda t:len(opts[t]))
    chosen={}
    def visit(k,cost):
        if k==len(order):
            s=frozenset().union(*(opts[t][i] for t,i in chosen.items()))
            assert len(s)==len({r[3:] for r in s})==840
            assert Counter(x[:4] for x in s)==count
            assert Counter(nxt(x)[0][:4] for x in s)==count
            yield s,cost
            return
        t=order[k]
        for i in range(len(opts[t])):
            c=cost+sum(chosen.get(u)==j for u,j in bad[t,i])
            if c<=1:
                chosen[t]=i
                yield from visit(k+1,c)
                del chosen[t]
    cases=list(visit(0,0))
    print('Local choices per group',sorted(Counter(map(len,opts.values())).items()))
    print('Complete sets by number of forbidden singletons',sorted(Counter(c for _,c in cases).items()))
    assert all(c==0 for s,c in cases)
    return {s for s,c in cases}


def passages(heads,sets,counts):
    common=frozenset.intersection(*sets)
    whole=frozenset.union(*sets)
    inside={}
    ends=set()
    found=set()
    for x in whole:
        seq=ring(x,U+'-')[::6]
        if not set(seq)<=whole:
            continue
        found.add(x)
        assert set(seq)<=common
        for j,r in enumerate(seq[:-1]):
            assert r not in inside
            inside[r]=j+1
        y=nxt(seq[-1])[0]
        assert y==x[2:4]+x[:2]+x[4:] and y in heads
        ends.add(y[:4])
    assert found==heads and len(found)==len(ends)==20
    assert ends=={q for q,z in counts.items() if z==3}
    assert all(counts[nxt(x)[0][:4]]<3 for x in inside)
    print('Common starts',len(common),'union',len(whole),'U passages',len(found))
    return inside


def translations(count):
    """Use only even relabellings, leaving reversal separate."""
    for g in map(''.join,permutations(BELLS)):
        if parity(g):
            continue
        t=str.maketrans(BELLS,g)
        if all(count[x.translate(t)]==n for x,n in count.items()):
            yield t


def contract(s,inside):
    """Suppress the paths on which the successor is already fixed."""
    incoming,outgoing=defaultdict(list),defaultdict(list)
    for x in sorted(s):
        incoming[x[:4]].append(x)
        outgoing[nxt(x)[0][:4]].append(x)
    assert incoming.keys()==outgoing.keys()
    free=[]
    decisions={}
    cuts=[]
    for q,src in sorted(outgoing.items()):
        dst=incoming[q]
        ways=[u for u in product([0,1],repeat=len(src))
              if sorted(nxt(x)[k] for x,k in zip(src,u))==dst]
        if len(src)==3:
            assert ways==[(0,0,0),(1,1,1)]
            free+=src
            continue
        choice,=ways
        decisions.update(zip(src,choice))
        if len(src)==2 and len(set(choice))==1:
            a,b=src
            # Of the two cross-edges exactly one is a legal call.
            assert sum(nxt(x)[choice[0]] in nxt(y) for x,y in [(a,b),(b,a)])==1
            cuts.append((a,b,-2 if choice[0] else 1))
    assert len(free)==60 and len(decisions)==780
    assert all(decisions[x]==int(U[j-1]=='B') for x,j in inside.items())
    at={x:i for i,x in enumerate(free)}
    for r in decisions:
        x=r
        trail=[]
        while x not in at:
            trail.append(x)
            assert len(trail)<=780
            x=nxt(x)[decisions[x]]
        for y in trail:
            at[y]=at[x]
    assert at.keys()==s
    pairs=[(at[a],at[b],cost,inside.get(a,inside.get(b,0))) for a,b,cost in cuts
           if at[a]!=at[b]]
    assert all(a not in inside or b not in inside for a,b,_ in cuts if at[a]!=at[b])
    return sum(decisions.values()),[[at[x] for x in nxt(y)] for y in free],pairs


def prepare(path):
    count,heads,sample=printed()
    sets=all_sets(count)
    assert frozenset(sample) in sets
    inside=passages(heads,sets,count)
    group=list(translations(count))
    seen=set()
    jobs=[]
    for s in sorted(sets,key=lambda a:sorted(a)):
        if s in seen:
            continue
        orbit={frozenset(x.translate(t) for x in s) for t in group}
        assert orbit<=sets and not seen&orbit
        seen.update(orbit)
        jobs.append((len(orbit),*contract(s,inside)))
    print('Renamings',len(group),'representatives',len(jobs),'sets',len(seen))
    if path:
        with path.open('w') as f:
            print(len(jobs),file=f)
            for weight,cost,edges,cuts in jobs:
                print(weight,cost,file=f)
                for p in edges:
                    print(*p,file=f)
                print(len(cuts),file=f)
                for c in cuts:
                    print(*c,file=f)
    return len(group),len(seen)


def summarise(report,d,n,output):
    lines=report.splitlines()
    flag,ns,covers,paths=lines.pop().split()
    assert flag=='end' and int(ns)==n
    freq=Counter()
    by_pair=Counter()
    openings=Counter()
    for line in lines:
        b,q,k,j,num=map(int,line.split())
        assert b%3==1 and j in (0,3,4,7,9,12,13)
        assert 0<=q<=20 and k in (0,1,2) and num>0 and num%d==0
        freq[b,q]+=num//d
        by_pair[b,min(j,16-j)]+=num//d
        openings[k]+=num
    total=sum(freq.values())
    assert int(paths)==d*total==sum(openings.values())
    print('Two cycles',covers,'labelled paths',paths,'by join type',dict(sorted(openings.items())))
    print('Calls from rounds',total,'intact',sum(n for (b,j),n in by_pair.items() if not j))
    print('By fully bobbed Q-sets',sorted(sum_by(freq).items()))
    bobs=sum(b*n for (b,q),n in freq.items())
    full=sum(3*q*n for (b,q),n in freq.items())
    print('Of',bobs,'bobs,',full,'in full Q-sets',f'{100*full/bobs:.6f}%')
    if output:
        header=['Bobs','All','20 intact','Split 3/13','Split 4/12','Split 7/9']
        qs=sorted({q for b,q in freq})
        rows=[header+[f'Q={q}' for q in qs]]
        for b in sorted({b for b,q in freq}):
            rows.append([b,sum(freq[b,q] for q in qs),
                         *(by_pair[b,j] for j in (0,3,4,7)),*(freq[b,q] for q in qs)])
        rows.append(['Total',*(sum(col) for col in list(zip(*rows[1:]))[1:])])
        output.write_text(''.join('\t'.join(map(str,row))+'\n' for row in rows))


def sum_by(freq):
    count=Counter()
    for (b,q),n in freq.items():
        count[q]+=n
    return count


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path)
    p.add_argument('--solver',type=Path)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    if args.solver:
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as d:
            path=args.input or Path(d)/'six.in'
            a,b=prepare(path)
            with path.open('rb') as f:
                result=subprocess.run([args.solver.resolve(strict=True)],stdin=f,
                                      text=True,stdout=subprocess.PIPE,check=True)
            summarise(result.stdout,a,b,args.output)
    else:
        prepare(args.input)
