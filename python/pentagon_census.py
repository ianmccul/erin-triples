"""Wren's twenty passages, before and after looking at the calls.

Python 3.10+, assertions enabled. See pentagon-census.md for the public
inputs. With no folder, check the geometry and the local examples.
"""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path

from check_parts import BELLS, EVEN, ROWS, ring
from check_kinds import NEXT
from fifths import end
from peal_392 import apply, calling

HERE = Path(__file__).resolve().parents[1]
T = 'PBBBBPBPBPBBBBP'
BODY = '31313'
PASSAGE = BODY.join([''] + list(T) + [''])
# Encode only the actual adjacent rows, ignoring names given to calls.
SYMBOL = {apply(BELLS, p): c for p, c in (
    ('3','3'), ('1','1'), ('7','P'), ('5','B'), ('567','S'), ('12567','I'),
    ('347','a'), ('345','b'), ('34567','c'), ('123','d'))}
SYMBOL['2143765'] = 'J'
DECISIONS = set('PBSIJ')
assert len(SYMBOL) == 11 and len(PASSAGE) == 95


def last(r):
    """A T read backwards starts at this row."""
    a,b,c,d,e,f,g = r
    return d+c+b+a+f+e+g


def even(r):
    """The even end of one six."""
    return r if r in EVEN else end(r)


def first(r):
    """The even end of the entire 96-row passage."""
    return r if r in EVEN else last(r)


def star(rim):
    return rim[::2] + rim[1::2]


def standard(rim):
    return min(readings(rim))


def readings(p):
    for q in (p, p[::-1]):
        for i in range(5):
            yield q[i:] + q[:i]


def heads(p, x, y):
    out = set()
    for a,b,c,d,e in readings(p):
        out.update((a+b+d+c+x+e+y, a+d+c+e+b+x+y))
    return frozenset(out)


def run(r):
    out = [r]
    for c in T:
        out.append(NEXT[out[-1]]['PB'.index(c)])
    assert end(out[-1]) == last(r)
    return tuple(out)


RUNS = {r: run(r) for r in EVEN}
FAMILIES = {}
DIHEDRAL = {}
for perm in permutations(BELLS, 5):
    p = ''.join(perm)
    if p != standard(p):
        continue
    q = standard(star(p))
    if p < q:
        DIHEDRAL[p] = {BELLS.translate(str.maketrans(p, g)) for g in readings(p)}
        assert len(DIHEDRAL[p]) == 10 and DIHEDRAL[p] <= EVEN
    for x,y in permutations(sorted(set(BELLS) - set(p))):
        group = heads(p,x,y)
        assert len(group) == 20
        assert {last(r) for r in group} == heads(q,x,y)
        if group <= EVEN:
            assert p not in FAMILIES
            FAMILIES[p] = (group,x,y)
            assert len({v for r in group for v in RUNS[r]}) == 320
        else:
            assert not group & EVEN
assert len(DIHEDRAL) == 126 and len(FAMILIES) == 252
assert len({v[0] for v in FAMILIES.values()}) == 252
assert set.union(*(set(s) for s,_,_ in FAMILIES.values())) == EVEN


def geometry():
    assert T == T[::-1]
    for r in ROWS:
        v = list(ring(r,PASSAGE.replace('P','7').replace('B','5')))
        assert len(set(v)) == len(v) == 96 and v[-1] == last(r)
        assert (v[0] in EVEN) != (v[-1] in EVEN)
        assert set(RUNS[first(r)]) == set(map(even,v[::6]))
    wren = heads('12634','5','7')
    assert wren == {r.split()[0] for r in
                    (HERE / 'data' / '5002-twenty.tsv').read_text().splitlines()[1:]}
    assert all(r not in EVEN for r in wren)
    sym = {g for g in ROWS if all(
        r.translate(str.maketrans(BELLS,g)) in wren for r in wren)}
    assert sym == DIHEDRAL[standard('12634')]
    assert {last(r) for r in wren} == heads('16423','5','7')
    assert {frozenset(first(r.translate(str.maketrans(BELLS,g))) for r in wren)
            for g in ROWS} == {s for s,_,_ in FAMILIES.values()}
    print('Checked all 5,040 renamings, 252 groups of twenty, 126 dihedral groups.')


