"""Compare literal omissions and equivalence under changes of names.

Use the usual start immediately before a calling position. Include the 160 tables
checked so far as well as all 184 lists allowed by the omission equations.
"""
from collections import Counter
from pathlib import Path
from back_calls import ALL, TWO, OTHER, WEEKS, CLASSES, omitted
from different_5002 import expanded, ordered, ring
from short_distance import extra_examples
from short_mixtures import LISTS, examples
from near_extent import reverse_short
from near_count_check import weeks_both_ways

HERE=Path(__file__).resolve().parents[1]
SWAP=str.maketrans('1234567','3215476')


def calculate():
    tables=examples()+extra_examples()
    assert len(set(tables))==160
    counts=Counter(m for m,n in tables)
    assert set(counts)=={m for m,n in examples()}
    assert set(m for m,n in weeks_both_ways())=={WEEKS,OTHER}
    assert len(counts)==22 and set(counts)<=set(LISTS)
    assert len(LISTS)==184
    all_sets=set()
    for m in LISTS:
        r=reverse_short(m)
        assert r in LISTS and r!=m and reverse_short(r)==m
        assert counts[m]==counts[r]
        lost=omitted(m)
        assert len(lost)==38 and TWO<=lost
        assert frozenset(lost) not in all_sets
        all_sets.add(frozenset(lost))
        assert {x.translate(SWAP) for x in lost}==omitted(r)
        assert [v for v in CLASSES.values() if 0<len(lost&v)<6]==[CLASSES['4567']]
        assert lost&CLASSES['4567']==TWO
    assert len(all_sets)==184
    assert reverse_short(WEEKS)==OTHER
    w,(original,back,early),files=expanded()
    before=omitted(WEEKS)
    assert before==ALL-set(original)
    assert omitted(OTHER)==ALL-set(back)
    assert before&omitted(OTHER)==TWO and not before.intersection(ALL-set(early))
    rowsets=[]
    for letters in (w,w[::-1]):
        changes=ordered(letters)
        for k in range(4):
            rows=ring(changes[-k:]+changes[:-k])
            assert len(set(rows))==5002 and rows[0]==rows[-1]
            rowsets.append(ALL-set(rows))
    assert rowsets==rowsets[:4]+rowsets[:4][::-1]
    assert len({frozenset(v) for v in rowsets})==4
    assert '1237546'.translate(SWAP)=='3216457' and '1237546' in before
    assert counts[WEEKS]==15
    assert Counter(len(before&omitted(m)) for m in counts)=={2:16,8:5,38:1}
    assert Counter(len(before&omitted(m)) for m,n in tables)=={2:96,8:49,38:15}
    print('Conventional and reversed',sorted(before&omitted(OTHER)))
    print('Moving 0 to 3 changes to the front',
          [len(before&v) for v in rowsets[:4]])
    print('Present',len(counts),'lists in',len(counts)//2,'pairs')
    print('Intersection sizes with Weeks',sorted(Counter(
          len(before&omitted(m)) for m in counts).items()))
    print('Among 184',sorted(Counter(len(before&omitted(m))for m in LISTS).items()))
    print('In each standard direction',counts[WEEKS])
    print('A and B',[(m,len(before&omitted(m)))for m,n in extra_examples()])
    pair=0
    header=['Pair','Omitted six labels','Count tables','Single block possible',
            'Also omitted by Weeks']+[f'Omission {i}' for i in range(1,39)]
    lines=['\t'.join(header)]
    for m in [WEEKS]+sorted(x for x in counts if x<reverse_short(x) and x not in (WEEKS,OTHER)):
        pair+=1
        for v in (m,reverse_short(m)):
            s=omitted(v)
            lines.append('\t'.join(map(str,[pair,' '.join(v),counts[v],
                'Yes' if v in (WEEKS,OTHER) else 'No',len(before&s),*sorted(s)])))
    assert pair==11 and len(lines)==23
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    path=HERE / 'data' / '5002-omission-lists.tsv'
    result=calculate()
    if parser.parse_args().write:
        path.write_text(result)
    assert path.read_text()==result
