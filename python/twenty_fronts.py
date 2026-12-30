"""Twenty full Q-sets in a pentagon force the known 5,039.

Python 3.10+ with python-sat. Work on the 840 even rows just before
calling positions, counting the final row too. Use no list of previous designs.
See twenty-fronts.md. Run with assertions enabled.
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.formula import CNF
from pysat.solvers import Solver

from parker_10817 import aligned
from check_394 import BELLS, START, CALLING, ring, nxt, fillings, parity
from check_kinds import (NEXT, SRC, components, matchings, minimum,
                         reduce_switches, switches)

RIM = '12634'
ROWS = sorted(r for r in map(''.join, permutations(BELLS)) if not parity(r))
ID = {r: i+1 for i, r in enumerate(ROWS)}
assert len(ROWS) == 2520
BY_FRONT = defaultdict(list)
for r in ROWS:
    BY_FRONT[r[:4]].append(r)


def shape(t):
    x, = set(RIM) - set(t)
    return ''.join('N' if (RIM.index(c)-RIM.index(x)) % 5 in (1, 4)
                   else 'F' for c in t)


def options():
    """The P/B successors in reverse are the predecessors forwards."""
    after = defaultdict(list)
    for r in ROWS:
        after[nxt(r)[0][:4]].append(r)
    for q in sorted(BY_FRONT):
        dest = after[q]
        src = []
        for r in dest:
            a, b, c, d, e, f, g = r
            t = q+f+g+d
            assert t not in nxt(r)
            src.append(t)
        assert len(src) == len(dest) == 3 and set(src) == set(BY_FRONT[q])
        for u in src:
            a, b, c, d, e, f, g = u
            assert {r for r in dest if u in nxt(r)} == {b+d+a+f+c+g+e,
                                                       b+d+a+e+c+f+g}
        yield q, src, dest


def problem():
    f = CNF()
    exceptions = []
    cells = {}
    for i, (q, src, dest) in enumerate(options()):
        cells[q] = (src, dest)
        err = 2521 + i
        exceptions.append(err)
        left, right = [list(map(ID.get, v)) for v in (src, dest)]
        for x, y in ((left, right), (right, left)):
            for j in range(3):
                # Count(y) >= Count(x), and no forbidden singleton
                # matched with itself unless the gap is here.
                f.append([-x[j], *y])
                f.append([-x[j], y[(j+1)%3], y[(j+2)%3], err])
                for a, b in combinations(y, 2):
                    f.append([-x[(j+1)%3], -x[(j+2)%3], a, b])
                f.append([-z for z in x] + [y[j]])
    f.extend(CardEnc.atmost(lits=exceptions, bound=1, top_id=f.nv,
                            encoding=EncType.seqcounter).clauses)
    back = defaultdict(list)
    for r in ROWS:
        back[r[3:]].append(ID[r])
    assert len(back) == len(cells) == 840
    for v in back.values():
        assert len(v) == 3
        f.append(v)
        for x, y in combinations(v, 2):
            f.append([-x, -y])

    orders = sorted(map(''.join, permutations(RIM, 4)))
    full = [q for q in orders if shape(q) == 'FNFN']
    other = [q for q in orders if shape(q) == 'NFNF']
    assert len(full) == len(other) == 20
    prescribed = {x for q in full for side in cells[q] for x in side}
    occupied = {r[3:] for r in prescribed}
    assert len(prescribed) == len(occupied) == 120
    for r in sorted(prescribed):
        f.append([ID[r]])

    # One side now has at most two rows. The other side has one
    # prescribed row. The bit is true exactly when the count is two.
    bits = {}
    for q in other:
        free = [[r for r in side if r in prescribed or r[3:] not in occupied]
                for side in cells[q]]
        two, three = sorted(free, key=len)
        assert len(two) == 2 and len(three) == 3
        assert len(set(three) & prescribed) == 1
        a, b = map(ID.get, two)
        c, d = map(ID.get, sorted(set(three)-prescribed))
        z = f.nv+1
        bits[q] = z
        f.extend([[-z, a], [-z, b], [z, -c], [z, -d], [z, a, b],
                  [z, -a, -b], [-z, c, d], [-z, -c, -d]])
    pairs = [(bits[q], bits[q[2:]+q[:2]]) for q in other if q < q[2:]+q[:2]]
    assert len(pairs) == 10 and {x for p in pairs for x in p} == set(bits.values())
    return f, pairs


def mixed(f, pairs, solver, progress):
    with Solver(name=solver, bootstrap_with=f) as s:
        for x, y in pairs:
            for z in (1, -1):
                a, b = z*x, -z*y
                assert s.solve(assumptions=[a, b]) is False
                s.add_clause([-a, -b])
        print('All ten pairs agree internally.')
        tries = 0
        for j in range(1, 1024):
            n = j ^ (j >> 1)
            if n == 1023:
                continue
            assumptions = [z if n >> i & 1 else -z for i, p in enumerate(pairs) for z in p]
            assert s.solve(assumptions=assumptions) is False, n
            tries += 1
            if progress and tries % 64 == 0:
                print('Mixed choices checked', tries, round(process_time(), 1), flush=True)
        assert tries == 1022
        print('All 1,022 mixed assignments excluded.')


def forbid(f, target):
    """Require at least one of the 840 counts to differ from target."""
    block = []
    for q, group in sorted(BY_FRONT.items()):
        z = f.nv+1
        xs = list(map(ID.get, group))
        assert len(xs) == 3 and 0 <= target[q] <= 3
        for w in product((0, 1), repeat=3):
            if sum(w) == target[q]:
                f.append([-z] + [-x if b else x for x, b in zip(xs, w)])
        block.append(z)
    f.append(block)


def alternate(target):
    """Count all fillings of the other table, including a possible gap."""
    swap = str.maketrans('12', '21') if parity(START) else {}
    by_cube = fillings(Counter({t.translate(swap): n for t, n in target.items()}))
    assert Counter(map(len, by_cube.values())) == {1: 40, 2: 30}
    a = {r.translate(swap) for v in by_cube.values() for r in v[0]}
    assert len(a) == len({r[3:] for r in a}) == 840 and a <= NEXT.keys()
    assert Counter(r[:4] for r in a) == target == Counter(NEXT[r][0][:4] for r in a)
    routing = {}
    for q in sorted(SRC):
        routing.update(matchings(a, q)[0])
    moves, whole, choices = switches(a, routing)
    assert len(moves) == 30 and len(choices) == 90
    # Every move preserves both tables. All 2**30 combinations
    # are independent, so this exhausts even the untested fillings.
    for left, right in moves:
        b = a - left | right
        assert len({r[3:] for r in b}) == 840
        assert Counter(x[:4] for x in b) == target == Counter(NEXT[x][0][:4] for x in b)
    fixed, base, kept = reduce_switches(routing, choices)
    minima = [minimum(p, c) for p, c in components(base, kept)]
    assert fixed == 20 and minima == [3]*10
    print('Alternate table. Every filling closes legally in at least', fixed + sum(minima), 'blocks.')


def uniform(f, pairs, solver, double):
    g = f.copy()
    for p in pairs:
        for z in p:
            g.append([z if double else -z])
    if double:
        path = ring(START, ''.join(CALLING.split()))
        assert len(set(path)) == len(path) == 5040
        pre = path[5::6]
        assert set(pre) <= ID.keys()
        target = Counter(r[:4] for r in pre)
    else:
        with Solver(name=solver, bootstrap_with=g) as s:
            assert s.solve() is True
            model = set(s.get_model())
            pre = [r for r in ROWS if ID[r] in model]
            assert len(pre) == 840
            target = Counter(r[:4] for r in pre)
        assert target == aligned()
        alternate(target)
    forbid(g, target)
    with Solver(name=solver, bootstrap_with=g) as s:
        assert s.solve() is False
    print('Unique table when each count is', 1+double, Counter(target.values()))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--solver', default='cadical195')
    ap.add_argument('--only', choices=['mixed', 'one', 'two'])
    ap.add_argument('--progress', action='store_true')
    args = ap.parse_args()
    f, pairs = problem()
    if args.only in (None, 'mixed'):
        mixed(f, pairs, args.solver, args.progress)
    if args.only in (None, 'one'):
        uniform(f, pairs, args.solver, False)
    if args.only in (None, 'two'):
        uniform(f, pairs, args.solver, True)
    print('CPU seconds', round(process_time(), 2))