def swap(q):
    a,b,c,d = q
    return b+a+d+c


def fronts(active):
    # Comparison on BOTH sides, which need not agree with several singles.
    a = Counter(r[:4] for r in active)
    b = Counter(swap(end(r)[:4]) for r in active)
    assert b == Counter(NEXT[r][0][:4] for r in active)
    return a,b


def mul(g,h):
    return h.translate(str.maketrans(BELLS,g))


def type_of(group):
    """Recognise the six groups in this snapshot by explicit faithful actions."""
    n = len(group)
    assert BELLS in group
    if n == 10:
        assert group in DIHEDRAL.values()
        return 'D5'
    if n in (20,21):
        # Use the order of a p-cycle as coordinates. The induced maps
        # must be ALL x -> ax+b with the displayed slopes.
        p, slopes = (5,(1,2,3,4)) if n == 20 else (7,(1,2,4))
        for g in sorted(group):
            work = next((x for x,y in zip(BELLS,g) if x!=y),None)
            if work is None:
                continue
            while (x:=g[int(work[-1])-1]) not in work:
                work += x
            if len(work) == p:
                break
        else:
            raise ValueError(n)
        induced = {tuple(work.index(h[int(x)-1]) for x in work) for h in group}
        assert induced == {tuple((a*i+b)%p for i in range(p))
                           for a in slopes for b in range(p)}
        return 'F'+str(n)
    if n not in (12,24,60):
        return f'order {n}'
    if n in (12,24):
        objects = {frozenset((g,mul(g,g))) for g in group
                   if g != BELLS and mul(g,mul(g,g)) == BELLS}
        assert len(objects) == 4
    else:
        involutions = {g for g in group if g != BELLS and mul(g,g) == BELLS}
        objects = {frozenset(h for h in involutions if mul(h,g) == mul(g,h))
                   for g in involutions}
        assert len(objects) == 5 and all(len(o) == 3 for o in objects)
    # Conjugate the four subgroups or five triples by each allowed renaming.
    seq = sorted(objects,key=sorted)
    maps = set()
    for h in group:
        inv = BELLS.translate(str.maketrans(h,BELLS))
        maps.add(tuple(seq.index(frozenset(mul(mul(h,g),inv) for g in o)) for o in seq))
    d = len(seq)
    assert maps == {v for v in permutations(range(d)) if n == 24 or
                    sum(a>b for a,b in combinations(v,2))%2 == 0}
    return ('S' if n == 24 else 'A')+str(d)


def comparisons(a,b):
    # The 5-cycle and every flip that fixes the two outsiders are even.
    keep = set()
    for g in EVEN:
        tr = str.maketrans(BELLS,g)
        if all(n[q.translate(tr)] == k for n in (a,b) for q,k in n.items()):
            keep.add(g)
    return sorted(p for p,h in DIHEDRAL.items() if h <= keep), keep


def step(a,b):
    return SYMBOL[''.join(str(a.index(v)+1) for v in b)]


