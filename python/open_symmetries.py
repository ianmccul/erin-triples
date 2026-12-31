"""Count the known 5,039s by symmetries, with a separate check of each drawing.

Python 3.10+, standard library. Use --solver with cpp/open_symmetries.cpp.
"""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import subprocess

from ten_lines import after, exchanges, maps, match, names, orbits, originals, starts

ROOT = Path(__file__).resolve().parent.parent
BOBS = list(range(391,479,3))


def compress(s):
    follow, triples, price = match(s)
    by_joint = defaultdict(list)
    for x in sorted(s):
        p,b = after(x,False)
        assert p[:4] == b[:4]
        by_joint[p[:4]].append(x)
    assert len(triples) == 20
    assert all(follow[x] == after(x,False)[0] for t in triples.values() for x in t)
    src = [x for q in sorted(triples) for x in triples[q]]
    index = {x:j for j,x in enumerate(src)}
    slot = index.copy()
    steps = []
    for last in (0,1):
        seen = set()
        step = []
        for x in src:
            y = after(x,False)[last]
            path = []
            while y not in index:
                assert y not in seen
                seen.add(y)
                path.append(y)
                y = follow[y]
            step.append(index[y])
            for r in path:
                assert slot.setdefault(r, index[y]) == index[y]
        assert len(seen) == 780 and set(slot) == s and sorted(step) == list(range(60))
        steps.append(step)
    # Test both crossed links at a double. There has to be one legal
    # link, the other being the gap. Store its effect on the bob count.
    pairs = []
    heads = set()
    for t in by_joint.values():
        if len(t) != 2:
            continue
        x,y = t
        if slot[x] == slot[y]:
            continue
        choices = []
        for u,v in [(x,y),(y,x)]:
            if follow[v] in after(u,False):
                choices.append((follow[u],after(u,False).index(follow[v])))
        if not choices:
            continue
        (head, cost), = choices
        assert head not in heads
        heads.add(head)
        cost -= sum(after(u,False).index(follow[u]) for u in t)
        assert cost in (-2,1)
        pairs.append((slot[x],slot[y],cost))
    assert len(pairs) == 140
    for t in triples.values():
        for x,y in combinations(t,2):
            first, = [follow[u] for u,v in ((x,y),(y,x)) if follow[v] in after(u,False)]
            assert first not in heads
            heads.add(first)
    assert len(heads) == 200
    lines = [[price], *steps, [len(pairs)], *pairs]
    return '\n'.join(' '.join(map(str, l)) for l in lines)+'\n'


def encode():
    base = originals()
    moves = exchanges(base)
    actions = maps(base,moves)
    # The first ten actions preserve direction. The others reverse the sixes.
    shapes = list(orbits(actions))
    assert len(shapes) == 72
    check_shapes(shapes, actions)
    info = []
    text = '72\n'
    for k, drawings in enumerate(shapes):
        d = drawings[0]
        fixed = [i for i,a in enumerate(actions) if {a[y] for y in d} == d]
        even = sum(i < 10 for i in fixed)
        assert even in (1,2,10) and len(fixed)*len(drawings) == 20
        info.append((k,names(d),even,len(fixed),len(drawings)))
        text += compress(starts(base,moves,d))
    return info,text


