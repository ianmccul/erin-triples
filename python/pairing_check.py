"""Generate the 5,002 pairing tests and independently read the results.

See sixth-place.md. Python 3.10 or later. No SAT library is needed here.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations
from pathlib import Path

from five_pairings import BELLS, ID, ROWS, LISTS, HOLE, N, step
from pairing_supports import supports, classes, mask, orbits

HERE=Path(__file__).resolve().parents[1]
END='3124567'


def write(k,path):
    v=supports(k)
    with path.open('w') as f:
        print(k,len(v),file=f)
        for b in range(7):
            for rows in classes(b):
                print(*rows,file=f)
        for t in v:
            print(mask(t),file=f)
        for t in LISTS:
            print(*t,file=f)


def nextrow(r,c):
    v=step(r,c)
    if v[3:]!='4567':
        return v
    return BELLS if v==END else None


def starting_rows(w):
    r=BELLS
    v=set()
    for c in w:
        assert r not in v
        v.add(r)
        r=nextrow(r,c)
    assert r==BELLS and len(v)==834
    return v


@cache
def reference():
    w=dict(x.split() for x in (HERE / 'callings' / '5002-openings.txt').read_text().splitlines())['468']
    return {j:starting_rows(word) for j,word in [(176,w),(146,w[::-1])]}


def profile(rows):
    sets=defaultdict(set)
    for a,b,c,d,e,f,g in rows:
        sets[f].add(tuple(sorted(''.join(sorted(t)) for t in (a+c,b+d,e+g))))
    return tuple(len(sets[x]) for x in BELLS)


@cache
def matching(v):
    """All legal matchings at one joint for these active rows."""
    src,dst=v
    return [p for p in permutations(dst)
            if all(t==nextrow(r,'P') or t==nextrow(r,'B') for r,t in zip(src,p))]


def transitions(rows):
    left,right=defaultdict(list),defaultdict(list)
    for r in rows:
        left[r[:4]].append(r)
        s=END if r==BELLS else r
        right[s[2]+s[0]+s[4]+s[1]].append(r)
    assert left.keys()==right.keys()
    for k,v in left.items():
        src=tuple(sorted(v))
        dst=tuple(sorted(right[k]))
        assert len(src)==len(dst)
        ways=matching((src,dst))
        assert len(ways)==1+(len(src)==3)
        for i,x in enumerate(src):
            yield x,{p[i] for p in ways}


def each_case(j,words):
    common,union=set(ROWS),set()
    data=None
    cycle={162:'1436275',166:'1237546'}.get(j)
    assert len(words)==512
    for word in words:
        rows={r for r,v in zip(ROWS,word,strict=True) if v=='1'}
        assert len(rows)==834 and BELLS in rows and END not in rows
        assert {r[3:] for r in rows}==HOLE.keys()-set(LISTS[j])
        counts=Counter(r[:4] for r in rows)
        if data is None:
            data=counts
        assert data==counts
        choices=dict(transitions(rows))
        assert len(choices)==834
        if cycle:
            r=cycle
            for _ in range(5):
                v=step(r,'B')
                assert choices[r]=={v}
                r=v
            assert r==cycle
        common.intersection_update(rows)
        union.update(rows)
    assert len(common)==798 and len(union)==870
    p=profile(common)
    assert profile(union)==p
    if j in reference():
        assert data==Counter(r[:4] for r in reference()[j])
        assert ''.join('1' if r in reference()[j] else '0' for r in ROWS) in words
    else:
        assert cycle
    print('Omissions',j,*LISTS[j], 'pairings', *p,'forced 30',cycle)


def short(k,paths):
    """An at-most-k result can reappear under several k-element supersets."""
    masks=[mask(t) for t in supports(k)]
    n=len(masks)
    tests={}
    found=defaultdict(set)
    pending=Counter()
    raw=0
    for path in paths:
        for line in path.read_text().splitlines():
            op,*v=line.split()
            if op=='end':
                j,b,length,init,nodes,probes,hits=map(int,v)
                assert length==n and 0<=init<=n and nodes>=hits and probes>=0
                assert (j,b) not in tests and pending.pop((j,b),0)==hits
                tests[j,b]=init,nodes,probes,hits
            else:
                assert op=='rows'
                q,word=v
                u,t=divmod(int(q),n)
                j,b=divmod(u,7)
                assert 0<=j<184 and len(word)==N and set(word)=={'0','1'}
                item=(j,b,word)
                assert t not in found[item]
                found[item].add(t)
                pending[j,b]+=1
                raw+=1
        assert not pending
    assert set(tests)=={(j,b) for j in range(184) for b in range(7)}
    print('Tests',len(tests)*n,'total outputs',raw,'totals',
          [sum(x) for x in zip(*tests.values())])
    out=defaultdict(set)
    for (j,b,word),which in found.items():
        m=mask(i for i,u in enumerate(classes(b)) if any(word[x]=='1' for x in u))
        assert which=={i for i,v in enumerate(masks) if m&v==m}
        assert (j,b) in ((176,6),(146,5),(162,5),(166,6))
        assert word not in out[j]
        out[j].add(word)
    assert set(out)==({176} if k==5 else {146,162,166,176})
    for j in sorted(out):
        each_case(j,out[j])


def exact(k,paths):
    """Check every bell and exact pairing set was proved impossible."""
    masks=[mask(t) for t in supports(k)]
    finished=set()
    seconds=0
    for path in paths:
        for line in path.read_text().splitlines():
            op,size,b,i,m,n,c,t=line.split()
            assert op=='done' and int(size)==k and int(n)==0 and int(c)>=0
            b,i=int(b),int(i)
            assert 0<=i<len(masks) and masks[i]==int(m) and (b,i) not in finished
            finished.add((b,i))
            seconds+=float(t)
    assert finished=={(b,i) for b in range(7) for i in range(len(masks))}
    print(k,'pairings, 5,002, cases',len(finished),'no sets, seconds',round(seconds,2))


def extent(k,paths):
    wanted=dict(orbits(k))
    seen=set()
    seconds=0
    for path in paths:
        for line in path.read_text().splitlines():
            if int(line.split()[1])!=k:
                continue
            flag,size,n,w,result,c,t=line.split()
            assert flag=='test' and result=='False' and int(c)>=0
            n=int(n)
            assert n not in seen and wanted[n]==int(w)
            seen.add(n)
            seconds+=float(t)
    assert seen==wanted.keys()
    print(k,'pairings, 5,039, orbits',len(seen),'weight',sum(wanted.values()),
          'no sets, seconds',round(seconds,2))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['input','short','exact','extent'])
    p.add_argument('k',type=int,choices=range(5,16))
    p.add_argument('files',type=Path,nargs='+')
    a=p.parse_args()
    if a.task=='input':
        output,=a.files
        write(a.k,output)
    else:
        fn={'short':short, 'exact':exact, 'extent':extent}[a.task]
        fn(a.k,a.files)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
