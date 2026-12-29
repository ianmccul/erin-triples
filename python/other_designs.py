"""Check two 5,002 covers, their minimum numbers of blocks and the failed restoration.

Uses Python 3.10 or later with other-designs.txt and mark-seeds.txt.
Keep assertions enabled. The callings start with a decision.
"""
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
import argparse

BELLS = '1234567'
JOINTS = [''.join(v) for v in permutations(BELLS, 4)]
ALL = {''.join(p) for p in permutations(BELLS)}
EVEN = sorted(r for r in ALL if sum(a>b for i,a in enumerate(r) for b in r[i+1:])%2==0)
FULL = tuple('3152 3127 5341 1734 7415 4573'.split())
ROWS = (Path(__file__).resolve().parents[1] / 'callings' / 'other-designs.txt')
SITES = {'A':'1236457', 'B':'1237465'}
WEEKS = '1726 2467 3126 4265 5326 7546'.split()
OMIT = {'A':'1724 2547 3124 5246 6324 7654'.split(),
        'B':'1426 2564 3126 4756 5267 7326'.split()}
LOST = {'1325476', '3124567'}


def change(s, p):
    y = list(s)
    q = int(p) - 1
    for i in (*range(0, q, 2), *range(q+1, 7, 2)):
        y[i], y[i+1] = y[i+1], y[i]
    return ''.join(y)


def walk(s, pn):
    for x in pn:
        s = change(s, x)
        yield s


def triangle(r):
    a,b,c = r[:3]
    return min(a+b+c, b+c+a, c+a+b)


def label(r):
    a,b,c,d,e,f,g = r
    return d+e+f+g if r in ESET else e+d+g+f


ESET = set(EVEN)
NORMAL = {r:(c+a+e+b+g+d+f, c+a+e+b+d+f+g) for r in EVEN for a,b,c,d,e,f,g in (r,)}
SHORT = {**NORMAL, BELLS:('2351746', '2351467')}
for r, (a,b) in SHORT.items():
    h = '313' if r == BELLS else '31313'
    assert tuple(list(walk(r,h+c))[-1] for c in '75') == (a,b)


def read():
    data = defaultdict(list)
    for line in ROWS.read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        k, r, w = line.split()
        assert k in SITES and r in ESET and set(w) <= set('PB')
        data[k].append((r,w))
    assert set(data) == set(SITES)
    return data


def ring(k, records):
    """Allow one short group, ending with 3.1.3 back at rounds."""
    starts, rows, lengths = set(), set(), Counter()
    assert sum(s == BELLS for s,w in records)==1
    for s,w in records:
        r = s
        n = 0
        for i,c in enumerate(w):
            assert r in ESET
            starts.add(r)
            h = '313' if s == BELLS and i+1 == len(w) else '31313'
            for x in (('7' if c == 'P' else '5')+h):
                assert r not in rows
                rows.add(r)
                n += 1
                r = change(r,x)
        assert r == s
        lengths[n] += 1
    assert len(starts) == len({r[3:] for r in starts}) == 834
    assert len(rows)==5002
    assert ALL-rows == LOST | {r for r in ALL if label(r) in OMIT[k]}
    n = Counter(r[:4] for r in starts)
    assert n == Counter(SHORT[r][0][:4] for r in starts)
    assert Counter(n[q] for q in JOINTS)=={0:243,1:383,2:191,3:23}
    print(k, 'lengths and multiplicities',sorted(lengths.items()), 'bobs',sum(w.count('B') for s,w in records))
    return n


