"""Recognise Weeks's 5,002 by pairing the six bells other than the 7th.

Only back_calls.py and Python 3.10+ are required. No list of known
covers is used. With --all, try the rule in all possible bell names.
See sixth-place.md.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations

from back_calls import ALL, BELLS, WEEKS, candidates

ROWS = sorted(x for x in ALL if sum(a>b for i,a in enumerate(x) for b in x[i+1:])%2==0)
ID = {x:j for j,x in enumerate(ROWS)}
N = len(ROWS)
assert N == 2520 and ROWS[0] == BELLS
LISTS = sorted(m for m in candidates() if '4567' not in m)
assert len(LISTS) == 184 and LISTS[176] == WEEKS


def pairs(x, end=False):
    """Use places 1-3, 2-4, 5-7 when 7 is in sixths. For sevenths,
    read back across 3.1.3.1.3 to obtain the second set of pairs."""
    assert x[6 if end else 5]=='7'
    a,b,c,d,e,f,g = x
    rows = (a+b,c+e,d+f) if end else (a+c,b+d,e+g)
    return tuple(sorted(''.join(sorted(p)) for p in rows))


def fits(v):
    t, = [p for p in v if '6' in p]
    return all((int(a)+int(b)-2*int(t[0]))%5==0 for a,b in v if b!='6')


def patterns():
    """All five ways of pairing, then all possible renamings of the rule."""
    v = [x for x in ROWS if x[5]=='7' and fits(pairs(x))]
    assert len(v)==len({x[3:] for x in v})==120
    assert Counter(pairs(x) for x in v)=={
        ('12','35','46'):24, ('13','26','45'):24, ('14','23','56'):24,
        ('15','24','36'):24, ('16','25','34'):24}
    t = {}
    for g in ROWS:
        h = str.maketrans(BELLS,g)
        t.setdefault(tuple(sorted(ID[x.translate(h)] for x in v)),g)
    # Check also odd renamings. The inverse test acts on pairs, so it
    # works on rows of either parity. All give rules already in t.
    def action(g):
        tr = str.maketrans(BELLS,g)
        def renamed(pattern):
            return tuple(sorted(''.join(sorted(p.translate(tr))) for p in pattern))
        return tuple(sorted(renamed(m) for m in reference))
    reference = {pairs(x) for x in v}
    assert len(t)==len({action(g) for g in ALL})==42
    return t


def step(r,c):
    a,b,x,d,e,f,g = r
    return b+d+a+(e+x+f+g if c=='B' else f+x+g+e)


def constraints():
    suffix, fronts = defaultdict(list),defaultdict(list)
    for i,r in enumerate(ROWS):
        suffix[r[3:]].append(i)
        fronts[r[:4]].append(i)
    assert len(suffix)==len(fronts)==840
    cells = list(suffix.values())
    for left in fronts.values():
        nxt = [{step(ROWS[i],c) for c in 'PB'} for i in left]
        targets = set.union(*nxt)
        assert len(targets)==3
        right = []
        for choices in nxt:
            z, = targets-choices
            # The short group is entered at 3124567 and left at rounds.
            # Arriving at rounds by an entire six is forbidden.
            right.append(N if z==BELLS else 0 if z=='3124567' else ID[z])
        cells.append(left+right)
    incidence = [[] for _ in range(N+1)]
    for j,u in enumerate(cells):
        for i,x in enumerate(u):
            incidence[x].append((j,1<<i))
    # One row per occupied label. At a joint forbid the three singleton
    # matches between a source and its one unreachable destination.
    masks = tuple(a+(b<<3) for a in range(8) for b in range(8)
                  if a.bit_count()==b.bit_count() and not (a==b and a.bit_count()==1))
    assert len(masks)==17
    original = [(1,2,4)]*840 + [masks]*840
    return cells,incidence,dict(zip(suffix, range(840))),original


CELLS,INCIDENCE,HOLE,DOMAINS = constraints()


@cache
def update(domain, bit, value):
    kept = tuple(m for m in domain if bool(m & bit)==value)
    if not kept or kept==domain:
        return kept,()
    agree = []
    for i in range(6):
        if any((m^kept[0])>>i&1 for m in domain) and not any(
                (m^kept[0])>>i&1 for m in kept):
            agree.append((i,bool(kept[0]>>i&1)))
    return kept,tuple(agree)


def require(state, stack):
    values,domains = state
    while stack:
        x,b = stack.pop()
        if values[x] is not None:
            if values[x]!=b:
                return False
            continue
        values[x]=b
        for j,bit in INCIDENCE[x]:
            d,more = update(domains[j],bit,b)
            if not d:
                return False
            domains[j] = d
            for i,v in more:
                stack.append((CELLS[j][i],v))
    return True


def extend(state,required):
    child = state[0].copy(),state[1].copy()
    if require(child,required):
        return child


def complete(state):
    """Decide each remaining row both ways. Never choose the calls."""
    if state is None:
        return
    try:
        i = state[0].index(None)
    except ValueError:
        found = frozenset(x for x,b in enumerate(state[0]) if b)
        assert 0 in found and len(found)==834
        yield found
        return
    for b in (False,True):
        yield from complete(extend(state,[(i,b)]))


def solve(all_names):
    rules = list(patterns().items())
    if not all_names:
        rules = rules[:1]
    found = set()
    for j,m in enumerate(LISTS):
        base = [None]*(N+1), DOMAINS.copy()
        stack = [(0,True),(N,False)]
        for z in m:
            i = HOLE[z]
            base[1][i]=(0,)
            stack.extend((x,False) for x in CELLS[i])
        if not require(base,stack):
            continue
        for rows,g in rules:
            # A missing label does not count as a failure of the rule.
            marks = [(x,True) for x in rows if ROWS[x][3:] not in m]
            for out in complete(extend(base,marks)):
                assert (j,g)==(176,BELLS)
                assert out not in found
                found.add(out)
    assert len(found)==512
    return found


def compare(found):
    r = BELLS
    readings = set()
    from back_calls import HERE
    grid = (HERE / 'callings' / '5002-openings.txt').read_text().splitlines()
    w = dict(line.split() for line in grid)['468']
    for c in w:
        readings.add(ID[r])
        r = step(r,c)
    assert r=='3124567' and len(readings)==834 and frozenset(readings) in found
    ref = Counter(ROWS[i][:4] for i in readings)
    for rowset in found:
        assert Counter(ROWS[i][:4] for i in rowset)==ref
        assert {ROWS[i][3:] for i in rowset}==HOLE.keys()-set(WEEKS)
    print('All 512 sets have the omissions and the first-four counts of Weeks.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--all',action='store_true',help='allow any naming of the rule')
    p.add_argument('--compare',action='store_true',help='also read Weeks from 5002-openings.txt')
    args=p.parse_args()
    solutions=solve(args.all)
    print(len(LISTS),'lists,',42 if args.all else 1,'rules,',len(solutions),'sets of calling positions')
    if args.compare:
        compare(solutions)
