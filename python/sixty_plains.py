"""Replace sixty plains and twenty-four 30s in bobs-only Erin Triples.

See sixty-plains.md. The two supplied lists use the names of kinds 3 and 5
in Claude's catalogue. The check itself is independent of that catalogue.
"""
import argparse
from collections import Counter
from itertools import islice, permutations
from pathlib import Path

from check_kinds import BELLS, EVEN, NEXT, SRC, read_kinds, switches
from open_5039 import formatted
from saddleton_pair import notation, ring
from twenty_open import target

HERE = Path(__file__).resolve().parents[1]
T = 'PBBBBPBPBPBBBBP'
MIDDLE = '5342761'
RENAME = '6135742'


def place(x,p):
    return ''.join(x[int(i)-1] for i in p)


def follow(x,w):
    for c in w:
        x = NEXT[x]['PB'.index(c)]
    return x


def advance(x,y):
    return 'PB'[NEXT[x].index(y)]


def circuits(g):
    todo = set(g)
    assert todo==set(g.values())
    while todo:
        x = min(todo)
        rows = []
        while x in todo:
            todo.remove(x)
            rows.append(x)
            x = g[x]
        assert rows[0]==x
        yield rows


def lengths(g):
    return Counter(6*len(a) for a in circuits(g))


def calls(g,rows):
    return ''.join(advance(r,g[r]) for r in rows)


def check(g):
    """Look at the actual 5,040 changes, including all joins."""
    assert len(g)==840 and g.keys()<=EVEN
    assert len({x[3:] for x in g})==840
    occupied = set()
    for v in circuits(g):
        rows = ring(v[0],notation(calls(g,v)))
        assert rows[::6]==v+v[:1]
        occupied.update(rows[:-1])
    assert len(occupied)==5040
    return sum(g[x]==NEXT[x][1] for x in g)


def make_rule():
    seeds = ['1246753']
    for x in seeds:
        for p in ['4352167','4253761']:
            y = place(x,p)
            if y not in seeds:
                seeds.append(y)
    heads = set(seeds)
    assert len(heads)==60 and heads<=EVEN and all(x[5]=='5' for x in heads)
    old, new, turn = {}, {}, {}
    for x in heads:
        # Old starts of the two sixes to be borrowed from the 30s.
        a,b = place(x,'5312467'),place(x,'3451726')
        assert NEXT[a][1]==place(place(x,'4352167'),'5312467')
        assert NEXT[b][1]==place(place(x,'4253761'),'3451726')
        old.update({x:NEXT[x][0],a:NEXT[a][1],b:NEXT[b][1]})
        u,v = follow(x,'B'),follow(x,'BP')
        assert place(u,'3124567')==a and place(v,'2314567')==b
        y = place(x,MIDDLE)
        assert follow(x,'BPB')==follow(y,'P')
        turn[x] = y
        new.update({x:u,u:v,v:follow(y,'P')})
    assert len(old)==len(new)==180
    assert len({x[3:] for x in old})==180
    assert {x[3:] for x in new}=={x[3:] for x in old}
    assert old.keys()&new.keys()==heads
    assert lengths(turn)=={18:20}
    assert lengths({x:y for x,y in old.items() if x not in heads})=={30:24}
    assert sum(advance(x,y)=='B' for x,y in old.items())==120
    assert sum(advance(x,y)=='B' for x,y in new.items())==120
    return heads,old,new


def apply(g,old,new):
    assert old.items()<=g.items()
    H = {x:g[x] for x in g if x not in old}
    assert H.keys().isdisjoint(new)
    out = H|new
    assert check(g)==check(out)
    return out



# Starting each line at a copy of the short word makes all twenty
# occurrences literal. None straddles a line ending.
SHORT = 'PPBBBBPPPBBBBPP'
LONG = 'BPBPBBBBPBPBPBBBBPBPB'
H = 'PBPBPP'
J = 'PBBPPBPBBBBPPPPBPBBPP'
K = 'PBBPPBPBPPBPPPPBBPPPBPBBBBPPPPBPBBPP'
LINES = {
    '4123657': '*H*J'*2,
    '3426751': '*R'*5,
    '1427653': '*R'*5,
    '4167253': '*J*J*K'*2,
}


