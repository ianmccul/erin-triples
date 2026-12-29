"""The 250 pairs behind the 391s and the 394s with twenty passages.

Use the printed 391 as a source of the 840 rows only. Compute all 5,120
settings capable of giving two circuits with 393 bobs. Make every join
in both directions. Compare distinct words from rounds, including their
reverses. Python 3.10+, standard library and four_strips.py only.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

from four_strips import read, ring

A='1234567'
T='PBBBBPBPBPBBBBP'
SMALL=(T+'P')*2
REFLECTION='6243517'
OTHER='1346527'
HERE=Path(__file__).resolve().parents[1]


def back(x):
    """From a pre-call row to its six start, or conversely."""
    a,b,c,d,e,f,g=x
    return a+c+b+e+d+g+f


def step(x,c):
    """Go to the next pre-call row."""
    a,b,c0,d,e,f,g=x
    return b+d+a+(f+c0+g+e if c=='P' else e+c0+f+g)


def pre_calls(x,w):
    rows=ring(x,'31313'+'31313'.join(w)+'31313')
    assert len(rows)==len(set(rows))==5040
    r=rows[5::6]
    assert [back(x) for x in r]==rows[::6]
    assert [step(x,c) for x,c in zip(r,w)]==r[1:]
    return r


def arrangements(s):
    """At each joint, match available sources to available arrivals."""
    depart,arrive=defaultdict(list),defaultdict(list)
    for r in sorted(s):
        depart[r[:4]].append(r)
        arrive[r[2]+r[0]+r[4]+r[1]].append(r)
    assert depart.keys()==arrive.keys()
    free={}
    calls={}
    for key,x in depart.items():
        y=arrive[key]
        assert len(x)==len(y)
        ways=[v for v in product('PB',repeat=len(x))
              if sorted(step(a,b) for a,b in zip(x,v))==y]
        assert ways
        if len(ways)>1:
            assert ways==[tuple('PPP'),tuple('BBB')]
            free[key]=x
        calls.update(zip(x,ways[0]))
    assert len(free)==20 and len(calls)==840 and Counter(calls.values())['B']==366
    return calls,free,depart


def orbit(x,follow):
    path=[x]
    x=follow[x]
    while x!=path[0]:
        path.append(x)
        x=follow[x]
    return path


def set_up(calls,free):
    follow={x:step(x,c) for x,c in calls.items()}
    assert set(follow.values())==calls.keys()
    left=set(follow)
    small=[]
    while left:
        rows=orbit(min(left),follow)
        left.difference_update(rows)
        if len(rows)!=32:
            continue
        w=''.join(calls[x] for x in rows)
        i=(w+w).find(SMALL)
        assert i>=0
        a=rows[i:]+rows[:i]
        keys=[x[:4] for x in a if x[:4] in free]
        assert keys==[a[15][:4],a[31][:4]]
        small.append((a,keys))
    assert len(small)==10 and {k for a,b in small for k in b}==free.keys()
    return small,follow


def normal(a,b,calls):
    """Of the two possible T starts on the short circuit, choose
    the lower six start. Rotate the long circuit to its least start."""
    def shift(v,k):
        return v[k:]+v[:k]
    w=''.join(calls[x] for x in a)
    starts=[i for i in range(32) if (w+w).startswith(SMALL,i)]
    assert len(starts)==2
    a=shift(a,min(starts,key=lambda i:back(a[i])))
    b=shift(b,min(range(len(b)),key=lambda i:back(b[i])))
    assert ''.join(calls[x] for x in a)==SMALL
    return a,b


def reverse(a,b,calls):
    tr=str.maketrans(A,OTHER)
    flip=lambda r:back(r).translate(tr)
    out={}
    for x,c in calls.items():
        out[flip(step(x,c))]=c
    return list(map(flip,a[::-1])),list(map(flip,b[::-1])),out


def joins(a,b,calls,groups):
    """S i / j means start just after i on the 192, go through
    i with the other letter to just after j on the 4,848 and
    finish without j. L i / j starts on the 4,848 instead."""
    other={'P':'B','B':'P'}
    index={x:i for i,x in enumerate(b)}
    for i,x in enumerate(a):
        for y in groups[x[:4]]:
            if y not in index:
                continue
            j=index[y]
            if calls[x]!=calls[y]:
                continue
            c=other[calls[x]]
            for tag,v,k,u,l in [('S',a,i,b,j),('L',b,j,a,i)]:
                if step(v[k],c)==u[(l+1)%len(u)]:
                    r=v[k+1:]+v[:k+1]+u[l+1:]+u[:l+1]
                    w=''.join(map(calls.get,r[:len(v)-1]))+c+''.join(map(calls.get,r[len(v):-1]))
                    assert step(r[-1],'P')!=r[0] and step(r[-1],'B')!=r[0]
                    yield f'{tag}{k+1}/{l+1}',w,r


def optimal(a,b):
    """Verify maximal overlap and determine the four-strip order."""
    w,r=a
    v,t=b
    f=dict(zip(t,v))
    cuts=[i+1 for i,(x,c) in enumerate(zip(r,w)) if f.get(x)!=c]
    assert len(cuts)==3 and all(w[i-1]=='P' for i in cuts)
    assert f[r[-1]]=='B'
    idx=[0,*cuts,840]
    parts=[r[j:k] for j,k in zip(idx,idx[1:])]
    order=next(''.join('XYZT'[q] for q in p) for p in [(1,0,3,2),(3,2,1,0)]
               if sum((parts[q] for q in p),[])==t)
    assert 'B'.join(w[idx[q]:idx[q+1]-1] for q in map('XYZT'.index,order))==v
    return tuple(cuts),order


def extra(w,r,free):
    """The gap can also stay put. Turn three plains at a Q-set."""
    letters=dict(zip(r,w))
    pos={x:i+1 for i,x in enumerate(r)}
    for q in free.values():
        if not all(letters.get(x)=='P' for x in q):
            continue
        i,j,k=sorted(pos[x] for x in q)
        t=r[:i]+r[j:k]+r[i:j]+r[k:]
        if all(step(t[z],'B')==t[z+1] for z in (i-1,i+k-j-1,k-1)):
            v='B'.join((w[:i-1],w[j:k-1],w[i:j-1],w[k:]))
            assert len(v)==839 and v.count('B')==394 and v.count(T)==19
            yield (i,j,k),v


def symmetries(s):
    opposite={back(x) for x in s}
    same=[]
    for g in map(''.join,permutations(A)):
        tr=str.maketrans(A,g)
        assert not all(x.translate(tr) in s for x in opposite)
        if all(x.translate(tr) in s for x in s):
            same.append(g)
    assert same==[A,REFLECTION]


def parents(s,base,free):
    small,plain=set_up(base,free)
    reflected=str.maketrans(A,REFLECTION)
    examined=found=0
    for i,(a,_) in enumerate(small):
        rest=s-set(a)
        start=min(rest)
        for choice in product(*(k for j,(r,k) in enumerate(small) if i!=j)):
            examined+=1
            f=plain.copy()
            for k in choice:
                for x in free[k]:
                    f[x]=step(x,'B')
            b=orbit(start,f)
            if len(b)!=808:
                continue
            assert set(b)==rest
            found+=1
            p=sorted(choice)
            q=sorted(x.translate(reflected) for x in choice)
            assert p!=q
            if p<q:
                calls={x:'B' if x[:4] in p else c for x,c in base.items()}
                yield a,b,calls
                yield reverse(a,b,calls)
    assert examined==5120 and found==250


def use_pair(line,join):
    """Reconstruct directly from four-joins.tsv, in printed order."""
    which,h1,h2,large,z0,z1=line.split('\t')
    if join not in (z0+' '+z1).split():
        raise ValueError(f'For pair {which}, choose from {z0} {z1}')
    first,second=map(int,join[1:].split('/'))
    blocks=[(h1,SMALL),(h2,large)]
    (x,a),(y,b)=blocks[::1 if join[0]=='S' else -1]
    cut='P' if join in z0.split() else 'B'
    assert a[first-1]==b[second-1]!=cut
    word=a[first:]+a[:first-1]+cut+b[second:]+b[:second-1]
    start=ring(x,''.join('31313'+c for c in a[:first]))[-1]
    path=pre_calls(start,word)
    assert path[-1].translate(str.maketrans(start,A))=='2143765'
    assert word.count('B')==(391 if cut=='P' else 394)
    return start,word


def display(number,join):
    data=(HERE / 'data' / 'four-joins.tsv').read_text().splitlines()
    start,w=use_pair(data[number],join)
    print(f'5,039 Erin Triples from rounds, {w.count("B")} bobs. Pair {number}, {join}.')
    print('Ring 3.1.3.1.3 before each P or B and once more at the dash.')
    print('P makes sevenths, B makes fifths. In the common names start at',start)
    u=w+'-'
    for i in range(0,840,60):
        print(f'{i+1:3d}',*(u[j:j+10] for j in range(i,i+60,10)))


def census(write):
    w0,w1=read(391),read(394)
    r0=pre_calls('5126374',w0)
    r1=pre_calls('6314527',w1)
    s=set(r0)
    assert set(r1)==s
    symmetries(s)
    base,free,groups=arrangements(s)
    rev={back(x).translate(str.maketrans(A,OTHER)) for x in s}
    _,newfree,newgroups=arrangements(rev)
    assert rev!=s
    lengths=Counter()
    extra_counts=Counter()
    words={391:set(),394:set()}
    more=Counter()
    orders=Counter()
    ours=[]
    table=[]
    for a,b,calls in parents(s,base,free):
        a,b=normal(a,b,calls)
        f,g=(free,groups) if calls.keys()==s else (newfree,newgroups)
        assert calls.keys()==s or calls.keys()==rev
        v=''.join(calls[x] for x in b)
        assert v.count('B')==373
        h1,h2=back(a[0]),back(b[0])
        assert len(v)==808 and len(a)==32
        visited=set()
        for row,z,path in [(h1,SMALL,a),(h2,v,b)]:
            raw=ring(row,''.join('31313'+c for c in z))
            assert raw[5::6]==path and raw[-1]==row
            visited.update(raw[:-1])
        assert len(visited)==5040
        links={391:[],394:[]}
        for tag,w,r in joins(a,b,calls,g):
            k=w.count('B')
            assert len(w)==839 and w not in words[k]
            assert [step(x,c) for x,c in zip(r,w)]==r[1:]
            assert (w.count(T),w.count(T+'P'+T))==({391:(19,9),394:(20,10)}[k])
            if k==391:
                assert len(g[r[-1][:4]])==2
            words[k].add(w)
            links[k].append((tag,w,r))
        n,m=len(links[391]),len(links[394])
        assert n in (6,7) and m==4
        lengths[n,m]+=1
        key=(h1,h2,v,*(' '.join(sorted(tag for tag,w,r in links[k])) for k in (391,394)))
        table.append(key)
        for tag,w,r in links[391]:
            z=list(extra(w,r,f))
            extra_counts[len(z)]+=1
            for pos,u in z:
                more[u]+=1
            for q,u,t in links[394]:
                cuts,order=optimal((w,r),(u,t))
                orders[order]+=1
                if w==w0:
                    assert (u==w1)==(cuts==(25,32,787))
                    ours.append((cuts,order,u==w1,tag,q,key))
            if w==w0:
                for cuts,u in z:
                    print('Same gap',*cuts,'XZYT')
    assert lengths=={(6,4):230,(7,4):20}
    assert all({z[::-1] for z in ws}==ws for ws in words.values())
    assert len(words[391])==1520 and w0 in words[391]
    assert len(words[394])==1000 and w1 in words[394]
    assert orders=={'YXTZ':3040,'TZYX':3040}
    assert not words[394]&more.keys()
    assert extra_counts=={2:160,3:320,4:720,5:320}
    assert Counter(more.values())=={1:1528,2:2116}
    print('Pairs by numbers of joins',lengths)
    print('Distinct words',*(len(words[k]) for k in (391,394)))
    print('Moved gap',orders,'same gap',extra_counts)
    print('Other 394s reached',len(more),'by',sum(more.values()),'joins')
    table.sort()
    assert len(table)==len(set(table))==250 and len(ours)==4
    for cuts,order,printed,tag,q,key in sorted(ours):
        print('Pair',table.index(key)+1,tag,q,*cuts,order,'printed 394' if printed else '')
    rows=['Pair\t192 start\t4848 start\t4848 letters\t391 joins\t394 joins']
    rows+=['\t'.join([str(i),*v]) for i,v in enumerate(table,1)]
    assert use_pair(rows[60],'S23/10')==('5126374',w0)
    assert use_pair(rows[60],'S16/765')==('6314527',w1)
    data='\n'.join(rows)+'\n'
    path=HERE / 'data' / 'four-joins.tsv'
    if write:
        path.write_text(data)
    assert path.read_text()==data


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='regenerate four-joins.tsv')
    p.add_argument('--example',nargs=2,metavar=('PAIR','JOIN'),help='e.g. 60 S23/10')
    args=p.parse_args()
    if args.example:
        n,j=args.example
        if not n.isdigit() or not 1<=int(n)<=250:
            p.error('the pair number must be in 1 to 250')
        try:
            display(int(n),j)
        except ValueError as e:
            p.error(str(e))
    else:
        census(args.write)
