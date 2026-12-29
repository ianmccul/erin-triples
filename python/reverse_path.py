"""Test whether the missing long passage can connect two short words.

The interval W, including both end starts, must use exactly one start per
pair of suffixes. Its reflected copy supplies the other one. This script
uses the compiled generator only when --connectors is supplied.
See reverse-runs.md. Python 3.10+ and python-sat, with assertions enabled.
"""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

from boundary import BOBS, PLAINS, POS, P_ORDER
from boundary_space import SUFFIX
from check_kinds import NEXT
from check_parts import BELLS, EVEN
from long_repeat import play
from reverse_runs import STR, cases, endpoints, flip, inverse, kind, mul, suffix


def paint_choices(g, allowed):
    variable = 7561
    empty = -variable
    x = {}

    def paint(s, a):
        # x[s] means s belongs to W. Each unused suffix breaks a cycle.
        if s in x:
            assert x[s] == a
            return
        x[s] = a
        z = suffix(g, s)
        if z in allowed:
            paint(z, -a)

    for s in sorted(set(SUFFIX)-allowed):
        paint(s, empty)
    for s in sorted(SUFFIX):
        if s not in x:
            variable += 1
            paint(s, variable)
    return x


def choice_key(t, ends, groups):
    """Free suffix choices for W up to reversing the ordinary path.

    Normalize its last row to rounds. The path constraints depend only on
    its first row, forced suffixes and the unordered alternating choices.
    """
    head, q, removed = ends
    tail = BELLS
    allowed = set(SUFFIX)-removed | {z[3:] for z in (head, tail, q, t[3])}
    assert len(allowed) == groups+2-len(t[1])-len(t[2])
    x = paint_choices(t[0], allowed)
    required = {7561, x[head[3:]], x[tail[3:]]}
    assert not any(-a in required for a in required)
    l = inverse(mul(head, STR))
    assert l not in EVEN and flip(l, head) == tail
    backwards = head > flip(l, tail)

    def key(rev):
        slots = defaultdict(list)
        for s, a in x.items():
            slots[a].append(suffix(l, s) if rev else s)
        fixed = tuple(sorted(u for a in required for u in slots[a]))
        pairs = []
        for a in sorted(slots):
            if a in required or -a in required or a < 0:
                continue
            b, c = sorted((tuple(sorted(slots[a])), tuple(sorted(slots[-a]))))
            assert b and len(b) == len(c)
            pairs.append((b, c))
        assert len(fixed)+sum(len(b) for b, c in pairs) == 1+(groups-len(t[1]+t[2]))//2
        return flip(l, tail) if rev else head, fixed, tuple(sorted(pairs))

    if head == flip(l, tail):
        return min(key(True), key(False))
    return key(backwards)


def group_fours(data, records, ends, groups):
    """Keep one query per choice list for the pure four-cycle cases."""
    keep = set()
    covered = {}
    for t in sorted(data, key=lambda z: (z not in records, z)):
        if kind(t[0]) != (4,):
            keep.add(t)
            continue
        k = choice_key(t, ends(t), groups)
        if k in covered:
            u = covered[k]
            assert len(t[1]+t[2]) == len(u[1]+u[2])
            continue
        covered[k] = t
        keep.add(t)
    print('Four-cycle path problems', len(covered), 'duplicates removed', len(data-keep),
          flush=True)
    return keep


def formula(t, depth=1):
    return path_formula(t, endpoints(t), 840, depth)