def expanded(pattern,w):
    pieces = {'H':H, 'J':J, 'K':K, 'R':J[::-1], '*':w}
    return ''.join(pieces[c] for c in pattern)


def four_lines(before,after,heads):
    assert SHORT=='P'+'PBBBBP'+'P'+'PBBBBP'+'P'
    assert LONG=='BPB'+T+'BPB'
    assert follow(BELLS,SHORT)==follow(BELLS,LONG)=='2417356'
    assert len(SHORT)==15 and len(LONG)==21
    starts = []
    for phrase,g in ((SHORT,before),(LONG,after)):
        occupied = set()
        for r,p in LINES.items():
            w = expanded(p,phrase)
            assert w.count(phrase)==p.count('*')
            a = ring(r,notation(w))
            assert a[-1]==r
            assert all(g[x]==y for x,y in zip(a[::6],a[6::6]))
            assert len(a)==len(set(a))+1 and occupied.isdisjoint(a)
            occupied.update(a)
            if phrase==SHORT:
                marked = {i for i,x in enumerate(a[:-1:6]) if x[5]=='5' and w[i]=='P'}
                ix = [j for j in range(len(w)) if w.startswith(SHORT,j)]
                assert len(ix)==p.count('*')
                assert marked=={j+y for j in ix for y in (0,7,14)}
                assert all(q[5]!='5' or q in heads for q in a[:-1:6])
                starts.extend(a[6*i] for i in ix)
                assert ''.join('BPB' if i in marked else c
                               for i,c in enumerate(w))==expanded(p,LONG)
        assert len(occupied)==(4320 if phrase==SHORT else 5040)

    # Which groups of four substitutions can be made simultaneously?
    assert len(starts)==len(set(starts))==20
    assert set(starts)=={x for x in heads if '4' in x[:2]}
    def inside(x,w):
        return set(ring(x,notation(w))[:-1])
    old = {x:inside(x,SHORT) for x in starts}
    new = {x:inside(x,LONG) for x in starts}
    thirties = [inside(v[0],'BBBBB') for v in circuits(before) if len(v)==5]
    assert len(thirties)==24 and len(set().union(*thirties))==720
    assert {len(s) for s in thirties}=={30}
    seen = set()
    quartets = []
    for x in sorted(starts):
        # Each replacement needs two other passages removed first.
        cats = {}
        for y in starts:
            count = len(new[x]&old[y])
            if count:
                cats[''.join(str(x.index(q)+1) for q in y)] = count
        assert cats=={'1234567':6,'2137564':42,'2154367':42}
        if x in seen:
            continue
        four = [place(x,t) for t in ('1234567','2137564','2154367','1257364')]
        assert seen.isdisjoint(four) and set(four)<=set(starts)
        s = set().union(*(old[r] for r in four))
        t = set().union(*(new[r] for r in four))
        assert s<t and (len(s),len(t))==(360,504)
        assert all(not s&v and len(t&v)==6 for v in thirties)
        quartets.append(four)
        seen.update(four)
    assert len(seen)==20
    print('Four-line construction, five sets of four',quartets)


def compact_text():
    lines=['Erin Triples. The four blocks before and after the replacements.',
           'P means 3.1.3.1.3.7 and B means 3.1.3.1.3.5.',
           'The first column is the starting row. Repeat the letters as shown.','']
    for r,p in LINES.items():
        rep = 5 if p=='*R'*5 else 2
        lines.append(f'{r}   ({p[:len(p)//rep]}) x {rep}')
    lines.extend(['',f'H    {H}',f'J    {J}',f'R    {J[::-1]}',f'K    {K}',
                  '',f'*    {SHORT}        for 4,320 rows in four blocks',
                  f'*    {LONG}  for 5,040 rows in four blocks',''])
    for r,p in LINES.items():
        for w in (SHORT,LONG):
            letters = expanded(p,w)
            lines.append(f'{r}   {len(letters)*6:4} changes   {letters.count("B"):3} bobs')
            for j in range(0,len(letters),60):
                chunk = letters[j:j+60]
                lines.append(' '.join(chunk[i:i+15] for i in range(0,len(chunk),15)))
        lines.append('')
    return '\n'.join(lines)


