"""Test several placements of one symmetric parity table together.

This is an optional shortcut for the W jobs of near_actions.py. The same
outputs can be checked there whether or not this shortcut is used.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path

from boundary_space import combine, basis, kernel, reduce_by
from check_kinds import SRC,DST,NEXT,EVEN
from check_parity import JOINT, ROW, ONES, INDEX as QINDEX, binary, bits, position, forbidden
from mix_parities import SLOTS
from near_actions import WEEKS, BELLS, project, repair, setup
from parity_groups import (GROUP, INDEX, ADJACENT, conjugacy, TESTS, generated)
from parity_symmetry import action, coordinates, normalizer
from short_distance import inverse
from start_symmetry import operation

# The corrected counts require the following entry and exit at each
# omission. 123 is the one front triple where they are different. Away
# from it, adding the required starts works except at 1734, where a
# forbidden singleton might have been created. Its target is 1734265.
A,B = BELLS,'1734265'


def check_exception():
    add = list(bits(repair(WEEKS)))
    ins = {next(r for r in DST[JOINT[i]] if r[3:] in WEEKS) for i in add}
    outs = {next(r for r in SRC[JOINT[i]] if r[3:] in WEEKS) for i in add}
    assert {r[3:] for r in ins} == {r[3:] for r in outs} == set(WEEKS)
    assert ins-outs == {'3127546'} and outs-ins == {'1237546'}
    assert ROW['3127546'][0]==ROW[A][0]==ROW['1237546'][0]
    failed = set()
    for i in add:
        u, = SRC[JOINT[i]] & outs
        v, = DST[JOINT[i]] & ins
        if v not in NEXT[u]:
            failed.add((u,v))
    assert failed=={('1237546','3152467'), ('7415326',B)}
    # A legal set of starts can therefore be extended on every cube
    # except these two. In that relaxation ignore all links touching
    # either one. The integer counts on every remaining slot are the
    # original counts plus the indicated units.


def right(a,b):
    """Apply a, then b."""
    return a.translate(str.maketrans(BELLS,b))


def transports(gens):
    """The same breadth-first traversal as near_actions.conjugated."""
    root = tuple(INDEX[g] for g in gens)
    seen = {generated(root)}
    todo = [(root,BELLS)]
    for a,t in todo:
        yield [GROUP[i] for i in a],t
        for i in ADJACENT:
            b = tuple(conjugacy(i)[j] for j in a)
            h = generated(b)
            if h not in seen:
                seen.add(h)
                todo.append((b,right(t,GROUP[i])))


def project_words(words,g):
    p = action(g)
    return [sum(1<<p[i] for i in bits(w)) for w in words]


def pair(g):
    f = operation(g)
    a,b = f('7415326'), f(B)
    if g not in EVEN:
        a,b=b,a
    assert forbidden(a)==b
    c,i,j = position(a,True)
    assert ROW[f(A)][0]!=c and ROW[f(A)][0]!=ROW[b][0]
    return ROW[f(A)][0],c,3*i+j


def one_bell(k, words):
    """Expose coordinates visible at the 30 cyclic triples containing 1.

    The low bits span the kernel of this restriction. The inverse
    map takes the old coordinates to the new ones. The C++ side
    independently verifies both maps and the actual visible cubes.
    """
    dims = dict(zip(range(66,73),[15,12,13,16,17,13,14]))
    dims.update({74:18,75:16,76:13,77:13,78:23,81:15,82:17})
    assert k in dims
    visible = [j for j,row in enumerate(SLOTS) if '1' in row[0][:2]+row[0][3]]
    assert len(visible) == 30
    d = len(words)
    eq = [binary(w >> QINDEX[q] for w in words) for j in visible for q in SLOTS[j]]
    pivots = sorted(basis(eq))
    free = [j for j in range(d) if j not in pivots]
    hidden = kernel(eq, d)
    n = len(hidden)
    assert n == len(free) == dims[k]
    # Grow the visible set, adding a cube that costs as few extra
    # coordinates as possible. Order the basis to get nested kernels.
    levels = [hidden]
    rows = list(basis(eq).values())
    other = [[binary(w >> QINDEX[q] for w in words) for q in row]
             for c,row in enumerate(SLOTS) if c not in visible]
    while other and len(rows) < d-2:
        costs = [(len(basis(rows+block)), block) for block in other]
        costs = [x for x in costs if x[0] > len(rows)]
        if not costs:
            break
        size, block = min(costs)
        rows = list(basis(rows+block).values())
        assert size == len(rows)
        levels.append(kernel(rows,d))
        other = [v for _,v in costs]
    old = []
    for space in reversed(levels):
        for x in space:
            if len(basis(old+[x])) > len(old):
                old.append(x)
        assert len(old) == len(space)
    old += [1 << j for j in pivots]
    assert len(basis(old)) == d
    ext = basis((x<<d) | (1<<j) for j,x in enumerate(old))
    new = [reduce_by(1<<(d+i),ext) for i in range(d)]
    assert all(x < (1<<d) and combine(x,old) == 1<<i for i,x in enumerate(new))
    assert all(all(project(combine(u,words))[c] == 0 for c in visible)
               for u in hidden)
    return n, visible, old, new


def input_file(k,folder,path,info=None,section=False):
    check_exception()
    if k in TESTS:
        order,d,s = TESTS[k]
        gens = s.split()
    else:
        assert info is not None
        order,_,gens = info[k]
        d = len(coordinates(gens)[0])
    h = [GROUP[i] for i in sorted(generated([INDEX[g] for g in gens]))]
    assert order==len(h)
    words,encode,_ = coordinates(gens)
    assert d==len(words)
    moves = normalizer(gens,order)
    jobs = [(int(i),gs) for i,name,a,l,*gs in map(str.split,(folder/'jobs').read_text().splitlines())
            if int(a)==k and name=='W']
    assert len(moves)*len(jobs)*order==5040
    pairs = {}
    by_id = []
    all_names = set()
    for (i,gs),(g,t) in zip(jobs,transports(gens),strict=True):
        assert g==gs
        # t carries the model action to this particular placement.
        w = project_words(words,t)
        lines = (folder/f'{i}.in').read_text().splitlines()
        assert list(map(int,lines[0].split()))==[i,d]
        assert list(map(int,lines[1].split()))==project(ONES ^ repair(WEEKS))
        assert [list(map(int,l.split())) for l in lines[2:]]==[project(v) for v in w]
        by_id.append((i,lines[1:]))
    images = []
    for m in moves:
        z = project_words(words,m)
        coeff = [encode(u) for u in z]
        assert all(v == combine(i,words) for i,v in zip(coeff,z))
        definitions = []
        for (i,_),(g,t) in zip(jobs,transports(gens),strict=True):
            # A raw field w appears as t(m(w)) in the canonical W
            # problem. Every representative h(w)=w gives the same image.
            p = inverse(right(m,t))
            names = {right(p,a) for a in h}
            assert all_names.isdisjoint(names)
            all_names.update(names)
            key = tuple(sorted({pair(g) for g in names}))
            assert all(c!=a and r<36 for c,a,r in key)
            j = pairs.setdefault(key,len(pairs))
            definitions.append(j)
        images.append((coeff,definitions))
    assert len(all_names)==5040
    assert len(pairs)<=1024
    with path.open('w') as f:
        f.write((folder/'W.geom').read_text())
        print(k,d,len(jobs),len(moves),len(pairs),file=f)
        for v in [ONES]+words:
            print(*project(v),file=f)
        for key,j in pairs.items():
            print(j,len(key),*(a for p in key for a in p),file=f)
        for coeff,defs in images:
            print(*coeff,file=f)
            print(*defs,file=f)
        for i,lines in by_id:
            print(i,file=f)
            for line in lines:
                print(line,file=f)
        if section:
            n, visible, old, new = one_bell(k, words)
            print(n, *visible, file=f)
            print(*old, file=f)
            print(*new, file=f)
    print('Input',k,len(jobs),len(moves),len(pairs),d,sha256(path.read_bytes()).hexdigest(),flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('classes',nargs='+',type=int)
    p.add_argument('--one-bell',action='store_true',
                   help='use the 30 cubes containing bell 1 first')
    args = p.parse_args()
    args.output.mkdir(exist_ok=True)
    info = None
    if any(k not in TESTS for k in args.classes):
        from parity_groups import classes
        info = classes()
    for k in args.classes:
        input_file(k,args.folder,args.output/f'{k}.dat',info,args.one_bell)


if __name__=='__main__':
    main()