def inspect(rows):
    """Rows include both occurrences of rounds. Check cyclically across the join."""
    size = len(rows)-1
    assert rows[0] == rows[-1] == BELLS and set(rows) <= ROWS
    freq = Counter(rows[:-1])
    assert len(freq) == min(size,5040)
    assert max(freq.values()) == (size+5039)//5040
    ops = ''.join(step(a,b) for a,b in zip(rows,rows[1:]))
    # The short group of the 5,002 finishes at rounds.
    offset = (next(i for i,c in enumerate(ops) if c in DECISIONS)+1) % 6
    if size == 5002:
        assert offset == 1 and ops[-3:] == '313'
    cyc = ops[offset:] + ops[:offset]
    assert len(cyc) == size
    calls = cyc[5::6]
    assert set(calls) <= DECISIONS
    active, bodies = [], Counter()
    for i in range(0,size-5,6):
        body = cyc[i:i+5]
        bodies[body] += 1
        assert body in ('31313','13131','31a13','31b13','31c13','31d13')
        if body == BODY:
            z = rows[(offset+i)%size]
            assert end(z) == rows[(offset+i+5)%size]
            active.append(even(z))
    assert sum(bodies.values()) == len(calls) == size//6
    if size == 5002:
        assert cyc[-4:-1] == '313' and cyc[-1] in 'PB'
        calls += cyc[-1]
    full = size%6 == 0 and set(bodies) == {BODY}
    if full and size == 5040:
        assert len({r[3:] for r in active}) == len(active) == 840
    places = {}
    wrapped = ops + ops[:94]
    for i in range(size):
        if wrapped.startswith(PASSAGE,i):
            r = rows[i]
            assert rows[(i+95)%size] == last(r)
            places.setdefault(first(r),[]).append(i)
    starts = set(active)
    slots = {r for r,v in RUNS.items() if starts.issuperset(v)}
    assert places.keys() <= slots
    whole = {p:s for p,(s,_,_) in FAMILIES.items() if s <= slots}
    # Each detected group uses 320 distinct sixes.
    intact = sum(map(len,places.values()))
    best = max(len(s & slots) for s,_,_ in FAMILIES.values())
    longest = max(sum(x in starts for x in v) for v in RUNS.values())
    if full:
        a,b = fronts(active)
        pent, group = comparisons(a,b)
        order = len(group)
        triples = sum(a[q] == b[q] == 3 for q in a)
    else:
        pent = order = triples = group = None
    return dict(size=size, calls=calls, bodies=bodies, full=full, active=active,
                slots=slots, whole=whole, places=places, intact=intact, best=best,
                longest=longest, pent=pent, order=order, group=group, triples=triples)


def letters_absent(r, adj):
    """Test each of the fifteen joins, allowing either direction."""
    path = RUNS[r]
    return [k for k,(a,b) in enumerate(zip(path,path[1:]),1) if b not in adj[end(a)]]


def breaks(rows, rec):
    adj = {r:set() for r in rows}
    for a,b in zip(rows,rows[1:]):
        adj[a].add(b)
        adj[b].add(a)
    info = {}
    for r in sorted(rec['slots']):
        cut = letters_absent(r,adj)
        if rec['size'] == 5040:
            assert bool(cut) == (r not in rec['places'])
        info[r] = cut
    return info


def summary(rec):
    letters = Counter(rec['calls'])
    print(rec['size'],'changes',letters,rec['intact'],'intact',
          len(rec['slots']),'sets of 16',len(rec['whole']),'complete twenties',
          'D5 groups on counts',rec['pent'])


def local():
    (w,_),(v,b) = calling()
    assert w.count('B') == 391 and v.count('B') == 392
    rec = inspect(b)
    assert rec['intact'] == 19 and len(rec['whole']) == 1
    assert len(rec['slots']) == 20 and rec['order'] == 10
    cuts = breaks(b,rec)
    assert sorted(min(j,16-j) for c in cuts.values() for j in c) == [7]
    assert {h:k for h,k in cuts.items() if k} == {'5274316':[9]}
    assert b[3953:3899:-1] + b[4091:4049:-1] == list(ring(
        '5274316',PASSAGE.replace('P','7').replace('B','5')))
    print('The 392. Change numbers 3953 to 3900, then 4091 to 4050.')
    summary(rec)
    for line in (HERE / 'callings' / '5002-openings.txt').read_text().splitlines():
        n,word = line.split()
        if n not in {'393','468'}:
            continue
        ops = BODY.join(word) + '313'
        assert word.count('B') == int(n)
        rows = list(ring(BELLS,ops.replace('P','7').replace('B','5')))
        rec = inspect(rows)
        assert rec['size'] == 5002 and rec['intact'] == len(rec['slots']) == 20
        assert len(rec['whole']) == 1
        summary(rec)


