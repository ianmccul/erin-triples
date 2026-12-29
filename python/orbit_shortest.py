"""How short can two single round blocks sharing a symmetry be at distance 108?

See orbit-exchange.md. Python 3.10 or later, with python-sat and assertions.
"""

import argparse
from itertools import combinations
from time import monotonic

from boundary import BOBS, PLAINS, P_ORDER, POS
from check_kinds import BACK, BELLS, NEXT, TR
from orbit_exchange import HEADS, WORDS, Z, obligations, ring_all
from same_place import SUFFIX, Y, arc_query, joint_query


def cycles(name):
    tr = {}
    for word in name.split(','):
        tr.update(dict(zip(word, word[1:]+word[:1])))
    return str.maketrans(tr)


def groups(components):
    """Even relabellings, plus reversal followed by an odd relabelling."""
    _, x, _ = ring_all(HEADS, WORDS[0], 3)
    shifts = set()
    stabilizer = 0
    for flip in (False, True):
        for tr in TR:
            def act(r):
                return (BACK[r] if flip else r).translate(tr)

            if {act(r) for r in Z} != Z:
                continue
            stabilizer += 1
            if all(act(act(r)) == r for r in Z) and any(act(r) != r for r in Z):
                # An invariant component is interchanged between the two
                # covers. Reversing the component's assignment cannot help.
                assert any({act(r) for r in x & c} == c - x for c in components)
            if all(act(act(act(r))) == r for r in Z):
                assert not flip
                shifts.add(act(BELLS))
    assert stabilizer == 36
    expected = {BELLS}
    names = ('234', '567', '234,567', '234,576')
    for name in names:
        tr = cycles(name)
        g = BELLS.translate(tr)
        h = g.translate(tr)
        assert g != h and h.translate(tr) == BELLS
        expected.update([g, h])
    assert expected == shifts and len(shifts) == 9
    return names


def arc(r, b, j):
    return 4225 + 2*POS[r] + b + 5040*j


def formula(name, demands):
    # The same variables for start rows in both covers, complemented on Z.
    # Arcs are independent, without any symmetry restriction.
    q = list(joint_query(Z, partial=True)) + list(arc_query(Z, partial=True))
    q.append([Y[min(Z)]])
    for b, orbits in enumerate((PLAINS, BOBS)):
        for orb in orbits:
            for j in (0, 1):
                q.append([-arc(r, b, j) for r in orb])
    tr = cycles(name)
    assert {r.translate(tr) for r in Z} == Z
    for r in P_ORDER:
        q.append([-Y[r], Y[r.translate(tr)]])

    def least(group):
        a = sorted(group)
        b = sorted(r.translate(tr) for r in a)
        c = sorted(r.translate(tr) for r in b)
        assert len({tuple(a), tuple(b), tuple(c)}) == 3
        return a < b and a < c

    costs = []
    last = max(abs(i) for t in q for i in t)
    assert last == 14304
    used = set()
    family = {frozenset(g) for g in demands}
    for group in demands:
        assert not (group & (used | Z))
        used.update(group)
        assert frozenset(r.translate(tr) for r in group) in family
        # Every demand supplies one or two common starts. For a triple
        # the other side has just two changes and at most one more row.
        choices = [Y[r] for r in sorted(group)]
        q.append(choices)
        if len(choices) == 3:
            q.append([-v for v in choices])
        if least(group):
            last += 1
            costs.append(last)
            for i, j in combinations(choices, 2):
                q.append([-i, -j, last])
    assert len(costs) == 30
    # Of the remaining common starts at most one per suffix is possible.
    for tri in SUFFIX.values():
        # A fixed suffix cannot select one of its three rotating starts.
        if set(tri) & Z:
            continue
        if tri[0][3:].translate(tr) == tri[0][3:]:
            assert all(r.translate(tr) in tri and r.translate(tr) != r for r in tri)
            q.extend([-Y[r]] for r in tri)
            continue
        if not least(tri):
            continue
        options = [Y[r] for r in tri if r not in used]
        if len(options) == 1:
            costs.append(options[0])
        elif options:
            last += 1
            costs.append(last)
            q.extend([-v, last] for v in options)
    assert len(costs) == len(set(costs))
    # At 270 sixes only 24 extra orbits of three are possible.
    return q, costs, last


def circuits(model, j):
    todo = {r for r in P_ORDER if (Y[r] in model) ^ bool(j and r in Z)}
    assert len(todo & Z) == 108
    assert 198 <= len(todo) <= 270
    while todo:
        head = r = min(todo)
        path = []
        while r in todo:
            todo.remove(r)
            b, = [b for b in (0, 1) if arc(r, b, j) in model]
            path.append((r, b))
            r = NEXT[r][b]
        assert r == head
        yield path


def check(name, demands, solver):
    from pysat.card import ITotalizer
    from pysat.solvers import Solver

    start = monotonic()
    q, cost, last = formula(name, demands)
    cuts = 0
    with ITotalizer(lits=cost, ubound=24, top_id=last) as tree, Solver(
            name=solver, bootstrap_with=q+tree.cnf.clauses) as sat:
        # The first three passes only accelerate the final exclusion.
        for bound in (12, 19, 22, 24):
            while True:
                answer = sat.solve(assumptions=[-tree.rhs[bound]])
                if answer is False:
                    break
                assert answer is True
                model = set(sat.get_model())
                before = cuts
                for j in (0, 1):
                    paths = list(circuits(model, j))
                    assert sum(map(len, paths)) <= 198 + 3*bound
                    for p in paths:
                        if sum(r in Z for r, b in p) < 108:
                            sat.add_clause([-arc(r, b, j) for r, b in p])
                            cuts += 1
                if before == cuts:
                    raise RuntimeError(("Two short blocks", name, model))
            print(name, 198+3*bound, "excluded", cuts, "cuts",
                  round(monotonic()-start, 3), "seconds", flush=True)


def main():
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--solver", default="cadical195")
    p.add_argument("--group", nargs="+")
    args = p.parse_args()
    components, demands = obligations(details=True)
    names = groups(components)
    for name in args.group or names:
        assert name in names
        check(name, demands, args.solver)


if __name__ == '__main__':
    main()
