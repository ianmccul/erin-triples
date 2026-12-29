"""Test long identical intervals 2,520 changes apart in Erin Triples.

Use the output of long_repeat.cpp. See long-repeat.md. Keep assertions enabled.
"""
import argparse
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
from time import monotonic

from additive_counters import basis_values
from boundary import B, BOBS, D, P, PLAINS, POS, P_ORDER
from boundary_space import SUFFIX
from check_parts import BELLS, EVEN
from local_sign import TRIPLES, cyclic

F = {r: P[D[D[r]]] for r in EVEN}


def play(r, word):
    path = []
    for letter in word:
        path.append(r)
        r = {"P": P, "B": B, "F": F}[letter][r]
    return path, r


def unpack(line, gap):
    order, g, a, b, x, y = line.split()
    assert g in EVEN and len(a) == len(b)
    assert a.count('F') == gap and set(a+b) <= set('PBF') and 'F' not in b
    assert a[0] != b[0] and a[-1] != b[-1] and (gap or a[0] == 'P')
    shift = str.maketrans(BELLS, g)
    right = BELLS.translate(str.maketrans(g, BELLS))
    ord_g = int(order)
    assert ord_g in (2, 4, 6)
    u = BELLS
    for i in range(ord_g):
        u = u.translate(shift)
        assert (u == BELLS) == (i+1 == ord_g)
    first, left = play(BELLS, a)
    second, end = play(right, b)
    assert x == left and y == end.translate(shift) == left.translate(shift).translate(shift)
    used = {r[3:] for r in first+second}
    assert len(used) == 2*len(a)
    return g, left, right, used


def choices(g, used):
    """Fixed suffixes of the first long interval, then the alternating choices."""
    tr = str.maketrans(BELLS, g)
    remaining = set(SUFFIX)
    pairs = []
    fixed = set()
    while remaining:
        orbit = []
        s = start = min(remaining)
        while s in remaining:
            remaining.remove(s)
            orbit.append(s)
            s = s.translate(tr)
        assert s == start and len(orbit) % 2 == 0
        if used.isdisjoint(orbit):
            pairs.append([set(orbit[::2]), set(orbit[1::2])])
            continue
        i = next(j for j, x in enumerate(orbit) if x in used)
        second = False
        for v in orbit[i:]+orbit[:i]:
            if v in used:
                assert not second
                continue
            if not second:
                fixed.add(v)
            second = not second
        assert not second
    return fixed, pairs


@cache
def counters(r):
    return (*basis_values(r), *(int(cyclic(r[4:]) == t) for t in TRIPLES))


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


@cache
def delta(s):
    values = {sub(counters(q[r]), counters(r)) for r in SUFFIX[s] for q in (P, B, F)}
    v, = values
    return v


def total(suffixes):
    if not suffixes:
        return (0,)*len(counters(BELLS))
    return tuple(map(sum, zip(*(delta(s) for s in suffixes))))


def test_vectors(g, left, right, used):
    fixed, pairs = choices(g, used)
    options = []
    for a, b in pairs:
        if left[3:] in a | b:
            fixed.update(a if left[3:] in a else b)
        else:
            options.append(sub(total(b), total(a)))
            fixed.update(a)
    assert left[3:] in fixed
    tr = str.maketrans(BELLS, g)
    assert fixed | {s.translate(tr) for s in fixed} == SUFFIX.keys()-used
    return options, sub(sub(counters(right), counters(left)), total(fixed))


def excluded(columns, target, prime):
    pivots = {}
    for v in columns+[target]:
        w = [x % prime for x in v]
        for j in range(len(w)):
            if not w[j]:
                continue
            if j in pivots:
                a = w[j]
                w = [(x-a*y) % prime for x, y in zip(w, pivots[j])]
            else:
                u = pow(w[j], -1, prime)
                pivots[j] = [x*u % prime for x in w]
                break
    return any(w)


def formula(g, left, right, used):
    """The repeated path begins at left and ends at right (exclusive)."""
    prev = str.maketrans(g, BELLS)
    q = []

    def exact(lits, condition=None):
        q.append(lits if condition is None else [-condition]+lits)
        q.extend([-u, -v] for u, v in combinations(lits, 2))
        if condition is not None:
            q.extend([-u, condition] for u in lits)

    def node(r):
        return 1+POS[r]

    def arc(r, c):
        return 2521+2*POS[r]+c

    for s in SUFFIX:
        possible = [node(r) for t in (s, s.translate(prev)) for r in SUFFIX[t]]
        assert len(set(possible)) == 6
        if s in used:
            q.extend([-v] for v in possible)
        else:
            exact(possible)
    q.append([node(left)])
    entering = {}
    for r in P_ORDER:
        arcs = []
        for c, d in enumerate((P[r], B[r])):
            x = arc(r, c)
            arcs.append(x)
            entering.setdefault(d, []).append(x)
        exact(arcs, node(r))
    for r, arcs in entering.items():
        assert len(arcs) == 2
        if r == left:
            q.extend([-u] for u in arcs)
        elif r == right:
            exact(arcs)
        else:
            exact(arcs, node(r))
    for c, orbits in enumerate((PLAINS, BOBS)):
        for orb in orbits:
            q.append([-arc(r, c) for r in orb])
    return q


def check(line, gap, solver):
    from pysat.solvers import Solver
    case = unpack(line, gap)
    columns, target = test_vectors(*case)
    for prime in (2, 3):
        if excluded(columns, target, prime):
            return prime
    t = monotonic()
    q = formula(*case)
    with Solver(name=solver, bootstrap_with=q) as sat:
        if sat.solve() is not False:
            raise RuntimeError(("Unresolved interval", line))
    print("Path test", line.strip(), "excluded in", round(monotonic()-t, 3), flush=True)
    return 0


def read_all(paths, gap, upper):
    steps = {j: {} for j in range(1, upper+1)}
    cases = set()
    for p in paths:
        here = Counter()
        expected = Counter()
        for line in p.read_text().splitlines():
            if line.startswith("checked "):
                mode, a, b, k, first, nodes, ends, paired, accepted = map(int, line.split()[1:])
                assert mode == gap and 0 <= a < b <= 945
                assert a not in steps[k] and 0 < first <= nodes and ends >= paired >= accepted
                steps[k][a] = b
                expected[k] += accepted
            else:
                k = len(line.split()[2])
                assert line not in cases and k in steps
                here[k] += 1
                cases.add(line)
        assert here == expected
    for k, records in steps.items():
        current = 0
        for a, b in sorted(records.items()):
            assert a == current, (k, current, a)
            current = b
        assert current == 945
    return sorted(cases, key=lambda s: (len(s.split()[2]), s))


def main():
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("upper", type=int)
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--gap", action="store_true")
    p.add_argument("--solver", default="cadical195")
    args = p.parse_args()
    assert 1 <= args.upper < 60
    cases = read_all(args.files, args.gap, args.upper)
    print("Candidates", len(cases), Counter(len(s.split()[2]) for s in cases), flush=True)
    stats = Counter()
    for line in cases:
        reason = check(line, args.gap, args.solver)
        stats[len(line.split()[2]), reason] += 1
    for j in sorted({k for k, v in stats}):
        print(j, *(stats[j, p] for p in (2, 3, 0)))
    print("At most", 419-args.upper, "matching calls in succession")


if __name__ == "__main__":
    main()
