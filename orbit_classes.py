"""Determine every cover in each known class modulo plain and bob orbits.

Python 3.10+ with python-sat, without -O. See orbit-classes.md.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
from time import monotonic

from boundary import B, BOBS, JOINTS, P, PLAINS, P_ORDER
from check_fields import counts
from check_kinds import BACK, TR, read_kinds
from check_parts import BELLS, EVEN
from mixed_census import Family
from product_tests import WORDS
from two_blocks import stabilizer

# Complementing all the first 864 bits leaves every edge difference unchanged.
FACES = PLAINS + BOBS
H = {r: j+1 for j, c in enumerate(PLAINS) for r in c}
F = {r: j+361 for j, c in enumerate(BOBS) for r in c}
Y = {r: j+1705 for j, r in enumerate(P_ORDER)}
assert len(FACES) == 864 and len(Y) == len(H) == len(F) == 2520


def colouring(z):
    """Solve h(C(r)) + f(L(r)) = z(r), normalizing h(1) = 0."""
    work = [1]
    label = {1: False}
    while work:
        i = work.pop()
        for r in FACES[i-1]:
            j = H[r] if i == F[r] else F[r]
            bit = label[i] ^ (r in z)
            if j in label:
                assert label[j] == bit
            else:
                label[j] = bit
                work.append(j)
    assert len(label) == 864
    return frozenset(i for i in label if label[i])


def block(bits):
    assert 1 not in bits
    return [-i if i in bits else i for i in range(2, 865)]


def pairs(a, b):
    """In the input orientations the bases agree on all free choices."""
    assert set(a.free) == set(b.free) and len(a.free) == 30
    switches = set().union(*(u | v for u, v in a.free))
    fixed = a.starts ^ b.starts
    assert len(fixed) == len(switches) == 240 and not fixed & switches
    for family in (a, b):
        n = counts(family.starts)
        for u, v in family.free:
            assert n == counts(family.starts ^ (u | v))
        assert len(stabilizer(family.starts, family.free, family.union)) == 120
    x, y = counts(a.starts), counts(b.starts)
    assert Counter((x[j], y[j]) for j in x.keys() | y.keys() if x[j] != y[j]) == {
        (0, 1): 120, (3, 2): 60, (2, 1): 60}
    z = fixed | switches
    bits = colouring(z)
    h = {r for r in EVEN if H[r] in bits}
    f = {r for r in EVEN if F[r] in bits}
    assert h ^ f == z and (len(h), len(f), len(h & f)) == (420, 420, 180)
    assert Counter(r.index('5')+1 for r in fixed) == {6: 120, 7: 120}
    assert Counter(r.index('5')+1 for r in switches) == {2: 120, 3: 120}
    return bits


def zero_class(family):
    """List and check all images of kind 10. Keep the ones through rounds."""
    assert not family.changes
    images = set()
    for s in (family.starts, {BACK[r] for r in family.starts}):
        for tr in TR:
            images.add(frozenset(r.translate(tr) for r in s))
    assert len(images) == 126
    labels = set()
    for s in images:
        h = [c for c in PLAINS if set(c) <= s]
        f = [c for c in BOBS if set(c) <= s]
        assert (len(h), len(f)) == (60, 84)
        assert {r for c in h + f for r in c} == s
        assert max(counts(s).values()) <= 2
        if BELLS in s:
            labels.add(colouring(s))
    assert len(labels) == 42
    return sorted(labels, key=sorted)


def impossible():
    """Minimal forbidden partial assignments at a joint."""
    def fails(p):
        return not any(all(w >> i & 1 == b for i, b in p) for w in WORDS)

    patterns = []
    for n in range(1, 7):
        for a in combinations(range(6), n):
            for v in product((0, 1), repeat=n):
                p = tuple(zip(a, v))
                if fails(p) and all(not fails([s for s in p if s != t]) for t in p):
                    patterns.append(p)
    assert len(patterns) == 18
    assert [w for w in range(64) if not any(
        all(w >> i & 1 == b for i, b in p) for p in patterns)] == WORDS
    return patterns


def cover_clauses(arcs):
    if arcs:
        entering, leaving = defaultdict(list), defaultdict(list)
        for r in P_ORDER:
            for b, target in enumerate((P[r], B[r])):
                edge = 4225 + 2*(Y[r]-1705) + b
                leaving[r].append(edge)
                entering[target].append(edge)
        for r, x in Y.items():
            for u, v in (leaving[r], entering[r]):
                yield [-x, u, v]
                yield [x, -u]
                yield [x, -v]
                yield [-u, -v]
    else:
        patterns = impossible()
        for c in JOINTS:
            a = [Y[r] for r in c] + [Y[P[r]] for r in c]
            for p in patterns:
                yield [-a[i] if v else a[i] for i, v in p]
    suffix = defaultdict(list)
    for r in P_ORDER:
        suffix[r[3:]].append(Y[r])
    for tri in suffix.values():
        assert len(tri) == 3
        yield tri
        for i, j in combinations(tri, 2):
            yield [-i, -j]


def formula(family, clauses, partner, zero):
    out = clauses.copy()
    if family.kind == 10:
        starts = set()
        owner = {}
        out.append([Y[BELLS]])
        out.extend(block(bits) for bits in zero)
    else:
        starts = family.starts
        owner = {r: i+865 for i, (a, b) in enumerate(family.free) for r in a | b}
        assert len(owner) == 8*len(family.free) and len(family.free) < 840
        out.append(block(set()))
        if family.kind in (2, 3):
            out.append(block(partner))
    out.append([-1])
    for r, x in Y.items():
        d = [x, H[r], F[r]]
        if r in owner:
            d.append(owner[r])
        for w in range(1 << len(d)):
            if w.bit_count() % 2 != (r in starts):
                out.append([-u if w >> i & 1 else u for i, u in enumerate(d)])
    return out


def main():
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data")
    parser.add_argument("--solver", default="cadical195")
    parser.add_argument("--arcs", action="store_true")
    parser.add_argument("--kinds", nargs="+", type=int)
    parser.add_argument("--dimacs")
    args = parser.parse_args()
    from pysat.solvers import Solver

    families = {a[0][0]: Family(*a) for a in read_kinds(args.data)}
    assert sorted(families) == list(range(1, 61))
    partner = pairs(families[2], families[3])
    zero = zero_class(families[10])
    clauses = list(cover_clauses(args.arcs))
    if args.dimacs and len(args.kinds or []) != 1:
        parser.error("Use --dimacs with exactly one kind")
    for k in args.kinds or sorted(families):
        start = monotonic()
        query = formula(families[k], clauses, partner, zero)
        if args.dimacs:
            with open(args.dimacs, "w") as f:
                print("p cnf", max(abs(x) for c in query for x in c), len(query), file=f)
                for c in query:
                    print(*c, 0, file=f)
            return
        with Solver(name=args.solver, bootstrap_with=query) as sat:
            if sat.solve() is not False:
                raise RuntimeError(("Unexpected class member", k, sat.get_model()))
        print(k, len(query), "UNSAT", round(monotonic()-start, 3), flush=True)
    if not args.kinds:
        n = 28_658_395_895_718
        p = 42 * 2**30
        print(n-p-125, "classes,", p, "pairs and one class of size 126")


if __name__ == "__main__":
    main()
