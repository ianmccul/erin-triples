"""Check four quarters preserved by the same 5- or 7-cycle.

Use start_symmetry.cpp to find all symmetric sets of starts. The search
below tests every invariant routing on them. See four-quarters.md.
"""
import argparse

from check_kinds import BELLS, EVEN, NEXT, matchings
from four_quarters import BLOCKS, OTHER, closed
from start_symmetry import GENERATORS, Problem, normalizer, operation, solve


def orbit(x, tr):
    out = [x]
    while (v := out[-1].translate(tr)) != x:
        out.append(v)
    return out


def choices(starts, tr):
    """The only optional calls are one binary switch per orbit of full joints."""
    suffix = {r[3:]: r for r in starts}
    pending = {r[:4] for r in starts}
    fixed, switches = {}, []
    while pending:
        q = min(pending)
        pending.difference_update(orbit(q, tr))
        opts = matchings(starts, q)
        assert opts and len(opts) <= 2
        lifted = []
        for matching in opts:
            arcs = {}
            for a, b in matching.items():
                for u, v in zip(orbit(suffix[a], tr), orbit(suffix[b], tr), strict=True):
                    assert u not in arcs and v in NEXT[u]
                    arcs[u] = v
            lifted.append(arcs)
        if len(opts) == 1:
            fixed.update(lifted[0])
        else:
            assert lifted[0].keys() == lifted[1].keys()
            assert set(lifted[0].values()) == set(lifted[1].values())
            switches.append(lifted)
    test = fixed.copy()
    for a, _ in switches:
        assert test.keys().isdisjoint(a)
        test.update(a)
    assert test.keys() == set(test.values()) == starts
    return fixed, switches


def feasible(arcs):
    """Reject a long open path or an already closed cycle of the wrong length."""
    unused = set(arcs)
    for s in arcs.keys()-set(arcs.values()):
        r, k = s, 0
        while r in arcs:
            unused.remove(r)
            r, k = arcs[r], k+1
        if k >= 210:
            return False
    while unused:
        s = r = next(iter(unused))
        k = 0
        while r in unused:
            unused.remove(r)
            r, k = arcs[r], k+1
        assert s == r
        if k != 210:
            return False
    return True


def routings(fixed, choices):
    if not feasible(fixed):
        return
    if not choices:
        assert len(fixed) == 840
        yield fixed
        return
    for opt in choices[0]:
        yield from routings(fixed | opt, choices[1:])


def moved(route, g):
    act = operation(g)
    if g in EVEN:
        return frozenset((act(u), act(v)) for u, v in route)
    return frozenset((act(v), act(u)) for u, v in route)


def example(blocks):
    path = {}
    for r, w in blocks:
        sixes = closed(r, w*5)[::6]
        path.update(zip(sixes, sixes[1:]+[r]))
    assert len({v[3:] for v in path}) == len(path) == 840
    assert all(t in NEXT[s] for s, t in path.items())
    return frozenset(path.items())


def check(solver, k):
    problem = Problem(k)
    number = 0
    generator = GENERATORS[k]
    tr = str.maketrans(BELLS, generator)
    answers = set()
    lines = list(solve(problem, solver, 1, 0))
    problem.verify(lines)
    assert len(lines) == {73: 36, 82: 793}[k]
    for line in lines:
        weight, z = line.split()
        assert int(weight) == 1
        starts = {r for i, c in enumerate(z) for r in problem.rows[3*i+c-48]}
        fixed, switches = choices(starts, tr)
        number += 1 << len(switches)
        for route in routings(fixed, switches):
            key = frozenset(route.items())
            assert key not in answers and key == moved(key, generator)
            answers.add(key)
    print('Order', problem.order, 'invariant routings', number,
          'in four quarters', len(answers), flush=True)
    if k == 73:
        assert number == 50 and not answers
        return
    assert number == 527113 and len(answers) == 6
    representatives = normalizer([generator], 5)
    assert len(representatives) == 8
    # Map one of the indicated part ends to the fixed 5-cycle.
    # After this, only the normalizer of its subgroup acts.
    for blocks, size in [(BLOCKS, 4), (OTHER, 2)]:
        route = example(blocks)
        r, w = blocks[0]
        s = closed(r, w*5)[252]
        part = BELLS.translate(str.maketrans(r, s))
        rename = next(g for g in sorted(EVEN)
                      if part.translate(str.maketrans(BELLS, g)) == g.translate(tr))
        base = moved(route, rename)
        copies = {moved(base, h) for h in representatives}
        forward = {moved(base, h) for h in representatives if h in EVEN}
        assert len(copies) == size and copies <= answers and forward == copies
        answers -= copies
        print('Bobs', w.count('B')*20, 'images', size, 'with even relabellings', len(forward))
    assert not answers


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solver')
    parser.add_argument('--seven-only', action='store_true')
    args = parser.parse_args()
    check(args.solver, 73)
    if not args.seven_only:
        check(args.solver, 82)
