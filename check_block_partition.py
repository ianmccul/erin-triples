"""Test both levels of block_partition.py on concrete positive examples."""
from itertools import pairwise

from block_partition import (BOBS, NEXT, PLAINS, STARTS, VERTEX, actual, arc, operation,
                             orbits, positions, possible, total, trial)
from check_parts import BELLS, EVEN, ROWS
from five_part_pairs import read
from four_quarters import closed
from near_blocks import examples
from orbit_rectangles import example as pure
from reverse_examples import words
from suffix_symmetry import SUFFIXES, action


def route(r, w):
    rows = closed(r, w)
    if r not in EVEN:
        rows.reverse()
    assert rows[0] in EVEN
    starts = rows[::6]
    return {a: NEXT[a].index(b) for a, b in pairwise(starts + starts[:1])}


def pairs():
    for name, p in read().items():
        yield name, [route(r, w*5) for r, w, _, _ in p]
    for i, p in enumerate(examples()):
        yield 'pair '+str(i+1), [route(r, w) for r, w in p]
    for tag, start, factor in [('A', '1735462', 1), ('Q', '1326547', 2)]:
        w = words()[tag]*factor
        yield 'reversed '+tag, [route(BELLS, w), route(start, w[::-1])]


def cases():
    for name, graphs in pairs():
        yield name, graphs, True
    # Test the cases of a pure cycle and a nontrivial odd symmetry.
    # Here the second side is allowed to have multiple circuits.
    chosen = pure()
    all_steps = {}
    for b, blocks in enumerate((PLAINS, BOBS)):
        for c in blocks:
            if set(c) <= chosen:
                for r in c:
                    assert r not in all_steps
                    all_steps[r] = b
    assert all_steps.keys() == chosen
    for r, n, b in [('1235647', 7, 0), ('1234675', 5, 1)]:
        a = route(r, 'PB'[b]*n)
        assert a.items() <= all_steps.items()
        yield 'pure '+str(n), [a, {r: b for r, b in all_steps.items() if r not in a}], False


def occurrences(group, blocks, graphs):
    # Build orbits from their least starts, independently of their
    # enumeration in the main program. Check both truth values.
    translates = [operation(g) for g in group]
    classes = sorted({frozenset(f(r) for f in translates) for r in STARTS}, key=min)
    for i, cls in enumerate(classes):
        for side, graph in enumerate(graphs):
            j = len(blocks) + 1 + i + 2*side*len(classes)
            yield j if not cls.isdisjoint(graph) else -j
            j += len(classes)
            yield j if cls-graph.keys() else -j


def check():
    from pysat.solvers import Solver
    for name, graphs, both in cases():
        chosen = [{r[3:] for r in graph} for graph in graphs]
        x, y = chosen
        assert len(graphs[0])+len(graphs[1]) == 840 and x | y == SUFFIXES
        assert not any(total(x)) and not any(total(y))
        fixed = {g for g in ROWS if all(action(g, k) in x for k in x)}
        swaps = {g for g in ROWS if len(x) == len(y) and all(action(g, k) in y for k in x)}
        assert not swaps or len(swaps) == len(fixed)
        if not both:
            assert len(fixed) == 2*len(x) and fixed-EVEN
        blocks = list(orbits(fixed))
        pos = positions(blocks)
        if blocks[0][0] not in x:
            graphs.reverse()
            x, y = y, x
        a = [i if w[0] in x else -i for i, w in enumerate(blocks, 1)]
        with Solver(name='cadical195', bootstrap_with=possible(fixed, blocks)) as sat:
            assert sat.solve(assumptions=a+list(occurrences(fixed, blocks, graphs)))
        for g in swaps:
            assert all((i in a) != (pos[action(g, w[0])] in a)
                       for i, w in enumerate(blocks, 1))
        with Solver(name='cadical195', bootstrap_with=actual(blocks, both)) as sat:
            for side, graph in enumerate(graphs):
                bits = [-i if side else i for i in a]
                witness = bits + [VERTEX[r] for r in graph] + [arc(r, b) for r, b in graph.items()]
                assert sat.solve(assumptions=witness)
                if both or len(graph) < 10:
                    found = trial(sat, bits, pos, 0)
                    assert isinstance(found, tuple) and len(found[1]) == len(graph)
        print(name, len(x), len(y), 'preserve', len(fixed), 'exchange', len(swaps), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    check()
