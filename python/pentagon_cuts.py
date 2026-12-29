"""Where singles can split Wren's twenty passages. See pentagon-cuts.md.

Use Python 3.10+ with assertions. No network or external catalogue needed.
"""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from check_fields import cube, fillings
from check_parts import EVEN
from fifths import end
from peal_392 import apply, calling, ring
from pentagon_census import FAMILIES, RUNS, breaks, fronts, inspect, swap

HERE = Path(__file__).resolve().parents[1]
CALLS = {r:tuple((apply(r,p),c) for p,c in
                 [('7','P'),('5','B'),('567','S')]) for r in
         (s for x in EVEN for s in (x,end(x)))}


def matches(ends):
    """All ways to connect these ends, including any number of singles."""
    if not ends:
        yield frozenset()
        return
    x = min(ends)
    for y,c in CALLS[x]:
        if y in ends:
            for m in matches(ends-{x,y}):
                yield m | {(x,y,c)}


def key(r):
    return min(r[:4],swap(r[:4]))


def local_choices(sample):
    """First restrict each cube by both lists of first-four counts.
    Then require a matching at every pair of fronts abcd, badc.
    """
    cubes = defaultdict(set)
    for r in sample:
        cubes[cube(r)].add(r)
    opts = [fillings(cubes[k]) for k in sorted(cubes)]
    assert Counter(map(len,opts)) == {1:40,2:30}
    sources = defaultdict(set)
    for i,group in enumerate(opts):
        for choice in group:
            for x in choice:
                for r in (x,end(x)):
                    sources[key(r)].add(i)
    # A row appears at just one paired front. Its availability is decided
    # by its cube. Look at all combinations of the relevant cubes only.
    links = {}
    for q,nums in sorted(sources.items()):
        ks = sorted(nums)
        ways = {}
        for vals in product(*(range(len(opts[i])) for i in ks)):
            ends = {r for i,j in zip(ks,vals) for v in opts[i][j]
                    for r in (v,end(v)) if key(r)==q}
            ms = tuple(matches(ends))
            if ms:
                ways[vals] = ms
        links[q] = ks,ways

    domains = [set(range(len(g))) for g in opts]
    while True:
        old = list(map(len,domains))
        for ks,ways in links.values():
            ok = [vals for vals in ways if all(x in domains[i] for i,x in zip(ks,vals))]
            assert ok
            for i,keep in zip(ks,zip(*ok)):
                domains[i].intersection_update(keep)
        if list(map(len,domains)) == old:
            break
    assert Counter(map(len,domains)) == {1:60,2:10}
    for ks,ways in links.values():
        for vals in list(ways):
            if any(x not in domains[i] for i,x in zip(ks,vals)):
                del ways[vals]
        # The remaining ten binary choices really are independent.
        assert set(ways) == set(product(*(domains[i] for i in ks)))
    xs = [[opts[i][j] for j in sorted(d)] for i,d in enumerate(domains)]
    return xs,domains,links


def table(links):
    """Reduce all local choices without assuming any pattern to the singles."""
    # Edges used in every remaining filling and matching.
    compulsory = set()
    for ks,ways in links.values():
        compulsory.update(set.intersection(*(set(m) for ms in ways.values() for m in ms)))
    assert len(compulsory)==480
    next_end = {x:y for a,b,c in compulsory for x,y in ((a,b),(b,a))}
    assert len(next_end)==960

    def closed(m):
        local = {x:y for a,b,c in m for x,y in ((a,b),(b,a))}
        for r in local:
            t,steps = r,0
            while t in local or t in next_end:
                t = end(local[t] if t in local else next_end[t])
                steps += 1
                if t == r:
                    assert steps == 5
                    return True
        return False

    fixed,variable,removed = {},{},Counter()
    for q,(ks,ways) in links.items():
        clean = {}
        for vals,ms in ways.items():
            good = []
            for m in ms:
                if len(ms)>1 and closed(m):
                    removed[sum(c=='S' for x,y,c in m)] += 1
                else:
                    good.append(m)
            assert good
            clean[vals] = good
        if any(len(v)>1 for v in clean.values()):
            assert len(clean)==1
            variable[q], = clean.values()
        else:
            fixed[q] = ks,{v:s[0] for v,s in clean.items()}
    assert removed == {2:40}
    assert Counter(map(len,variable.values())) == {2:20,5:20}
    assert len(fixed)==320
    print('Discarded 40 choices closing their own 30. Paired fronts with choices',len(variable))
    return fixed,variable


def counts(m):
    return sum(c=='B' for x,y,c in m),sum(c=='S' for x,y,c in m)


