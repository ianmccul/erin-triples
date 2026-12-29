"""Check the positive crossing weights by grouping four corners at a time.

Use the C++20 programs bell_sites.cpp and start_symmetry.cpp, the latter
compiled with ERIN_ALL_SUFFIXES. See bell-sites.md.
"""
import argparse
import lzma
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from pathlib import Path
from subprocess import run

from bell_gap import (CORNERS, JOINT, cycle_order, flow_data, full_test,
                      integer_data, parity_data, read_witness)


def data():
    """Check the grouping used by the C++ code against actual joint names."""
    stream = StringIO()
    parity_data(stream)
    codes = list(map(int, stream.getvalue().splitlines()[0].split()))
    labels = cycle_order()
    together = defaultdict(list)
    for i, c in enumerate(CORNERS):
        triples = {frozenset(JOINT[u]) - {'1'} for u in c}
        name, = triples
        together[name].append(i)
    assert len(together) == 20
    edges = []
    for i in range(80):
        a = labels.index(JOINT[CORNERS[i][0]])//12
        group = {j for j in range(80) if labels.index(JOINT[CORNERS[j][0]])//12 == a
                 or codes[3*i] in codes[3*j:3*j+3]}
        edges.append(group)
    for site in together.values():
        assert len(site) == 4
        for i in site:
            assert set().union(*(edges[j] for j in edges[i])) == set(site)
    integer_data(stream)
    flow_data(stream)
    return stream.getvalue()


def solve(solver, input_data, t, part, parts):
    result = run([solver, str(t), str(part), str(parts)], input=input_data,
                 text=True, capture_output=True, check=True)
    return list(map(int, result.stderr.split())), result.stdout.splitlines()


def verify(solver, t, part, parts, counts, lines):
    assert len(counts) == 15 and counts[:3] == [t, part, parts]
    assert counts[4] == len(range(part, counts[3], parts))
    assert len(lines) == counts[-1]
    nodes = 0
    for line in lines:
        assert int(line.split()[1]) in range(part, counts[3], parts)
        nodes += full_test(read_witness(line, t), solver)
    return counts[3:] + [nodes]


def total(t, results):
    assert results and all(v[0] == results[0][0] for v in results)
    sums = list(map(sum, zip(*results)))
    assert sums[1] == results[0][0]
    print('Weight', 2*t, 'supports', sums[1], 'passing local tests', sums[2],
          'weight vectors', sums[3], 'site nodes', sums[4],
          'leaves', sums[5], 'passing parity', sums[6],
          'variants', sums[7], 'field nodes', sums[8], 'tables', sums[9],
          'all cubes', sums[10], 'witnesses', sums[11],
          'final nodes', sums[12], flush=True)
    return sums[1:]


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('site_solver', type=Path)
    p.add_argument('start_solver', type=Path)
    p.add_argument('--cases', type=int, nargs='+', choices=range(1, 19), default=[8],
                   help='Numbers of crossing corners with even entries, half the weight')
    p.add_argument('--jobs', type=int, default=1)
    p.add_argument('--parts', type=int)
    p.add_argument('--save', type=Path, help='Save every witness in one xz file for independent tests')
    args = p.parse_args()
    parts = args.parts or (1 if args.jobs == 1 else 8*args.jobs)
    if parts < 1 or args.jobs < 1:
        p.error('Expected positive numbers of parts and jobs')
    input_data = data()
    saved = []
    for t in args.cases:
        def work(i):
            batch = solve(args.site_solver.resolve(), input_data, t, i, parts)
            return verify(args.start_solver.resolve(), t, i, parts, *batch), batch[1]
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            totals = []
            for result, lines in pool.map(work, range(parts)):
                totals.append(result)
                if args.save:
                    saved.extend(f'{t} {line}\n' for line in lines)
            total(t, totals)
    if args.save:
        with lzma.open(args.save, 'wt') as out:
            out.writelines(saved)


if __name__ == '__main__':
    main()
