"""Can a true 5,002 take a small number of sixes from neither direction?

The pre-call rows of Weeks, the printed 393, and the two reversals
make up the pool. Count pre-call rows outside it. See both-ways.md.
With no --solve, print information about the formula. With --dimacs,
also write the instance for use with another solver.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from time import monotonic

from back_calls import BELLS, OTHER, WEEKS
from both_ways import row_set
from course_prefix import ID, ROWS, calls, examples, prefix
from pysat.card import CardEnc
from pysat.solvers import Solver


def make(d, encoding, restrict, control):
    words = examples()
    w, v = words['468'], words['393']
    pool = row_set(w) | row_set(v) | row_set(w[::-1]) | row_set(v[::-1])
    assert len(pool) == 1362
    start = w if control else ''
    if control:
        # Remove one actual pre-call row. The reference now costs exactly one.
        pool.remove(list(prefix(w))[1][0])
    q, lists, arcs = calls(start, None)
    outside = [r for r in ROWS if r not in pool and r[3:] != '4567']
    assert len(outside) == 1156+int(control)
    if restrict == 'other':
        q.extend([[-j] for j, m in lists.items() if m in (WEEKS, OTHER)])
    elif restrict == 'weeks':
        q.append([j for j, m in lists.items() if m == WEEKS])
    else:
        assert restrict == 'any'
    xs = [ID[r] for r in outside]
    if restrict != 'other':
        q.append(xs)
    top = max(abs(i) for line in q for i in line)
    q.extend(CardEnc.atmost(lits=xs, bound=d, top_id=top, encoding=encoding).clauses)
    return q, outside, lists, arcs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('limit', type=int)
    p.add_argument('--solver', '--solve', dest='solver')
    p.add_argument('--dimacs', type=Path)
    p.add_argument('--encoding', type=int, default=1)
    p.add_argument('--lists', choices=['any', 'other', 'weeks'], default='any')
    p.add_argument('--control', action='store_true')
    a = p.parse_args()
    if not __debug__ or not 0 <= a.limit <= 834:
        p.error('Use assertions and a limit between 0 and 834')
    if a.control and a.lists != 'any':
        p.error('Use --control with the default list setting')
    q, outside, possible, arcs = make(a.limit, a.encoding, a.lists, a.control)
    data = q.dimacs()
    if a.dimacs:
        a.dimacs.write_bytes(data)
    print('Input', a.limit, a.lists, a.encoding, len(q), sha256(data).hexdigest(), flush=True)
    if not a.solver:
        return
    start = monotonic()
    with Solver(name=a.solver, bootstrap_with=q) as solver:
        ok = solver.solve()
        assert ok is not None
        print('SAT' if ok else 'UNSAT', a.limit, a.solver,
              round(monotonic()-start, 3), flush=True)
        if a.control:
            assert ok == (a.limit >= 1)
        if not ok:
            return
        model = set(solver.get_model())
    rows = [r for r in outside if ID[r] in model]
    m, = [s for j, s in possible.items() if j in model]
    print('List', *m, 'outside rows', len(rows), *rows)
    assert 1 <= len(rows) <= a.limit
    circuit = {r: (c, t) for j, (r, c, t) in arcs.items() if j in model}
    assert len(circuit) == 834 and set(circuit) == {t for _, t in circuit.values()}
    r = BELLS
    word = ''
    while True:
        c, r = circuit.pop(r)
        word += c
        if r == BELLS:
            break
    print('Circuit from rounds', len(word), word)
    print('Rows in separate circuits', len(circuit))
    if a.control:
        assert not circuit and word == examples()['468']


if __name__ == '__main__':
    main()