def domains(holes, n):
    """Enumerate local selections with all prescribed entry and exit totals."""
    step = SHORT if holes else NORMAL
    front = defaultdict(list)
    out, incoming = defaultdict(set), defaultdict(set)
    for r in EVEN:
        t = triangle(r)
        front[t].append(r)
        incoming[r[:4]].add(r)
        out[step[r][0][:4]].add(r)
    assert len(front)==70
    tables = {}
    for t, rows in sorted(front.items()):
        # The four sets with a given bell in fourths are independent
        # until their exit totals are compared.
        choices = defaultdict(set)
        for r in rows:
            if r[3:] not in holes:
                choices[r[3]].add(r[3:])
        names = (t, t[1:]+t[0], t[2:]+t[:2])
        groups = []
        for d, ends in sorted(choices.items()):
            labels = sorted(ends)
            colours = [a for a in names for _ in range(n[a+d])]
            assert len(colours)==len(labels)
            variants = [tuple(a+b for a,b in zip(p,labels)) for p in sorted(set(permutations(colours)))]
            if holes and BELLS[3:] in ends:
                variants = [v for v in variants if BELLS in v]
            groups.append(variants)
        target = Counter({step[r][0][:4]:n[step[r][0][:4]] for r in rows})
        table = []
        for groupset in product(*groups):
            used = frozenset(sum(groupset,()))
            if len(used) != 12-sum(r[3:] in holes for r in rows)//3:
                continue
            assert used <= ESET
            if Counter(step[r][0][:4] for r in used)==target:
                table.append(used)
        assert table
        tables[t] = table

    # Only a joint of size one can fail to have a legal matching.
    bad = defaultdict(set)
    assert set(out) == set(incoming) == set(JOINTS)
    for q in JOINTS:
        if n[q]!=1:
            continue
        a, = {triangle(r) for r in out[q]}
        b, = {triangle(r) for r in incoming[q]}
        assert a!=b
        for i,u in enumerate(tables[a]):
            r, = out[q] & u
            for j,v in enumerate(tables[b]):
                s, = incoming[q] & v
                if s not in step[r]:
                    bad[a,b].add((i,j))
                    bad[b,a].add((j,i))
    return tables,bad


def propagate(d, bad):
    """Delete an option only when an adjacent list has lost all its partners."""
    while True:
        before = sum(map(len,d.values()))
        for (a,b), incompatible in bad.items():
            d[a] = {i for i in d[a] if any((i,j) not in incompatible for j in d[b])}
            if not d[a]:
                return False
        if sum(map(len,d.values())) == before:
            return True


def prune(tables,bad):
    d = {t:set(range(len(v))) for t,v in tables.items()}
    assert propagate(d,bad)
    while True:
        size = sum(map(len,d.values()))
        for t,choices in d.items():
            allowed = set()
            for i in choices:
                if propagate({**d,t:{i}},bad):
                    allowed.add(i)
            if not allowed:
                return None,t
            d[t] = allowed
        if sum(map(len,d.values())) == size:
            break
    assert all(not incompatible.intersection(product(d[a],d[b])) for (a,b),incompatible in bad.items())
    return d,None


def matches(s):
    """Read backwards. Attach the call to the destination in this direction."""
    left, right = defaultdict(list), defaultdict(list)
    for r in sorted(s):
        left[SHORT[r][0][:4]].append(r)
        right[r[:4]].append(r)
    assert left.keys()==right.keys()
    base, triplets = {}, {}
    for q, source in left.items():
        target = right[q]
        assert len(target)==len(source)
        options = []
        for p in permutations(target):
            if all(b in SHORT[a] for a,b in zip(source,p)):
                options.append({a[3:]:(b[3:],a,'PB'[SHORT[a].index(b)]) for a,b in zip(source,p)})
        assert len(options)==1+(len(source)==3)
        base.update(options[0])
        if len(options)>1:
            triplets[q]=options[1]
    return base,triplets


def switches(tables,d):
    original = set().union(*(v[min(d[t])] for t,v in tables.items()))
    assert len(original) == 834
    base,triplets = matches(original)
    moves = list(triplets.values())
    touched = set(triplets)
    for t,options in d.items():
        if len(options)==1:
            continue
        i,j = sorted(options)
        changed = tables[t][i] ^ tables[t][j]
        assert len(changed)==8
        names = {q for r in changed for q in (r[:4],SHORT[r][0][:4])}
        assert touched.isdisjoint(names)
        touched.update(names)
        p,extra = matches(original^changed)
        assert extra == triplets
        moves.append({s:v for s,v in p.items() if base[s]!=v})
    assert Counter(map(len,moves)) == {3:23,8:18}
    assert len(set().union(*moves)) == sum(map(len,moves))
    for p in moves:
        assert {v[0] for v in p.values()} == {base[s][0] for s in p}
    return base, moves


def routes(p):
    """Traverse each circuit backwards, then print in conventional order."""
    left, records = set(p), []
    prev = {v[0]:s for s,v in p.items()}
    assert prev.keys()==p.keys()
    while left:
        s = first = BELLS[3:] if BELLS[3:] in left else min(left)
        word = ''
        while s in left:
            left.remove(s)
            s, r, c = p[s]
            assert r in SHORT
            word += c
        assert s == first
        start = p[s][1]
        w = word[::-1]
        if start != BELLS:
            cycle = []
            for i in range(len(w)):
                cycle.append((w[i:]+w[:i],start))
                s = prev[s]
                start = p[s][1]
            w, start = min(cycle)
        records.append((start,w))
    return sorted(records,key=lambda p:(p[0]!=BELLS,-len(p[1]),p[1],p[0]))


