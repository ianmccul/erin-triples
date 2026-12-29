"""Can forty named front fours force the calling into the known design?

Work at the row before each call. For a 5,039 include the last row.
Use Python 3.10+ and C++20. No external data or libraries.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
import subprocess

from check_394 import BELLS, START, CALLING, ring, parity
from back_three import RIM, shape, next_pre


def problem():
    w=''.join(CALLING.split())
    path=ring(START,w)
    actual=path[5::6]
    assert len(path)==len(set(path))==5040 and len(actual)==840
    rows=sorted(r for r in map(''.join,permutations(BELLS)) if not parity(r))
    ix={r:i for i,r in enumerate(rows)}
    assert len(rows)==2520 and set(actual)<=ix.keys()
    suffix=defaultdict(list)
    joint=defaultdict(list)
    for r in rows:
        suffix[r[3:]].append(r)
        joint[r[:4]].append(r)
    assert len(suffix)==len(joint)==840
    target=Counter(r[:4] for r in actual)
    assert len({r[3:] for r in actual})==840
    seen=set()
    cells={}
    for q,src in sorted(joint.items()):
        # The P images are the whole set of three possible destinations.
        # Align each source with the one destination it cannot reach.
        poss=[{next_pre(r,c) for c in 'PB'} for r in src]
        dest=set.union(*poss)
        assert len(src)==len(dest)==3 and not dest&seen
        seen|=dest
        dst=[]
        for p in poss:
            y,=dest-p
            dst.append(y)
        assert dest==set(dst)
        cells[q]=src,dst
    assert seen==set(rows)
    # Check the target and the single missing link from the 394.
    for r,c,t in zip(actual,w,actual[1:]+actual[:1],strict=True):
        assert t in cells[r[:4]][1]
        if c=='-':
            assert all(next_pre(r,k)!=t for k in 'PB')
        else:
            assert next_pre(r,c)==t
    qs=list(map(''.join,permutations(RIM,4)))
    full=[q for q in qs if shape(q)=='FNFN']
    double=[q for q in qs if shape(q)=='NFNF']
    assert len(full)==len(double)==20
    assert {q[1]+q[0]+q[3]+q[2] for q in full}==set(double)
    assert all(target[q]==3 for q in full) and all(target[q]==2 for q in double)
    required={x for q in full for side in cells[q] for x in side}
    used={r[3:] for r in required}
    assert len(used)==len(required)==120
    new=set()
    for q in double:
        free=[[x for x in side if x in required or x[3:] not in used] for side in cells[q]]
        # One side is down to two. They are both compulsory by the
        # hypothesis that the front in question occurs at least twice.
        assert sorted(map(len,free))==[2,3]
        for a in free:
            if len(a)==2:
                new.update(a)
    assert len(new)==40 and not new&required
    required|=new
    assert len(required)==160 and required<=set(actual)
    output=[]
    for q,(a,b) in cells.items():
        output.append(' '.join(map(str,[*(ix[r] for r in a+b),target[q]])))
    for c in suffix.values():
        assert len(c)==3
        output.append(' '.join(str(ix[r]) for r in c))
    output.append(str(len(required)))
    output.append(' '.join(str(ix[r]) for r in sorted(required)))
    return '\n'.join(output)+'\n'


def verify(solver):
    data=problem()
    print('Twenty fronts occur three times. Twenty others occur at least twice.')
    print('These hypotheses force 120 + 40 pre-call rows.')
    r=subprocess.run([solver.resolve(strict=True)],input=data,check=True,
                     stdout=subprocess.PIPE,text=True)
    key,n,fixed,nodes,tries,depth=r.stdout.split()
    assert key=='verified' and int(n)==160
    print('Forced bits',fixed,'nodes',nodes,'trials',tries,'depth',depth)
    print('The full table of 840 counts is forced.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('solver',type=Path)
    verify(p.parse_args().solver)
