"""Compare one-bell and ordinary searches on the known positive cases."""
import argparse
from collections import defaultdict
from pathlib import Path
from subprocess import run

from boundary_space import combine
from check_parity import ONES, binary, bits
from near_actions import (WEEKS, action, change, image, inverse, known, repair,
                          selected, site, verify, word, BELLS)
from paired_actions import (coordinates, normalizer, one_bell, transports, TESTS)


def gray_index(y):
    initial = y
    x = 0
    while y:
        x ^= y
        y >>= 1
    assert x ^ (x >> 1) == initial
    return x


def representative(v, moves, encode, matrix):
    return min(combine(encode(sum(1<<p[i] for i in bits(v))),matrix) for p in moves)


def samples(k, folder):
    if k in TESTS:
        count, dim, names = TESTS[k]
        gens = names.split()
    else:
        assert k in (74,75,76,77,78,81,82)
        count=5 if k==82 else 6
        job=next(row for row in map(str.split,(folder/'jobs').read_text().splitlines())
                 if int(row[2])==k)
        dim,gens=int(job[3]),job[4:]
    moves = [action(g) for g in normalizer(gens, count)]
    words, encode, _ = coordinates(gens)
    assert len(words) == dim
    _, _, _, forward = one_bell(k, words)
    ident = [1 << i for i in range(dim)]
    ids = [int(i) for i,_,z,*_ in map(str.split,(folder/'jobs').read_text().splitlines())
           if int(z) == k]
    cases = defaultdict(set)
    for i,(g,t) in zip(ids,transports(gens),strict=True):
        for (m,n),group in known().items():
            if any(x not in group for x in g):
                continue
            cut, = [a for a in site(WEEKS) if image(m,a) == WEEKS]
            x = binary(change(n,cut)) ^ repair(WEEKS) ^ ONES
            p = action(inverse(t))
            v = sum(1 << p[j] for j in bits(x))
            assert v == combine(encode(v),words)
            coords = [representative(v,moves,encode,a) for a in [ident,forward]]
            cases[tuple(map(gray_index,coords))].add((i,site(WEEKS).index(cut),n))
    assert len({a for a,b in cases}) == len({b for a,b in cases}) == len(cases)
    return cases


def test(solver, path, j, k):
    with path.open('rb') as f:
        raw = run([solver,str(j),str(j+1),'768'],stdin=f,capture_output=True,check=True)
    rows = raw.stdout.decode().splitlines()
    end = rows.pop().split()
    assert end[:5] == ['done',str(k),str(j),str(j+1),'1']
    assert int(end[8]) == len(rows)
    seen = set()
    for row in rows:
        kind, task, field, cut, *local = row.split()
        assert kind == 'hit'
        t = site(WEEKS)[int(cut)]
        starts = selected(WEEKS,list(map(int,local)))
        assert t in starts
        h = str.maketrans(t,BELLS)
        n = verify(5002,image(WEEKS,inverse(t)),word({r.translate(h) for r in starts}))
        seen.add((int(task),int(cut),n))
    assert len(seen)==len(rows)
    return seen


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('ordinary',type=Path)
    p.add_argument('section',type=Path)
    p.add_argument('--solver',type=Path,required=True)
    args = p.parse_args()
    for k in range(66,73):
        cases = samples(k,args.folder)
        print('Test',k,'orbits',len(cases),'answers',sum(map(len,cases.values())),flush=True)
        for (a,b),expected in sorted(cases.items()):
            runs = [test(args.solver.resolve(), d/f'{k}.dat', i,k) for d,i in
                    ((args.ordinary,a),(args.section,b))]
            assert runs[0] == runs[1] and expected <= runs[0]
            assert expected == runs[0], 'Check for a new table'
    print('All positive controls passed')


if __name__ == '__main__':
    main()
