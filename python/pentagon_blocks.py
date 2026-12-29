"""The 192s, the 312s, and the range 391 to 478 in the known design.

Use Python 3.10+ and check_394.py. No C++ or catalogue needed.
The optional comparison reads the 424 from open-5039.txt.
"""
from collections import Counter, defaultdict
from itertools import product
from math import comb
from pathlib import Path

from check_394 import BELLS, START, U, CALLING, ring, nxt, tri, fillings, translations

V='PPPBPPBPPPPBBPPPPPBPPBPBPB'
BLOCKS=[('6314527', U+'P'), ('1623547', V[::-1]),
        ('6142357', U+'P'), ('1325476', V)]
TYPES=['123','124','125','127','135','137','157','175']


def base():
    rows=set()
    cost=0
    starts=[]
    pieces=[]
    for g,w in BLOCKS:
        x=ring(g,w*2)
        assert x[0]==x[-1] and len(x)-1==len(w)*12
        print(g,w,'twice',x[len(w)*6],len(x)-1,'changes',2*w.count('B'),'bobs')
        for n in range(5):
            tr=str.maketrans('12634',('12634'*2)[n:n+5])
            seq=[r.translate(tr) for r in x[:-1]]
            assert len(set(seq))==len(seq) and not rows.intersection(seq)
            rows.update(seq)
            cycle=seq[::6]
            starts+=cycle
            pieces.append(cycle)
            cost+=2*w.count('B')
    assert len(rows)==5040 and len(starts)==840 and cost==360
    counts=Counter(r[:4] for r in starts)
    assert Counter(counts.values())=={1:340,2:220,3:20}
    full={q for q,n in counts.items() if n==3}
    block_of={x:j for j,v in enumerate(pieces) for x in v}
    for q in full:
        turns=[x for x in starts if x[:4]==q]
        assert len(turns)==3 and len({block_of[x]//10 for x in turns})==1
        assert all(nxt(x)[0] in block_of for x in starts if nxt(x)[0][:4]==q)
    check=Counter()
    for j,v in enumerate(pieces):
        assert len(v) in (32,52)
        for x,y in zip(v,v[1:]+v[:1]):
            assert y in nxt(x)
            if y[:4] in full:
                assert nxt(x)[0]==y
        if len(v)==32:
            assert [i for i,x in enumerate(v) if x[:4] in full]==[0,16]
            check.update((v[0][:4],v[16][:4]))
            assert v[16]==v[0][2:4]+v[0][:2]+v[0][4:]
    assert check==Counter({q:1 for q in full})
    for h in range(2):
        parts=pieces[10*h:10*h+10]
        assert sum(map(len,parts))==420
        print('Half',h+1,'full groups',*sorted(x for x in full if
              any(r[:4]==x for v in parts for r in v)))
    print('Twenty circuits, 5,040 distinct rows,',cost,'bobs')
    return frozenset(starts),counts,pieces


def examples(counts):
    data=[(394,START,''.join(CALLING.split()),9)]
    f=(Path(__file__).resolve().parents[1] / 'callings' / 'open-5039.txt')
    if f.exists():
        w=''.join(''.join(line.split()[-7:-1]) for line in f.read_text().splitlines()[-14:])
        data.append((424,'1325476',w,12))
    for b,g,w,q in data:
        assert len(w)==840 and w[-1]=='-' and w.count('B')==b
        rows=ring(g,w)
        assert len(rows)==len(set(rows))==5040
        assert Counter(r[:4] for r in rows[::6])==counts
        hits=Counter(r[:4] for r,c in zip(rows[5::6],w,strict=True) if c=='B')
        assert sum(z==3 for z in hits.values())==q
        print(b,'from',g,'same first-four counts, fully bobbed groups',q)


def local(starts,counts):
    """Eight small calculations up to the pentagon group.
    In each cyclic group, encode a filling as four strings of three
    digits in lexicographic order of the twelve available suffixes.
    """
    group=list(translations(counts))
    assert len(group)==10
    opts=fillings(counts)
    for t,v in opts.items():
        v.sort(key=lambda s:not s<=starts)
        assert sum(s<=starts for s in v)==1
    todo=set(opts)
    one={r[:4]:r for r in starts if counts[r[:4]]==1}
    two={nxt(r)[0][:4]:r for r in starts if counts[nxt(r)[0][:4]]==1}
    assert len(one)==len(two)==340
    def fixed(x):
        return len(opts[tri(x)])==1
    def blocked(alt):
        for x in sorted(alt):
            q=x[:4]
            if q in two and fixed(two[q]) and x not in nxt(two[q]):
                yield two[q],x
            q=nxt(x)[0][:4]
            if q in one and fixed(one[q]) and one[q] not in nxt(x):
                yield x,one[q]
    for t in TYPES:
        orbit={tri(t.translate(a)) for a in group}
        assert orbit<=todo
        todo-=orbit
        colour=[t[i:]+t[:i] for i in range(3)]
        def code(s):
            a=''.join(str(colour.index(x[:3])) for x in sorted(s,key=lambda r:r[3:]))
            return ' '.join(a[i:i+3] for i in range(0,12,3))
        print(t,len(orbit),'groups',*[code(s) for s in opts[t]],sep='  ')
        for u in orbit:
            assert len(opts[u])==len(opts[t])
        if t in ('125','135'):
            print('  Impossible links',*list(blocked(opts[t][1])))
            for u in orbit:
                assert len(list(blocked(opts[u][1])))==3
    assert not todo
    pairs=[]
    for t,v in sorted(opts.items()):
        if len(v)>1 and not list(blocked(v[1])):
            a,b=v
            assert set('57')<=set(t)
            assert len(a-b)==len(b-a)==4
            pairs.append((a-b,b-a))
    assert len(pairs)==10
    return pairs


def settings(starts,counts,pieces,pairs):
    """2^10 choices, with each full Q-set plain or each one bobbed.
    No mixed Q-set choices are needed to show the two bounds.
    """
    permanent=[x for part in pieces if len(part)==32 for x in part]
    costs,plain,bob=Counter(),Counter(),Counter()
    for k in product([0,1],repeat=10):
        s=set(starts)
        for bit,(a,b) in zip(k,pairs):
            if bit:
                s-=a
                s|=b
        assert len(s)==len({x[3:] for x in s})==840
        assert Counter(x[:4] for x in s)==counts
        src=defaultdict(list)
        for x in s:
            src[nxt(x)[0][:4]].append(x)
        assert {q:len(v) for q,v in src.items()}==counts
        follow={}
        all_bobs={}
        cost=0
        for q,v in src.items():
            ways=[w for w in product([0,1],repeat=len(v))
                  if len({nxt(x)[b] for x,b in zip(v,w)}&s)==len(v)]
            assert (len(ways)==1 if len(v)<3 else ways==[(0,0,0),(1,1,1)])
            cost+=sum(ways[0])
            follow.update({x:nxt(x)[b] for x,b in zip(v,ways[0])})
            all_bobs.update({x:nxt(x)[b] for x,b in zip(v,ways[-1])})
        if not any(k):
            normal={x:y for v in pieces for x,y in zip(v,v[1:]+v[:1])}
            keep={x:normal[x] for x in permanent}
            assert follow==normal
        assert keep.items()<=follow.items() and cost==360+6*sum(k)
        costs[cost]+=1
        for d,h in [(follow,plain),(all_bobs,bob)]:
            assert d.keys()==s==set(d.values())
            seen=set()
            n=0
            for x in d:
                if x in seen:
                    continue
                n+=1
                while x not in seen:
                    seen.add(x)
                    x=d[x]
            h[n]+=1
    print('Bobs with full Q-sets plain',sorted(costs.items()))
    print('Circuits with full Q-sets plain',sorted(plain.items()))
    print('Circuits with full Q-sets bobbed',sorted(bob.items()))
    assert costs=={360+6*i:comb(10,i) for i in range(11)}
    assert all(n%2==0 for n in list(plain)+list(bob))
    assert min(bob)==4


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    starts,counts,pieces=base()
    examples(counts)
    pairs=local(starts,counts)
    settings(starts,counts,pieces,pairs)
