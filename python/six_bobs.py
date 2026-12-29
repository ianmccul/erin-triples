"""Recover Wren's pentagon and the full count table from two Q-sets.

A check from the printed 394 and the four short blocks, with no search
through 5,039s. Keep assertions enabled. See six-bobs.md.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path

from check_394 import BELLS, START, U, CALLING, change, parity, ring
from pentagon_blocks import base

RIM='12634'


def undirected(a,b):
    return ''.join(sorted((a,b)))


def pentagon(rim):
    return frozenset(undirected(a,b) for a,b in zip(rim,rim[1:]+rim[:1]))


def neighbours(rim):
    return {x:{rim[i-1],rim[(i+1)%5]} for i,x in enumerate(rim)}


def recover(x,y):
    """Fill the two specified neighbourhoods and recover the other edges."""
    p=set(x+y)
    assert len(p)==5
    first,=p-set(x)
    second,=p-set(y)
    n={first:set(x[1::2]),second:set(y[1::2])}
    assert (second in n[first])==(first in n[second])
    edges={undirected(a,b) for a in n for b in n[a]}
    if len(edges)==3:
        middle,=p-set(''.join(edges))
        ends=[t for t in p if sum(t in e for e in edges)==1]
        assert len(ends)==2
        edges.update(undirected(middle,t) for t in ends)
    else:
        assert len(edges)==4
        a,b=[t for t in p if sum(t in e for e in edges)==1]
        edges.add(undirected(a,b))
    assert len(edges)==5 and all(sum(t in e for e in edges)==2 for t in p)
    return frozenset(edges)


def all_tables(counts,fronts):
    """The named example has odd six starts. Keep that parity here.
    Changing all starts to even instead gives the same bijection."""
    by_cycle={}
    by_table=set()
    seen={}
    for p in map(''.join,permutations(BELLS)):
        if parity(p):
            continue
        tr=str.maketrans(BELLS,p)
        rim=RIM.translate(tr)
        graph=pentagon(rim)
        table=frozenset((x.translate(tr),n) for x,n in counts.items())
        fresh=graph not in by_cycle
        assert by_cycle.setdefault(graph,table)==table
        by_table.add(table)
        if fresh:
            checked=0
            for a,b in combinations(sorted(fronts),2):
                x,y=a.translate(tr),b.translate(tr)
                if set(x)==set(y):
                    continue
                assert recover(x,y)==graph
                key=tuple(sorted((x,y)))
                assert key not in seen
                seen[key]=graph
                checked+=1
            assert checked==160
    assert len(by_cycle)==len(by_table)==252 and len(seen)==40320
    print('Labelled pentagons',len(by_cycle),'tables',len(by_table),
          'compatible pairs of fronts',len(seen))


def check(r,w,name):
    before=r[5::6] if len(r)==5040 else r[:-1:6]
    letters=defaultdict(list)
    for i,(x,c) in enumerate(zip(before,w,strict=True),1):
        if c=='B':
            letters[x[:4]].append((i,x))
    q=sorted(x for x in letters if len(letters[x])==3)
    if name==394:
        assert letters['3146']==[(247,'3146275'),(279,'3146527'),(667,'3146752')]
        assert letters['1243']==[(741,'1243576'),(773,'1243657'),(825,'1243765')]
        for x in ('3146','1243'):
            print(x,*letters[x])
    cnt=Counter()
    for x in q:
        z,=set(RIM)-set(x)
        cnt[z]+=1
        assert set(x[1::2])==neighbours(RIM)[z]
    assert sorted(cnt.values())[1]>=2 and set(cnt)==set(RIM)
    number=0
    other=pentagon(RIM[::2]+RIM[1::2])
    assert not other & pentagon(RIM)
    for a,b in combinations(q,2):
        if set(a)!=set(b):
            assert recover(a,b)==pentagon(RIM)
            backwards=[''.join(x[i] for i in (1,0,3,2)) for x in (a,b)]
            assert recover(*backwards)==other
            number+=1
    assert number>=32
    print(name,'calls',len(q),'fully bobbed Q-sets, by corner',
          *(cnt[x] for x in RIM),'pairs recovering the pentagon',number)


def test():
    assert parity(START)==1
    starts,counts,pieces=base()
    fronts={q[1]+q[0]+q[3]+q[2] for q,n in counts.items() if n==3}
    groups=defaultdict(list)
    for cycle in pieces:
        if len(cycle)==52:
            continue
        a,b,c,d,e,f,g=cycle[0]
        x=ring(cycle[0],(U+'P')*2)
        v=x[95][:4];u=x[191][:4]
        assert (v,u)==(d+c+b+a,b+a+d+c)
        corner,=set(RIM)-set(v)
        assert neighbours(RIM)[corner]=={a,c}
        groups[corner].append(tuple(sorted((u,v))))
    assert len(fronts)==20
    assert {x for corner in groups for pair in groups[corner] for x in pair}==fronts
    assert [tuple(groups[c]) for c in RIM]==[
        (('3462','6234'),('3264','6432')),
        (('3641','4136'),('3146','4631')),
        (('1243','4312'),('1342','4213')),
        (('1426','2614'),('1624','2416')),
        (('2163','6321'),('2361','6123'))]
    for c in RIM:
        assert len(groups[c])==2
        print(c,'between',' and '.join(sorted(neighbours(RIM)[c])),sorted(groups[c]))
    all_tables(counts,fronts)
    here=Path(__file__).resolve().parents[1]
    w=''.join(CALLING.split())
    check(ring(START,w),w,394)
    for b,g in [(391,'5126374'),(424,'1325476')]:
        f=here / 'callings' / ('open-5039.txt' if b==424 else 'open-5039-391.txt')
        w=''.join(''.join(line.split()[-7:-1]) for line in f.read_text().splitlines()[-14:])
        r=ring(g,w)
        assert len(r)==len(set(r))==5040 and w.count('B')==b
        check(r,w,b)
    from check_5002_q import read_table,weeks
    from check_393 import reduction,route
    _,short_pairs=reduction(route(weeks()[1]),route(read_table()[1]))
    before=lambda x:x[1]+x[0]+x[3]+x[2]
    assert {tuple(sorted(map(before,t))) for t in short_pairs}=={
        v for pairs in groups.values() for v in pairs}
    s=(here / 'callings' / '5002-sources-462.txt').read_text().splitlines()[-60:]
    for b,w in [(393,read_table()[0]),(462,''.join(line.split()[2] for line in s)),
                (468,weeks()[0])]:
        r=[BELLS]
        for i,c in enumerate(w):
            t=ring(change(r[-1],c),'-')
            r.extend(t[:-2] if i==833 else t)
        assert len(r)==5003 and len(set(r))==5002 and r[-1]==BELLS and w.count('B')==b
        check(r,w,b)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    test()
