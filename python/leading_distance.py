"""Small changes among six starts with one bell leading.

See leading-distance.md. Use Python 3.10+ with python-sat and assertions.
"""

import argparse
from collections import Counter
from io import StringIO
from pathlib import Path
from subprocess import run

from boundary import JOINTS, P, P_ORDER
from boundary_space import SUFFIX, basis, combine, indices, insert, reduce_by, rows
from check_kinds import BACK, TR
from orbit_classes import Y
from product_tests import WORDS
from same_place import (SLOT, arc_query, differences, fixed_bell_orbit, joint_clauses, joint_query,
                        linear_clauses, projections)

LEADING = [r for r in P_ORDER if r[0] == '1']
POSITION = {r: j for j, r in enumerate(LEADING)}
SIX = '1234567 1267534 1452367 1467352 1734652 1752634'.split()
GROUPS = sorted({tuple(sorted(POSITION[r.translate(tr)] for r in SIX))
                 for tr in TR if '1'.translate(tr) == '1'})
assert len(GROUPS) == 60 and sorted(sum(GROUPS, ())) == list(range(360))

BASES = (
    [1, 2, 3, 5, 6, 7, 12, 13, 18, 20, 21, 24, 25, 28, 31,
     32, 33, 35, 39, 41, 42, 43, 46, 47, 49, 50, 51, 52, 55, 56],
    [0, 2, 6, 8, 9, 10, 13, 14, 18, 20, 22, 23, 26, 28, 31,
     32, 33, 35, 37, 38, 39, 40, 42, 43, 45, 47, 48, 52, 58, 59],
)
HALVES = BASES + tuple(sorted(set(range(60))-set(h)) for h in BASES)


def positive(a):
    """Positive definiteness by exact, fraction-free elimination."""
    n = len(a)
    old = 1
    for k in range(n):
        p = a[k][k]
        assert p > 0
        for i in range(k+1, n):
            for j in range(k+1, n):
                v = p * a[i][j] - a[i][k] * a[k][j]
                a[i][j], rem = divmod(v, old)
                assert not rem
        old = p


def check_average():
    actions = []
    for rev in (False, True):
        for tr in TR:
            if ('2' if rev else '1').translate(tr) != '1':
                continue
            def act(i):
                r = LEADING[i]
                return POSITION[(BACK[r] if rev else r).translate(tr)]
            actions.append([GROUPS.index(tuple(sorted(map(act, g)))) for g in GROUPS])
    assert len(actions) == 720
    matrix = [[0]*60 for _ in range(60)]
    for half in BASES:
        assert sorted(set(half)) == half and len(half) == 30
        # Three translates add to zero over the binary field.
        assert any(all(g[g[g[i]]] == i and
                       (int(i in half) + (g[i] in half) + (g[g[i]] in half)) % 2 == 0
                       for i in range(60)) for g in actions)
        for g in actions:
            d = [1 if i in half else -1 for i in g]
            for i, u in enumerate(d):
                for j, v in enumerate(d):
                    matrix[i][j] += 21*u*v
    # On the subspace of mean zero the all-ones matrix contributes zero.
    n = 2*len(actions)
    positive([[a + (20*n if i != j else 0) for j, a in enumerate(row)]
              for i, row in enumerate(matrix)])
    for m in range(14, 19):
        assert 20*m*(60-m) >= 21*60*min((m-14)**2, 12)


def project(z):
    return sum(1 << POSITION[r] for r in rows(z) if r[0] == '1')


def read_columns():
    generators = differences()
    assert len(generators) == 197
    columns = [project(z) for z in generators]
    assert len(basis(columns)) == 152
    forms = [sum((w >> i & 1) << j for j, w in enumerate(columns)) for i in range(360)]
    assert all(combine(sum(1 << j for j in g), forms) == 0 for g in GROUPS)
    return forms, basis((w << 2520) | z for w, z in zip(columns, generators))


