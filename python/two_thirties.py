"""Two blocks of 30 when a bell is marked. Use Python 3.10+ with assertions.

The first check is local. The second uses forced choices with a possible
gap to rule out another five lists. No count table is used for either.
We ring actual examples at the end as a control.
"""
import csv
from collections import Counter, defaultdict, deque
from itertools import permutations, product
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent/'data'
NAMES = '1234567'
FIVE = ('15 24 36', '16 25 34', '14 23 56', '12 35 46', '13 26 45')
PRINTED = (('1246375','4132675','3461275','6324175','2613475'),
           ('1423675','2164375','6231475','3642175','4316275'))
BESIDE = (('4236175','3162475','6421375','2314675','1643275'),
          ('2463175','6134275','3241675','4612375','1326475'))


def even(x):
    return sum(a>b for i,a in enumerate(x) for b in x[i+1:])%2 == 0


def change(x, place):
    a = list(x)
    for i in (*range(0,place-1,2), *range(place,7,2)):
        a[i],a[i+1] = a[i+1],a[i]
    return ''.join(a)


def six(x):
    rows = [x]
    for n in (3,1,3,1,3):
        rows.append(change(rows[-1], n))
    return rows, (change(rows[-1], 7), change(rows[-1], 5))


def act(x,h):
    return x.translate(str.maketrans(NAMES, h))


def turn(x):
    return x[1:3]+x[0]+x[3:]


def pair(a,b):
    return ''.join(sorted(a+b))


def pairing(x):
    a,b,c,d,e,_,g = x
    return ' '.join(sorted([pair(a,c), pair(b,d), pair(e,g)]))


ALL = [''.join(p) for p in permutations(NAMES)]
EVEN = [x for x in ALL if even(x)]
NEXT = {x:six(x)[1] for x in EVEN}
BACK = defaultdict(list)
for x in EVEN:
    BACK[x[3:]].append(x)
REF = {x[3:]:x for x in EVEN if x[5]=='7' and pairing(x) in FIVE}
FIX = set()
VAR = set()
for x in REF.values():
    a,b,c,d,e,f,g = x
    group, = [p for p in FIVE if pair(a,b) in p.split()]
    assert (pair(c,g) in group.split()) != (pair(c,e) in group.split())
    if pair(c,g) in group.split():
        FIX.add(turn(turn(x)))
    else:
        VAR.add(x)


def rules():
    yield 'zero', '', {x:0 for x in VAR}
    for m in '123456':
        yield 'bell', m, {x:1 if m in (x[0], x[4]) else 2 for x in VAR}
    for mark in FIVE:
        partner = {x:y for a,b in mark.split() for x,y in [(a,b),(b,a)]}
        for name, rule in [('pair','22111'),('middle','22012'),('outside','22002')]:
            turns = {}
            for x in VAR:
                pos = 'abcdefg'[x.index(partner[x[1]])]
                turns[x] = int(rule['acdeg'.index(pos)])
            yield name,mark,turns


def selections():
    with (DATA/'pairing-rotations.tsv').open() as f:
        heading, *rr = csv.reader(f,delimiter='\t')
    assert len(rr)==120==len(REF)
    assert len(FIX)==len(VAR)==60
    assert all(REF[r[0]]==r[1] and (r[2]=='varies')==(r[1] in VAR) for r in rr)
    lists = {}
    for name,m,turns in rules():
        starts = FIX | {(x,turn(x),turn(turn(x)))[i] for x,i in turns.items()}
        assert len(starts)==len({x[3:] for x in starts})==120
        if name in ('bell','pair'):
            col = heading.index(('Bell ' if name=='bell' else 'Pairing ')+m)
            assert starts=={v[col] for v in rr}
        lists[name,m] = frozenset(starts)
    assert len(set(lists.values()))==len(lists)==22
    return lists


def companions(x):
    a,b,c,d,e,f,g = x
    return (c+b+e+d+a+f+g, e+b+a+d+c+f+g)


def circuit(x):
    result = []
    for _ in range(5):
        result.append(x)
        x = NEXT[x][1]
    assert x==result[0] and len(set(result))==5
    return tuple(result)


def local(lists):
    # An entire six has the same rows whichever of its three turns we start from.
    extent = []
    for back,rows in BACK.items():
        assert len(rows)==3
        six_rows, = {tuple(sorted(six(x)[0])) for x in rows}
        extent.extend(six_rows)
    assert sorted(extent)==ALL
    for x,(p,b) in NEXT.items():
        a,h,c,d,e,f,g = x
        assert p==c+a+e+h+g+d+f and b==c+a+e+h+d+f+g
        mates = companions(x)
        assert {NEXT[z][1] for z in mates}=={turn(b),turn(turn(b))}
        assert {NEXT[z][0] for z in mates}=={turn(p),turn(turn(p))}
    assert {NEXT[x][1] for x in FIX}==FIX
    groups = sorted(circuit(x) for x in FIX if x==min(circuit(x)))
    assert len(groups)==12 and len(set().union(*groups))==60
    assert tuple(v for v in groups if v[0].endswith('75'))==PRINTED
    assert tuple(tuple(companions(x)[0] for x in v) for v in PRINTED)==BESIDE
    found = {x for x in lists['bell','5'] if x.endswith('75')}
    assert len(found)==20 and found==set().union(*PRINTED,*BESIDE)
    assert found=={turn(turn(x)) for x in REF.values() if x.endswith('75')}
    assert {companions(x)[0] for x in FIX}=={turn(turn(z)) for z in VAR}
    assert {companions(x)[1] for x in FIX}==VAR
    assert len(set().union(*(companions(x) for x in FIX)))==120
    for g in '123456':
        for d in set('123456')-{g}:
            xx = sorted(x for x in FIX if x[3]==d and x[-1]==g)
            assert len(xx)==2
            u,v = [companions(x) for x in xx]
            assert u[0][3:]==v[1][3:] and u[1][3:]==v[0][3:]
            assert xx[1] not in circuit(xx[0])
    expected = {'zero':(0,12),'bell':(20,2),'pair':(36,0),
                'middle':(12,0),'outside':(0,12)}
    summary = Counter()
    for (name,m),rows in lists.items():
        covered = {x for x in FIX if set(companions(x)) & rows}
        assert all(len(set(companions(x)) & rows)<=1 for x in FIX)
        once = sum(turn(x) in rows for x in VAR)
        full = [v for v in groups if set(v)<=covered]
        assert once==60-len(covered)
        assert (once,len(full))==expected[name]
        if name=='bell':
            assert all(v[0].endswith('7'+m) for v in full)
        if name=='middle':
            assert all(len(set(v)&covered)==4 for v in groups)
        summary[name,once,len(full)] += 1
    for (name,once,forced),n in sorted(summary.items()):
        print(name,n,'lists,',once,'single turns,',forced,'forced 30s in the common sixty')



