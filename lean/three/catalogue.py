"""Rebuild the small printed catalogue without Lean, or reuse its guides.

See README.md. The same branch hints are used by two different checkers.
Python derives the rules here by ringing out the place notation. No solver
library or previously known families of covers are required.
"""
from argparse import ArgumentParser
from itertools import product
import lzma
from pathlib import Path
from subprocess import run, PIPE

import jobs
import short_check as short


def patterns(row, options):
    return {frozenset(x for i,x in enumerate(row) if option >> i & 1)
            for option in options}


def compatible(variables, ones):
    for j in {x//3 for x in variables}:
        triple = {3*j, 3*j+1, 3*j+2}
        if len(triple & ones) > 1 or triple <= variables and not (triple & ones):
            return False
    return True


def inputs():
    reps, owner = short.labels()
    maps = short.numberings(reps, owner)
    triple = lambda j: range(3*j,3*j+3)
    tests, go, _ = short.joints(reps, owner)
    rules = short.rules()
    by_set = {frozenset(r): patterns(r, rules) for r in tests}
    assert len(by_set) == 280
    for mask, *row in jobs.JOINTS:
        variables = frozenset(row)
        assert len(variables) == 6
        expected = by_set.pop(variables)
        expected = {s for s in expected if compatible(variables, s)}
        supplied = patterns(row, (i for i in range(64) if mask >> i & 1))
        assert expected == supplied
    assert not by_set
    for p in maps:
        assert sorted(p) == list(range(840))
        assert all(len({p[x]//3 for x in triple(j)}) == 1 for j in range(280))
        # Each renumbering preserves the plain/bob arrows or reverses
        # them all. This also preserves the legal joint matchings.
        assert any(all((go[p[u]][b] == p[v] if forward else go[p[v]][b] == p[u])
                       for u in range(840) for b,v in enumerate(go[u]))
                   for forward in [True,False])
    slots = sorted({v//3 for root in jobs.ROOTS for v in root})
    assert len(slots) == 6
    remaining = set(product(*(triple(j) for j in slots)))
    for root in jobs.ROOTS:
        images = {tuple(sorted(p[i] for i in root)) for p in maps}
        assert images <= remaining
        remaining -= images
    assert not remaining
    print('Checked 280 joint tables and 76 representatives of 729 assignments.', flush=True)


def path(job):
    return Path('answers') / (job.name+'.txt')


def replay(job):
    d = ''.join(' '.join(map(str, r))+'\n' for r in jobs.JOINTS)
    d += ' '.join(map(str, job.seed))+'\n'
    words = run(['./replay', job.trace()], input=d, text=True, stdout=PIPE, check=True).stdout
    count = int(job.trace().with_suffix('.stats').read_text().split()[2])
    assert len(words.splitlines()) == count
    tmp = path(job).with_suffix('.part')
    tmp.write_text(words)
    tmp.replace(path(job))
    print('replayed', job.name, count, flush=True)


def compare(selected, full):
    words = [w for j in selected for w in path(j).read_bytes().splitlines()]
    assert len(words) == len(set(words))
    rebuilt = b''.join(w+b'\n' for w in sorted(words))
    reference = lzma.decompress((jobs.SRC / 'settings.xz').read_bytes())
    if full:
        assert rebuilt == reference
        print('Every entry recovered in order.', len(words), 'settings.')
    else:
        assert set(words) <= set(reference.splitlines())
        print(len(words), 'settings in this partial run. All appear in the catalogue.')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['inputs','run','replay','compare'])
    parser.add_argument('--roots', default='all')
    parser.add_argument('-j','--workers', type=int, default=1)
    parser.add_argument('--discard', action='store_true',
                        help='remove each newly created guide after reading it')
    parser.add_argument('--resume', action='store_true',
                        help='reuse completed answers from an unchanged computation')
    args = parser.parse_args()
    if not __debug__:
        parser.error('use Python without -O')
    if args.workers < 1:
        parser.error('give a positive number of workers')
    inputs()
    if args.stage == 'inputs':
        return
    selected = jobs.select(jobs.LEAVES, args.roots)
    if args.stage == 'run':
        if not args.resume and any(Path.cwd().iterdir()):
            parser.error('use an empty directory or use --resume for an unchanged computation')
        jobs.build_guide()
    if args.stage in ('run','replay'):
        if Path.cwd() in (jobs.SRC,jobs.SRC.parent):
            parser.error('use an isolated build directory')
        Path('answers').mkdir(exist_ok=True)
        run(['g++','-std=c++20','-O3','-march=native',jobs.SRC / 'replay.cpp',
             '-o','replay'], check=True)

        def one(j):
            if args.resume and path(j).is_file():
                return
            new = args.stage == 'run' and not j.trace().exists()
            if new:
                jobs.guide(j)
            replay(j)
            if new and args.discard:
                j.trace().unlink()

        jobs.batch(args.workers, list(selected), one)
    compare(selected, args.roots == 'all')


if __name__ == '__main__':
    main()