def path_formula(t, ends, groups, depth):
    g, w, v, r = t[:4]
    head, q, removed = ends
    tail = BELLS
    # The two end pairs in the connectors are part of W and its reverse.
    allowed = set(SUFFIX)-removed | {z[3:] for z in (head, tail, q, r)}
    assert len(allowed) == groups+2-len(w)-len(v)
    clauses = []

    def vertex(a):
        return 1+POS[a]

    def edge(a, c):
        return 2521+2*POS[a]+c

    def exact(lits, condition):
        clauses.append([-condition, *lits])
        clauses.extend([condition, -u] for u in lits)
        clauses.extend([-u, -v] for u, v in combinations(lits, 2))

    clauses.append([7561])
    empty = -7561
    x = paint_choices(g, allowed)
    for s in sorted(SUFFIX):
        exact([vertex(u) for u in sorted(SUFFIX[s])], x[s])
        z = suffix(g, s)
        if z in allowed:
            assert x[s] == -x[z]
        else:
            assert (x[s], x[z]) == (empty, empty)
    clauses.extend(([vertex(head)], [vertex(tail)]))

    incoming = defaultdict(list)
    outgoing = defaultdict(list)
    arcs = {}
    for u in P_ORDER:
        if u == tail:
            continue
        for c, z in enumerate(NEXT[u]):
            if z == head:
                continue
            a = edge(u, c)
            outgoing[u].append((a, z))
            incoming[z].append((a, u))
            arcs[a] = u, c, z
    for data, terminal in ((outgoing, tail), (incoming, head)):
        for u in P_ORDER:
            if u == terminal:
                continue
            e = data[u]
            exact([a for a, z in e], vertex(u))
            clauses.append([-vertex(u), *(vertex(z) for a, z in e)])
            clauses.append([-vertex(u), *(x[z[3:]] for a, z in e)])
        if depth:
            # Redundant implications for nearby predecessors and successors.
            for s in sorted(SUFFIX):
                if s != terminal[3:]:
                    clauses.append([-x[s], *(x[z[3:]] for u in SUFFIX[s] for _, z in data[u])])
            for u in P_ORDER:
                if u == terminal:
                    continue
                front = [u]
                for i in range(depth+1):
                    front = [z for b in front for _, z in data[b]]
                    if terminal in front or not front:
                        break
                    if i > 0:
                        clauses.append([-vertex(u), *(x[z[3:]] for z in front)])
                        clauses.append([-vertex(u), *(vertex(z) for z in front)])
    # A path cannot contain any separate circuit.
    for c, family in enumerate((PLAINS, BOBS)):
        for cycle in family:
            if all(edge(u, c) in arcs for u in cycle):
                clauses.append([-edge(u, c) for u in cycle])
    return clauses, arcs, x


def positive_check():
    """The 415-bob open example supplies a model with a 413-call W."""
    from reverse_examples import words
    t = '7235164 FPBBPPP BPPBBPP 1237546'.split()
    word = words()['A'][6:419][::-1]
    head, q, taken = endpoints(t)
    path, end = play(head, word)
    assert len(path) == 413 and end == BELLS
    chosen = path+[end]
    v = {s[3:] for s in chosen}
    assert len(v) == len(chosen)
    other = {suffix(t[0], s) for s in v}
    assert v.isdisjoint(other) and v | other | taken == set(SUFFIX)
    for level in (0, 1, 2):
        clauses, arcs, x = formula(t, level)
        model = {1+POS[u] for u in chosen}
        model.update(2521+2*POS[u]+int(b == 'B') for u, b in zip(path, word))
        model.update(x[s] for s in v if x[s] > 0)
        model.add(7561)
        assert all((x[s] > 0) == (abs(x[s]) in model) for s in v)
        assert all(any((y > 0) == (abs(y) in model) for y in clause) for clause in clauses)
    print('Checked a complete 413-call path and its reflection', flush=True)


def prepare(low, gap, path):
    expected = {t for k in range(max(low, 412), 419) for t in cases(k, gap)[1]}
    if path is None:
        assert low >= 412
        return expected
    assert not gap
    all_cases = set()
    for line in path.read_text().splitlines():
        t = tuple(line.split())
        g, x, y, r = t
        assert g not in EVEN and r in EVEN
        assert len(x) <= len(y) and x[0] != x[-1] and y[0] != y[-1]
        assert set(x+y) == {'P', 'B'} and len(x+y) % 2 == 0
        assert len(x) != len(y) or x <= y
        if 420-len(x+y)//2 < low:
            continue
        assert t not in all_cases
        endpoints(t)
        all_cases.add(t)
    assert {t for t in all_cases if len(t[1]+t[2]) <= 16} == expected
    return all_cases