def pieces(base, moves):
    """Contract every path through common arrows. Retain lengths and fixed circuits."""
    who = {v:i for i,m in enumerate(moves) for v in m}
    todo = set(base)-who.keys()
    compressed = {}
    def length(s):
        return 4 if s == BELLS[3:] else 6
    for s in who:
        u = base[s][0]
        k = 0
        while u not in who:
            todo.remove(u)
            k += length(u)
            u = base[u][0]
        compressed[base[s][0]] = u,k
    fixed = []
    while todo:
        s = u = min(todo)
        w = ''
        while u in todo:
            todo.remove(u)
            u,r,c = base[u]
            w += c
        assert u==s and len(w)==10 and w in 'BPBBP'*3
        fixed.append(w)
    links = {i:{i} for i in range(len(moves))}
    for s,i in who.items():
        j = who[compressed[base[s][0]][0]]
        links[i].add(j)
        links[j].add(i)
    groups = []
    left = set(links)
    while left:
        start = min(left)
        todo = [start]
        left.remove(start)
        for i in todo:
            todo.extend(sorted(links[i]&left))
            left.difference_update(links[i])
        groups.append(sorted(todo))
    assert sorted(map(len,groups)) == [6,6,6,6,17]
    return fixed,groups,compressed


def region(base,moves,ids,compressed):
    """Try every switch setting in a connected component."""
    starts = [u for i in ids for u in sorted(moves[i])]
    place = {s:j for j,s in enumerate(starts)}
    slots = []
    size = len(starts)
    def arrows(p):
        acc = []
        for s,(t,r,c) in p.items():
            u,z = compressed[t]
            acc.append((place[s],place[u],z+(4 if s==BELLS[3:] else 6),int(c=='B')))
        return acc

    for i in ids:
        rows = moves[i]
        slots.append((arrows({s:base[s] for s in rows}),arrows(rows)))
    ends = [0]*size
    lengths = [0]*size
    best, choice, counts = None, None, Counter()
    max_length = 0
    for subset in product((0,1),repeat=len(ids)):
        bobs = 0
        for j,bit in enumerate(subset):
            for i,u,n,b in slots[j][bit]:
                ends[i], lengths[i] = u,n
                bobs += b
        taken = bytearray(size)
        blocks = 0
        longest = 0
        for u in range(size):
            if taken[u]:
                continue
            blocks += 1
            span = 0
            v = u
            while not taken[v]:
                taken[v] = 1
                span += lengths[v]
                v = ends[v]
            assert u == v
            longest = max(longest,span)
        counts[blocks,bobs] += 1
        max_length = max(max_length,longest)
        pair = blocks,bobs
        if best is None or pair<best:
            best = pair
            choice = subset
    selected = [i for i,bit in zip(ids,choice) if bit]
    few = best[0]
    number = sum(x for (k,b),x in counts.items() if k==few)
    return selected,few,number,counts[best],max_length


def optimum(k,n):
    tables,bad = domains(OMIT[k],n)
    assert Counter(map(len,tables.values()))=={1:34,2:29,5:7}
    d,err = prune(tables,bad)
    assert err is None and Counter(map(len,d.values()))=={1:52,2:18}
    base,moves = switches(tables,d)
    fixed,groups,compressed = pieces(base,moves)
    assert len(fixed)==dict(A=26,B=25)[k]
    minimum, ways, cheapest, max_length = len(fixed),1,1,60
    chosen = base.copy()
    stats = []
    for ids in groups:
        indices,c,n1,n2,z = region(base,moves,ids,compressed)
        stats.append((len(ids),c,n1,n2,z))
        for i in indices:
            chosen.update(moves[i])
        minimum += c
        ways *= n1
        cheapest *= n2
        max_length = max(max_length,z)
    print(k,'fixed 60s',len(fixed),'regions',sorted(Counter(stats).items()))
    print(k,'minimum',minimum,'ways',ways,'fewest bobs among these attained',cheapest,'longest possible',max_length)
    records = routes(chosen)
    assert len(records)==minimum==dict(A=32,B=30)[k]
    assert ring(k,records)==n
    return records


def normalized(k,n):
    p = str.maketrans(BELLS,SITES[k])
    assert sorted(r.translate(p) for r in OMIT[k]) == WEEKS
    c = Counter({q.translate(p):x for q,x in n.items()})
    c.update(FULL)
    assert Counter(c[q] for q in JOINTS)=={0:240,1:384,2:192,3:24}
    return c