def entries(folder):
    all_items = {}
    i = 1
    while True:
        page = json.loads((folder/f'c{i}.json').read_bytes())
        assert page['page'] == i
        for v in page['compositions']:
            assert v['id'] not in all_items
            all_items[v['id']] = v
        if len(all_items) >= page['count']:
            break
        i += 1
    assert len(all_items) == page['count']
    skip = {59712,64094,98367}  # two spliced, one Erin Minimus
    print(len(all_items),'search results')
    for k,v in sorted(all_items.items()):
        if v['length'] < 4900 or k in skip:
            continue
        r = json.loads((folder/f'{k}rows.json').read_bytes())
        assert r['id'] == k
        if r.get('methodid') != 27984:
            continue
        rows = [x[0] for x in r['rows'][1:]]
        assert len(rows) == v['length']+1
        yield k,v,rows


def special(rec):
    x = rec['calls']
    if rec['size'] == 5002:
        return 'Short group'
    if 'J' in x:
        return 'Jump'
    if 'I' in x:
        return '12567'
    if not rec['full']:
        return 'Other body'
    return 'Ordinary'


def ordinary_checks(data,rows_by_id):
    from check_fields import canonical
    (word,rows),_ = calling()
    goal = canonical(set(rows[::6]))[0]
    assert len(word) == 840
    types = Counter()
    sizes = Counter()
    couples = Counter()
    for k,rec in data.items():
        s = rec['calls'].count('S')
        types[type_of(rec['group'])] += 1
        sizes[bool(rec['whole']),bool(rec['pent'])] += 1
        n,m = fronts(rec['active'])
        same = n == m and canonical(set(rec['active']))[0] == goal
        assert same == bool(rec['whole']) == bool(rec['intact'])
        assert s and s%2 == 0
        if same:
            assert rec['order'] == 10 and len(rec['slots']) == 20
            assert rec['intact'] == 20-s//2
            cuts = breaks(rows_by_id[k],rec)
            assert max(map(len,cuts.values())) == 1
            couples[s,rec['intact']] += 1
    assert types == {'D5':27,'F20':4,'A5':29,'A4':10,'F21':2,'S4':8}
    assert sizes == {(True,True):15,(False,True):45,(False,False):20}
    assert couples == {(2,19):7,(10,15):5,(18,11):2,(20,10):1}
    assert sum(t['calls'].count('S') == 2 for t in data.values()) == 7
    print('Ordinary entries',len(data),types)
    print('Whole twenty and D5 on counts',sizes)
    print('Singles and intact passages',couples)
    sample = data[161968]
    assert Counter(sample['calls']) == {'P':484,'B':346,'S':10}
    assert 'BBBB' not in sample['calls']*2
    a,b = fronts(sample['active'])
    assert a == b and Counter(a.values()) == {1:456,2:192}
    assert sample['longest'] == 12
    assert all(sum(x in k for k in a if a[k] == 2) == (114 if x in '1234' else 104)
               for x in BELLS)
    assert data[23769]['triples'] == 21 and data[23769]['order'] == 21
    assert data[10817]['triples'] == 60 and len(data[10817]['pent']) == 6


