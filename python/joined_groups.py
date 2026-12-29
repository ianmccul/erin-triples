"""Exact sum of squares for groups formed by joining overlapping pairs of runs."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path
import lzma
import numpy as np

from adjacent_bound import PAIRS
from plain_weights import B, ROOT, SUFFIXES, consistent, run
from square_bound import E, INDEX, group


def bind(a,b,c):
    return ((min(a,c) >= 4 and b in (2,3) and max(a,c) >= 6)
            or (min(a,c) >= 6 and b == 1 and max(a,c) == 7))


# The first join groups adjacent pairs. The second joins two such groups.
TRIPLES = [g for g in product(range(1,8),repeat=3) if bind(*g)]
LONG = [(a,2,b,3,c) for a,b,c in product((6,7),repeat=3)]
GROUPS = PAIRS + TRIPLES + LONG
N = len(GROUPS)
assert N == 68
SCALE = 60_000**2
ALPHA = 4190*SCALE//1000
EPS = 50_000
TABLE = (Path(__file__).resolve().parents[1] / 'data' / 'joined-weights.xz')


def weights(path=TABLE):
    open_text = lzma.open if path.suffix == '.xz' else open
    with open_text(path,'rt') as f:
        assert int(next(f)) == 60_000
        w, u = {}, {}
        for s in sorted(SUFFIXES):
            r, *values = next(f).split()
            assert r == s and len(values) == N
            w[s] = tuple(map(int,values))
        assert all(sum(w[s][j] for s in w)==0 for j in range(N))
        a = np.zeros((2520,N,N),dtype=np.int64)
        for t,x in enumerate(E):
            r,*values = next(f).split()
            assert r == x and len(values)==(7+N)*N
            z = tuple(map(int,values))
            u[x] = [z[7*i:7*i+7] for i in range(N)]
            a[t] = np.reshape(z[N*7:],(N,N))
        assert not f.read().strip()
    lo, hi = int(a.min()),int(a.max())
    assert max(-lo,hi)**2*N*len(E) < 2**63
    return w,u,a


def detail(x, lengths):
    used,need,end = group(x,lengths)
    starts,slots = [], []
    for i,n in enumerate(lengths):
        starts.append((x,n))
        rows = run(x,n)
        slots.extend([r[3:] for r in rows]*(1 if i in (0,len(lengths)-1) else 2))
        x = B[rows[-1]]
    assert x == end and set(slots)==used
    return starts,slots,need


def apart(first,second):
    # Distinct groups cannot include a common pair. Pairs or joined
    # pairs required to merge must belong to the same final group.
    for i in range(len(first)-1):
        for j in range(len(second)-1):
            if first[i:i+2] == second[j:j+2]:
                return False
            if first[i+1] == second[j] and bind(first[i][1],first[i+1][1],second[j+1][1]):
                return False
    for i in range(len(first)-2):
        for j in range(len(second)-2):
            if first[i+2] == second[j]:
                if tuple(x[1] for x in first[i:i+2]+second[j:j+3]) in LONG:
                    return False
    return True


def costs(w,u,i,facts):
    starts,slots,_ = facts
    x,a = starts[0]
    y,b = starts[-1]
    return sum(w[s][i] for s in slots) + u[x][i][a-1] - u[y][i][b-1]


def check(path=TABLE):
    w,u,a = weights(path)
    fixed = [detail(ROOT,p) for p in GROUPS]
    total = 0
    worst = 0
    peak = (0,1)
    done = 0
    for y in E:
        inv = ROOT.translate(str.maketrans(y,ROOT))
        if inv < y:
            continue
        tr = str.maketrans(ROOT,y)
        perm = [INDEX[r.translate(tr)] for r in E]
        # Exact integer arithmetic. The sum of absolute values fits
        # in int64 by the entry bound checked in weights.
        dots = np.einsum('til,tjl->ij',a[perm],a).tolist()
        other = [detail(y,p) for p in GROUPS]
        back = [detail(inv,p) for p in GROUPS]
        for i,(x,slots,need) in enumerate(fixed):
            c = len(x)-1
            for j,(z,_,req) in enumerate(other):
                if not consistent(need,req):
                    continue
                score = dots[i][j]+costs(w,u,i,other[j])+costs(w,u,j,back[i])
                if i==j and y==ROOT:
                    diag = 2*score+SCALE*len(slots)
                    assert diag <= 2*c*ALPHA
                    if diag*peak[1] > peak[0]*2*c:
                        peak = (diag,2*c)
                elif apart(x,z) and apart(z,x):
                    total += 1 if y == inv else 2
                    denom = c*(len(z)-1)
                    assert score <= denom*EPS, (i,j,y,score,denom)
                    worst = max(worst,-(-score//denom))
        done += 1
        if done%100==0 or done==1:
            print('Checked',done,'through',y,'diagonal',peak,'off-diagonal',worst,flush=True)
    print('Groups',N,'distinct pairs',total,'diagonal',peak,'off-diagonal',worst)
    assert 200*(ALPHA+199*EPS) < 840*SCALE
    print('A full cover with no plain course needs at least 201 bobs.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--weights',type=Path,default=TABLE)
    check(parser.parse_args().weights)
