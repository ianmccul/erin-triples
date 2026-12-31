"""Count the symmetric sets of six starts by drawing lines.

Only the five named columns of first-four-counts.tsv are used here.
There is no search outside these tables in this program. Compare the
totals with the separate search which does not assume a table.
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
from itertools import combinations, permutations, product
from hashlib import sha256

DATA = Path(__file__).resolve().parent.parent/'data'
NAMES = '1234567'
FIVE = ('15 24 36','16 25 34','14 23 56','12 35 46','13 26 45')
G = '1462537'

LOW = {4:'5',6:'5',7:'5',27:'5',30:'4'}
Q = {4:0,6:20,7:40,27:0,30:0}
BITS = {4:30,6:10,7:10,27:18,30:0}
PRIMES = (2,3,5)
RENAME = {4:'1243765',6:'1265743',7:'1265743',27:'1342756',30:'1327564'}
KEY = {'16 25 34':'A','13 26 45':'B','14 23 56':'C','12 35 46':'D'}


def act(x,t):
    return ''.join(t[int(c)-1] for c in x)


def pairs(x):
    return ' '.join(sorted(''.join(sorted(x[i]+x[j])) for i,j in ((0,2),(1,3),(4,6))))


def change(row,place):
    a = list(row)
    for j in list(range(0,place-1,2))+list(range(place,7,2)):
        a[j],a[j+1] = a[j+1],a[j]
    return ''.join(a)


def ring(x):
    rows = [x]
    for place in (3,1,3,1,3):
        x = change(x,place)
        rows.append(x)
    return rows,(change(x,7),change(x,5))


STARTS = [''.join(p) for p in permutations(NAMES)
          if sum(a>b for i,a in enumerate(p) for b in p[i+1:])%2==0]
NEXT = {x:ring(x)[1] for x in STARTS}
IN,OUT,TAILS = defaultdict(list),defaultdict(list),defaultdict(list)
for x,(p,b) in NEXT.items():
    assert p[:4]==b[:4] and p in NEXT and b in NEXT
    IN[x[:4]].append(x)
    OUT[p[:4]].append(x)
    TAILS[x[3:]].append(x)
assert len(TAILS)==len(IN)==len(OUT)==840


def counts(table):
    with (DATA/'first-four-counts.tsv').open() as f:
        names,*rows = list(csv.reader(f,delimiter='\t'))
    i = names.index('Kind '+str(table))
    s = RENAME[table]
    assert s in STARTS and act(LOW[table],s)=='7'
    n = {act(r[0],s):int(r[i]) for r in rows}
    assert n.keys()==IN.keys()==OUT.keys() and sum(n.values())==840
    assert set(n.values())<=set(range(4)) and list(n.values()).count(3)==Q[table]
    return n


def legal(n):
    """Join the two sides in all possible ways at the prescribed multiplicity."""
    for triple in TAILS.values():
        yield frozenset(triple), [frozenset([x]) for x in triple]
    for q,k in n.items():
        allowed = []
        for a in combinations(OUT[q],k):
            for b in combinations(IN[q],k):
                ways = sum(all(y in NEXT[x] for x,y in zip(a,r)) for r in permutations(b))
                if ways:
                    assert ways == (2 if k==3 else 1)
                    allowed.append(frozenset(a+b))
        assert allowed
        yield frozenset(OUT[q]+IN[q]), allowed


def exchange(n):
    rules = list(legal(n))
    touched = defaultdict(set)
    for i,(group,allowed) in enumerate(rules):
        for x in group:
            touched[x].add(i)
    assert len(touched)==2520 and all(len(t)==3 for t in touched.values())

    def force(yes, no, todo):
        todo = set(todo)
        while todo:
            g,valid = rules[todo.pop()]
            a,b = g & yes,g & no
            choices = [m for m in valid if a<=m and not b&m]
            if not choices:
                return None
            for x in g-a-b:
                if all(x in m for m in choices):
                    yes.add(x)
                elif all(x not in m for m in choices):
                    no.add(x)
                else:
                    continue
                todo.update(touched[x])
        return yes,no

    yes,no = force(set(),set(),range(len(rules)))
    while True:
        switches = []
        left = set(STARTS)-yes-no
        while left:
            x = min(left)
            u = force(yes|{x},no.copy(),touched[x])
            v = force(yes.copy(),no|{x},touched[x])
            if u is None or v is None:
                # One setting contradicts a local condition. Restart with
                # every choice forced by the opposite setting.
                assert u is not None or v is not None
                yes,no = u or v
                break
            first,second = u[0]-yes,v[0]-yes
            if (first,second) != (v[1]-no,u[1]-no):
                # There may still be a contradiction elsewhere in this
                # component. Try a row implied in only one direction.
                found = False
                for y in sorted((u[0]|v[0]|u[1]|v[1])&left):
                    s = force(yes|{y},no.copy(),touched[y])
                    t = force(yes.copy(),no|{y},touched[y])
                    if s is None or t is None:
                        assert s is not None or t is not None
                        yes,no = s or t
                        found = True
                        break
                assert found
                break
            assert len(first)==len(second)==4 and not first&second
            assert first|second <= left
            switches.append(frozenset([frozenset(first),frozenset(second)]))
            left -= first|second
        else:
            break
    assert len(yes)+4*len(switches)==840
    # Every legal filling has been retained. Check the converse locally.
    # Try all binary switches touching a rule, independently of one another.
    byrow = {x:B for B in switches for side in B for x in side}
    assert set(byrow)==set(STARTS)-yes-no
    for g,valid in rules:
        nearby = {byrow[x] for x in g if x in byrow}
        for setting in product(*nearby):
            assert (g&yes) | (g&set().union(*setting)) in valid
    return yes, frozenset(switches)


def pairing_name(p,h):
    return ' '.join(sorted(''.join(sorted(act(q,h))) for q in p.split()))


def group(table,n,yes):
    b = '7'
    part = [x for x in yes if x[5]==b]
    assert len(part)==120
    hold = frozenset(pairs(x) for x in part)
    for other in '123456':
        assert len({pairs(x) for x in yes if x[5]==other})==15
    all15 = {pairs(x) for x in STARTS if x[5]==b}
    system = hold if len(hold)==5 else frozenset(all15-hold)
    assert len(system)==5 and len({q for p in system for q in p.split()})==15
    assert system==frozenset(FIVE)
    assert len(hold)==(5 if table in (4,6) else 10)
    H = frozenset(t for t in STARTS if act(b,t)==b and {pairing_name(p,t) for p in system}==system)
    assert len(H)==60
    def fixes(h):
        return all(n[act(q,h)]==k for q,k in n.items())
    K = frozenset(h for h in STARTS if fixes(h))
    assert K<=H and len(K)=={4:60,6:10,7:10,27:12,30:12}[table]
    assert G in K
    return H,K,system


def lines(table,K,system):
    """Return labels for the edges and their group action."""
    if table==30:
        return {}
    if table==4:
        points = '123456'
        edges = list(permutations(points,2))
    elif table in (6,7):
        points = [x for x in NAMES if any(act(x,h)!=x for h in K)]
        assert ''.join(points)=='12346'
        edges = list(combinations(points,2))
    else:
        points = [p for p in sorted(system) if any(pairing_name(p,h)!=p for h in K)]
        assert set(points)==set(KEY)
        edges = list(combinations(points,2))+list(permutations(points,2))

    def move(t,x):
        return pairing_name(x,t) if table==27 else act(x,t)

    result = {}
    for i,(a,b) in enumerate(edges):
        ordered = table==4 or table==27 and i>=6
        def line(u,v):
            return (1,u,v) if ordered else (0,*sorted((u,v)))
        result[line(a,b)] = {h:line(move(h,a),move(h,b)) for h in K}
    return result


def check_action(yes,switches,K,graph):
    """Match the switch orbits to the diagram, including their two sides."""
    def shift(part,h):
        return frozenset(act(x,h) for x in part)
    assert all(shift(yes,t)==yes for t in K)
    todo = set(switches)
    assignment = {}
    while todo:
        s = min(todo,key=lambda s:min(min(side) for side in s))
        choice,other = sorted(s,key=min)
        moved = {h:frozenset([shift(choice,h),shift(other,h)]) for h in K}
        assert set(moved.values())<=todo
        keep = {h for h in K if moved[h]==s}
        assert all(shift(choice,h)==choice for h in keep)
        # Transitive sets agree when point stabilizers agree.
        e = next(e for e,images in graph.items() if e not in assignment and
                 keep=={h for h in K if images[h]==e})
        for h in K:
            value = (shift(choice,h),shift(other,h))
            assert assignment.setdefault(graph[e][h],value)==value
        todo -= set(moved.values())
    assert len(switches)==len(assignment)==len(graph)
    for e,t in graph.items():
        for h,v in t.items():
            assert tuple(shift(a,h) for a in assignment[e])==assignment[v]
    return assignment


def label(edge):
    directed,u,v = edge
    x,y = KEY.get(u,u),KEY.get(v,v)
    return x+'>'+y if directed else '-'.join(sorted((x,y)))


def build(table):
    n = counts(table)
    yes,switches = exchange(n)
    assert len(switches)==BITS[table]
    H,K,system = group(table,n,yes)
    graph = lines(table,K,system)
    pairs = check_action(yes,switches,K,graph)
    settings = {label(e):sides for e,sides in pairs.items()}
    assert len(settings)==len(graph)
    for take in (False,True):
        assert blocks(yes.union(*(s[take] for s in settings.values())))
    return yes,H,K,graph,settings


def blocks(rows):
    """Choose plains at each of the free three-way joints, then ring every block."""
    edges = {}
    for q in IN:
        a,b = [sorted(set(v)&rows) for v in (OUT[q],IN[q])]
        assert len(a)==len(b)
        images = [u for u in permutations(b) if all(y in NEXT[x] for x,y in zip(a,u))]
        assert len(images)==(2 if len(a)==3 else 1)
        dest = tuple(NEXT[x][0] for x in a) if len(a)==3 else images[0]
        assert dest in images
        edges.update(zip(a,dest))
    assert set(edges)==set(edges.values())==rows
    seen,extent = set(),[]
    result = []
    for start in sorted(rows):
        if start in seen:
            continue
        x,word = start,''
        while x not in seen:
            seen.add(x)
            six,ends = ring(x)
            extent.extend(six)
            word += 'PB'[ends.index(edges[x])]
            x = edges[x]
        assert x==start
        result.append((start,word))
    assert len(seen)==840 and len(extent)==len(set(extent))==5040
    return result


def draw(table,take,starts,output):
    yes,H,K,graph,settings = build(table)
    print('Available lines',*sorted(settings))
    if len(set(take))!=len(take) or not set(take)<=settings.keys():
        raise SystemExit('Use each selected line once. Quote labels containing > in the shell.')
    rows = set(yes)
    for name,v in settings.items():
        rows.update(v[name in take])
    assert Counter(x[:4] for x in rows)==Counter(counts(table))
    order = sum(all(act(x,t) in rows for x in rows) for t in K)
    words = blocks(rows)
    print('Symmetries including identity',order,'round blocks',len(words))
    if starts:
        with starts.open('x') as f:
            for x in sorted(rows,key=lambda r:r[3:]):
                print(x,file=f)
    if output:
        with output.open('x') as f:
            print('Start\tCalls',file=f)
            for x,s in words:
                print(x,s,sep='\t',file=f)


def all_groups(K):
    """All subgroups by adjoining one generator at a time."""
    products = {(a,b):act(a,b) for a in K for b in K}
    assert set(products.values())==K
    Y = [frozenset([NAMES])]
    known = set(Y)
    for S in Y:
        for a in K-S:
            T = set(S)
            steps = S|{a}
            pending = [a]
            while pending:
                x = pending.pop()
                if x not in T:
                    T.add(x)
                    for y in steps:
                        if products[x,y] not in T:
                            pending.append(products[x,y])
            T = frozenset(T)
            if T not in known:
                Y.append(T)
                known.add(T)
    return sorted(Y,key=len,reverse=True)


def profile(S):
    def order(x):
        y = x
        for n in (1,2,3,4,5):
            if y==NAMES:
                return n
            y = act(y,x)
        raise AssertionError
    d = Counter(order(x) for x in S)
    result = tuple(d[p]//(p-1) for p in PRIMES)
    assert len(S)==1+sum(m*(p-1) for m,p in zip(result,PRIMES))
    return result


def involution_words(table,components):
    """Read the G-fixed drawings in the 420 back-four representatives."""
    assert table in (7,27,30)
    yes,H,K,graph,settings = components
    orbit = sorted({tuple(sorted({label(e),label(images[G])})) for e,images in graph.items()})
    assert len(orbit)=={7:6,27:10,30:0}[table]
    moves = [NAMES]
    if table==7:
        # Change the centre from 5 to 1 without changing G.
        moves.append(min(t for t in H if act(t,G)==act(G,t) and act('5',t)=='1'))
    tails = [q for q in sorted(TAILS) if q<act(q,G)]
    assert len(tails)==420
    output = set()
    for switches in product((0,1), repeat=len(orbit)):
        rows = set(yes)
        for v,group in zip(switches,orbit):
            for line in group:
                rows.update(settings[line][v])
        assert len(rows)==840 and all(act(x,G) in rows for x in rows)
        for t in moves:
            renamed = {act(x,t) for x in rows}
            digit = {x[3:]:str(TAILS[x[3:]].index(x)) for x in renamed}
            assert len(digit)==840
            output.add(''.join(digit[q] for q in tails))
    assert len(output)==len(moves)*(1<<len(orbit))
    return output


def census(table,components):
    yes,H,K,graph,settings = components
    subgroups = all_groups(K)
    exact = {}
    d = Counter()
    for S in subgroups:
        orbits = {frozenset(row[h] for h in S) for row in graph.values()}
        f = 1 << len(orbits)
        exact[S] = f-sum(v for T,v in exact.items() if T>S)
        assert exact[S]>=0
        if len(S)>1 and exact[S]:
            d[len(S),profile(S)] += exact[S]
    assert sum(exact.values())==1<<len(settings)
    assert len(H)%len(K)==0
    copies = len(H)//len(K)
    result = {}
    for (order,signature),amount in sorted(d.items()):
        types,r = divmod(amount*order,len(K))
        assert not r
        result[len({pairs(x)for x in yes if x[5]=='7'}),table,order,signature] = amount*copies,types
    print(table,len(K),len(settings),copies,sum(d.values()),sum(n for n,x in result.values()),sum(x for n,x in result.values()))
    return result


def drawings():
    out = {}
    words = set()
    print('Table Group Lines Copies PerCopy Distinct Classes')
    for t in LOW:
        components = build(t)
        if t==27:
            assert tuple(map(sorted,components[-1]['A-B'])) == (
                ['1753264','1756432','5173426','5176243'],
                ['1753426','1756243','5173264','5176432'])
        out.update(census(t,components))
        if t in (7,27,30):
            words.update(involution_words(t,components))
    assert sum(n for n,m in out.values())==1005677
    assert sum(m for n,m in out.values())==33879
    assert sum(n for (b,*_), (n,m) in out.items() if b==10)==17749
    assert sum(m for (b,*_), (n,m) in out.items() if b==10)==629
    digest = sha256(''.join(s+'\n' for s in sorted(words)).encode()).hexdigest()
    assert len(words)==1153
    assert digest=='6c1c1ea37efb44562068d8b84f6606a3fd518fb55e1a08a009ad7644e3e8427a'
    print('With the ten and (24)(36)',len(words),'sets. SHA256',digest)
    return out


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--table', type=int, choices=sorted(LOW))
    p.add_argument('--take', nargs='+', default=[], help='select these lines')
    p.add_argument('--starts', type=Path, help='new file for the 840 starts')
    p.add_argument('--blocks', type=Path, help='new file for one set of round blocks')
    a = p.parse_args()
    if a.table is not None:
        draw(a.table,a.take,a.starts,a.blocks)
    elif a.take or a.starts or a.blocks:
        p.error('Choose a table')
    else:
        drawings()
