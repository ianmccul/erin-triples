"""Test large symmetries which exchange two sets of 2,520 rows.

The subgroup K preserving each side has index two. See block-partition.md.
Uses python-sat. Run with assertions enabled.
"""
import argparse
from collections import Counter
from time import monotonic

from block_partition import TESTS, actual, positions, possible, symmetries, trial
from check_parts import ROWS
from parity_groups import TESTS as SUBGROUPS, classes
from suffix_symmetry import action, conjugate, group, mul, orbits


def generators(k):
    return (TESTS[k] if k == 48 else SUBGROUPS[k][2]).split()


def image(perm, x):
    out = [0]*len(x)
    for i, j in enumerate(x):
        out[perm[i]-1] = perm[j-1]
    return tuple(out)


def exchanges(k):
    """All fixed-point-free involutions of K-orbits induced by its normalizer."""
    gens = generators(k)
    elements = group(gens)
    blocks = list(orbits(elements))
    pos = positions(blocks)
    maps = symmetries(gens, elements, blocks)
    reps = {}
    for x in sorted(ROWS):
        if x in elements or mul(x, x) not in elements:
            continue
        if not all(conjugate(x, t) in elements for t in gens):
            continue
        v = tuple(pos[action(x, a[0])] for a in blocks)
        assert v in maps and all(v[j-1] == i for i, j in enumerate(v, 1))
        if any(i == j for i, j in enumerate(v, 1)):
            continue
        if min(image(p, v) for p in maps) == v:
            reps.setdefault(v, x)
    return elements, blocks, maps, reps


def coverage():
    table = classes()
    small = {k for k, (n, _, _) in enumerate(table) if 7 <= n <= 14}
    assert small == set(range(48, 74))
    tested = Counter()
    for k in sorted(small):
        assert table[k][2] == generators(k)
        g, b, _, reps = exchanges(k)
        tested[len(g)] += len(reps)
        print(k, 'order', len(g), 'orbits', len(b), 'exchanges', *reps.values())
    assert sum(tested.values()) == 21
    print('Exchange tests by order', sorted(tested.items()))


def check(k, name):
    from pysat.solvers import Solver
    elements, blocks, maps, reps = exchanges(k)
    if not reps:
        return
    pos = positions(blocks)
    t = monotonic()
    cnf = possible(elements, blocks)
    # All cores from single-side tests, including their images, can be
    # reused for every exchange. The orbit labelling stays the same.
    with Solver(name=name, bootstrap_with=actual(blocks)) as sat:
        cuts = []
        for perm, x in reps.items():
            rules = []
            for i, j in enumerate(perm, 1):
                if i < j:
                    rules.extend(([i, j], [-i, -j]))
            assert len(rules) == len(perm)
            with Solver(name=name, bootstrap_with=cnf+rules+cuts) as master:
                loops = 0
                print('Testing', k, x, 'orbits', len(blocks), flush=True)
                while master.solve():
                    model = set(master.get_model())
                    a = [i if i in model else -i for i in range(1, len(perm)+1)]
                    assert sum(len(blocks[i-1]) for i in a if i > 0) == 420
                    core = trial(sat, a, pos, 0)
                    if not isinstance(core, list):
                        raise RuntimeError(('Pair found', k, x, core))
                    for p in maps:
                        # If either side extends this impossible partial choice
                        # there cannot be two circuits, one on each side.
                        clause = [p[abs(i)-1]*(1 if i > 0 else -1) for i in core]
                        for cut in [clause, [-i for i in clause]]:
                            master.add_clause(cut)
                            if len(reps) > 1:
                                cuts.append(cut)
                    loops += 1
                    if loops % 2000 == 0:
                        print('Progress', k, x, loops, round(monotonic()-t, 1), flush=True)
                assert master.get_status() is False
                print('Excluded', k, x, 'cores', loops, 'seconds',
                      round(monotonic()-t, 2), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--coverage', action='store_true')
    p.add_argument('--groups', nargs='+', type=int, choices=range(48, 74))
    p.add_argument('--solver', default='cadical195')
    args = p.parse_args()
    if args.coverage:
        coverage()
    if not args.coverage or args.groups:
        for k in args.groups or range(48, 74):
            check(k, args.solver)