def order_bits(word, order):
    return sum(((word >> i) & 1) << j for j, i in enumerate(order))


def extensions(half, forms):
    """Order 152 independent entries. The first 150 are in the chosen half."""
    rest = sorted(set(range(60)) - set(half))
    head, tail = [[i for g in t for i in GROUPS[g]] for t in (half, rest)]
    pivots = {}
    selected = []
    for i in head+tail:
        old = len(pivots)
        insert(pivots, forms[i])
        if len(pivots) != old:
            selected.append(i)
    assert len(selected) == 152 and selected[149] in head and selected[150] in tail
    # Express each coordinate in the 152 selected ones.
    tagged = basis((forms[i] << 152) | 1 << j for j, i in enumerate(selected))
    vector = [reduce_by(v << 152, tagged) for v in forms]
    assert all(v < 1 << 152 for v in vector)
    generators = [sum(((v >> j) & 1) << i for i, v in enumerate(vector)) for j in range(152)]
    for j, w in enumerate(generators):
        assert order_bits(w, selected) == 1 << j
    assert len(basis(generators)) == 152
    output = StringIO()

    def write(w):
        y = order_bits(w, tail)
        print(*(y >> (60*i) & ((1 << 60)-1) for i in range(3)), file=output)

    for j, k in enumerate(half):
        for t in sorted(range(1, 64), key=lambda x: (x.bit_count(), x)):
            if t.bit_count() % 2:
                continue
            h = sum(1 << GROUPS[k][i] for i in indices(t))
            w = combine(order_bits(h, selected), generators)
            assert order_bits(w, head) == t << (6*j)
            write(w)
    x, y = generators[-2:]
    for w in sorted([x, y, x ^ y], key=lambda a: (order_bits(a, tail[:6]).bit_count(), a))[:2]:
        assert not order_bits(w, head)
        write(w)
    return output.getvalue(), head+tail


def lift(column, tagged):
    d = reduce_by(column << 2520, tagged)
    assert d.bit_length() <= 2520 and project(d) == column
    return d


def short_columns(solver, half, forms, tagged):
    data, order = extensions(half, forms)
    result = run([solver], input=data, text=True, capture_output=True, check=True)
    lines = result.stdout.splitlines()
    assert lines.pop() == 'complete'
    assert lines.count('small 4 1800 393300 55593120 5714386200 0 54810000') == 1
    found = set()
    for line in lines:
        if line.startswith('small '):
            continue
        tag, wt, *u = line.split()
        assert tag == 'hit' and len(u) == 6
        raw = sum(int(a) << (60*i) for i, a in enumerate(u))
        w = sum(1 << order[i] for i in indices(raw))
        assert 0 < w.bit_count() == int(wt) <= 36
        assert order_bits(w, order[:180]).bit_count() <= 12
        lift(w, tagged)
        found.add(w)
    return found


def local_forbidden(z):
    """Impose the two joint tables together on the 240 internal joints."""
    for c in JOINTS:
        if '1' not in P[c[0]][:2]:
            continue
        a = c + tuple(P[r] for r in c)
        assert all('1' in r[:3] for r in a)
        slots = [SLOT[r[3:]] for r in a]
        assert len(set(slots)) == 6
        valid = []
        for d in range(64):
            change = blocked = 0
            for j, r in enumerate(a):
                switch = bool(d >> j & 1)
                def changes(s):
                    return (s in z) ^ (switch and s[0] != '1')
                if changes(r):
                    change |= 1 << j
                elif any(changes(s) for s in SUFFIX[r[3:]]):
                    blocked |= 1 << j
            if any(not (x & blocked) and x ^ change in WORDS for x in WORDS):
                valid.append(d)
        for support, value in joint_clauses(0, tuple(valid), 6):
            yield [-slots[i] if value >> i & 1 else slots[i] for i in indices(support)]


