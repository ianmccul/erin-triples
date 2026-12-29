"""Extra omission lists in a 5,002 with at least four close matches.

The W and M calculations are separate. Prepare all the other cases
with 'make', run them with 'run' and check the ranges with 'audit'.
Run with assertions enabled. See orbit-sections.md.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
from random import Random
from subprocess import run

V = tuple('1324 2564 3124 5274 6745 7642'.split())


def cases():
    """Four non-identity comparisons: X gives subgroups, E and V give subsets."""
    from boundary_space import basis
    from near_actions import (BELLS, CUTS, EXTRA, EIGHT, FIVE, WEEKS, affine,
                              backwards, close, image, patterns, subgroups48)
    from start_symmetry import group

    lists = [WEEKS, EXTRA, EIGHT, FIVE, V]
    sizes = [5040, 48, 8, 10, 6]
    count = Counter()
    for m in patterns():
        size = len(close(m))
        if size < 5:
            continue
        i, = [i for i, r in enumerate(lists) if any(
            image(m, '123'+s) in (r, backwards(r)) for s in CUTS)]
        assert size == sizes[i]
        count[i] += 1
    assert count == {i: 2 for i in range(len(lists))}

    # X has the group property. Any subgroup with seven or more
    # elements is already excluded. Only order six is left.
    opts = close(EXTRA)
    small = [g for g in subgroups48(opts, 5) if len(group(g)) < 7]
    assert len(small) == 12 and all(len(group(g)) == 6 for g in small)
    answers = []
    counts = Counter()
    for g in small:
        v, w = affine(EXTRA, opts, g)
        counts[len(w)] += 1
        if v is not None:
            answers.append((EXTRA, g, v, w))
    assert counts == {0: 4, 38: 8} and len(answers) == 8

    # For each selection of four nonidentity comparisons solve the
    # linear equations. Do not assume group closure.
    remaining = []
    for m in (EIGHT, V):
        opts = close(m)
        same = None
        tiny = []
        for g in combinations(sorted(set(opts) - {BELLS}), 4):
            v, w = affine(m, opts, g)
            assert v is not None
            if len(w) == 3:
                tiny.append((m, g, v, w))
                continue
            assert len(w) == 44
            if same is None:
                same = (m, g, v, w)
            else:
                # This is equality of affine spaces, independent of
                # the choice of a particular solution or basis.
                assert len(basis(w + same[3] + [v ^ same[2]])) == 44
        assert same and len(tiny) == (30 if m == EIGHT else 0)
        answers.append(same)
        remaining.extend(tiny)
    return answers + remaining


def columns(gens, words):
    """Order the basis so the first 25 or 27 bits determine many whole cubes."""
    from boundary_space import basis, combine, kernel
    from near_actions import BELLS, INDEX, SLOTS, binary

    n = len(words)
    if n <= 3:
        return [n], words
    rows = [[binary(t >> INDEX[q] for t in words) for q in row] for row in SLOTS]

    def front(c):
        q = SLOTS[c][0]
        return set(q[:2] + q[3])

    if n == 38:
        j, = [i for i in BELLS[3:] if all(g[int(i)-1] == i for g in gens)]
        seen = [c for c in range(70) if j in front(c)]
    else:
        assert n == 44
        seen = [c for c in range(70) if front(c) <= set('13567')]
    r = basis(y for j in seen for y in rows[j])
    assert len(r) == {38: 25, 44: 27}[n]
    levels = [kernel(r.values(), n)]
    while n - len(r) > 2:
        cost = [(len(basis([*r.values(), *x])), c) for c, x in enumerate(rows)]
        z, c = min((z, c) for z, c in cost if z > len(r))
        r = basis([*r.values(), *rows[c]])
        assert len(r) == z
        levels.append(kernel(r.values(), n))
    old = []
    for block in reversed(levels):
        for u in block:
            if len(basis(old + [u])) > len(old):
                old.append(u)
        assert len(old) == len(block)
    for j in range(n):
        if len(basis(old + [1 << j])) > len(old):
            old.append(1 << j)
    assert len(basis(old)) == len(old) == n
    generators = [combine(v, words) for v in reversed(old)]
    steps = [n - len(block) for block in levels]
    if steps[-1] != n:
        steps.append(n)
    assert len(basis(words + generators)) == len(basis(generators)) == n
    return steps, generators


def prepare(folder):
    from near_actions import EXTRA, EIGHT, project, setup

    folder.mkdir(exist_ok=True)
    items = cases()
    listing = []
    for label, (m, gens, root, words) in enumerate(items):
        steps, w = columns(gens, words)
        name = {EXTRA: 'X', EIGHT: 'E', V: 'V'}[m]
        setup(folder, name, m)
        with (folder/f'{label}.dat').open('w') as f:
            f.write((folder/(name + '.geom')).read_text())
            print(label, len(w), len(steps), *steps, file=f)
            for v in [root] + w:
                print(*project(v), file=f)
        listing.append(' '.join(map(str, [label, name, len(w), steps[0], *gens])))
    (folder/'jobs').write_text(''.join(s+'\n' for s in listing))
    print(len(listing), 'systems')


def tasks(source, power):
    todo = []
    for row in (source/'jobs').read_text().splitlines():
        i, _, dim, bits, *_ = row.split()
        step = 1 << min(power, int(bits))
        for a in range(0, 1 << int(bits), step):
            todo.append((int(i), int(dim), int(bits), a, a+step))
    Random(2857).shuffle(todo)
    return todo


def check(path, item):
    i, dim, bits, a, b = item
    lines = path.read_text().splitlines()
    op, lab, d, x, y, exact, sites, hits, nodes, time = lines.pop().split()
    assert op == 'done' and list(map(int, [lab, d, x, y])) == [i, dim, a, b]
    assert float(time) >= 0 and int(hits) == 0, (path, lines[:1])
    size = b-a
    last = bits
    initial = None
    for row in lines:
        op, k, cubes, runs, kept = row.split()
        k, cubes, runs, kept = map(int, (k, cubes, runs, kept))
        assert op == 'stage' and last <= k < dim and 0 <= cubes < 70
        assert (size << (k-last)) == runs and 0 <= kept <= runs
        if initial is None:
            assert k == bits
            initial = kept
        else:
            assert k > last
        size, last = kept, k
    assert (size << (dim-last)) == int(exact)
    assert 0 <= int(sites) <= 12*int(exact) and int(nodes) >= 0
    return Counter(prefix=b-a, fields=(b-a) << (dim-bits), kept=initial or 0,
                   exact=int(exact), sites=int(sites), nodes=int(nodes))


def search(args):
    args.out.mkdir(exist_ok=True)
    todo = tasks(args.inputs, args.power)
    i, n = args.slice
    assert 0 <= i < n and args.workers > 0
    solver = args.solver.resolve(strict=True)

    def one(work):
        j, dim, bits, a, b = work
        target = args.out/f'{j}-{a}-{b}.done'
        if target.exists():
            check(target, work)
            return
        inp = args.inputs/f'{j}.dat'
        temp = target.with_suffix('.part')
        with inp.open('rb') as src, temp.open('wb') as dest:
            run([solver, str(a), str(b)], stdin=src, stdout=dest, check=True)
        check(temp, work)
        temp.rename(target)
        print('Finished', j, a, b, flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(one, todo[i::n]))


def audit(args):
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as temp:
        check_inputs = Path(temp)
        prepare(check_inputs)
        for f in check_inputs.iterdir():
            assert f.read_bytes() == (args.inputs/f.name).read_bytes(), f
    counts = {}
    names = set()
    for item in tasks(args.inputs, args.power):
        j, d, bits, a, b = item
        path = args.out/f'{j}-{a}-{b}.done'
        assert path not in names
        names.add(path)
        counts.setdefault(j, Counter()).update(check(path, item))
    assert names == set(args.out.glob('*.done'))
    total = Counter()
    for j, t in sorted(counts.items()):
        assert t['fields'] == 1 << (38 if j < 8 else 44 if j < 10 else 3)
        total.update(t)
        if j < 10:
            print('Case', j, dict(t))
    assert total['fields'] == 8*(1 << 38) + 2*(1 << 44) + 30*8
    print('Total', len(names), dict(total))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    cmd = p.add_subparsers(dest='task', required=True)
    for op in ['make', 'run', 'audit']:
        s = cmd.add_parser(op)
        s.add_argument('inputs', type=Path)
        if op != 'make':
            s.add_argument('out', type=Path)
            s.add_argument('--power', type=int, default=18)
        if op == 'run':
            s.add_argument('--solver', type=Path, required=True)
            s.add_argument('--slice', type=int, nargs=2, default=[0, 1])
            s.add_argument('--workers', type=int, default=1)
    args = p.parse_args()
    if args.task == 'make':
        prepare(args.inputs)
    elif args.task == 'run':
        search(args)
    else:
        audit(args)


if __name__ == '__main__':
    main()
