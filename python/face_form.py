"""Construct the 204 products for block parity plus the number of stars.

No census input is needed for the linear algebra. See face-parity.md.
"""

import argparse
from functools import reduce
from operator import xor

from boundary import B, JOINTS, P, P_ORDER, POS, quadratic
from boundary_space import (BOUNDARY, JOINT, N, SIX, TARGET, basis, combine,
                            kernel, polar, reduce_by, rows)
from check_kinds import count, read_kinds
from cube_sign import FACES, names
from heptagon import F
from local_sign import bob_complete
from singleton_plains import mirror


BALANCE = [s ^ t for s, t in zip(JOINT, TARGET)]
EQUATIONS = SIX + BALANCE
NAME = {P[c[0]][:4]: e for c, e in zip(JOINTS, JOINT)}
FULL = (1 << N)-1


def images(perm):
    return [1 << POS[perm[r]] for r in P_ORDER]


def adjacent(perm):
    inv = {v: r for r, v in perm.items()}
    return [x ^ y for x, y in zip(images(perm), images(inv))]


TO_F = images(F)
NEAR_F = adjacent(F)
TO_B = images(B)
NEAR_B = adjacent(B)
MIRROR = [1 << POS[mirror(r)] for r in P_ORDER]


def q(x):
    """Sign form on start indicators, after taking the boundary along P."""
    return quadratic(rows(combine(x, BOUNDARY)))


def q_polar(x):
    """A functional on the start indicators, using the transpose on return."""
    u = polar(combine(x, BOUNDARY))
    return sum(1 << i for i, w in enumerate(BOUNDARY) if (u & w).bit_count() % 2)


def correction(x):
    return q(x) ^ ((x & combine(x, TO_F)).bit_count() % 2)


def functional(x):
    return q_polar(x) ^ combine(x, NEAR_F)


def reflection():
    """Check both the diagonal and all cross terms even on binary-balanced sets."""
    eq = basis(BALANCE)
    xs = kernel(BALANCE, N)
    assert len(xs) == 1681
    for x in xs:
        y = combine(x, MIRROR)
        assert q(x) ^ q(y) == (x.bit_count() + (x & combine(x, TO_B)).bit_count()) % 2
        row = q_polar(x) ^ combine(q_polar(y), MIRROR) ^ combine(x, NEAR_B)
        assert not reduce_by(row, eq)
    print("Reflection formula on the full binary balance space, dimension", len(xs), flush=True)


def face_rows():
    """Two parity bits on each of three representative faces of each cube."""
    for c in range(70):
        for f in FACES[:3]:
            for bit in (1, 2):
                yield reduce(xor, (NAME[a] for v in f for i, a in enumerate(names(c)[v])
                                   if (i+1) & bit), 0)


def values(x, functionals):
    return sum(1 << j for j, f in enumerate(functionals) if (x & f).bit_count() % 2)


def split(xs, face):
    """Choose independent original coordinates and dual lifts. Return the kernel too."""
    pivots, zero = {}, []
    for x in xs:
        d = values(x, face)
        while d:
            j = d.bit_length()-1
            if j not in pivots:
                pivots[j] = (d, x)
                break
            a, b = pivots[j]
            d ^= a
            x ^= b
        if not d:
            zero.append(x)
    order = sorted(pivots)
    for i, j in enumerate(order):
        d, x = pivots[j]
        for k in order[:i]:
            if d >> k & 1:
                a, b = pivots[k]
                d ^= a
                x ^= b
        pivots[j] = d, x
    lifts = [pivots[j][1] for j in order]
    chosen = [face[j] for j in order]
    assert all(values(x, chosen) == 1 << j for j, x in enumerate(lifts))
    assert all(not values(x, face) for x in zero)
    assert len(basis(zero+lifts)) == len(xs)
    return order, lifts, zero


def evaluate(x, rule):
    a, b = rule
    return (values(x, a) & values(x, b)).bit_count() % 2


def build():
    """Give the exact identity on the whole homogeneous space."""
    face = list(face_rows())
    assert len(face) == 420
    xs = kernel(EQUATIONS, N)
    order, lifts, zero = split(xs, face)
    d = [face[i] for i in order]
    assert (len(xs), len(d), len(zero)) == (931, 204, 727)
    eq = basis(EQUATIONS)
    assert len(basis(EQUATIONS + JOINT)) == N-700
    kernel_eq = basis(EQUATIONS + d)
    assert len(kernel_eq) == N-len(zero)
    for w in zero:
        assert correction(w) == 0 and not reduce_by(functional(w), kernel_eq)
    print("Face rank", len(d), "zero subspace", len(zero), "correction vanishes there.", flush=True)

    # Write x as an element of the zero subspace plus sum_i d_i(x) r_i.
    # The i-th second factor uses the polar row of r_i, the diagonal
    # correction and the cross terms with earlier lifts.
    linear = []
    for i, r in enumerate(lifts):
        a = functional(r)
        b = a ^ (d[i] if correction(r) else 0)
        for j in range(i):
            if (a & lifts[j]).bit_count() % 2:
                b ^= d[j]
        linear.append(b)

    rule = d, linear
    assert not values(FULL, d+linear)
    assert len(basis(reduce_by(a, eq) for a in d+linear)) == 408
    # Independent check of the finished products on every basis vector,
    # including all polarisations on pairs of basis vectors.
    derivatives = []
    for x in xs:
        assert correction(x) == evaluate(x, rule)
        actual = reduce_by(functional(x), eq)
        predicted = combine(values(x, d), linear) ^ combine(values(x, linear), d)
        assert actual == reduce_by(predicted, eq)
        derivatives.append(actual)
    assert len(basis(derivatives)) == 408
    print("Polar rank 408. The 204 products agree on every diagonal and cross term.", flush=True)
    return rule


def check_examples(path, rule):
    seen = 0
    for _, s, _ in read_kinds(path):
        x = sum(1 << POS[r] for r in s)
        k = count(bob_complete(s)) % 2
        stars = (x & combine(x, TO_F)).bit_count()
        assert k == q(x) == evaluate(x, rule) ^ (stars % 2)
        assert k == q(combine(x, MIRROR)) ^ ((x & combine(x, TO_B)).bit_count() % 2)
        seen += 1
    assert seen == 60
    print("Actual permutations checked", seen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", help="optional pinned kinds60.txt")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    reflection()
    rule = build()
    if args.data:
        check_examples(args.data, rule)


if __name__ == "__main__":
    main()