def changes():
    # Add the third possible link only as a marker for a missing call.
    for x in EVEN:
        a,b,c,d,e,f,g = x
        p,h = NEXT[x]
        j = c+a+e+b
        options = p,h,j+f+g+d
        assert len(set(options))==3 and all(y in NEXT and y[:4]==j for y in options)
        yield x,options


# Literals are signed integers. Of a group marked "exact" just one must
# hold. In a group marked "short" at least one must be false.
ID = {x:j for j,x in enumerate(EVEN,1)}


def arc(x,i):
    return ID[x]+(i+1)*len(EVEN)


def conditions():
    for rows in BACK.values():
        yield 'exact',tuple(ID[x] for x in rows)
    incoming = defaultdict(list)
    for x,options in changes():
        out = []
        for i,y in enumerate(options):
            incoming[y].append(arc(x,i))
            out.append(arc(x,i))
        yield 'exact',(-ID[x],*out)
    for x in EVEN:
        assert len(incoming[x])==3
        yield 'exact',(-ID[x],*incoming[x])
    for x in EVEN:
        v = circuit(x)
        if min(v)==x:
            yield 'short',tuple(arc(z,1) for z in v)


def propagate(rules, assumptions):
    touching = defaultdict(list)
    for i,(_,row) in enumerate(rules):
        for x in row:
            touching[abs(x)].append(i)
    queue = deque(assumptions)
    yes = set()
    while queue:
        v = queue.popleft()
        if v in yes:
            continue
        if -v in yes:
            return None
        yes.add(v)
        for i in touching[abs(v)]:
            kind,row = rules[i]
            known = [z for z in row if z in yes]
            unknown = [z for z in row if z not in yes and -z not in yes]
            if kind=='exact':
                if len(known)>1 or (not known and not unknown):
                    return None
                if known:
                    queue.extend(-z for z in unknown)
                elif len(unknown)==1:
                    queue.extend(unknown)
            else:
                assert kind=='short'
                if len(known)==len(row):
                    return None
                if len(known)==len(row)-1:
                    queue.extend(-z for z in unknown)
    return yes


def one_gap(lists,rules):
    chosen = lists['middle',FIVE[0]]
    renamings = {t for t in EVEN if t[-1]=='7'}
    answers = {frozenset(act(x,t) for x in chosen) for t in renamings}
    assert {lists['middle',m] for m in FIVE}<=answers
    group = [t for t in renamings if {act(x,t) for x in chosen}==chosen]
    assert len(group)==12
    first = {min(act(a+b,t) for t in group) for a,b in permutations(NAMES,2)}
    assert len(first)==5
    for pair in sorted(first):
        # Allow as many exceptional links as we please at joints
        # beginning with this pair. A true 5,039 needs at most one.
        given = [ID[x] for x in sorted(chosen)]
        given += [-arc(x,2) for x in EVEN if NEXT[x][0][:2]!=pair]
        assert propagate(rules,given) is None
        print('No short circuits allowed, possible gaps at',pair,'... contradiction')


def examples(lists,rules):
    with (DATA/'common-blocks.tsv').open() as f:
        groups = defaultdict(list)
        for row in csv.DictReader(f,delimiter='\t'):
            groups[int(row['Table'])].append((row['Start'],row['Calls']))
    names = {3:'zero',5:'zero',7:'bell',27:'pair',30:'pair',31:'middle',32:'outside'}
    assert groups.keys()==names.keys()
    for t,blocks in groups.items():
        truth,starts,extent = set(),set(),[]
        for x,word in blocks:
            a = x
            for c in word:
                starts.add(x)
                truth.update([ID[x],arc(x,'PB'.index(c))])
                six_rows,after = six(x)
                extent.extend(six_rows)
                x = after['PB'.index(c)]
            assert a==x
        assert sorted(extent)==ALL and len(starts)==840
        part = {x for x in starts if x[5]=='7'}
        assert any(part==v for (n,_),v in lists.items() if n==names[t])
        # These are legal blocks with short circuits, so omit the short rule.
        yes = truth | {-j for j in range(1,4*len(EVEN)+1) if j not in truth}
        legal = [(k,row) for k,row in rules if k=='exact']
        assert all(sum(z in yes for z in row)==1 for _,row in legal)
        assert propagate(legal,sorted(truth))==yes
    print('Rang seven examples in separate blocks, including the five-case test with 30s allowed.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    lists = selections()
    local(lists)
    rules = list(conditions())
    assert Counter(k for k,r in rules)=={'exact':5880,'short':504}
    one_gap(lists,rules)
    examples(lists,rules)