def extract(t, arcs, positives, head=None, groups=840):
    """Return the path word and the arc numbers of each separate circuit."""
    if head is None:
        head = endpoints(t)[0]
    graph = {u: (a, b, z) for a, (u, b, z) in arcs.items() if a in positives}
    assert 2*len(graph) == groups-len(t[1]+t[2])
    path, u = [], head
    while u != BELLS:
        a, b, u = graph.pop(u)
        path.append('PB'[b])
    circuits = []
    while graph:
        cycle = []
        u = first = next(iter(graph))
        while u in graph:
            a, b, u = graph.pop(u)
            cycle.append(a)
        assert u == first
        circuits.append(cycle)
    return ''.join(path), circuits


def exclude(clauses, arcs, cycles):
    for cycle in cycles:
        assert len(cycle) == len(set(cycle)) > 0
        assert all(arcs[a][2] == arcs[b][0] for a, b in zip(cycle, cycle[1:]+cycle[:1]))
        clauses.append([-a for a in cycle])


def solve(t, solver, depth=1, initial=()):
    """Kissat is single-shot. Rebuild after removing any separate circuits."""
    from pysat.solvers import Solver
    clauses, arcs, _ = formula(t, depth)
    cuts = list(initial)
    exclude(clauses, arcs, cuts)
    while True:
        with Solver(name=solver, bootstrap_with=clauses) as sat:
            while True:
                answer = sat.solve()
                if answer is False:
                    return clauses, cuts
                if answer is not True:
                    raise RuntimeError(('Inconclusive', t))
                path, extra = extract(t, arcs, set(sat.get_model()))
                if not extra:
                    raise RuntimeError(('Connected path found', t, path))
                exclude(clauses, arcs, extra)
                cuts.extend(extra)
                if solver.startswith('kissat'):
                    break
                sat.append_formula(clauses[-len(extra):])


def check(task):
    t, solver, depth, record = task
    if record:
        clauses, arcs, _ = formula(t, depth)
        if len(record) == 9:
            exclude(clauses, arcs, record[7])
        assert len(record) in (8, 9)
        assert record[0] == list(t) and record[-1] == 'UNSAT'
        assert record[1] == solver and record[2] == depth
        assert record[4] == len(clauses)
        assert record[5] == hashlib.sha256(repr(clauses).encode()).hexdigest()
    else:
        solve(t, solver, depth)
    return 420-len(t[1]+t[2])//2


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--minimum', type=int, default=412)
    p.add_argument('--gap', action='store_true')
    p.add_argument('--connectors', type=Path)
    p.add_argument('--solver', default='kissat404',
                   help='Use cadical195 for incremental deletion of circuits')
    p.add_argument('--depth', type=int, choices=(0, 1, 2), default=1)
    p.add_argument('--jobs', type=int, default=1)
    p.add_argument('--reversals', action='store_true', help='Identify equivalent four-cycle paths')
    p.add_argument('--audit', type=Path, help='Check stored run inputs only, without solving')
    args = p.parse_args()
    assert 399 <= args.minimum <= 418 and args.jobs >= 1
    if args.minimum < 412 and not args.connectors:
        p.error('Use the longer enumeration from reverse_runs.cpp')
    positive_check()
    data = prepare(args.minimum, int(args.gap), args.connectors)
    print('Connector pairs', len(data), flush=True)
    records = {}
    if args.audit:
        for f in args.audit.glob('*.ok'):
            z = json.loads(f.read_text())
            key = tuple(z[0])
            if key in data:
                assert key not in records and z[1] in ('kissat404', 'cadical195', 'glucose42')
                records[key] = z
    if args.reversals:
        data = group_fours(data, records, endpoints, 840)
    if args.audit:
        assert data <= records.keys()
    tasks = [(t, *(records[t][1:3] if t in records else (args.solver, args.depth)), records.get(t))
             for t in sorted(data)]
    if args.jobs > 1:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            result = Counter(pool.map(check, tasks))
    else:
        result = Counter(map(check, tasks))
    print('Inputs checked' if args.audit else 'Excluded', sorted(result.items(), reverse=True))
    if not args.audit:
        print('At most', args.minimum-1, 'consecutive calls repeated backwards')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
