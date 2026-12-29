"""Second count of the 20-block cases in mirror-blocks.md.

Cut every path at every complete Q-set. Enumerate all choices of starts
in a family first. There are just 16 different path tables to reconnect
in either family that can attain 20 blocks.
"""
from collections import Counter,defaultdict
from pathlib import Path

from check_parts import BELLS,EVEN,ROWS,SLOW,ring

T = str.maketrans(BELLS,'1325476')


def reflect(r):
    return ''.join(r[j] for j in (0,2,1,4,3,6,5)).translate(T)


def other(q):
    return ''.join(q[j] for j in (1,0,3,2)).translate(T)


P = {r:list(ring(r,SLOW+'7'))[-1] for r in EVEN}
B = {r:list(ring(r,SLOW+'5'))[-1] for r in EVEN}
PRE = {y:x for x,y in B.items()}
R = {r:reflect(r) for r in EVEN}
JOINTS = defaultdict(set)
for r in EVEN:
    assert P[r][:4]==B[r][:4]
    JOINTS[P[r][:4]].add(r)
assert len(JOINTS)==840 and all(len(a)==3 for a in JOINTS.values())


def options(x):
    # Take a bob unless its target is absent or the plain target needs
    # this source. Check afterwards that this gave a permutation.
    d = {r:P[r] if P[r] in x and (B[r] not in x or PRE[P[r]] not in x) else B[r]
         for r in x}
    return d if set(d.values())==x else None


def exchanges(starts):
    pairs=set()
    for g in EVEN:
        tr=str.maketrans(BELLS,g)
        a=frozenset(x.translate(tr) for x in ('1234567','1236745','2314756','2316574'))
        b=frozenset(x.translate(tr) for x in ('2314567','2316745','1234756','1236574'))
        if b<=starts:
            a,b=b,a
        if a<=starts and options((starts-a)|b) is not None:
            pairs.add((a,b))
    image={}
    for a,b in pairs:
        c,d=frozenset(map(R.get,a)),frozenset(map(R.get,b))
        assert (c,d) in pairs and not a & c
        image[a|c]=b|d
    assert 2*len(image)==len(pairs)
    assert len(set().union(*image))==8*len(image)
    return sorted(image.items(),key=lambda p:sorted(p[0]))


def selections(start,links):
    x=start.copy()
    for i in range(1<<len(links)):
        if i:
            j=(i & -i).bit_length()-1
            x.symmetric_difference_update(links[j][0] | links[j][1])
        yield x


def cycles(f):
    seen=bytearray(len(f))
    total=0
    for i in range(len(f)):
        if not seen[i]:
            total+=1
            while not seen[i]:
                seen[i]=1
                i=f[i]
    return total


def qtable(x,qs,rows):
    assert {q for q,s in JOINTS.items() if s<=x}==set(qs)
    p=options(x)
    assert p is not None
    assert all(p[R[y]]==R[r] for r,y in p.items())
    for r in rows:
        assert p.pop(r)==B[r]
    table=[]
    for r in rows:
        y=P[r]
        while y in p:
            y=p.pop(y)
        table.append(rows[y])
    assert sorted(table)==list(range(len(rows)))
    short=Counter()
    while p:
        first=r=next(iter(p))
        n=0
        while r in p:
            r=p.pop(r)
            n+=1
        assert r==first
        short[n]+=1
    assert short[5]>=24 or short[10]>=12
    return tuple(table),sum(short.values())