def corners(tables,bad):
    """The obstruction after adding the six tallies can be seen in 256 trials."""
    d = {x:set(range(len(v))) for x,v in tables.items()}
    assert propagate(d,bad)
    assert Counter(map(len,d.values()))=={1:32,2:30,4:8}
    black = '123 167 274 346'.split()
    white = '127 163 234 467'.split()
    assert set(black+white)=={x for x in d if len(d[x])==4}

    def allowed(u,v,i,j):
        return (i,j) not in bad.get((u,v),())

    graph = defaultdict(set)
    for (u,v),pairs in bad.items():
        if pairs.intersection(product(d[u],d[v])):
            graph[u].add(v)
    small = set(graph)-set(black+white)
    assert len(small)==12
    assert all(len(d[x])==2 and len(graph[x])==2 for x in small)
    test = {}
    between = []
    for x in black:
        for y in sorted(graph[x]-small):
            assert y in white
            z, = graph[x] & graph[y] & small
            between.append(z)
            test[x,y] = {(i,j) for i in d[x] for j in d[y] if allowed(x,y,i,j) and any(
                allowed(x,z,i,h) and allowed(y,z,j,h) for h in d[z])}
            assert len(test[x,y])==8
    assert len(test)==len(small) and set(between)==small
    assert all(len(graph[q]-small)==3 for q in black+white)
    assert all((x in black) != (y in black) for x in black+white for y in graph[x]-small)

    scores = Counter()
    for choices in product(*(d[x] for x in black)):
        option = dict(zip(black,choices))
        total = 0
        for y in white:
            total += max(sum((option[x],j) in test[x,y] for x in graph[y]-small) for j in d[y])
        scores[total]+=1
    print('Best number of edges out of twelve',sorted(scores.items()))
    assert scores=={8:28,9:152,10:76}


def restore(c):
    """Adding the six units in the common labelling gives an impossible full cover."""
    tables,bad = domains([],c)
    corners(tables,bad)
    d,failed = prune(tables,bad)
    assert d is None
    print('Full restoration is impossible. No option left at',failed)
    sym = []
    for g in sorted(ALL):
        p = str.maketrans(BELLS,g)
        if g in ESET:
            ok = all(c[q]==c[q.translate(p)] for q in JOINTS)
        else:
            ok = all(c[a+b+d+e]==c[(b+a+e+d).translate(p)] for a,b,d,e in JOINTS)
        if ok:
            sym.append(g)
    print('Symmetries of the restored table',len(sym))
    assert len(sym)==24


def full_cover(records):
    """Ring all rows of a full cover with a decision at change one."""
    seen=set()
    counts=Counter()
    for start,w in records:
        r=start
        for letter in w:
            assert r in ESET and letter in 'PB'
            counts[r[:4]]+=1
            for x in ('7' if letter=='P' else '5')+'31313':
                assert r not in seen
                seen.add(r)
                r=change(r,x)
        assert r==start
    assert seen==ALL
    return counts


def odd_three(common):
    parents=defaultdict(list)
    for line in ROWS.with_name('mark-seeds.txt').read_text().splitlines():
        if line and not line.startswith('#'):
            k,r,w=line.split()
            parents[k].append((r,w))
    assert set(parents)=={'X','Y'} and [len(parents[k]) for k in 'XY']==[50,50]
    X=full_cover(parents['X'])
    Y=full_cover(parents['Y'])
    # Reverse each actual block at the first decision and swap 2 and 6.
    # The starting row in reverse is the old row just after that decision.
    t=str.maketrans('26','62')
    Z=full_cover([(change(r,'7' if w[0]=='P' else '5').translate(t),w[0]+w[:0:-1])
                  for r,w in parents['Y']])
    assert all(Z[(b+a+d+c).translate(t)]==Y[a+b+c+d] for a,b,c,d in JOINTS)
    assert all((X[q]+Y[q]+Z[q]-common[q])%2==0 for q in JOINTS)
    assert any(X[q]+Y[q]+Z[q]!=common[q] for q in JOINTS)
    print('Odd marks from X, Y, reversed Y with 2 and 6 exchanged',
          *(sum(n[q]%2 for q in JOINTS) for n in [X,Y,Z,common]))


def main():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--ring-only',action='store_true')
    args = cli.parse_args()
    common = None
    for k,records in sorted(read().items()):
        n = ring(k,records)
        c = normalized(k,n)
        assert common is None or common==c
        common = c
        if not args.ring_only:
            assert records == optimum(k,n)
    if not args.ring_only:
        restore(common)
        odd_three(common)


if __name__=='__main__':
    main()
