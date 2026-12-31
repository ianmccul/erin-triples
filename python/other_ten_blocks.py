"""Count 3,690s in the complete sets with the other ten pairings.

The hypotheses here are the three count columns 7, 27, 30 up to naming
and reversal. See the separate exclusions for the role of symmetry.
Use Python 3.10 or newer with assertions enabled.
"""
import csv
from collections import Counter
from itertools import permutations, product
from pathlib import Path

from pairing_drawings import (DATA, FIVE, IN, NAMES, NEXT, OUT, STARTS, TAILS,
                               act, build, pairs, ring)

RIM = {'1-2','2-6','3-6','3-4','1-4'}
BOBBED = '2153 2415 3452 3521 4352 4526 5124 5632 6125 6351 6435 6514'.split()
WORDS = DATA/'other-ten-3690.tsv'


def local(q,rows):
    src = [x for x in OUT[q] if x in rows]
    dst = [x for x in IN[q] if x in rows]
    assert len(src)==len(dst)
    choices = []
    for t in permutations(dst):
        if all(y in NEXT[x] for x,y in zip(src,t)):
            choices.append(dict(zip(src,t)))
    if len(src)==3:
        assert len(choices)==2 and all({x:NEXT[x][i] for x in src} in choices for i in (0,1))
    else:
        assert len(choices)==1
    return src,choices


def invariant(yes,bits):
    # Try just the settings of the switches that touch a given joint.
    control = {x:k for k,v in bits.items() for side in v for x in side}
    same = {}
    for q in IN:
        touching = {control[x] for x in IN[q]+OUT[q] if x in control}
        arcs = None
        for setting in product(*(bits[e] for e in sorted(touching))):
            _,ways = local(q,yes.union(*setting))
            for mapping in ways:
                part = set(mapping.items())
                arcs = part if arcs is None else arcs & part
        for x,y in arcs:
            assert x in yes and y in yes and x not in same
            same[x] = y
    assert len(set(same.values()))==len(same)
    return same


def circuits(arcs):
    """The forced part may have paths in addition to cycles."""
    seen = set()
    groups = []
    for x in arcs:
        if x in seen:
            continue
        a = x
        part = []
        while a in arcs and a not in seen:
            part.append(a)
            seen.add(a)
            a = arcs[a]
        if a==x:
            groups.append(part)
    return groups


def word(group,arcs):
    return ''.join('PB'[NEXT[x].index(arcs[x])] for x in group)


def first(w):
    return min(w[i:]+w[:i] for i in range(len(w)))


def unavoidable():
    for table,expect in [(7,{5:4,10:20}), (27,{5:24,57:4}), (30,{5:12,10:12,165:4})]:
        yes,_,_,_,bits = build(table)
        fixed = invariant(yes,bits)
        cc = circuits(fixed)
        assert Counter(map(len,cc))==expect
        for c in cc:
            if len(c)==5:
                assert word(c,fixed)=='BBBBB'
            if len(c)==10:
                assert first(word(c,fixed))==('BBPBP'*2 if table==7 else 'BBBPP'*2)
        print('Table',table,'compulsory blocks by length',dict(sorted(Counter(6*len(c) for c in cc).items())))
    for n in range(1,6):
        cycles = []
        for w in product('PB',repeat=n):
            x = NAMES
            for c in w:
                x = NEXT[x][c=='B']
            if x==NAMES:
                cycles.append(''.join(w))
        assert cycles==(['BBBBB'] if n==5 else [])


def chosen(yes,bits,take):
    return yes.union(*(v[k in take] for k,v in bits.items()))


def base(rows):
    out = {}
    triples = {}
    for q in IN:
        src,ways = local(q,rows)
        if len(src)==3:
            triples[q] = src
            out.update({x:NEXT[x][0] for x in src})
        else:
            out.update(ways[0])
    assert set(out)==set(out.values())==rows
    assert len(triples)==40
    return out,triples