def cuts(xs,fixed,variable):
    union = set().union(*(s for group in xs for s in group))
    essential = set().union(*(set.intersection(*map(set,group)) for group in xs))
    assert len(union)==880 and len(essential)==800
    heads = {h for h,v in RUNS.items() if union.issuperset(v)}
    assert len(heads)==20 and any(s==heads for s,x,y in FAMILIES.values())
    required = defaultdict(set)
    owner = {}
    for h in sorted(heads):
        v = RUNS[h]
        assert essential.issuperset(v)
        for j,(r,s) in enumerate(zip(v,v[1:]),1):
            e = tuple(sorted((end(r),s)))
            assert e not in owner and key(e[0])==key(e[1])
            owner[e] = h,j
            required[key(s)].add(e)
    assert len(owner)==300 and required.keys() <= fixed.keys()|variable.keys()

    def lost(q,m):
        missing = required[q] - {(x,y) for x,y,c in m}
        return {owner[e] for e in missing}

    for q,(ks,ways) in fixed.items():
        assert all(not lost(q,m) and counts(m)[1]==0 for m in ways.values())
    # Pair the two sites at which each passage may be split.
    by_head = defaultdict(list)
    for q,ways in variable.items():
        gone = [lost(q,m) for m in ways]
        h, = {v for g in gone for v,i in g}
        assert all(2*len(g)==counts(m)[1] for m,g in zip(ways,gone))
        by_head[h].append((q,ways))
    assert by_head.keys()==heads
    available,cheap = Counter(),{}
    for h,((q,left),(p,right)) in by_head.items():
        costs = []
        pos = set()
        for x,y in product(left,right):
            m = x|y
            miss = lost(q,x)|lost(p,y)
            pos.update(i for v,i in miss)
            b,s = counts(m)
            assert s == 2*len(miss)
            if s==2:
                costs.append((b,m))
        norm = (lambda j: j) if 1 in pos else (lambda j:16-j)
        catalog = set()
        for front,ways in ((q,left),(p,right)):
            cells = []
            for m in ways:
                cut = tuple(sorted(norm(j) for v,j in lost(front,m)))
                cells.append((*counts(m),cut))
            catalog.add(tuple(sorted(cells)))
        assert catalog == {((1,2,(9,)),(2,0,())),
                           ((0,0,()),(0,2,(1,)),(0,2,(6,)),(0,4,(1,6)),(3,0,()))}
        available[tuple(sorted(pos))] += 1
        assert sorted(b for b,m in costs)==[1,2,2,4]
        low, = (m for b,m in costs if b==1)
        cheap[h] = low,[m for b,m in costs if b>1]
    assert available == {(1,6,9):10,(7,10,15):10}
    print('Possible cuts from the even end',available)
    return cheap


def circuits(matching):
    adj = {x:y for a,b,c in matching for x,y in ((a,b),(b,a))}
    assert len(adj)==1680
    owner,sizes = {},{}
    for r in adj:
        if r in owner:
            continue
        x,k = r,0
        while x not in owner:
            owner[x]=owner[end(x)]=r
            x = adj[end(x)]
            k += 6
        assert x==r
        sizes[r]=k
    assert sum(sizes.values())==5040
    return {x:k for x,k in owner.items() if sizes[k]==60},Counter(sizes.values())


def minimum(domains,fixed,cheap,sample):
    base = set().union(*(m for m,_ in cheap.values()))
    scores = Counter()
    sample_seen=0
    for vals in product(*map(sorted,domains)):
        match = base.copy()
        for ks,ways in fixed.values():
            match.update(ways[tuple(vals[i] for i in ks)])
        b,s = counts(match)
        assert s==40
        if {z for x,y,c in match for z in (x,y) if z in EVEN} == sample:
            assert b==346
            sample_seen+=1
        scores[b]+=1
        if b>=350:
            continue
        small,sizes = circuits(match)
        for low,others in cheap.values():
            for alt in others:
                hit = {small[x] for x,y,c in low-alt if x in small}
                assert len(hit)<=1
        assert b+sizes[60]>=350
        if b==340:
            assert sizes=={60:10,444:10}
        else:
            assert b==346 and sizes=={60:8,444:8,504:2}
    from math import comb
    assert sample_seen==1
    assert scores=={340+6*k:comb(10,k) for k in range(11)}
    print('Cheapest choices for 40 singles and no intact passage',sorted(scores.items()))


def witnesses(sample):
    from check_fields import canonical
    goal = canonical(sample)[0]
    data = (HERE / 'data' / 'pentagon-cuts.tsv').read_text().splitlines()[1:]
    seen = []
    for line in data:
        b,s,t,w = line.split()
        b,s,t = map(int,(b,s,t))
        rows = ring(w)
        rec = inspect(rows)
        a = set(rec['active'])
        assert rec['intact']==t and w.count('S')==s and w.count('B')==b
        assert len(rec['whole'])==1 and canonical(a)[0]==goal
        gaps = breaks(rows,rec)
        assert sum(map(len,gaps.values()))*2 == s
        if s==40:
            path = HERE / 'callings' / f'5040-{b}-forty-singles.txt'
            lines = path.read_text().splitlines()[6:]
            assert len(lines)==14
            for i,text in enumerate(lines):
                assert ''.join(text.split()[-7:-1])==w[60*i:60*(i+1)]
                assert text.split()[-1]==rows[360*(i+1)]
            assert len(a & sample)=={350:836,354:840}[b]
        seen.append((b,s,t))
    assert seen==[(423,4,19),(422,6,19),(350,40,0),(354,40,0)]
    print('Verified bobs, singles, intact',seen)


def main():
    _,(_,rows) = calling()
    sample = set(inspect(rows)['active'])
    a,b = fronts(sample)
    assert a==b and len(sample)==840
    xs,domains,links = local_choices(sample)
    fixed,variable = table(links)
    cheap = cuts(xs,fixed,variable)
    minimum(domains,fixed,cheap,sample)
    witnesses(sample)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    main()