def lift_all(w, tagged, solver):
    from pysat.solvers import Solver
    base = lift(w, tagged)
    gens = differences(1)
    deps, inverse = projections(gens)
    # Keep the 315 projection equations from the unchanged-leader case.
    query = linear_clauses(deps) + list(local_forbidden(rows(base)))
    with Solver(name=solver, bootstrap_with=query) as sat:
        while True:
            ok = sat.solve()
            if ok is False:
                break
            assert ok is True
            model = set(sat.get_model())
            bits = sum(1 << i for i in range(360) if i+1 in model)
            v = sum(((a & bits).bit_count() & 1) << j for j, a in enumerate(inverse))
            z = base ^ combine(v, gens)
            assert project(z) == w
            yield frozenset(rows(z))
            sat.add_clause([-j if j in model else j for j in range(1, 361)])


def test_lifts(candidates, solver, arcs):
    from pysat.solvers import Solver
    test = arc_query if arcs else joint_query
    stats = Counter()
    survive = []
    while candidates:
        z = min(candidates, key=lambda c: (len(c), sorted(c)))
        stats[len(z)] += 1
        candidates -= fixed_bell_orbit(z)
        rules = list(test(z, partial=True)) + [[Y[min(z)]]]
        with Solver(name=solver, bootstrap_with=rules) as sat:
            status = sat.solve()
            if status is False:
                continue
            assert status is True
            survive.append(len(z))
            for tri in SUFFIX.values():
                sat.add_clause([Y[r] for r in tri])
            if sat.solve() is not False:
                raise RuntimeError(("Possible collision", sorted(z), sat.get_model()))
    return sum(stats.values()), tuple(survive)


def check_pattern(weight, orbit):
    if weight == 24:
        # One unordered matching of the other six bells.
        def take(r):
            return {frozenset(r[i:i+2]) for i in (1, 3, 5)} == {
                frozenset(pair) for pair in ('23', '45', '67')}
    elif weight == 32:
        # A distinguished pair and a partition of the remaining four.
        def take(r):
            _, b, c, d, e, f, g = r
            return ({b, f} == {'2', '3'} or {c, g} == {'2', '3'}) and (
                (d in '47') != (e in '47'))
    else:
        assert weight == 36
        return
    assert sum(1 << j for j, r in enumerate(LEADING) if take(r)) in orbit


def main():
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("program", type=Path)
    p.add_argument("--solver", default="cadical195")
    p.add_argument("--arcs", action="store_true")
    args = p.parse_args()
    check_average()
    forms, tagged = read_columns()
    short = set()
    for half in HALVES:
        hits = short_columns(args.program.resolve(), half, forms, tagged)
        print("Distinct columns in one search", Counter(w.bit_count() for w in hits), flush=True)
        short |= hits
    classify(short, tagged, args.solver, args.arcs)


def classify(short, tagged, solver, arcs):
    observed = []
    while short:
        w = min(short, key=lambda x: (x.bit_count(), x))
        g = fixed_bell_orbit({LEADING[j] for j in indices(w)})
        orbit = {sum(1 << POSITION[r] for r in t) for t in g}
        short -= orbit
        print("Leading weight", w.bit_count(), "orbit", len(orbit), flush=True)
        check_pattern(w.bit_count(), orbit)
        z = set(lift_all(min(orbit), tagged, solver))
        count = len(z)
        groups, partial = test_lifts(z, solver, arcs)
        print(count, "lifts in", groups, "orbits. Partial", partial, "full none", flush=True)
        observed.append((w.bit_count(), len(orbit), count, groups, partial))
    assert sorted(observed) == [
        (24, 15, 140, 20, ()), (32, 45, 38, 14, ()),
        (36, 10, 48, 2, ()), (36, 60, 0, 0, ()), (36, 60, 43, 26, ()),
        (36, 60, 129, 47, ()), (36, 120, 31, 14, (216, 336))]


if __name__ == "__main__":
    main()
