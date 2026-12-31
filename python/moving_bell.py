"""Independent check using separate plain and bob variables at each start.

The formula places no symmetry on calls. One instance per group covers
all choices of pairings, without turning the 2,058 upper bounds into
separate problems. Python 3.10+, standard library, assertions required.
"""
import argparse
from collections import defaultdict
from itertools import combinations, permutations
from hashlib import sha256
from pathlib import Path

BELLS = '1234567'


def even(s):
    return sum(a > b for i,a in enumerate(s) for b in s[i+1:]) % 2 == 0


def act(s,g):
    return s.translate(str.maketrans(BELLS,g))


def group(g):
    h = {BELLS}
    t = g
    while t != BELLS:
        h.add(t)
        t = act(t,g)
    return frozenset(h)


ROWS = [''.join(s) for s in permutations(BELLS) if even(s)]
ID = {x:i+1 for i,x in enumerate(ROWS)}
MOVES = {'m2':'7432561', 'm3a':'2745361', 'm3b':'3475261', 'm4':'1345276',
         'm5':'2347561', 'm7':'2345671'}
FIXED = {'f2':'1462537', 'f3':'2316457', 'f5':'1365247'}


def check_groups():
    images = {}
    for tag,g in {**MOVES,**FIXED}.items():
        assert g in ROWS and (g[-1] == '7') == (tag in FIXED)
        images[tag] = {group(act(act(BELLS.translate(str.maketrans(t,BELLS)),g),t))
                       for t in ROWS if t[-1] == '7'}
        assert all(not images[tag] & images[z] for z in images if z != tag)
    for g in ROWS[1:]:
        h = group(g)
        if any(sum(a == b for a,b in zip(BELLS,x)) == 4 for x in h):
            # A 3-cycle fixes the ordered back four on the four fixed bells
            # while moving all three allowed starts of that six.
            continue
        assert any(v <= h for tag in (MOVES if g[-1] != '7' else FIXED) for v in images[tag])


def change(row, place):
    a = list(row)
    j = 1
    while j <= 7:
        if j == place:
            j += 1
        else:
            a[j-1],a[j] = a[j],a[j-1]
            j += 2
    return ''.join(a)


def pairing(x):
    return tuple(sorted(''.join(sorted(k)) for k in (x[::2][:2],x[1:4:2],x[4::2])))


def formula(tag):
    g = {**MOVES, **FIXED}[tag]
    rows, incoming, uses = defaultdict(set), defaultdict(list), defaultdict(list)
    cnf = []
    def flow(i,a,b):
        cnf.extend([(-i,a,b), (-a,-b), (-a,i), (-b,i)])
    for x,i in ID.items():
        p,b = 2520+i, 5040+i
        flow(i,p,b)
        y = x
        rows[y].add(i)
        for place in (3,1,3,1,3):
            y = change(y,place)
            rows[y].add(i)
        incoming[change(y,7)].append(p)
        incoming[change(y,5)].append(b)
        cnf.append((-i, ID[act(x,g)]))
        if x[5] == '7':
            uses[pairing(x)].append(i)
    assert len(rows) == 5040 and all(len(v) == 3 for v in rows.values())
    triples = {tuple(sorted(v)) for v in rows.values()}
    assert len(triples) == 840
    for t in sorted(triples):
        cnf.append(t)
        cnf.extend((-i,-j) for i,j in combinations(t,2))
    assert set(incoming) == set(ID)
    for x,i in ID.items():
        flow(i,*incoming[x])
    ids = {a:7561+j for j,a in enumerate(sorted(uses))}
    assert len(ids) == 15
    for a,m in ids.items():
        assert len(uses[a]) == 24
        cnf.extend((-i,m) for i in uses[a])
        cnf.append((-m,*uses[a]))
    limit = 10 if tag in MOVES else 9
    cnf.extend(tuple(-i for i in t) for t in combinations(ids.values(),limit+1))
    if tag in FIXED:
        # Demand a sixth pairing as well. Any five have covered every pair.
        cnf.extend(t for t in combinations(ids.values(),10))
    return cnf


def text(tag):
    clauses = formula(tag)
    h = [f'p cnf 7575 {len(clauses)}']
    h.extend(' '.join(map(str,row))+' 0' for row in clauses)
    return ('\n'.join(h)+'\n').encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--moving-only',action='store_true')
    a = p.parse_args()
    if not __debug__:
        p.error('Use Python with assertions enabled')
    check_groups()
    a.directory.mkdir(exist_ok=True)
    for tag in (MOVES if a.moving_only else {**MOVES,**FIXED}):
        formula = text(tag)
        path = a.directory/(tag+'.cnf')
        path.write_bytes(formula)
        print(tag, formula.count(b'\n')-1, sha256(formula).hexdigest())


if __name__ == '__main__':
    main()