def calls(out):
    return sum(y==NEXT[x][1] for x,y in out.items())


def print_calling(w):
    lines = [
        '3,690 Erin Triples',
        '251 bobs in 615 sixes',
        '',
        'Begin at rounds at a six boundary. Each letter calls one six.',
        'P = 3.1.3.1.3.7    B = 3.1.3.1.3.5',
        'Each line has 14 sixes except the last, which has 13.',
        'For the bob positions number the sixes afresh on each line.',
        '',
        'The first column starts from rounds. The second uses the',
        'same calls from 1234756 to go with the other 25 blocks.',
        'Both columns show the row AFTER the calls on the line.',
        '',
        '  1234567   1234756       Calls             Bobs',
    ]
    a,b = NAMES,'1234756'
    for i in range(0,len(w),14):
        s = w[i:i+14]
        for c in s:
            a,b = NEXT[a][c=='B'],NEXT[b][c=='B']
        here = '.'.join(str(j) for j,c in enumerate(s,1) if c=='B')
        lines.append(f'  {a}   {b}    {i//14+1:2d}  {s:<14}    {here}')
    assert (a,b)==(NAMES,'1234756')
    return '\n'.join(lines)+'\n'


def starting_points():
    yes,_,group,_,bits = build(7)
    assert len(bits)==10
    cheap = []
    freq = Counter()
    for setting in product((0,1),repeat=len(bits)):
        take = frozenset(k for k,i in zip(bits,setting) if i)
        out,triples = base(chosen(yes,bits,take))
        cc = circuits(out)
        assert sum(len(c)==5 for c in cc)==4
        n,b = len(cc),calls(out)
        freq[n] += 1
        assert b==360+6*len(take^RIM)
        if b==360:
            cheap.append((take,out,triples))
    assert freq=={48:36,50:120,52:220,54:260,56:212,58:120,60:45,62:10,64:1}
    (take,out,triples), = cheap
    assert take==RIM and len(circuits(out))==48
    print('All 1,024 drawings, with plains at every Q-set',dict(sorted(freq.items())))
    return group,out,triples


def extra_thirties(out,triples):
    """A 30 uses five bobs. It must include a newly bobbed Q-set."""
    home = {x:q for q,src in triples.items() for x in src}
    answer = {}
    for x in home:
        z = five(x)
        if all(y in home or out.get(y)==NEXT[y][1] for y in z):
            answer[min(z)] = frozenset(home[y] for y in z if y in home)
    assert len(answer)==20 and all(len(v)==2 for v in answer.values())
    return answer


def five(x):
    c = []
    for _ in range(5):
        c.append(x)
        x = NEXT[x][1]
    assert x==c[0]
    return c


def change(out,triples,take):
    new = out.copy()
    for q in take:
        for x in triples[q]:
            new[x] = NEXT[x][1]
    assert set(new)==set(new.values())==set(out)
    return new


def joins(vertices,edges):
    """Count ways to join the remaining components three at a time.

    If v is the chosen vertex, some edge through v must occur. Branch on
    the first such edge in list order. Keep distinct choices with equal
    images as separate entries. No edge containing two vertices already
    connected can be used.
    """
    if len(vertices)==1:
        return 1
    incident = {v:[] for v in sorted(vertices)}
    for i,e in enumerate(edges):
        for v in e:
            incident[v].append(i)
    answer = 0
    skip = set()
    for i in min(incident.values(),key=len):
        now = edges[i]
        skip.add(i)
        v = min(now)
        new = [e if e.isdisjoint(now) else (e-now)|{v}
               for j,e in enumerate(edges) if j not in skip and len(e&now)<2]
        answer += joins(vertices-(now-{v}),new)
    return answer


