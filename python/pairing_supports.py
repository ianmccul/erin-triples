"""Sets of pairings that cover every pair of the six other bells.

See sixth-place.md. In the 5,002 calculation, b is a zero-based index
into BELLS. When reading a row, use the actual name BELLS[b].
"""
from functools import cache
from itertools import combinations, permutations

from five_pairings import BELLS, ID, LISTS, ROWS, fits, pairs


def matching(x):
    return tuple(sorted(''.join(sorted(p)) for p in (x[:2], x[2:4], x[4:])))


MATCH = sorted({matching(''.join(x)) for x in permutations('123456')})
FIVE = tuple(i for i,x in enumerate(MATCH) if fits(x))
assert len(MATCH)==15 and len(FIVE)==5


@cache
def supports(k):
    """Every pair must occur in places 5 and 7 somewhere in the test."""
    return [x for x in combinations(range(15),k)
            if len(set().union(*(MATCH[i] for i in x)))==15]


@cache
def groups():
    g=[]
    for p in ROWS:
        if p[6]!='7':
            continue
        t=str.maketrans(BELLS,p)
        g.append([MATCH.index(matching(''.join(v).translate(t))) for v in MATCH])
    assert len(g)==360
    return g


def mask(t):
    return sum(1<<v for v in t)


def orbits(k):
    """Use the even renamings fixing 7. Return one set and its weight."""
    pool=set(supports(k))
    while pool:
        x=min(pool)
        orbit={tuple(sorted(p[i] for i in x)) for p in groups()}
        assert orbit<=pool
        pool-=orbit
        best=max(orbit,key=lambda b:(len(set(FIVE)&set(b)),b))
        yield mask(best),len(orbit)


@cache
def classes(b):
    p=next(g for g in ROWS if g[-1]==BELLS[b])
    tr=str.maketrans(BELLS,p)
    v=[[] for _ in MATCH]
    for r in ROWS:
        if r[5]=='7':
            v[MATCH.index(pairs(r))].append(ID[r.translate(tr)])
    assert len(set().union(*v))==360 and all(len(x)==24 for x in v)
    return v


def describe():
    for k in range(5,16):
        a = list(orbits(k))
        w = sum(n for _,n in a)
        assert w==len(supports(k))
        print(k,w,len(a))


if __name__=='__main__':
    describe()
