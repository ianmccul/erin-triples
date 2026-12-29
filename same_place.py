"""Distinguish covers in a binary orbit class by the starts at any one place.

See same-place.md. Python 3.10+ and python-sat. Keep assertions enabled.
"""

import argparse
from functools import lru_cache
from itertools import combinations, product
from time import monotonic

from boundary import JOINTS, P, P_ORDER
from boundary_space import SUFFIX, basis, combine, indices, kernel, mask, reduce_by, rows, span
from check_kinds import BACK, NEXT, TR, read_kinds
from check_parts import BELLS, EVEN
from mixed_census import Family
from orbit_classes import F, FACES, H, Y, cover_clauses, pairs
from product_tests import WORDS


def edge(r):
    return (1 << (H[r]-1)) ^ (1 << (F[r]-1))


FACE_BITS = [mask(c) for c in FACES]
BASE = [1]  # Normalize the first plain orbit to zero.
for tri in SUFFIX.values():
    a, b, c = tri
    BASE.append(edge(a) ^ edge(b) ^ edge(c))


def differences(*places):
    eq = BASE + [edge(r) for r in P_ORDER if r.index('1')+1 in places]
    z = [combine(v, FACE_BITS) for v in kernel(eq, len(FACES))]
    assert len(z) == len(basis(z))
    return z


def fixed_bell_orbit(z, reverse=True):
    ans = set()
    for rev in range(1 + reverse):
        source = {BACK[r] for r in z} if rev else z
        for tr in TR:
            # Test the relabelling on 1, including BACK's swap of labels.
            if ('2' if rev else '1').translate(tr) == '1':
                ans.add(frozenset(r.translate(tr) for r in source))
    return ans


LEAD = sorted(r for r in EVEN if r[0] == '1')
SLOT = {r[3:]: i+1 for i, r in enumerate(LEAD)}
assert len(LEAD) == len(SLOT) == 360


def restrictions():
    """The 1,440 obstructions from the 240 joints between front triples."""
    for c in JOINTS:
        a, t = list(c), [P[r] for r in c]
        if '1' not in t[0][:2]:
            continue
        if t[0][0] == '1':
            a, t = t, a
        assert all(r[0] == '1' for r in a)
        assert all('1' in r[1:3] for r in t)
        assert len({r[3:] for r in a+t}) == 6
        # If t[i], t[j] both change, a must supply their common
        # neighbour or be able to supply at least two starts.
        for i, j in combinations(range(3), 2):
            k, = [k for k in range(3) if all(a[k] in NEXT[t[l]] or t[l] in NEXT[a[k]]
                                              for l in (i, j))]
            for h in range(3):
                if h != k:
                    yield [-SLOT[r[3:]] for r in (t[i], t[j], a[k], a[h])]


def parity(variables):
    for word in product((0, 1), repeat=len(variables)):
        if sum(word) & 1:
            yield [-v if b else v for v, b in zip(variables, word)]


def projections(gens):
    # Each changed six here changes both rotations with the treble off lead.
    starts = [{r[3:] for r in rows(w) if r[1] == '1'} for w in gens]
    assert all({r[3:] for r in rows(w) if r[2] == '1'} == s
               for w, s in zip(gens, starts))
    entries = [sum((s in slots) << i for i, slots in enumerate(starts)) for s in SLOT]
    assert len(basis(entries)) == len(gens) == 45
    # Eliminate in 45 columns, retaining the 360 coefficients at the right.
    echelon = basis((w << 360) | (1 << i) for i, w in enumerate(entries))
    deps = [echelon[i] for i in sorted(echelon) if i < 360]
    assert len(deps) == 315
    assert all(combine(d, entries) == 0 for d in deps)
    lift = [reduce_by(1 << (360+i), echelon) for i in range(45)]
    assert all(t.bit_length() <= 360 and combine(t, entries) == 1 << i
               for i, t in enumerate(lift))
    return deps, lift


def linear_clauses(deps):
    clauses = []
    pairs_seen = {}
    for d in deps:
        terms = [i+1 for i in indices(d)]
        while len(terms) > 4:
            key = tuple(terms[:2])
            if key not in pairs_seen:
                v = 361 + len(pairs_seen)
                pairs_seen[key] = v
                clauses.extend(parity([*key, v]))
            terms = [pairs_seen[key]] + terms[2:]
        clauses.extend(parity(terms))
    return clauses


def small_query(deps):
    clauses = list(restrictions())
    assert len(clauses) == 1440
    return clauses + linear_clauses(deps)


def leader_candidates(gens, solver):
    from pysat.solvers import Solver
    deps, lift = projections(gens)
    query = small_query(deps)
    choices = set()
    with Solver(name=solver, bootstrap_with=query) as sat:
        while True:
            status = sat.solve()
            if status is False:
                break
            assert status is True
            model = set(sat.get_model())
            vector = sum(1 << i for i in range(360) if i+1 in model)
            coef = sum(((v & vector).bit_count() & 1) << i for i, v in enumerate(lift))
            z = frozenset(rows(combine(coef, gens)))
            assert z not in choices
            assert vector == sum(1 << (SLOT[r[3:]]-1) for r in z if r[1] == '1')
            choices.add(z)
            sat.add_clause([-i if i in model else i for i in range(1, 361)])
    assert len(choices) == 370
    assert sum(all('1' not in r[3:5] for r in z) for z in choices) == 214
    return choices


