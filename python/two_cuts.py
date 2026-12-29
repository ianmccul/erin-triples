"""Which open 391s can take the two singles at the former end rows?

The input lists the 250 pairs of circuits and their joins, from four_joins.py.
Ring each join from scratch and check all three possible outcomes.
"""
import csv
from collections import Counter
from functools import cache
from pathlib import Path

from peal_392 import apply, OPEN, ROUNDS

HERE = Path(__file__).resolve().parents[1]
SHORT = 'PBBBBPBPBPBBBBPP' * 2


@cache
def body(x):
    out = [x]
    for t in '31313':
        out.append(apply(out[-1], t))
    return out


def rows(word, start=ROUNDS):
    out = []
    for c in word:
        out.extend(body(start))
        if c == '-':
            assert len(out) == 5040
            return out
        start = apply(out[-1], {'B':'5','P':'7','S':'567'}[c])
    assert start == out[0]
    return out


def canonical(w):
    """Rotate to either single, in either direction."""
    a,b,end = w.split('S')
    assert not end
    return min(a+'S'+b, b+'S'+a, b[::-1]+'S'+a[::-1], a[::-1]+'S'+b[::-1])


def possibilities():
    with (HERE / 'data' / 'four-joins.tsv').open() as f:
        for r in csv.DictReader(f, delimiter='\t'):
            for p in r['391 joins'].split():
                a,b = SHORT,r['4848 letters']
                if p[0] == 'L':
                    a,b = b,a
                i,j = map(int,p[1:].split('/'))
                assert a[i-1] == b[j-1] == 'B'
                yield int(r['Pair']), p, a[i:]+a[:i-1]+'P'+b[j:]+b[:j-1]+'-'


def read_old():
    f = (HERE / 'callings' / 'open-5039-391.txt').read_text().splitlines()[5:19]
    return ''.join(w for line in f for w in line.split() if len(w)==10 and set(w)<=set('PB-'))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    used, good = set(), set()
    outcomes, classes = Counter(), Counter()
    previous, printed = read_old(), ''.join(OPEN.split())
    for k, p, w in possibilities():
        assert len(w)==840 and w.count('B')==391 and w not in used
        used.add(w)
        r = rows(w)
        assert len(set(r)) == len(r) == 5040 and r[-1]=='2143765'
        # Find the two changes, if present at six boundaries.
        cuts = {r[6*i-1]:i for i in range(1,840) if w[i-1]=='P'}
        a = cuts.get('1234657')
        b = cuts.get('1234765')
        if not a or not b:
            assert a is None and b is None
            outcomes['absent'] += 1
            continue
        assert r[6*a]=='2143567' and r[6*b]=='2143675'
        i,j = sorted([a,b])
        x,y,z = w[:i-1],w[i:j-1],w[j:-1]
        if a<b:
            peal = y+'S'+z[::-1]+'B'+x[::-1]+'S'
            assert peal.count('B')==392
            assert rows(peal,r[6*a]) == r[6*a:6*b]+r[6*b:][::-1]+r[:6*a][::-1]
            assert k not in good
            good.add(k)
            classes[canonical(peal)] += 1
            outcomes['peal'] += 1
        else:
            # The very same three connections, in two separate blocks.
            assert rows(y+'B', r[6*b]) == r[6*b:6*a]
            assert rows(x+'S'+z[::-1]+'S') == r[:6*b]+r[6*a:][::-1]
            outcomes['split'] += 1
        if w==printed:
            assert (k,p,a,b)==(123,'L52/9',25,675)
        if w==previous:
            assert (k,p,b,a)==(60,'S23/10',59,344)
            print('Earlier 391 gives blocks of',6*(a-b),'and',5040-6*(a-b))
    assert {previous,printed} <= used and len(used)==1520
    assert {w[:-1][::-1]+'-' for w in used} == used
    assert outcomes=={'peal':180,'split':820,'absent':520}
    with (HERE / 'data' / 'peals-392-393.tsv').open() as f:
        wanted = {canonical(r['Letters from rounds']) for r in csv.DictReader(f,delimiter='\t')
                  if r['Bobs']=='392' and r['Cuts on 391'].strip()}
    assert len(wanted)==90 and classes=={s:2 for s in wanted}
    print('Among',len(used),'open 391s',dict(outcomes))
    print(len(good),'pairs give a peal,',len(classes),'distinct up to renaming, rotation and reversal')


if __name__=='__main__':
    main()