def from_kinds(path):
    def unpack(s,d):
        places = {x[3:]:x for x in s}
        return {x:places[d[x[3:]]] for x in s}
    return {h[0]:unpack(s,d) for h,s,d in islice(read_kinds(path),2,6)}


def source_text(inputs):
    lines = []
    for k in [3,5]:
        g = inputs[k]
        a = sorted(circuits(g),key=lambda v:(len(v),v[0]))
        for i,v in enumerate(a,1):
            lines.append(f'{k}.{i:02} {v[0]} {calls(g,v)}')
    return '\n'.join(lines)+'\n'


def read_sources():
    g = {3:{},5:{}}
    for line in (HERE / 'callings' / 'sixty-sources.txt').read_text().splitlines():
        label,x,w = line.split()
        t = g[int(label.split('.')[0])]
        a = x
        for c in w:
            assert x not in t and c in 'PB'
            t[x] = follow(x,c)
            x = t[x]
        assert x==a
    assert source_text(g)==(HERE / 'callings' / 'sixty-sources.txt').read_text()
    return g


def exchanges(g):
    active = set(g)
    d = {x[3:]:y[3:] for x,y in g.items()}
    free,union,change = switches(active,d)
    all_switches = {}
    touched = set()
    for (a,b),z in zip(free,change):
        # A switch moves four starts. The suffix of each six stays fixed.
        alternate = {x[3:]:x for x in active-a|b}
        target = d|z
        h = {x:alternate[target[x[3:]]] for x in alternate.values()}
        left = g.items()-h.items()
        right = h.items()-g.items()
        assert len(left)==len(right)==len(z) and all(y in NEXT[x] for x,y in right)
        assert touched.isdisjoint(left|right)
        touched.update(left|right)
        all_switches[frozenset((a,b))] = left,right
    return all_switches


def check_sources(g,heads,old,new,catalogue):
    h = dict(g)
    for k in (3,5):
        h[k+1] = apply(g[k],old,new)
        assert g[k].items()-h[k+1].items()==old.items()
        assert h[k+1].items()-g[k].items()==new.items()
    assert lengths(h[3])=={30:24,60:30,126:20}
    assert lengths(h[4])=={60:30,162:20}
    assert lengths(h[5])=={30:24,684:1,1080:2,1476:1}
    assert lengths(h[6])=={828:1,1260:2,1692:1}
    assert check(h[5])==check(h[6])==474
    for f in (lambda x:x, lambda x:x[0], lambda x:x[0][:4]):
        a,b,c,d = [Counter(f(x) for x in h[k].items()) for k in (3,4,5,6)]
        assert a+d==b+c
    four_lines(h[5],h[6],heads)
    for i in (3,5):
        assert {x for x,y in h[i].items() if x[5]=='5' and y==NEXT[x][0]}==heads
        assert {x for x in h[i+1] if x[5]=='5' and NEXT[x][1] in h[i+1]}==heads
    choices = {k:exchanges(h[k]) for k in h}
    for k,n in ((3,30),(5,10)):
        assert len(choices[k])==n and choices[k]==choices[k+1]
        for left,right in choices[k].values():
            assert (old.items()|new.items()).isdisjoint(left|right)
    if catalogue:
        assert all(h[k]==catalogue[k] for k in (3,4,5))
        assert Counter(x[:4] for x in h[6])==Counter(x[:4] for x in catalogue[6])
        v = set(h[6])
        for pair in choices[6]:
            a,b = sorted(pair,key=lambda a: a<=v,reverse=True)
            assert a<=v
            if b<=catalogue[6].keys():
                v = (v-a)|b
        assert v==catalogue[6].keys()
    # The same twenty heads seen in the known 5,039s come from the
    # seventh calling position of T, one head for each cycle of the turn.
    sel = {x for x in heads if '4' in (x[2],x[4])}
    assert len(sel)==20
    assert all(len(set(t)&sel)==1 for t in circuits({x:place(x,MIDDLE) for x in heads}))
    starts = {place(x,'2417356') for x in sel}
    assert {follow(r,T[:6]) for r in starts}==sel
    assert {x.translate(str.maketrans(BELLS,RENAME)) for x in starts}==set(target())
    for k in h:
        def begins(x):
            for c in T:
                if advance(x,h[k][x])!=c:
                    return False
                x = h[k][x]
            return True
        here = {x for x in h[k] if begins(x)}
        assert len(here)=={3:0,4:60,5:0,6:20}[k]
        if k==6:
            assert here==starts
        print(k, 'blocks',sorted(lengths(h[k]).items()), 'bobs',check(h[k]),
              'exchanges',len(choices[k]),'passages',len(here))
    return h[6]