def summary(info, records):
    out = []
    stats = defaultdict(Counter)
    header = ['Shape', 'Lines', 'Even', 'All', 'Drawings', 'Pairs on one drawing',
              'Cuts on one drawing', 'Sets from rounds', 'Words', 'Min per set',
              'Max per set', *map(str,BOBS)]
    weighted_pairs = 0
    for (k,d,e,f,m),line in zip(info,records,strict=True):
        i,pairs,*row = map(int,line.split())
        assert k == i and len(row) == 200+len(BOBS)
        cuts = [x for x in row[:200] if x]
        counts = row[200:]
        assert sum(cuts) == sum(counts) and bool(cuts) == bool(k)
        assert 0 <= pairs <= 2**20 and all(0 < n <= pairs for n in cuts)
        assert all(n >= 0 and n*m%10 == 0 for n in counts) and len(cuts)*m%10 == 0
        weighted_pairs += pairs*m
        words = [n*m//10 for n in counts]
        lo = min(cuts,default=0)
        hi = max(cuts,default=0)
        sets = len(cuts)*m//10
        out.append([k,d,e,f,m,pairs,len(cuts),sets,sum(words),lo,hi,*words])
        if k:
            r = stats[e,f]
            r['shapes'] += 1
            r['drawings'] += m
            r['sets'] += sets
            r['words'] += sum(words)
            for b,n in zip(BOBS,words):
                if n:
                    r[b] += n
    assert weighted_pairs == 37655176
    assert min(r[9] for r in out[1:]) == 4 and max(r[10] for r in out) == 22544
    total = sum(stats.values(),Counter())
    assert (total['shapes'],total['drawings'],total['sets'],total['words']) == (71,1023,20378,97374548)
    data = '\n'.join('\t'.join(map(str,x)) for x in [header,*out])+'\n'
    return stats,data,out


def check_shapes(shapes, actions):
    index = {g:i for i,v in enumerate(shapes) for g in v}
    a = set('12 13 14 16'.split())
    b = set('26 46 34 23'.split())
    c = set('24 36'.split())
    rim = set('12 26 36 34 14'.split())
    star = (a|b|c) - rim
    examples = [c,a,b,rim,a|c,b|c,a|b,a|b|c]
    ids = [5,14,22,43,48,49,69,71]
    assert all(index[frozenset(g)] == k for g,k in zip(examples,ids))
    assert index[frozenset(star)] == 43
    # Check the order-four action fixing 1 and stepping round the star.
    tr = str.maketrans('2643','6432')
    for lines in (a,b,c):
        q = min(lines)
        orbit = set()
        for _ in range(4):
            orbit.add(q)
            q = ''.join(sorted(q.translate(tr)))
        assert orbit == lines
    assert [i for i,v in enumerate(shapes) if i and len(actions)//len(v) >= 3] == ids


def compare(stats,out):
    def read(name):
        with (ROOT/'data'/name).open() as f:
            return list(csv.DictReader(f, delimiter='\t'))
    total = sum(stats.values(),Counter())
    earlier = read('5039-qsets.tsv')
    assert {int(r['Bobs']):int(r['All']) for r in earlier
            if r['Bobs'].isdigit()} == {b:total[b] for b in BOBS}
    per_line = read('ten-line-counts.tsv')
    for r in per_line:
        selected = [q for q in out if len(q[1].split()) == int(r['Lines'])]
        assert len(selected) == int(r['Shapes']) and sum(q[8] for q in selected) == int(r['5039'])
        prices = [sum(q[i] for q in selected) for i in range(11,41)]
        assert next(n for n in prices if n) == int(r['5039 at minimum'])
    print('Even  All  Shapes  Drawings  From rounds       Words   Fewest')
    for (e,f), r in sorted(stats.items()):
        print(f"{e:4} {f:4} {r['shapes']:7} {r['drawings']:9} {r['sets']:12,} {r['words']:11,} {min(b for b in BOBS if r[b]):8}")
    for i,figures in [(1,(656,4156428,397,1376)), (0,(56,280576,415,736))]:
        q = sum((s for k,s in stats.items() if k[i]>=3),Counter())
        cost = min(b for b in BOBS if q[b])
        assert (q['sets'],q['words'],cost,q[cost]) == figures
        print('At least three', 'including reversal' if i else 'without reversal',
              f"{q['words']:,} words on {q['sets']} sets, {q[cost]:,} with {cost} bobs")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solver',type=Path)
    a = p.parse_args()
    if not __debug__:
        p.error('Use Python with assertions enabled')
    info,text = encode()
    folder = ROOT/'data'
    records = (folder/'5039-shapes.txt').read_text().splitlines()
    if a.solver:
        check = subprocess.run([str(a.solver.resolve())], input=text, text=True,
                               capture_output=True, check=True)
        assert check.stdout.splitlines() == records
        print('Recomputed all 72 drawings, 200 possible gaps in each.')
    stats,tab,out = summary(info,records)
    assert tab == (folder/'5039-shapes.tsv').read_text()
    compare(stats,out)


if __name__ == '__main__':
    main()
