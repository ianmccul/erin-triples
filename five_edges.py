"""An alternative to the joint clauses of five_bells.py.

Keep the calls between successive starts as variables. Also forbid
an internal circuit made entirely of one call. See five-bells.md.
"""
import argparse
from collections import defaultdict
from itertools import combinations

from five_bells import CALL, HI, ROWS, SIXES, cases, move, rep, starts, valid


def formula(case):
    assert valid(case)
    r, q, a, t = starts(case)[:4]
    ids = {}
    clauses = []

    def num(side, row, call=-1):
        key = side, row if side else rep(row), call
        return ids.setdefault(key, len(ids)+1)

    def one(literals):
        assert literals and len(set(map(abs, literals))) == len(literals)
        clauses.append(tuple(literals))
        clauses.extend((-i, -j) for i, j in combinations(literals, 2))

    def active(bit, values):
        # Exactly one selected value if bit is set, otherwise none.
        clauses.append((-bit, *values))
        clauses.extend((bit, -v) for v in values)
        clauses.extend((-i, -j) for i, j in combinations(values, 2))

    for s in SIXES:
        one([num(0, s), num(1, s), num(1, move(HI, s))])

    for side, first, last in ((0, r, q), (1, a, t)):
        def proj(u):
            return u if side else rep(u)

        def selected(u):
            return num(side, u)

        vertices = [u for u in ROWS if u == proj(u)]
        head, tail = proj(first), proj(last)
        leaving, entering = defaultdict(list), defaultdict(list)
        edges = {}
        before = defaultdict(dict)
        for u in vertices:
            for b, w in enumerate(CALL[u]):
                v = proj(w)
                before[v][b] = u
                if u == tail or v == head:
                    continue
                edge = num(side, u, b)
                leaving[u].append(edge)
                entering[v].append(edge)
                edges[u, b] = edge

        rotations = defaultdict(list)
        for u in vertices:
            assert sorted(before[u]) == [0, 1]
            if u != tail:
                active(selected(u), leaving[u])
            if u != head:
                active(selected(u), entering[u])
            if u in (head, tail):
                clauses.append((selected(u),))
            # These short clauses also follow from the edge variables.
            if u != head:
                clauses.append((-selected(u), *(selected(before[u][b]) for b in (0, 1)
                                               if before[u][b] != tail)))
            if u != tail:
                clauses.append((-selected(u), *(selected(v) for v in CALL[u] if proj(v) != head)))
            rotations[proj(u[3:])].append(selected(u))
        for s, values in rotations.items():
            assert len(values) == 3
            active(selected(s), values)

        for b, length in ((0, 7), (1, 5)):
            seen = set()
            for u in vertices:
                if u in seen:
                    continue
                block = []
                v = u
                while v not in seen:
                    seen.add(v)
                    block.append((v, b))
                    v = proj(CALL[v][b])
                assert v == u and len(block) == length
                if all(e in edges for e in block):
                    clauses.append(tuple(-edges[e] for e in block))
    assert len(ids) == 12592
    return ids, clauses


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gap', action='store_true')
    parser.add_argument('--index', type=int)
    parser.add_argument('--dimacs')
    parser.add_argument('--solve', action='store_true')
    parser.add_argument('--solver', default='cadical195')
    args = parser.parse_args()
    batch = cases(args.gap, verbose=True)
    if args.index is not None:
        batch = [batch[args.index]]
    if args.dimacs:
        if len(batch) != 1:
            parser.error('--dimacs also requires --index')
        ids, clauses = formula(batch[0])
        with open(args.dimacs, 'w') as f:
            print('p cnf', len(ids), len(clauses), file=f)
            for clause in clauses:
                print(*clause, 0, file=f)
    if args.solve:
        from pysat.solvers import Solver
        for c in batch:
            ids, clauses = formula(c)
            with Solver(name=args.solver, bootstrap_with=clauses) as solver:
                if solver.solve() is not False:
                    raise RuntimeError(('Possible path cover', c))
                print('UNSAT', *c, flush=True)
