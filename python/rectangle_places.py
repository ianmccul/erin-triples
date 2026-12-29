"""Distinguish covers with the same rectangle tests using one bell in one place.

Deals with differences outside the space of whole orbits. For the others
see same_place.py. Use Python 3.10+ with python-sat and assertions enabled.
"""
import argparse
from collections import Counter
from functools import cache
from itertools import product
from time import monotonic

from boundary import JOINTS, P, P_ORDER
from boundary_space import N, POS, SIX, SUFFIX, basis, combine, kernel, mask, rows, span
from check_kinds import TR
from check_parts import BELLS, EVEN
from orbit_rectangles import HEXAGON, pivot_add, rectangles, translate
from product_tests import WORDS
from same_place import (SLOT, Y, arc_query, joint_query, linear_clauses,
                        restrictions)

FIXED = [t for t in TR if '1'.translate(t) == '1']
AT = {i: mask(r for r in P_ORDER if r[i-1] == '1') for i in range(1, 8)}
TESTS = tuple(basis(mask(translate(HEXAGON, t)) for t in TR).values())


@cache
def equations():
    return (list(map(mask, rectangles())) + SIX +
            [mask(r for x in c for r in (x, P[x])) for c in JOINTS])


@cache
def space(*places):
    return kernel(equations()+[1 << POS[r] for r in P_ORDER if r.index('1')+1 in places], N)


def outside(v):
    return any((v & t).bit_count() & 1 for t in TESTS)


def maps(gens):
    """Action on coordinates of the given subspace by generators fixing 1."""
    pivots = {}
    for i, v in enumerate(gens):
        assert pivot_add(pivots, v, 1 << i) is None
    for a in ('1345627', '1234675'):
        assert a in EVEN and a[0] == '1'
        tr = str.maketrans(BELLS, a)
        cols = [pivot_add(pivots, mask(translate(rows(v), tr)), 0) for v in gens]
        assert None not in cols and len(basis(cols)) == len(gens)
        n = len(gens)//2
        lo, hi = span(cols[:n]), span(cols[n:])
        yield lambda v, n=n, lo=lo, hi=hi: lo[v % (1 << n)] ^ hi[v >> n]


def orbit_reps(gens, candidates):
    actions = list(maps(gens))
    domain = set(candidates)
    todo = domain.copy()
    for x in sorted(todo):
        if x not in todo:
            continue
        todo.remove(x)
        found = [x]
        for z in found:
            for f in actions:
                y = f(z)
                assert y in domain
                if y in todo:
                    todo.remove(y)
                    found.append(y)
        yield x, len(found)


def projection(gens):
    """Project to the 360 bits where the treble is second, indexed by suffix."""
    pivots, lost = {}, []
    seconds = mask(r for r in P_ORDER if r[1] == '1')
    thirds = mask(r for r in P_ORDER if r[2] == '1')
    for i, v in enumerate(gens):
        a = sum(1 << (SLOT[r[3:]]-1) for r in rows(v & seconds))
        assert a == sum(1 << (SLOT[r[3:]]-1) for r in rows(v & thirds))
        w = pivot_add(pivots, a, 1 << i)
        if w is not None:
            lost.append(w)
    cols = [v for v, x in pivots.values()]
    deps = kernel(cols, 360)
    return pivots, span(lost), linear_clauses(deps)


def projected_solutions(gens, clauses, solver):
    from pysat.solvers import Solver
    pivots, spill, eq = projection(gens)
    found = []
    with Solver(name=solver, bootstrap_with=eq+clauses) as sat:
        while sat.solve():
            model = set(sat.get_model())
            a = sum(1 << i for i in range(360) if i+1 in model)
            u = pivot_add(pivots, a, 0)
            assert u is not None
            found.extend(u ^ v for v in spill)
            sat.add_clause([-i if i in model else i for i in range(1, 361)])
        assert sat.get_status() is False
    assert len(found) == len(set(found))
    return found


def leading(solver):
    g = space(1)
    assert len(g) == 50
    solutions = projected_solutions(g, list(restrictions()), solver)
    print("Lead", len(solutions), "after front tests", flush=True)
    for x, size in orbit_reps(g, solutions):
        yield combine(x, g), size


