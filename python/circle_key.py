"""Find the common sixty without first choosing Wren's bell names.

Give one even start of a six per row, separated by whitespace. The input
may be 120 starts for one bell in sixths or all 840 even starts. No join
or truth test is made on the user's rows. Python 3.10+, standard library.
"""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
from pathlib import Path

from combined_marks import ALL, BELLS, COMMON, FIVE, SIX, even, pair
from common_sixty import QUESTIONS, TURNS, examples, position
from five_questions import chart

WREN = frozenset(FIVE)


def matching(text):
    x,y,z = text[:2],text[2:4],text[4:]
    return ' '.join(sorted(pair(*q) for q in (x,y,z)))


def alternate(row):
    a,b,c,d,e,_,g = row
    return frozenset([matching(a+b+c+d+e+g), matching(b+c+d+e+g+a)])


def mark_name(name, t):
    if len(name) == 1 or name == 'None' or name.startswith('Bell '):
        return name.translate(t)
    return matching(name.replace(' ','').translate(t))


def translate(system,t):
    return frozenset(mark_name(p,t) for p in system)


def labels(system):
    return ' / '.join(sorted(system))


@lru_cache(maxsize=None)
def colours(bell):
    rest = BELLS.replace(bell,'')
    pairings = {matching(''.join(t)) for t in permutations(rest)}
    assert len(pairings) == 15
    systems = [frozenset(s) for s in combinations(sorted(pairings),5)
               if len({p for m in s for p in m.split()}) == 15]
    assert len(systems) == 6
    assert all(len(x&y) == 1 for x,y in combinations(systems,2))
    which = {}
    for s in systems:
        for x,y in combinations(s,2):
            assert not set(x.split()) & set(y.split())
            k = frozenset([x,y])
            assert k not in which
            which[k] = s
    assert len(which) == 60
    result = {x:which[alternate(x)] for x in ALL if x[5] == bell and even(x)}
    assert len(result) == 360 and set(Counter(result.values()).values()) == {60}
    return result


@lru_cache(maxsize=None)
def normalization(bell):
    # Least even change of names taking a given system and bell to Wren's.
    # The inverse maps the original key back to the given names.
    answer = {}
    for s in ALL:
        if s[int(bell)-1] != '7' or not even(s):
            continue
        inverse = str.maketrans(s, BELLS)
        w = translate(WREN, inverse)
        answer.setdefault(w, s)
    assert set(answer) == set(colours(bell).values())
    return answer


def verify(chart22):
    colour = colours('7')
    systems = set(colour.values())
    assert {x for x in colour if colour[x] == WREN} == COMMON
    by_back = defaultdict(set)
    for row,side in colour.items():
        by_back[row[3:]].add(side)
    assert len(by_back) == 120 and all(len(s)==3 for s in by_back.values())
    triples = Counter(frozenset(s) for s in by_back.values())
    assert len(triples) == 20 and set(triples.values()) == {6}
    for u,v in combinations(systems,2):
        assert sum(1 for s in by_back.values() if {u,v} <= s) == 24
    H = [str.maketrans(SIX, ''.join(p)) for p in permutations(SIX) if even(p)]
    H = [t for t in H if translate(WREN,t) == WREN]
    assert len(H) == 60
    for mark in (*SIX, *WREN):
        fixed = [t for t in H if mark_name(mark,t) == mark]
        others = {s for s in systems-{WREN} if mark not in s}
        assert len(others) == (5 if mark in SIX else 4)
        assert {translate(next(iter(others)),t) for t in fixed} == others
    for x in QUESTIONS:
        for i,y in enumerate(TURNS[x]):
            p, = WREN & colour[y]
            assert 'acdeg'[position(x,p)] == 'cad'[i]
    hands = Counter()
    for code,(mark,tables,starts) in sorted(chart22.items()):
        counts = Counter(colour[x] for x in starts)
        assert counts[WREN] == 60
        for s in systems-{WREN}:
            if mark == 'None' or mark.startswith('Bell '):
                assert counts[s] == 12
            else:
                assert counts[s] == (0 if mark in s else 15)
        hands[tuple(sorted((counts[s] for s in systems),reverse=True))] += 1
    assert hands == {(60,12,12,12,12,12):7,(60,15,15,15,15,0):15}
    for b in BELLS:
        c = colours(b)
        all_lists = set()
        for w,s in normalization(b).items():
            t = str.maketrans(s,BELLS)
            assert {x.translate(t) for x in COMMON} == {x for x in c if c[x]==w}
            for mark,tables,starts in chart22.values():
                part = frozenset(x.translate(t) for x in starts)
                assert len(part) == 120 and len({x[3:] for x in part}) == 120
                assert Counter(c[x] for x in part)[w] == 60
                assert part not in all_lists
                all_lists.add(part)
        assert len(all_lists) == 132
    print('Six systems, 60 starts apiece. Each pair shares 24 back fours.')
    print('The 22 lists have scores 60 12 12 12 12 12 (7) or 60 15 15 15 15 0 (15).')


def classify(part, b, chart22):
    c = colours(b)
    counts = Counter(c[x] for x in part)
    print('Bell in sixths',b)
    print('Scores', *sorted((counts[s] for s in set(c.values())),reverse=True))
    if 60 not in counts.values():
        print('No complete common sixty.')
        return
    w, = (s for s,n in counts.items() if n==60)
    name = normalization(b)[w]
    rename = str.maketrans(BELLS,name)
    inverse = str.maketrans(name,BELLS)
    print('System',labels(w))
    print('Change the names 1234567 to',name,'to read the printed key.')
    transformed = frozenset(x.translate(rename) for x in part)
    for code,(mark,tables,rows) in chart22.items():
        if rows == transformed:
            print('All 120 agree. Reading',code,'in the key. Mark in your names',
                  mark_name(mark,inverse)+'. Known table',tables)
            return
    print('All sixty are present but the full list differs from every one of the 22.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path,nargs='?')
    p.add_argument('--bell',choices=BELLS)
    a = p.parse_args()
    if not __debug__:
        p.error('Enable assertions.')
    key = chart(examples()[1])
    if a.file is None:
        verify(key)
        return
    rows = a.file.read_text(encoding='utf-8').split()
    if len(rows) not in (120,840) or not all(''.join(sorted(x)) == BELLS and even(x) for x in rows):
        p.error('Supply 120 or 840 even seven-bell rows.')
    if len({x[3:] for x in rows}) != len(rows):
        p.error('Each back four must occur just once.')
    bells = sorted({x[5] for x in rows})
    if len(rows) != 120*len(bells):
        p.error('With 120 starts the same bell must be in sixths throughout.')
    if a.bell and a.bell not in bells:
        p.error('The named bell does not appear in sixths.')
    for b in a.bell or bells:
        classify([x for x in rows if x[5] == b], b, key)


if __name__ == '__main__':
    main()