def public(folder,write,rescan):
    data,rows_by_id,items = {},{},{}
    output = ['\t'.join(['Complib','Changes','Composer','Opus','Form','Bobs',
                         '567 singles','Intact T','Even starts as rung',
                         'Groups of 16','Most in one twenty','Whole twenties',
                         'Most sixes out of 16','Even symmetries of counts',
                         'D5 subgroups','One rim per D5','Rims for complete twenties',
                         'Ordinary sixes','URL'])]
    details = ['Complib\tRim\tOther two bells\tEven end of passage\tOther end'
               '\tFirst row numbers from rounds\tDirection as rung\tMissing letters from even end']
    for k,v,rows in entries(folder):
        rec = inspect(rows)
        data[k] = rec
        rows_by_id[k] = rows
        items[k] = v
        t, positions = rec['intact'],rec['places']
        aligned = [len(s & positions.keys()) for s in rec['whole'].values()]
        if t and not rescan:
            assert len(rec['whole']) == 1 and aligned == [len(positions)]
        if rec['size'] == 5040:
            cut = breaks(rows,rec)
        name = ' and '.join(e['name'] for e in v['composerDetails'])
        p = rec['pent']
        output.append('\t'.join(map(str,(
            k,rec['size'],name,v['opus'] or '',special(rec),rec['calls'].count('B'),
            rec['calls'].count('S'),t,sum(rows[i] in EVEN for s in positions.values() for i in s),
            len(rec['slots']),rec['best'],len(rec['whole']),rec['longest'],
            rec['order'] if p is not None else '-',len(p) if p is not None else '-',
            ' '.join(p) if p else '-', ' '.join(sorted(rec['whole'])) or '-',
            len(rec['active']),f'https://complib.org/composition/{k}'))))
        for rim,twenty in sorted(rec['whole'].items()):
            _,x,y = FAMILIES[rim]
            for h in sorted(twenty):
                pos = positions.get(h,[])
                direction = ' '.join('even' if rows[i]==h else 'odd' for i in pos)
                missing = ' '.join(map(str,cut[h])) if rec['size']==5040 else ''
                details.append('\t'.join(map(str,(k,rim,x+y,h,last(h),
                              ' '.join(map(str,pos)) or '-',direction or '-',missing or '-'))))
    print('Length and actual calls',Counter((r['size'],special(r)) for r in data.values()))
    exact = {k:r for k,r in data.items() if items[k]['title']=='5040 Erin Triples'}
    ordinary = {k:r for k,r in exact.items() if special(r)=='Ordinary'}
    hist = Counter(r['intact'] for r in exact.values())
    print('Intact among exact titles',hist)
    if rescan:
        print('\n'.join(output))
        return
    assert len(exact)==89 and len(ordinary)==80 and len(data)==97
    assert hist == {0:67,10:1,11:2,15:5,18:1,19:7,20:6}
    assert sum(bool(r['whole']) for r in exact.values()) == 22
    ordinary_checks(ordinary,rows_by_id)
    for k in (65019,87549,124151,124366,159417,159500):
        assert len(data[k]['whole']) == 1 and data[k]['order'] == 10
        assert data[k]['intact'] == (18 if k == 159417 else 20)
    assert {k for k,r in exact.items() if not r['full']} == {31190,157653,159452}
    assert data[159452]['bodies']['31a13'] == 4 and data[159452]['intact'] == 20
    assert set(data)-set(exact) == {117429,154148,124721,175562,35002,165714,44142,63805}
    for k in (117429,154148,31190,157653):
        assert not data[k]['slots'] and not data[k]['intact']
    for k in (124721,175562,35002,165714):
        assert data[k]['intact'] == 20 and len(data[k]['slots']) == 20
    # The same rows and the same twenty passages, in a different order.
    assert set(rows_by_id[175562]) == set(rows_by_id[124721])
    old, new = (data[k]['places'] for k in (124721,175562))
    assert old.keys() == new.keys()
    assert [old[h] for h in old if old[h] == new[h]] == [[7]]
    assert rows_by_id[175562][7] == rows_by_id[124721][7] == '4261357'
    assert [data[k]['calls'].count('B') for k in (124721,175562)] == [468,393]
    from erin5002 import read_grid, ring as ring_5002
    word, _ = read_grid((HERE/'data'/'5002-393-complib.tsv').read_text())
    assert rows_by_id[175562] == ring_5002(word)[0]
    a,b = data[44142],data[63805]
    assert a['intact'] == 40 and len(a['whole'])==1
    assert all(len(s)==2 for s in a['places'].values())
    assert b['intact']==0 and len(b['whole'])==6 and len(b['slots'])==60
    assert b['order']==60 and len(b['pent'])==6
    assert all(sum(h in s for s in b['whole'].values())==2 for h in b['slots'])
    for file,lines in [('pentagon-census.tsv',output),('pentagon-positions.tsv',details)]:
        path = HERE / 'data' / file
        text = '\n'.join(lines)+'\n'
        if write:
            path.write_text(text)
        assert path.read_text()==text
        print('Checked',file,len(lines)-1,'lines of data')


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('folder',nargs='?',type=Path)
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--write',action='store_true')
    mode.add_argument('--rescan',action='store_true')
    args=ap.parse_args()
    geometry()
    local()
    if args.folder:
        public(args.folder,args.write,args.rescan)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    main()
