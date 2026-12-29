"""Can a partition of the rows with a given symmetry give two round blocks?

The required group preserves the rows of each block separately. Its
elements need not preserve a single start or call. See block-partition.md.
Keep assertions enabled. Requires python-sat for the search.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import gcd
from time import monotonic

from boundary import BOBS, PLAINS
from check_kinds import NEXT, SRC
from check_parts import BELLS, EVEN, ROWS
from five_bells import joint_clauses
from four_quarters import closed
from long_repeat import F, total
from start_symmetry import operation
from suffix_symmetry import action, classes, conjugate, group, orbits

# Minimal groups of order at least 16, and the dihedral group of order 14.
TESTS = {
    15: '1235476 1342675', 16: '1234675 1245367', 25: '1234675 2315476',
    26: '1235476 2461573', 27: '1243675 3412576', 28: '1235674 1462735',
    29: '1235476 4561273', 30: '1235476 4561237', 31: '1235476 1463725',
    32: '1234675 1325476', 33: '1234675 1325467', 34: '1234576 2341657',
    35: '1234576 2316745', 36: '1234576 1365724', 37: '1234576 1235467 2143567',
    38: '1234576 1325467 6452317', 39: '1234576 1235647', 40: '1342675 2357416',
    41: '1235476 2145637', 42: '1235476 2143657', 43: '1235476 1245637',
    44: '1234675 1567234', 45: '1234576 1342657', 46: '1234675 1243576 1324576',
    47: '1234576 1235467 1452367', 48: '1325476 2143657',
}

STARTS = sorted(EVEN)
AT = defaultdict(list)
BEFORE = defaultdict(list)
for r in STARTS:
    AT[r[3:]].append(r)
    for t in NEXT[r]:
        BEFORE[t].append(r)
VERTEX = {r: 841+3*i for i, r in enumerate(STARTS)}


def coverage():
    groups = classes()
    for j, gens in TESTS.items():
        assert groups[j][2] == gens.split()
    for i, (m, _, gens) in enumerate(groups):
        if m < 14:
            break
        elements = group(gens)
        assert len(elements) == m
        candidates = [j for j in sorted(TESTS) if not m % groups[j][0]
                      and (m == 14 or groups[j][0] > 14)]
        assert any(all(conjugate(x, t) in elements for t in TESTS[j].split())
                   for j in candidates for x in ROWS)
    assert [m for m, _, _ in groups if 12 < m < 16] == [14]
    print('All groups of order above 14 covered by', len(TESTS)-1, 'tests')
    print('The remaining group of order 14 is test 48')


def equal_sum(weights, clauses, top):
    """Encode sum(weights[i-1]*bit[i]) = 0 by partial sums."""
    assert sum(weights) == 0 and any(weights)
    terms = [(abs(t), i if t > 0 else -i)
             for i, t in enumerate(weights, 1) if t]
    terms.sort(key=lambda p: (-p[0], abs(p[1])))
    target = sum(t for t in weights if t > 0)
    left = 2*target
    prev = {0: None}
    for w, bit in terms:
        left -= w
        states = {}
        for a, flag in prev.items():
            for lit, b in ((-bit, a), (bit, a+w)):
                clause = ([-flag] if flag else []) + [-lit]
                if b <= target <= b+left:
                    if not left:
                        continue
                    if b not in states:
                        top += 1
                        states[b] = top
                    clause.append(states[b])
                clauses.append(clause)
        prev = states
    return top


def normalized(values):
    d = gcd(*values)
    if not d:
        return ()
    if next(x for x in values if x) < 0:
        d = -d
    return tuple(x//d for x in values)


def positions(blocks):
    return {s: i for i, w in enumerate(blocks, 1) for s in w}


def possible(elements, blocks, halves=False):
    """A small necessary test on suffix orbits before solving for full paths."""
    n = len(blocks)
    pos = positions(blocks)
    # For each start orbit in each block use two bits for whether the
    # values 1 and 0 occur. They can both occur at different starts.
    operators = [operation(g) for g in sorted(elements)]
    index = {}
    width = 0
    for r in STARTS:
        if r not in index:
            width += 1
            for op in operators:
                assert index.setdefault(op(r), n+width) == n+width
    clauses = set()

    def push(lits):
        z = set(lits)
        if not any(-x in z for x in z):
            clauses.add(tuple(sorted(z)))

    def require(bits):
        # In each translated solution a false literal requires another
        # literal in this clause to be true.
        for j, (_, opposite) in enumerate(bits):
            push([-opposite, *(a for i, (a, _) in enumerate(bits) if i != j)])

    for side in (0, 1):
        def bit(r, negate=False):
            x = index[r]+side*2*width
            return (x+width, x) if negate else (x, x+width)

        def flag(s):
            return pos[s]*(1-2*side)

        for w in blocks:
            s = w[0]
            choices = [bit(r) for r in AT[s]] + [(-flag(s), flag(s))]
            require(choices)
            for a, b in combinations(choices, 2):
                require([a[::-1], b[::-1]])
        checked = set()
        for r in STARTS:
            if index[r] not in checked:
                checked.add(index[r])
                push(bit(r))
                for side_rows in (NEXT[r], BEFORE[r]):
                    push([-bit(r)[0], *(flag(t[3:]) for t in side_rows)])
                    push([-bit(r)[0], *(bit(t)[0] for t in side_rows)])
        for key in sorted(SRC):
            src = sorted(SRC[key])
            rows = src + [F[u] for u in src]
            for clause in joint_clauses():
                require([bit(rows[i], v) for i, v in clause])

    cnf = list(sorted(clauses))
    cnf.append([1])  # Name the block using the first orbit.
    cnf.append(list(range(-1, -n-1, -1)))
    top = n+4*width
    rows = zip(*(total(o) for o in blocks))
    for eq in sorted(set(map(normalized, rows))):
        if eq:
            top = equal_sum(eq, cnf, top)
    if halves:
        from pysat.card import CardEnc, EncType
        # For D14 there are 72 orbits, of sizes 7 and 14. Count each
        # orbit once per seven suffixes, including repeated literals.
        assert all(len(o) % 7 == 0 for o in blocks)
        z = [i for i, o in enumerate(blocks, 1) for _ in range(len(o)//7)]
        assert len(z) == 120
        cnf.extend(CardEnc.equals(z, 60, top_id=top, encoding=EncType.totalizer).clauses)
    return cnf


def arc(r, b):
    return VERTEX[r]+1+b


def actual(blocks, forbid_pure=True):
    """One bit per orbit for the rows used, free starts and calls everywhere."""
    clauses = []
    pos = positions(blocks)

    def exact(values, bit):
        clauses.append([-bit, *values])
        clauses.extend([bit, -v] for v in values)
        clauses.extend([-a, -b] for a, b in combinations(values, 2))

    for s in sorted(AT):
        exact([VERTEX[r] for r in AT[s]], pos[s])
    incoming = defaultdict(list)
    for r in STARTS:
        for b, t in enumerate(NEXT[r]):
            incoming[t].append(arc(r, b))
    for r in STARTS:
        v = VERTEX[r]
        exact([arc(r, 0), arc(r, 1)], v)
        exact(incoming[r], v)
        for side in (NEXT[r], BEFORE[r]):
            clauses.append([-v, *(VERTEX[t] for t in side)])
            clauses.append([-v, *(pos[t[3:]] for t in side)])
    if forbid_pure:
        for c, family in enumerate((PLAINS, BOBS)):
            for cycle in family:
                clauses.append([-arc(r, c) for r in cycle])
    return clauses


def cycles(graph):
    while graph:
        start = r = min(graph)
        word, path = [], []
        while r in graph:
            b = graph.pop(r)
            path.append(arc(r, b))
            word.append('PB'[b])
            r = NEXT[r][b]
        assert r == start
        yield start, ''.join(word), path


def trial(sat, assignment, pos, budget):
    """Return an impossible subset, a true word, or None for deferred work."""
    count = 0
    while True:
        if budget:
            if count >= 8:
                return None
            sat.conf_budget(budget)
            result = sat.solve_limited(assumptions=assignment)
        else:
            sat.conf_budget(-1)
            result = sat.solve(assumptions=assignment)
        if result is None:
            assert budget
            return None
        if not result:
            core = sat.get_core()
            assert core and set(core) <= set(assignment)
            return core
        model = set(sat.get_model())
        graph = {r: c for r in STARTS for c in range(2) if arc(r, c) in model}
        yes = set(assignment)
        chosen = {s for s, i in pos.items() if i in yes}
        assert {r[3:] for r in graph} == chosen and len(chosen) == len(graph)
        circuits = list(cycles(graph.copy()))
        if len(circuits) == 1:
            r, word, _ = circuits[0]
            assert len(closed(r, word)) == 6*len(chosen)
            return r, word
        for _, _, path in circuits:
            # A solution containing this circuit cannot include an extra suffix.
            edges = set(path)
            t = next(u for u, b in graph.items() if arc(u, b) not in edges)
            sat.add_clause([-pos[t[3:]], *(-a for a in path)])
        count += 1


def symmetries(gens, elements, blocks):
    """Permutations of the orbits under the group normalizer."""
    pos = positions(blocks)
    result = set()
    for x in sorted(ROWS):
        if all(conjugate(x, t) in elements for t in gens):
            p = tuple(pos[action(x, o[0])] for o in blocks)
            assert sorted(p) == list(range(1, len(blocks)+1))
            result.add(p)
    return sorted(result)


def check(k, name='cadical195', halves=False):
    from pysat.solvers import Solver
    t = monotonic()
    gens = TESTS[k].split()
    elements = group(gens)
    blocks = list(orbits(elements))
    pos = positions(blocks)
    maps = symmetries(gens, elements, blocks)
    assert len(elements) >= 14
    n = len(blocks)
    print('Group', k, 'order', len(elements), 'orbits', n, 'normalizer images', len(maps), flush=True)
    seen = rejected = 0
    with Solver(name=name, bootstrap_with=possible(elements, blocks, halves)) as master, \
         Solver(name=name, bootstrap_with=actual(blocks, halves or len(elements) > 14)) as sat:
        while master.solve():
            model = set(master.get_model())
            a = [i if i in model else -i for i in range(1, n+1)]
            size = sum(len(blocks[i-1]) for i in a if i > 0)
            assert not halves or size == 420
            if size > 420:
                a = [-i for i in a]
            # The first two trials are short. If neither succeeds, finish
            # the deferred ones without a budget before eliminating anything.
            pair = [None, None]
            core = None
            for budget in (400, 0):
                for side in (0, 1):
                    if pair[side] is not None:
                        continue
                    z = a if not side else [-i for i in a]
                    out = trial(sat, z, pos, budget)
                    if isinstance(out, list):
                        core = out
                        break
                    pair[side] = out
                if core:
                    break
            if not core:
                (r, u), (s, v) = pair
                assert set(closed(r, u)+closed(s, v)) == ROWS
                raise RuntimeError(('Two blocks', k, r, u, s, v))
            for p in maps:
                lits = [p[abs(i)-1]*(1 if i > 0 else -1) for i in core]
                master.add_clause(lits)
                master.add_clause([-x for x in lits])
            seen += 1
            rejected += len(core)
            if seen % 5000 == 0:
                print('Progress', k, seen, round(monotonic()-t, 1), flush=True)
        assert master.get_status() is False
    print('Excluded', k, seen, 'cores', round(rejected/max(1, seen), 2),
          'mean size', round(monotonic()-t, 2), 's', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--coverage', action='store_true')
    parser.add_argument('--groups', type=int, nargs='+', choices=TESTS)
    parser.add_argument('--solver', default='cadical195')
    parser.add_argument('--halves', action='store_true', help='Test group 48 with equal blocks only')
    opts = parser.parse_args()
    if opts.halves:
        if opts.groups and opts.groups != [48]:
            parser.error('--halves applies to group 48')
        opts.groups = [48]
    if opts.coverage:
        coverage()
    if not opts.coverage or opts.groups:
        for label in opts.groups or TESTS:
            check(label, opts.solver, opts.halves)