def all_calls(table,bs,paired):
    f=list(table)
    hist,strict=Counter(),Counter()
    best=len(table)+1
    choices=[]
    for i in range(1<<(len(table)//3)):
        if i:
            j=(i & -i).bit_length()-1
            for k in range(3*j,3*j+3):
                f[k]=table[bs[k]] if (i>>(j+1))&1==0 else table[k]
        n=cycles(f)
        hist[n]+=1
        gray=i^(i>>1)
        same=all((gray>>a & 1)==(gray>>b & 1) for a,b in paired)
        if same:
            strict[n]+=1
        if n<best:
            best=n
            choices=[]
        if n==best:
            choices.append(gray)
    return hist,strict,choices


def record(x,qs,mask):
    p=options(x)
    for j,q in enumerate(qs):
        if not mask>>j & 1:
            for r in JOINTS[q]:
                p[r]=P[r]
    assert set(p.values())==x
    assert all(p[R[y]]==R[r] for r,y in p.items())
    remaining=x.copy()
    visit=set()
    lengths=[]
    bobs=0
    while remaining:
        head=r=min(remaining)
        block=set()
        while r in remaining:
            remaining.remove(r)
            block.add(r)
            b=p[r]==B[r]
            bobs+=b
            *six,y=ring(r,SLOW+('5' if b else '7'))
            assert y==p[r] and visit.isdisjoint(six)
            visit.update(six)
            r=y
        assert r==head
        lengths.append((6*len(block),R[head] in block))
    assert visit==ROWS and len(lengths)==20
    assert Counter(n for n,s in lengths if s)=={60:12}
    return bobs,tuple(sorted(n for n,s in lengths if not s))


def direct(word):
    label=sorted((r for r in EVEN if r[3:]<=R[r][3:]),key=lambda r:(r[3:],r))
    heads={label[3*j+int(c)] for j,c in enumerate(word)}
    starts=heads|{R[r] for r in heads}
    links=exchanges(starts)
    qs=sorted(q for q,a in JOINTS.items() if a<=starts)
    rows={r:i for i,r in enumerate(r for q in qs for r in sorted(JOINTS[q]))}
    index={P[r]:i for r,i in rows.items()}
    bs=[index[B[r]] for r in rows]
    paired=[(i,qs.index(other(q))) for i,q in enumerate(qs) if q<other(q)]
    assert 2*len(paired)==len(qs)
    groups=defaultdict(Counter)
    candidates=[]
    for i,x in enumerate(selections(starts,links)):
        v,n=qtable(x,qs,rows)
        if n<20:
            assert len(qs)==16
            candidates.append((i,n,v))
        elif len(qs)!=16:
            assert n>=24
        if len(qs)==16:
            groups[v][n]+=1
    print('Starts',i+1,'Q-sets',len(qs),'path tables tested',len(groups),flush=True)
    if not groups:
        return Counter(),Counter(),Counter()
    assert len(groups)==16
    full,sym=Counter(),Counter()
    winners={}
    for key,tally in groups.items():
        a,b,masks=all_calls(key,bs,paired)
        for n,m in tally.items():
            for k,f in a.items():
                full[k+n]+=m*f
            for k,f in b.items():
                sym[k+n]+=m*f
        assert min(a)+min(tally)>=20
        winners[key]=min(a),masks
    take={i:choices for i,n,key in candidates for k,choices in [winners[key]] if k+n==20}
    examples=Counter()
    for i,x in enumerate(selections(starts,links)):
        for m in take.get(i,[]):
            examples[record(x,qs,m)]+=1
    print('Minimizing starts',len(take),'settings',sum(examples.values()),flush=True)
    assert len(take)==sum(examples.values())==full[20]==sym[20]==256
    return full,sym,examples


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Use assertions')
    words=(Path(__file__).resolve().parents[1] / 'data' / 'mirror-five.txt').read_text().splitlines()
    counts=Counter()
    for i,w in enumerate(words):
        full,sym,examples=direct(w)
        # Compare only after both ways of counting have finished.
        from mirror_blocks import part
        families,loose,strict,_example,_forced=part(w)
        if full:
            assert loose==full and strict==sym
        else:
            assert min(loose)>=24 and min(strict)>=24
        for k,v in examples.items():
            counts[k]+=v*len(families)
    assert sum(counts.values())==3072
    assert all(bobs==432 for bobs,_ in counts) and counts[432,(540,)*8]==216
    for (bobs,lengths),n in sorted(counts.items()):
        print(bobs,'bobs',lengths,n)