def lead_parts():
    """Split fourths by the treble-leading bits under even relabelling."""
    pivots = {}
    for v in space(4):
        pivot_add(pivots, v & AT[1], v)
    assert len(pivots) == 10
    todo = set(span(a for a, b in pivots.values()))
    while todo:
        x = min(todo, key=lambda y: (y.bit_count(), y))
        images = {mask(translate(rows(x), t)) for t in FIXED}
        assert x in images <= todo
        todo -= images
        v = pivot_add(pivots, x, 0)
        assert v is not None and v & AT[1] == x
        yield v, len(images)


@cache
def admissible(changed, forbidden):
    """Selected rows in the first cover must avoid forbidden positions."""
    return any(not w & forbidden and (w ^ changed) in WORDS for w in WORDS)


def local_cuts(v):
    """Test each front joint separately with the leading projection fixed."""
    for c in JOINTS:
        if '1' not in P[c[0]][:4]:
            continue
        joint = c + tuple(P[r] for r in c)
        assert len({r[3:] for r in joint}) == 6
        assert all(r.index('1') < 5 for r in joint)
        chosen = [r for r in joint if '1' in r[:3]]
        variables = [SLOT[r[3:]] for r in chosen]
        base = sum(((v >> POS[r]) & 1) << i for i, r in enumerate(joint))
        fixed = sum((bool(v & mask(SUFFIX[r[3:]]))) << i for i, r in enumerate(joint)
                    if '1' not in r[:3])
        # A zero bit of the difference at a changed suffix forces absence.
        for bits in product((0, 1), repeat=len(variables)):
            changed, active = base, fixed
            for r, b in zip(chosen, bits):
                i = joint.index(r)
                if b and r[0] != '1':
                    changed ^= 1 << i
                if any(((v >> POS[s]) & 1) ^ (b and s[0] != '1')
                       for s in SUFFIX[r[3:]]):
                    active |= 1 << i
            if not admissible(changed, active & ~changed):
                yield [-x if b else x for x, b in zip(variables, bits)]


def fourths(solver):
    g = space(1, 4)
    assert len(g) == 40 and all(not v & AT[5] for v in g)
    parts = list(lead_parts())
    assert len(parts) == 22
    for i, (v, size) in enumerate(parts):
        w = (v & AT[1]).bit_count()
        if not w or w > 240:
            continue
        found = projected_solutions(g, list(local_cuts(v)), solver)
        print("Fourths", i, "leading differences", w, "orbit", size,
              "candidates", len(found), flush=True)
        for a in found:
            yield v ^ combine(a, g), size


def candidates(pos, solver):
    if pos == 1:
        yield from leading(solver)
    elif pos == 4:
        yield from fourths(solver)
    else:
        g = space(pos)
        assert len(g) == {2: 13, 6: 18}[pos]
        for x, size in orbit_reps(g, range(1 << len(g))):
            yield combine(x, g), size


def run(pos, args):
    from pysat.solvers import Solver
    t = monotonic()
    counts = Counter()
    for z, size in candidates(pos, args.solver):
        assert not z & AT[pos]
        counts['all'] += size
        if not outside(z):
            counts['orbit span'] += size
            continue
        counts['tested'] += size
        counts['queries'] += 1
        delta = rows(z)
        clauses = list(arc_query(delta) if args.arcs else joint_query(delta))
        clauses.append([Y[min(delta)]])  # exchange the covers if needed
        with Solver(name=args.solver, bootstrap_with=clauses) as sat:
            if sat.solve() is not False:
                raise RuntimeError(('Collision', pos, sorted(delta), sat.get_model()))
        if counts['queries'] % 100 == 0:
            print("Progress", pos, counts['queries'], round(monotonic()-t, 2), flush=True)
    expected = {1: (11840, 370, 94), 2: (8192, 16, 56), 4: (240, 0, 40),
                6: (262144, 16, 894)}
    assert (counts['all'], counts['orbit span'], counts['queries']) == expected[pos]
    print("Place", pos, dict(counts), "excluded", round(monotonic()-t, 2), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--places", type=int, nargs='+', default=[2, 6, 1, 4], choices=[1, 2, 4, 6])
    p.add_argument("--solver", default="cadical195")
    p.add_argument("--arcs", action="store_true")
    opts = p.parse_args()
    for place in opts.places:
        run(place, opts)