@lru_cache(None)
def joint_clauses(change, allowed, n):
    """For a fixed difference, minimize each six- or three-variable table."""
    valid = [w for w in allowed if w ^ change in allowed]
    tests = []
    for k in range(n+1):
        for pos in combinations(range(n), k):
            support = sum(1 << i for i in pos)
            for bits in product((0, 1), repeat=k):
                value = sum(b << i for i, b in zip(pos, bits))
                if any(w & support == value for w in valid):
                    continue
                if all(any((support ^ (1 << j)) & (w ^ value) == 0 for w in valid)
                       for j in pos):
                    tests.append((support, value))
    assert [w for w in range(1 << n) if all(w & s != v for s, v in tests)] == valid
    return tests


def joint_query(z, *, partial=False):
    sources = [c + tuple(P[r] for r in c) for c in JOINTS]
    words = (0, 1, 2, 4) if partial else (1, 2, 4)
    for table, allowed in ((sources, tuple(WORDS)), (SUFFIX.values(), words)):
        for c in table:
            change = sum((r in z) << i for i, r in enumerate(c))
            for support, value in joint_clauses(change, allowed, len(c)):
                yield [-Y[c[i]] if value >> i & 1 else Y[c[i]] for i in indices(support)]


def arc_query(z, *, partial=False):
    """Check X and X xor z separately, with independent arcs."""
    changed = {Y[r] for r in z}
    def second(i):
        if abs(i) in changed:
            return -i
        if abs(i) > 4224:
            return i + (5040 if i > 0 else -5040)
        return i
    for clause in cover_clauses(True):
        if partial and len(clause) == 3 and min(clause) > 0:
            assert all(1705 <= i <= 4224 for i in clause)
            continue
        yield clause
        yield [second(i) for i in clause]


def blocked_pair(data):
    """Choose the first cover on the kind-2 side. Block precisely its family."""
    fs = {a[0][0]: Family(*a) for a in read_kinds(data) if a[0][0] in (2, 3)}
    a, b = fs[2], fs[3]
    pairs(a, b)
    moved = set().union(*(u | v for u, v in a.free))
    z = a.starts ^ b.starts ^ moved
    clauses = [[Y[min(a.starts - b.starts)]]]
    out = [-Y[r] for r in sorted(a.starts - moved)]
    for u, v in a.free:
        for s in (u, v):
            # Certify that one of the four-row sets is partly selected.
            bit = 15000 + len(out)
            clauses.extend([[-bit] + [Y[r] for r in sorted(s)],
                            [-bit] + [-Y[r] for r in sorted(s)]])
            out.append(bit)
    clauses.append(out)
    tr = next(t for t in TR if '5'.translate(t) == '1')
    return z, frozenset(r.translate(tr) for r in z), clauses


def check(z, args, special=None):
    from pysat.solvers import Solver
    t = monotonic()
    clauses = list(arc_query(z) if args.arcs else joint_query(z))
    clauses.extend(special if special is not None else [[Y[min(z)]]])
    with Solver(name=args.solver, bootstrap_with=clauses) as sat:
        if sat.solve() is not False:
            raise RuntimeError(("Unexpected collision", sorted(z), sat.get_model()))
    print(len(z), "UNSAT", len(clauses), "clauses", round(monotonic()-t, 3), flush=True)


def main():
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data")
    parser.add_argument("--solver", default="cadical195")
    parser.add_argument("--arcs", action="store_true")
    args = parser.parse_args()
    start = monotonic()
    assert len(differences()) == 197
    gens = differences(1)
    assert len(gens) == 45
    # If either fourths or fifths is unchanged, the entire leading
    # column of a difference is zero or one. One requires 360 starts.
    leaders = mask(LEAD)
    for pos in (4, 5):
        d = differences(pos)
        assert len(d) == 41 and len(differences(1, pos)) == 40
        assert {v & leaders for v in d} <= {0, leaders}
    for pos in (2, 3, 6, 7):
        d = differences(pos)
        assert len(d) == 4
        g = fixed_bell_orbit(rows(d[0]), reverse=False)
        assert len(g) == 15 and g == {frozenset(rows(v)) for v in span(d)[1:]}
        assert d[0].bit_count() == 1152
        if pos in (2, 6):
            print("Place", pos, "and its reverse", flush=True)
            check(rows(d[0]), args)
    print("Enumerating leader differences", flush=True)
    candidates = leader_candidates(gens, args.solver)
    print(len(candidates), "candidates", round(monotonic()-start, 3), flush=True)
    example, translated, block = blocked_pair(args.data)
    results = []
    assert translated in candidates
    while candidates:
        z = min(candidates, key=lambda w: (len(w), sorted(w)))
        g = fixed_bell_orbit(z)
        assert g <= candidates
        candidates -= g
        results.append((len(z), len(g)))
        if translated in g:
            assert len(z) == 480
            check(example, args, block)
        elif z:
            check(z, args)
    assert results == [(0, 1), (216, 20), (432, 10), (480, 6), (500, 72), (544, 45),
                       (576, 10), (600, 60), (864, 90), (864, 10), (960, 6),
                       (1008, 10), (1104, 30)]
    print("Orbits", results, "total seconds", round(monotonic()-start, 3))


if __name__ == "__main__":
    main()
