"""Follow four Q-set switches on pair B, and count every setting.

Use Python 3.10 or later. No search data is needed beyond the two
five-part words in five-part-pairs.txt. See joining.md.
"""
import argparse
from collections import Counter
from pathlib import Path

from check_parts import BELLS,ROWS,SLOW,ring
from round_parts import NEXT,SRC

WALK = ('1426','2614','7146','1247')


def plan():
    successor={}
    for chunk in (Path(__file__).resolve().parents[1] / 'callings' / 'five-part-pairs.txt').read_text().strip().split('\n\n')[1:]:
        header,*lines=chunk.splitlines()
        name,length,bobs,r,part=header.split()
        if name!='B':
            continue
        word=''.join(''.join(lines).split())
        assert int(length)==30*len(word) and int(bobs)==5*word.count('B')
        head=r
        for j,c in enumerate(word*5,1):
            assert r not in successor and c in 'PB'
            successor[r]=NEXT[r][c=='B']
            r=successor[r]
            if j==len(word):
                assert r==part
        assert r==head
    assert len(successor)==840 and set(successor)==set(successor.values())
    assert len({s[3:] for s in successor})==840
    return successor


def complete(p):
    qs=sorted(q for q,v in SRC.items() if v<=p.keys())
    assert len(qs)==20
    for q in qs:
        assert len({NEXT[u].index(p[u]) for u in SRC[q]})==1
    return qs


def switch(p,q):
    for r in SRC[q]:
        p[r]=NEXT[r][p[r]==NEXT[r][0]]
    assert set(p.values())==set(p)


def blocks(p):
    remaining=set(p)
    result=[]
    rows=set()
    while remaining:
        r=head=min(remaining)
        calls=''
        while r in remaining:
            remaining.remove(r)
            c='B' if p[r]==NEXT[r][1] else 'P'
            calls+=c
            *six,t=ring(r,SLOW+('7' if c=='P' else '5'))
            assert p[r]==t and rows.isdisjoint(six)
            rows.update(six)
            r=t
        assert r==head
        result.append((6*len(calls),calls.count('B'),head,calls))
    assert rows==ROWS
    return sorted(result)


def verify(show=False):
    p=plan()
    assert set(WALK)<=set(complete(p))
    lengths=[(1260,3780),(192,4848),(696,4344),(1260,3780),(2520,2520)]
    for i,(a,b) in enumerate(lengths):
        if i:
            q=WALK[i-1]
            call='P' if p[min(SRC[q])]==NEXT[min(SRC[q])][1] else 'B'
            switch(p,q)
            print('Change all three leading to',q,'to',call)
        z=blocks(p)
        assert tuple(v[0] for v in z)==(a,b)
        print([v[:3] for v in z])
        if show and i==4:
            for n,k,r,w in z:
                print(r,n,k)
                for j in range(0,420,70):
                    print(' '.join(w[t:t+10] for t in range(j,j+70,10)))


def all_settings():
    p=plan()
    qs=complete(p)
    rows=[r for q in qs for r in sorted(SRC[q])]
    index={r:i for i,r in enumerate(rows)}

    def next_cut(t):
        length=1
        while t not in index:
            t=p[t]
            length+=1
            assert length<=840
        return index[t],length

    original=[next_cut(p[r]) for r in rows]
    changed=[next_cut(NEXT[r][p[r]==NEXT[r][0]]) for r in rows]
    assert sum(k for j,k in original)==sum(k for j,k in changed)==840
    for i in range(0,60,3):
        assert set(original[i:i+3])==set(changed[i:i+3])

    hist=Counter()
    halves=Counter()
    lengths=Counter()
    minimum={}
    steps=original.copy()
    for i in range(1<<20):
        mask=i^(i>>1)
        if i:
            j=(i & -i).bit_length()-1
            choice=changed if mask>>j&1 else original
            steps[3*j:3*j+3]=choice[3*j:3*j+3]
        seen=bytearray(60)
        size=[]
        for v in range(60):
            if not seen[v]:
                length=0
                while not seen[v]:
                    seen[v]=1
                    v,k=steps[v]
                    length+=k
                size.append(length)
        assert sum(size)==840 and len(size)%2==0
        hist[len(size)]+=1
        if len(size)==2:
            a=min(size)*6
            lengths[a]+=1
            if a==2520:
                halves[mask.bit_count()]+=1
                r=mask.bit_count()
                if r not in minimum:
                    minimum[r]=[q for i,q in enumerate(qs) if mask>>i&1]
    print('Blocks',sorted(hist.items()))
    print('Different pairs of lengths',len(lengths),'shortest',min(lengths),
          'two blocks',sum(lengths.values()))
    print('Equal pairs',sum(halves.values()),'by switches',sorted(halves.items()))
    print('Example at minimum',minimum[min(halves)])
    assert sum(hist.values())==1<<20 and min(hist)==2
    assert len(lengths)==36 and min(lengths)==192 and sum(lengths.values())==83_308
    assert sum(halves.values())==260 and min(halves)==4 and halves[4]==10


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Use assertions')
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--show',action='store_true',help='print the equal pair')
    a.add_argument('--all',action='store_true',help='try all choices at the twenty Q-sets')
    opt=a.parse_args()
    verify(opt.show)
    if opt.all:
        all_settings()
