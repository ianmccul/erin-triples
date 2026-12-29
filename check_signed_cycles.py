"""Small checks for signed-cycles.md. No SAT solver or input files.

This verifies the examples and the reductions used in the case split.
Exclusion of additional solutions uses the separate solver commands.
"""
from collections import Counter
from itertools import product

from check_parts import BELLS, EVEN, ROWS
from orbit_rectangles import example, rectangles
from signed_cases import TESTS, normalizer
from signed_cycles import (Formula, Rotation, TYPES, P_ORDER, POS, EDGES,
                           FACES, JOINTS, P, TR)
from signed_reflection import change, B, SUFFIX

EXPECTED = {'single': {484:18,586:72,672:36},
            'double': {500:36,532:18,586:54,590:18},
            'five': {0:1,484:20,532:20,586:50,590:30,672:5},
            'seven': {484:7,500:28,532:7,586:28,590:56}}
RANKS = {'double':[132,108,84,60,36,12,4,0],
         'five':[156,124,92,60,28,0],
         'seven':[168,132,96,60,24,0]}


def inequalities():
    # Check the actual clauses for unequal ranges and both orders of endpoints.
    for n,m in product(range(8), repeat=2):
        f = Formula.__new__(Formula)
        f.c, f.top = [], 1
        a,b = {},{}
        f.heights(a,n)
        f.heights(b,m)
        x,y = f.var(),f.var()
        f.difference(a,b,x,y)
        for i,j,u,v in product(range(n+1),range(m+1),range(2),range(2)):
            val = {z:k<=i for k,z in a.items()}
            val.update({z:k<=j for k,z in b.items()})
            val.update({x:u,y:v})
            ok = all(any(val[abs(q)] == (q>0) for q in c) for c in f.c)
            assert ok == (i-j == u-v)


def ranks(test,g):
    # Independent elimination. Eliminate one coordinate per orbit first,
    # use a different modulus and eliminate in increasing coordinate order.
    forms = [None]*864
    free = 0
    for w in g.blocks:
        for i in w[:-1]:
            forms[i] = {free:1}
            free += 1
        forms[w[-1]] = {i:-1 for i in range(free-len(w)+1,free)}
    basis = {}
    p = 101
    def insert(row):
        row = {i:x%p for i,x in row.items() if x%p}
        while row:
            lead = min(row)
            if lead not in basis:
                basis[lead] = row
                return
            u = basis[lead]
            mult = row[lead]*pow(u[lead],-1,p)%p
            for i,x in u.items():
                t = (row.get(i,0)-mult*x)%p
                if t:
                    row[i] = t
                else:
                    row.pop(i,None)

    for w in SUFFIX.values():
        d = Counter()
        for r in w:
            i,j = EDGES[POS[r]]
            d.update(forms[i])
            d.subtract(forms[j])
        insert(d)
    dims = [free-len(basis)]
    # Independently find all normalizing renamings, acting on starts.
    power = [BELLS]
    while len(power)<g.p:
        power.append(power[-1].translate(str.maketrans(BELLS,g.name)))
    sym = []
    for name in sorted(ROWS):
        t = str.maketrans(BELLS,name)
        inv = str.maketrans(name,BELLS)
        if name.translate(str.maketrans(BELLS,g.name)).translate(inv) not in power:
            continue
        w = {r:change(name,r) for r in P_ORDER}
        assert set(w.values()) == EVEN
        for f in (P,B):
            if name in EVEN:
                assert all(w[f[r]] == f[w[r]] for r in P_ORDER)
            else:
                assert all(f[w[f[r]]] == w[r] for r in P_ORDER)
        assert all(len({w[r][3:] for r in a}) == 1 for a in SUFFIX.values())
        sym.append([EDGES[POS[w[u[0]]]][i>=360] for i,u in enumerate(FACES)])
    assert sym == normalizer(g)
    for i in TESTS[test]:
        for j in sorted({w[i] for w in sym}):
            insert(forms[j])
        dims.append(free-len(basis))
    assert dims == RANKS[test]
    print(test,'dimensions modulo',p,dims)


def examples():
    original = example()
    labels = {frozenset(r.translate(t) for r in original) for t in TR}
    assert len(labels)==126
    rect = rectangles()
    for s in labels:
        assert len(s) == len({r[3:] for r in s}) == 840
        assert all(not set(w) <= s for w in JOINTS)
        assert all((a in s)+(c in s)==(b in s)+(d in s) for a,b,c,d in rect)
        whole = [i for i,u in enumerate(FACES) if set(u) <= s]
        assert sum(i<360 for i in whole) == 60 and len(whole)==144
        assert {r for i in whole for r in FACES[i]} == s
        # Write X directly as a difference of vertex labels.
        labels_at = [0]*864
        for i in whole:
            labels_at[i] = 1 if i<360 else -1
        assert all(labels_at[i]-labels_at[j] == (r in s)
                   for (i,j),r in zip(EDGES,P_ORDER))
        yield s,labels_at


def auxiliary(g,s,labels):
    t = [0]*864
    for u in g.blocks:
        m = min(labels[i] for i in u)
        for i in u:
            t[i] = labels[i]-m
            assert 0<=t[i]<=g.range[i]
    w = {r:int(r in s)-t[i]+t[j] for r,(i,j) in zip(P_ORDER,EDGES)}
    assert all(w[r] in (0,1) and w[r]==w[P_ORDER[k]] for r,k in zip(P_ORDER,g.rows))
    for u in JOINTS:
        # Select one of three actions at each source, independently.
        targets = [P[r] for r in u if w[P[r]]]
        chosen = [r for r in u if w[r]]
        assert any(sorted(out)==sorted(targets)
                   for out in product(*[(P[r],B[r]) for r in chosen]))
    return any(t)


def main():
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    inequalities()
    sets = list(examples())
    for test,name in TYPES.items():
        g = Rotation(name)
        perm = {r:change(name,r) for r in P_ORDER}
        distance = Counter()
        for s,labels in sets:
            k = sum(perm[r] not in s for r in s)
            assert auxiliary(g,s,labels) == bool(k)
            distance[k] += 1
        assert distance == EXPECTED[test]
        print(test,'fixed',distance[0],'changed',len(sets)-distance[0])
        if test in TESTS:
            ranks(test,g)


if __name__ == '__main__':
    main()
