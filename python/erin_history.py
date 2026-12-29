"""Check open extents in five published compositions against downloaded rows.

Use python3 erin_history.py folder. See saddleton-pair.md for sources.
Everything is local. Python 3.10+ with assertions and saddleton_pair.py.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from saddleton_pair import (ALL, HERE, ORIGINAL, PLANS, R, SADDLETON_5070,
                            complete_runs, full, letters, open_letters, ring, rotate,
                            notation, pattern, LINE)


def read(folder,k):
    data=json.loads((folder/f'{k}rows.json').read_text())
    assert data['id']==k and data['methodid']==27984
    rows=[s[0] for s in data['rows'][1:]]
    assert rows[0]==rows[-1]==R and (len(rows)-1)%6==0
    # Detect the actual changes without relying on the printed calling.
    decisions=[]
    for i in range(0,len(rows)-1,6):
        x,y=rows[i:i+2]
        assert ring(y,'31313')==rows[i+1:i+7]
        if ring(x,'7')[-1]==y:
            c='P'
        elif ring(x,'5')[-1]==y:
            c='B'
        else:
            assert k==87549 and i==5034
            assert x=='3152674' and y=='1325476'
            assert y==''.join(x[j] for j in (1,0,3,2,6,5,4))
            c='J'
        decisions.append(c)
    assert decisions.count('J')==int(k==87549)
    return rows[:-1],''.join(decisions)


def scan_double(folder,k):
    r,w=read(folder,k)
    assert len(r)==10080 and set(r)==ALL and set(Counter(r).values())=={2}
    counts=list(complete_runs(r))
    last={}
    before=best=0
    for i,x in enumerate(2*r):
        before=max(before,last.get(x,-1)+1)
        best=max(best,i+1-before)
        last[x]=i
    scores=(counts[0],max(counts),best)
    expected={44142:(3780,4128,2964),63805:(3720,4176,1026)}
    assert scores==expected[k]
    print(k,'first 5040, best 5040, longest run without repeats',*scores)
    if k==44142:
        assert r==rotate(full(ORIGINAL)[1],5)
        assert w==letters(ORIGINAL)
    return set(r[1::6])


def open_word(r):
    assert len(r)==5040 and set(r)==ALL
    rename=str.maketrans(r[0],R)
    assert r[-1].translate(rename)=='2143765'
    w=''.join('P' if ring(r[i],'7')[-1]==r[i+1] else 'B'
              for i in range(5,5039,6))
    assert ring(r[0],notation(w)+'31313')==r
    assert len(w)==839
    return w


def scan_single(folder,k):
    r,calls=read(folder,k)
    if k==87549:
        assert len(r)==5040
        offset=6*calls.index('J')+1
    else:
        assert len(r)==5070
        offset,=[i for i,n in enumerate(complete_runs(r)) if n==5040]
    cyc=rotate(r,offset)
    rows=cyc[:5040]
    w=open_word(rows)
    if k!=87549:
        join='7'+('31313'+'5')*4+'31313'+'7'
        assert len(join)==31 and ring(rows[-1],join)==cyc[5039:]+[cyc[0]]
    observed=(offset,rows[0],rows[-1],w.count('B'))
    assert observed=={35002:(2857,'1325647','3152746',475),
                      87549:(5035,'1325476','3152674',469),
                      165714:(5065,'1325476','3152674',451)}[k]
    print(k,'start change, first row, last row, bobs',*observed)
    if k==35002:
        assert w==open_letters(SADDLETON_5070)
        # This word ends at V. Omit an artificial exit at the end.
        steps=[]
        from saddleton_pair import JOINS, successor
        node=(LINE[0],'U')
        for t,u in zip(SADDLETON_5070,SADDLETON_5070[1:]):
            steps.append(node)
            node=successor(*node,JOINS[t+u])
        assert len(set(steps+[node]))==30
        assert pattern(steps+[node])=='PBBBBBBBB'
        other=full(PLANS[1])[1][:5040]
        assert rows[0]==other[0] and rows[-1]==other[-1]
        old=dict(zip(rows,rows[1:]))
        new=dict(zip(other,other[1:]))
        assert old.keys()==new.keys()
        diff={x for x in old if old[x]!=new[x]}
        assert Counter(x[:4] for x in diff)=={'2453':3,'4125':3,'1342':3}
        assert all(ring(x,'5')[-1]==old[x] and ring(x,'7')[-1]==new[x] for x in diff)
        assert diff=={x for x in rows[5:-1:6] if x[:4] in {'2453','4125','1342'}}
        print('Version II differs in just nine moves, all B to P.')
    return w,set(rows[::6])


def ours(n):
    suffix='' if n==424 else f'-{n}'
    text=(HERE / 'callings' / f'open-5039{suffix}.txt').read_text().splitlines()[5:]
    w=''.join(''.join(line.split()[-7:-1]) for line in text)
    assert w[-1]=='-' and w.count('B')==n
    rows=ring(R,notation(w[:-1])+'31313')
    assert open_word(rows)==w[:-1]
    return w[:-1],set(rows[::6])


def parity(bells):
    return sum(a>b for i,a in enumerate(bells) for b in bells[i+1:])%2


def align(a,b):
    """Require every first-four count to agree, then maximise equal starts."""
    assert len(a)==len(b)==840
    target=Counter(x[:4] for x in b)
    assert Counter(target.values())=={1:340,2:220,3:20}
    best=-1
    number=0
    for rev in (False,True):
        src={ring(x,'31313')[-1] if rev else x for x in a}
        counts=Counter(x[:4] for x in src)
        probes=[p for p,v in counts.items() if v==3]
        # Reversing a six changes the parity of its first row.
        source_parity,={parity(x) for x in src}
        target_parity,={parity(x) for x in b}
        for p in ALL:
            if parity(p)!=(source_parity^target_parity):
                continue
            swap=str.maketrans(R,p)
            if any(target[x.translate(swap)]!=3 for x in probes):
                continue
            if {x.translate(swap):v for x,v in counts.items()}!=target:
                continue
            number+=1
            best=max(best,sum(x.translate(swap) in b for x in src))
    return number,best


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    args=ap.parse_args()
    base=scan_double(args.folder,44142)
    assert len(scan_double(args.folder,63805))==1140
    results={k:scan_single(args.folder,k) for k in (35002,87549,165714)}
    results.update({k:ours(k) for k in (424,406,391)})
    versions=[letters(seq)[i:i+839] for seq in PLANS for i in (0,840)]
    assert len(set(versions))==4
    words=set()
    for k,(w,rows) in results.items():
        score=align(base,rows)
        print(k,'alignments, best common six starts at equal counts',*score)
        assert score==(20,{35002:840,87549:840,165714:828,424:820,406:812,391:804}[k])
        assert w not in words and w[::-1] not in words
        assert w not in versions and w[::-1] not in versions
        words.add(w)
    print('All published and local row comparisons verified.')


if __name__=='__main__':
    main()
