"""All two-single peals on the table of the open 391. See two-singles.md.

Build count_peals.cpp first. Run with --solver PATH, or use --write
to write the two TSVs. Assertions are part of the check.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
import subprocess
from tempfile import TemporaryFile

from check_kinds import BELLS, DST, EVEN, NEXT, SRC, switches
from check_394 import all_sets
from fifths import end, single
from peal_392 import calling, ring
from two_blocks import stabilizer

ROOT = Path(__file__).resolve().parents[1]


def cross(x):
    """Exchange 5ths and 7ths across 6ths, never a permitted call."""
    r = end(x)
    return single(r)[:4] + r[4:][::-1]


def bijections(left, right):
    assert len(left) == len(right)
    return [dict(zip(left, v)) for v in permutations(right)
            if all(t in NEXT[x] for x, t in zip(left, v))]


def table():
    (_, rows), _ = calling()
    sample = set(rows[::6])
    assert sample <= EVEN and len(sample) == 840
    n = Counter(x[:4] for x in sample)
    assert n == Counter(NEXT[x][0][:4] for x in sample)
    g = {}
    for q in sorted(n):
        left, right = sample & SRC[q], sample & DST[q]
        ways = bijections(left, right)
        assert len(ways) == (2 if n[q] == 3 else 1)
        if n[q] == 3:
            assert {x:NEXT[x][0] for x in left} in ways
            assert {x:NEXT[x][1] for x in left} in ways
            g.update({x:NEXT[x][0] for x in left})
        else:
            g.update(ways[0])
    routing = {x[3:]:t[3:] for x,t in g.items()}
    moves, union, changes = switches(sample, routing)
    group = stabilizer(sample, moves, union)
    assert len(group) == len(changes)-len(moves) == 20 and len(moves) == 10
    fixed = sample - set().union(*(a for a,b in moves))
    assert len(fixed) == 800 and len(union) == 880

    # Independent cube enumeration. Its convention is odd starts. Even
    # allowing a single bad singleton, exactly these choices are possible.
    swap = str.maketrans('12', '21')
    old = all_sets(Counter(x.translate(swap)[:4] for x in sample))
    settings = set()
    for mask in range(1024):
        s = sample
        for j,(a,b) in enumerate(moves):
            if mask>>j & 1:
                s = s-a | b
        settings.add(frozenset(x.translate(swap) for x in s))
    assert len(settings) == 1024 and settings == old
    return sample, n, union, fixed, moves, group


def candidates(union, fixed, n):
    for x in sorted(union):
        y = end(single(end(x)))
        if x >= y or y not in union:
            continue
        for p, step in ((5, lambda r: NEXT[r][1]), (6, cross), (7, lambda r: NEXT[r][0])):
            t, u = step(x), step(y)
            if not {t,u} <= union:
                continue
            assert u == single(t)
            forced = {}
            for source, dest in [(x,t), (y,u)]:
                q = dest[:4]
                left, right = union & SRC[q], union & DST[q]
                assert (left | right) <= fixed
                assert len(left) == len(right) == n[q]
                ways = bijections(left - {source}, right - {dest})
                if not ways:
                    break
                only, = ways
                forced.update(only)
            else:
                yield p, (x,y,t,u), forced


def representatives(n, union, fixed, group):
    # Odd renamings interchange the two ends of each six. The set of
    # four incident sixes determines the two singles with their place p.
    opts = list(candidates(union, fixed, n))
    keys = {(p, frozenset(cut)) for p,cut,_ in opts}
    assert len(keys) == len(opts) == 100
    taken = set()
    reps = []
    for p, cut, forced in opts:
        if (p, frozenset(cut)) in taken:
            continue
        orbit = set()
        for name in group:
            tr = str.maketrans(BELLS, name)
            new = frozenset((r if name in EVEN else end(r)).translate(tr) for r in cut)
            orbit.add((p,new))
        assert len(orbit) == 20 and orbit <= keys and not taken & orbit
        taken |= orbit
        reps.append((p,cut,forced))
    assert taken == keys and [p for p,*_ in reps] == [6,6,6,7,7]
    assert reps[1][1][2:] == ('2143567', BELLS)
    return reps


def setup(s, n):
    """Forced transitions and the full Q-sets before removing the two singles."""
    targets = defaultdict(set)
    sources = defaultdict(set)
    for x in s:
        targets[x[:4]].add(x)
        sources[NEXT[x][0][:4]].add(x)
    assert targets.keys() == sources.keys() == n.keys()
    forced, full = {}, {}
    for q in sorted(n):
        a, b = sources[q], targets[q]
        assert len(a) == len(b) == n[q]
        if n[q] == 3:
            full[q] = sorted(a)
        else:
            options, = bijections(a,b)
            forced.update(options)
    return forced, full


def chains(s, basic, rep):
    p, (x,y,t,u), patch = rep
    forced, full = basic
    g = forced | patch
    g.pop(x, None)
    g.pop(y, None)
    free = [r for q,v in full.items() if q not in {t[:4],u[:4]} for r in v]
    assert len(free) in (57,60)
    assert set(g) == s - set(free) - {x,y}
    assert len(g) == len(set(g.values()))
    assert {t,u}.isdisjoint(g.values())
    marks = {}
    if p == 6 and len(free) == 60:
        assert len(patch) == 2
        for r,z in patch.items():
            marks[r] = 1 if z[:4] == t[:4] else 2
        assert set(marks.values()) == {1,2}

    # Stop at a free source or a loose end. Each run includes its last six.
    where = {v:(k,1,0) for k,v in enumerate(free+[x,y])}
    for v in g:
        path, seen = [], set()
        while v not in where:
            if v in seen:
                loop = path[path.index(v):]
                assert len(loop) == 5 and all(g[r] == NEXT[r][1] for r in loop)
                return None
            seen.add(v)
            path.append(v)
            v = g[v]
        dest, length, code = where[v]
        for w in reversed(path):
            length += 1
            code |= marks.get(w,0)
            where[w] = dest, length, code
    assert len(where) == 840
    cost = sum(z == NEXT[r][1] for r,z in g.items())
    data = [cost, len(free)//3]
    for v in [t,u] + [z for r in free for z in NEXT[r]]:
        data.extend(where[v])
    return data, g, free


def lower_bound(items, reps):
    """Short argument for 392, independent of counting the peals."""
    sample,n,union,fixed,moves,group = items
    u = 'PBBBBPBPBPBBBBP'
    def walk(r, word):
        chain = [r]
        for c in word:
            chain.append(NEXT[chain[-1]]['PB'.index(c)])
        return chain
    small = {}
    for r in sorted(fixed):
        path = walk(r,(u+'P')*2)
        if set(path) <= fixed and r < path[16]:
            assert path[32] == r
            small[r] = path[:32]
    assert len(small) == 10 and len(set().union(*map(set,small.values()))) == 320
    exits = [seq[i] for seq in small.values() for i in (15,31)]
    assert {NEXT[x][0][:4] for x in exits} == {q for q in n if n[q]==3}
    required = {}
    for a in small.values():
        for j,r in enumerate(a):
            if j not in (15,31):
                required[r] = a[j+1]
    p,(x,y,t,v),patch = reps[1]
    assert p == 6 and (t,v) == ('2143567',BELLS)
    altered = {x,y}|set(patch)
    assert altered == {'1327456','1326475','2417356','2415367'}
    assert altered & required.keys() == {'2417356'}
    assert required['2417356'] == '1234756'
    assert not altered.intersection(exits)

    # At the cheapest all-plain-Q setting all possible Q switches stay
    # inside two halves. The four cuts touch just one six in one half.
    s = sample
    for a,b in moves:
        h,_ = setup(sample-a|b,n)
        if sum(NEXT[r][1]==z for r,z in h.items()) == 360:
            s = sample-a|b
    g,free = setup(s,n)
    assert sum(NEXT[r][1]==z for r,z in g.items()) == 360
    graph = {r:set() for r in s}
    for r in s:
        for z in ([g[r]] if r in g else NEXT[r]):
            graph[r].add(z)
            graph[z].add(r)
    by = {}
    for r in sorted(s):
        if r in by:
            continue
        by[r] = r
        work = [r]
        for x0 in work:
            for y0 in graph[x0]:
                if y0 not in by:
                    work.append(y0)
                    by[y0] = r
    assert Counter(by.values()) == {BELLS:420,'1234756':420}
    assert {r for r in altered if by[r]=='1234756'} == {'2417356'}
    plain = g | {r:NEXT[r][0] for q in free for r in free[q]}
    cycles = Counter()
    while plain:
        r = z = min(plain)
        cycles[by[r]] += 1
        while z in plain:
            z = plain.pop(z)
        assert z == r
    assert cycles == {BELLS:10,'1234756':10}
    print('Only one of ten 192s touched. At cost 360 one half has only one cut.')
    return required


def emit(f, items):
    sample, n, union, fixed, moves, group = items
    reps = representatives(n, union, fixed, group)
    for j,(p,(x,y,t,u),_) in enumerate(reps,1):
        print('Case',j,'same place',p,'at',end(x),end(y),'and',t,u)
    live, costs = Counter(), Counter()
    required = lower_bound(items, reps)
    for k in range(1024):
        s = sample
        for i,(a,b) in enumerate(moves):
            if k>>i & 1:
                s = s-a | b
        ordinary = setup(s,n)
        cuts = {'1327456':'2143675', '1326475':'2143567',
                '2417356':'1234756', '2415367':'1234567'}
        assert cuts.items() <= ordinary[0].items()
        assert required.items() <= ordinary[0].items()
        price = sum(NEXT[r][1]==z for r,z in ordinary[0].items())
        costs[price] += 1
        for j,rep in enumerate(reps,1):
            z = chains(s,ordinary,rep)
            if z is not None:
                assert z[0][0] == price - int(j == 2)
                live[j] += 1
                print(j,k,*z[0],file=f)
    from math import comb
    assert costs == {360+6*i:comb(10,i) for i in range(11)}
    assert live == {2:1024, 4:1024, 5:1024}
    print('Fillings with no forced separate 30', live)
    return reps


def canonical(w):
    """Begin just after either single and allow reversal."""
    assert len(w) == 840 and w[-1] == 'S' and w.count('S') == 2
    a,b,_ = w.split('S')
    words = {x+'S'+y+'S' for x,y in [(a,b),(b,a),(a[::-1],b[::-1]),(b[::-1],a[::-1])]}
    assert len(words) == 4
    return min(words)


def path(g, start):
    used = []
    x = start
    while x in g:
        used.append(x)
        x = g[x]
        assert len(used) <= 839
    return used + [x], ''.join('PB'[NEXT[v].index(g[v])] for v in used)


def reconstruct(s, basic, rep, mask, marks):
    """Rebuild the word from the switches. Also test both contact repairs."""
    p, (x,y,t,u), patch = rep
    data, g, free = chains(s,basic,rep)
    assert mask < 1 << data[1] and len(free) == 3*data[1]
    for i,r in enumerate(free):
        g[r] = NEXT[r][(mask>>(i//3))&1]
    a, left = path(g,t)
    b, right = path(g,u)
    assert a[-1] == x and b[-1] == y
    assert len(a)+len(b) == len(set(a+b)) == 840
    word = left+'S'+right[::-1]+'S'
    assert word.count('B') == (392 if p == 6 else 393) and mask.bit_count() == 9
    rows = ring(word)
    tr = str.maketrans(t,BELLS)
    assert rows[:-1:6] == [v.translate(tr) for v in a + [end(v) for v in b[::-1]]]
    assert rows[6*len(a)-1] == end(x).translate(tr)
    assert rows[-2] == u.translate(tr)

    other = ''
    if p == 6:
        assert u == BELLS and len(patch) == 2
        assert set(patch) == {'1326475','2415367'}
        assert marks == int('1326475' in a)+2*int('2415367' in a)
        # Restoring the two ordinary calls at one joint gives an open
        # extent exactly when the surviving call is on the other path.
        for bit, start, r, z in [(1,u,x,'1326475'),(2,t,y,'2415367')]:
            repair = g | {r:basic[0][r], z:basic[0][z]}
            used, v = path(repair,start)
            assert (len(used) == 840) == bool((marks^1)&bit)
            if len(used) == 840:
                assert bit == 1 and v.count('B') == 391
                old = ring(v+'-')
                j = old.index('2143567')//6
                i = (old.index('1234765')+1)//6
                assert j < i and v[i-1] == v[j-1] == 'P'
                assert v[j:i-1]+'S'+v[i:][::-1]+'B'+v[:j-1][::-1]+'S' == word
                other = f'{j} {i}'
        # Put all four ordinary calls back. Count the circuits directly.
        ordinary = g | {v:basic[0][v] for v in set(patch) | {x,y}}
    else:
        assert marks == 0
        ordinary = g | {x:t,y:u}
    assert set(ordinary.values()) == s
    assert sum(NEXT[v][1]==z for v,z in ordinary.items()) == 393
    sizes = []
    while ordinary:
        start = k = next(iter(ordinary))
        size = 0
        while k in ordinary:
            k = ordinary.pop(k)
            size += 6
        assert k == start
        sizes.append(size)
    if p == 7 or other:
        assert sorted(sizes) == [192,4848]
    else:
        assert len(sizes) == 4 and 192 in sizes and 1290 in sizes
    return word, other


def results(lines, items, reps):
    sample, n, _, _, moves, _ = items
    total, gap = Counter(), Counter()
    cheap = {}
    seen = set()
    for line in lines:
        tag, *w = line.split()
        if tag == 'end':
            break
        if tag == 'by_calls':
            j,b,q,*v = map(int,w)
            assert j in {2,4,5} and len(v) == 4 and sum(v) > 0
            assert b%3 == (2 if j == 2 else 0)
            assert not sum(v[1:]) or j == 2
            for m,value in enumerate(v):
                total[j,b,q,m] += value
        elif tag == 'by_gap':
            j,b,d,v = map(int,w)
            assert j in {2,4,5} and v > 0 and 1 <= d <= 420
            gap[j,b,d] += v
        else:
            assert tag == 'word'
            j,k,mask,marks = map(int,w)
            assert j in {2,4,5} and 0 <= k < 1024
            s = sample
            for i,(a,b) in enumerate(moves):
                if k>>i & 1:
                    s = s-a | b
            word, other = reconstruct(s,setup(s,n),reps[j-1],mask,marks)
            key = canonical(word)
            assert key not in seen
            seen.add(key)
            cheap[j,word] = other
    else:
        raise ValueError('missing last line')
    assert not any(x.strip() for x in lines)
    assert Counter(j for j,w in cheap) == {2:110,4:200,5:200}
    assert sum(bool(v) for v in cheap.values()) == 90
    _, printed = calling()
    assert cheap[2,printed[0]] == '25 675'
    tally = Counter()
    head = ['Case','Same place','Bobs','Fully bobbed Q-sets','Peals',
            'Open with one bob fewer only','Open with two bobs more only',
            'Both repairs','Neither repair']
    tsv = ['\t'.join(head)]
    for j in (2,4,5):
        p = reps[j-1][0]
        joint = Counter()
        for b,q in sorted({(b,q) for z,b,q,i in total if z == j}):
            a,c,d,e = [total[j,b,q,i] for i in range(4)]
            count = a+c+d+e
            joint[b] += count
            fields = (a,e,d,c) if p == 6 else ('','','','')
            tsv.append('\t'.join(map(str,(j,p,b,q,count,*fields))))
        by_length = Counter()
        for (h,b,d),k in gap.items():
            if h == j:
                by_length[b] += k
        assert joint == by_length
        tally[j] = sum(joint.values())
        print('Case', j, tally[j], 'peals, bobs', min(joint), 'to', max(joint))
        assert min(joint) == (392 if j == 2 else 393)
        assert joint[min(joint)] == sum(z == j for z,w in cheap)
    assert tally == {2:5592660,4:2267190,5:2164092}
    assert sum(tally.values()) == 10023942
    print(sum(tally.values()), 'peals up to renaming, rotation and reversal')
    print('Individually rung', len(cheap), 'minimum examples')
    words = ['Case\tBobs\tFirst single at six\tSecond single at six\tCuts on 391\tLetters from rounds']
    for j,w in sorted(cheap):
        words.append('\t'.join(map(str,(j,w.count('B'),w.index('S')+1,840,cheap[j,w],w))))
    return {'peals-by-bobs.tsv':tsv, 'peals-392-393.tsv':words}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--solver', type=Path, required=True)
    ap.add_argument('--write',action='store_true')
    args = ap.parse_args()
    items = table()
    with TemporaryFile(mode='w+') as f:
        reps = emit(f, items)
        f.seek(0)
        out = subprocess.run([args.solver.resolve(strict=True)], stdin=f, text=True,
                             stdout=subprocess.PIPE, check=True).stdout
    for name,values in results(iter(out.splitlines()),items,reps).items():
        text = '\n'.join(values)+'\n'
        if args.write:
            (ROOT / 'data' / name).write_text(text)
        if (ROOT / 'data' / name).exists():
            assert (ROOT / 'data' / name).read_text() == text


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