def count_one(x,initial,out,triples):
    updated = change(out,triples,initial)
    cc = circuits(updated)
    owner = {a:j for j,c in enumerate(cc) for a in c}
    assert len(cc)==46 and set(cc[owner[x]])==set(five(x))
    forced = {i for i,c in enumerate(cc)
              if not any(updated[a]==NEXT[a][0] and NEXT[a][0][:4] in triples for a in c)}
    assert len(forced)==25 and sum(len(cc[i]) for i in forced)==225
    edges = []
    for q,src in sorted(triples.items()):
        if q in initial:
            continue
        vertices = frozenset(owner[a] for a in src)
        if len(vertices)==3:
            edges.append(vertices)
    live = set(range(len(cc)))-forced
    assert len(live)==21 and len(edges)==37 and set().union(*edges)==live
    answer = joins(live,edges)
    assert answer==27292
    return answer


def symmetry(rows,group,candidates):
    def last(x):
        return ring(x)[0][-1]
    # A second way to write down the same long calling must carry
    # at least 615 starts into this set. Count every possible overlap.
    for reverse in (False,True):
        source = {last(x) for x in rows} if reverse else rows
        counts = Counter()
        best = set()
        for h in (sorted(set(''.join(v) for v in permutations(NAMES))-set(STARTS))
                  if reverse else STARTS):
            perm = str.maketrans(NAMES,h)
            n = sum(x.translate(perm) in rows for x in source)
            counts[n] += 1
            if n==840:
                best.add(h)
        assert max(set(counts)-{840})==564 and len(best)==10
        if reverse:
            flip = min(best)
        else:
            assert best==group
    classes = []
    for x in sorted(candidates):
        if any(x in orbit for orbit in classes):
            continue
        orbit = {min(five(act(x,h))) for h in group}
        assert len(orbit)==10 and orbit<=set(candidates)
        classes.append(orbit)
    assert len(classes)==2
    assert classes[1]=={min(five(act(last(x),flip))) for x in classes[0]}
    return classes


def example(out,triples):
    actual = change(out,triples,BOBBED)
    with WORDS.open() as f:
        blocks = list(csv.DictReader(f,delimiter='\t'))
    assert len(blocks)==26
    assert Counter(len(r['Calls']) for r in blocks)=={5:5,10:20,615:1}
    assert len(BOBBED)==12 and calls(actual)==396
    extent = []
    written = {}
    for row in blocks:
        x,w = row['Start'],row['Calls']
        assert len(w)*6==int(row['Changes']) and w.count('B')==int(row['Bobs'])
        for c in w:
            rows,after = ring(x)
            extent.extend(rows)
            assert x not in written
            written[x] = after['PB'.index(c)]
            x = written[x]
        assert x==row['Start']
    assert written==actual and sorted(extent)==sorted(''.join(v) for v in permutations(NAMES))
    long = blocks[0]
    assert long['Start']=='1234756' and int(long['Bobs'])==251
    assert print_calling(long['Calls'])==(DATA.parent/'callings'/'3690-251.txt').read_text()
    rows,x = [],NAMES
    for c in long['Calls']:
        chunk,after = ring(x)
        rows.extend(chunk)
        x = after['PB'.index(c)]
    assert x==NAMES and len(set(rows))==len(rows)==3690
    print('Rang all 26 blocks and the 251-bob 3,690 from rounds.')


def main():
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    unavoidable()
    group,out,triples = starting_points()
    example(out,triples)
    extras = extra_thirties(out,triples)
    classes = symmetry(set(out),group,extras)
    assert extras['1235647']=={'5623','6351'} and extras['1264573']=={'2415','4526'}
    assert {min(orbit) for orbit in classes}=={'1235647','1264573'}
    total = 0
    for orbit in classes:
        x = min(orbit)
        n = count_one(x,extras[x],out,triples)
        print('Extra 30 from',x,'choices of ten joins',n)
        total += len(orbit)*n
    assert total==545840
    print('Settings',total,'up to rotation',total//10,'and reversal',total//20)
    print('Different 251-bob words from rounds',total*615//10)


if __name__=='__main__':
    main()