def join(h,x,y):
    """Change the call from y and leave a gap from x."""
    start = h[y]
    t = h[x]
    assert start[:4]==t[:4] and start not in NEXT[x] and t in NEXT[y]
    z = start
    w = []
    while z!=x:
        a = t if z==y else h[z]
        w.append(advance(z,a))
        z = a
        assert len(w)<=839
    w = ''.join(w)
    assert len(w)==839
    return w


def choices(g,verify):
    full = sorted(j for j in SRC if SRC[j]<=g.keys())
    assert len(full)==20
    print('Q-sets',*full)
    solutions = {}
    summary = Counter()
    for j in full:
        h = dict(g)
        for r in SRC[j]:
            assert h[r]==NEXT[r][1]
            h[r] = NEXT[r][0]
        assert check(h)==471
        blocks = list(circuits(h))
        if len(blocks)!=2:
            assert len(blocks) in (4,6)
            print('No join at',j,'blocks',sorted(len(p)*6 for p in blocks))
            continue
        sizes = tuple(sorted(6*len(p) for p in blocks))
        summary[sizes]+=1
        first = set(blocks[0])
        for v in SRC.values():
            for x,y in permutations(sorted(v&h.keys()),2):
                if (x in first)==(y in first) or h[x] not in NEXT[y] or h[y] in NEXT[x]:
                    continue
                w = join(h,x,y)
                solutions.setdefault(w,[]).append((j,x,y,h[x],h[y],*sizes))
                if j=='1326' and (x,y)==('2416375','2417356'):
                    assert sizes == (1260,3780)
                    assert (h[x],h[y])==('1234675','1234756')
                    selected = w
    print('Splits',sorted(summary.items()))
    print('Multiplicity',Counter(map(len,solutions.values())))
    print('Words by bobs',Counter(w.count('B') for w in solutions))
    assert summary=={(1260,3780):8,(828,4212):8,(1692,3348):2}
    assert Counter(map(len,solutions.values()))=={2:676}
    assert Counter(w.count('B') for w in solutions)=={469:594,472:82}
    assert sum(map(len,solutions.values()))==1352
    if verify:
        for w in solutions:
            rows = ring(BELLS,notation(w)+'31313')
            assert len(rows)==len(set(rows))==5040 and rows[-1]=='2143765'
    assert selected.count('B')==469
    return selected,solutions


def text_files(selected,solutions):
    yield 'open-5039-469.txt',formatted(selected)
    yield 'sixty-plains.txt',compact_text()
    table=['Bobs\tFirst Q-set\tLeave gap after six starting\tAlter call after six starting'
           '\tAltered call goes to\tBegin from\tShorter block\tLonger block'
           '\tOther joins giving same word\tCalling from rounds']
    for w,v in sorted(solutions.items(),key=lambda t:(t[0].count('B'),t[0])):
        other=' | '.join(' '.join(map(str,line)) for line in v[1:])
        table.append('\t'.join(map(str,[w.count('B'),*v[0],other,w])))
    yield 'sixty-joins.tsv','\n'.join(table)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kinds',type=Path)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--quick',action='store_true',help='skip replay of all 676 callings')
    args=parser.parse_args()
    catalog = from_kinds(args.kinds) if args.kinds else None
    if catalog and args.write:
        (HERE / 'callings' / 'sixty-sources.txt').write_text(source_text(catalog))
    old = read_sources()
    z = check_sources(old,*make_rule(),catalog)
    for name,text in text_files(*choices(z,not args.quick)):
        path = HERE / ('callings' if name.endswith('.txt') else 'data') / name
        if args.write:
            path.write_text(text)
        assert path.read_text()==text
        print('Checked',name)


if __name__=='__main__':
    main()
