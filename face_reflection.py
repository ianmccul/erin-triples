"""Check the hand derivation in face-reflection.md and face-rank.md.

The local tests and the full quadratic comparison do not use a census.
The optional kinds60.txt adds a test on actual covering permutations.
"""

import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product

from boundary_space import indices
from check_balances import EDGES, PERMS
from check_fields import counts
from check_kinds import SRC, count, read_kinds
from check_parts import BELLS, EVEN
from cube_sign import CUBES, FACES, INDEX, VERTICES, by_cube, face_change
from face_form import (EQUATIONS, JOINT, N, NAME, POS, basis, combine, correction,
                       functional, kernel, reduce_by)
from heptagon import F
from local_sign import bob_complete, corner, cyclic, tables

ONE = 1 << N  # homogeneous coordinate of value 1 in affine functions


def transpose(q):
    return q[1] + q[0] + q[3] + q[2]


def reflect(r):
    return r[0] + r[2] + r[1] + r[4] + r[3] + r[5:]


def four_bells():
    """All allowed binary count patterns on a single four-set."""
    rows = defaultdict(list)
    for j, q in enumerate(PERMS):
        for i in (2, 3):
            parity = sum(a > b for a, b in combinations(q, 2)) % 2
            rows[parity, i, q[i]].append(1 << j)
    assert len(rows) == 16 and all(len(a) == 3 for a in rows.values())
    cols = kernel([sum(a) for a in rows.values()], 24)
    assert len(cols) == 10
    images, differences, zero_delta = set(), set(), set()
    for bits in range(1 << len(cols)):
        x = combine(bits, cols)
        v = dict(zip(PERMS, ((x >> j) & 1 for j in range(24))))

        def h(q):
            a, b, c, d = q
            return v[q] ^ v[c+a+d+b]

        def delta(q):
            a, b, c, d = q
            return h(q) ^ h(a+c+b+d)

        for q in PERMS:
            a, b, c, d = q
            assert v[q] ^ v[a+c+b+d] == h(d+a+b+c) ^ h(d+a+c+b)
            assert delta(q) == delta(b+a+d+c)
            assert delta(q) ^ delta(b+c+a+d) ^ delta(c+a+b+d) == 0
            assert h(q) ^ h(c+a+d+b) ^ h(d+c+b+a) ^ h(b+d+a+c) == 0
        values = tuple(map(h, PERMS))
        diff = tuple(map(delta, PERMS))
        images.add(values)
        differences.add(diff)
        if not any(diff):
            zero_delta.add(values)
        if not any(values):
            assert all(v[q] == v[transpose(q)] for q in PERMS)
    assert (len(images), len(differences), len(zero_delta)) == (256, 4, 64)
    print("Four-set patterns 1024, images 256, differences 4, symmetric images 64.")


def partition_space():
    """Independently check both dimensions in the seven-bell argument."""
    values, eq = {}, []
    for site in combinations(BELLS, 4):
        block = {}
        for i in range(1, 4):
            left = frozenset([site[0], site[i]])
            right = frozenset(site)-left
            block[left] = block[right] = 1 << (len(eq)*3+i-1)
        eq.append(sum(set(block.values())))
        values[frozenset(site)] = block
    for a, b, c in permutations(BELLS, 3):
        eq.append(sum(values[frozenset(a+b+c+d)][frozenset(a+d)]
                      for d in BELLS if d not in (a, b, c)))
    assert len(eq) == 245 and len(basis(eq)) == 105-21

    # For the residuals use one off-diagonal entry g_ad in each four-set.
    constraints, totals = [], defaultdict(list)
    for i, site in enumerate(combinations(BELLS, 4)):
        g = {pair: 1 << (12*i+j) for j, pair in enumerate(permutations(site, 2))}
        for d in site:
            other = frozenset(site)-{d}
            constraints.append(sum(g[a, d] for a in other))
            for a in other:
                totals[other, a].append(g[a, d])
        for a, b, c, d in permutations(site):
            constraints.append(g[a, d] ^ g[d, a] ^ g[c, b] ^ g[b, c])
    assert len(basis(constraints)) == 210
    assert len(basis(constraints + [sum(t) for t in totals.values()])) == 280
    print("Partition dimension 21, residual rank 70, joint dimension", 70+21+140)


def beta(x, y):
    return ((x & 1)*((y & 1) ^ (y >> 1))) ^ ((x >> 1)*(y >> 1))


def bracket(x, y):
    return beta(x, y) ^ beta(y, x)


def psi(a, b, c):
    return beta(a, b) ^ beta(a, c) ^ beta(b, c) ^ bracket(a ^ b ^ c, b)


def embeddings():
    """Find the two orientations in which all six faces are coherently read."""
    for flips in product((False, True), repeat=8):
        order = tuple(a[::-1] if flag else a for a, flag in zip(VERTICES, flips))
        for i, j, k, l in FACES:
            edges = [EDGES.index(pair) for pair in
                     [(i, k-4), (j, k-4), (j, l-4), (i, l-4)]]
            turns = {(order[v].index(edges[a])-order[v].index(edges[a-1])) % 3
                     for a, v in enumerate([i, k, j, l])}
            if len(turns) != 1:
                break
        else:
            yield order


BASE, OPPOSITE = embeddings()
REVERSE = [CUBES.index(t[0]+t[2]+t[1]) for t in CUBES]


@cache
def orientation(c, v):
    if c < REVERSE[c]:
        return BASE[v]
    return tuple(EDGES.index(EDGES[e][::-1]) for e in BASE[(v+4) % 8])


def inversion(c, v, cols):
    """Use the very same table order as the original sign proof."""
    rr = [INDEX[c, 3*e+i-1] for e, i in zip(orientation(c, v), cols)]
    if v < 4:
        t, = {cyclic(r[3]+r[5:]) for r in rr}
        row = {r[3]: r[1] for r in rr}
    else:
        t, = {cyclic(r[4:]) for r in rr}
        row = {r[4]: r[2] for r in rr}
    return corner([row[d] for d in t])


@cache
def offset(c, v):
    return inversion(c, v, (1, 2, 3)) ^ psi(1, 2, 3)


def transport():
    for r in EVEN:
        a, b, c, d, e, f, g = r
        w = reflect(r)
        assert w in EVEN and reflect(w) == r
        assert w[:4] == transpose(c+a+e+b)
        assert w[3] == e and w[2] == b and w[4:] == d+f+g
    for c in range(70):
        for v in range(8):
            for a, b, d in product((1, 2, 3), repeat=3):
                u = psi(a, b, d) ^ (offset(c, v) if not a ^ b ^ d else 0)
                assert u == inversion(c, v, (a, b, d)) ^ int(a == b == d)
    print("Transported 2520 starts and checked 560 corner orders.")


def products():
    """The hand formula as products of affine forms in the binary start space.

    Use the homogeneous coordinates x = X + 1 of face_form.py. All three
    colour labels sum to zero so complementing does not affect edge colours.
    """
    def bilinear(a, b):
        return ((a[0], b[0] ^ b[1]), (a[1], b[1]))

    for c in range(70):
        colours = []
        for e in range(12):
            a, b, d = [1 << POS[INDEX[c, 3*e+i]] for i in range(3)]
            colours.append((a ^ d, b ^ d))
        for y in colours:
            yield from bilinear(y, y)
        for v in range(8):
            a, b, d = [colours[i] for i in orientation(c, v)]
            p = tuple(i ^ j ^ k for i, j, k in zip(a, b, d))
            for r, s in ((a, b), (a, d), (b, d), (p, b), (b, p)):
                yield from bilinear(r, s)
            if offset(c, v):
                yield p[0] ^ ONE, p[1] ^ ONE

    # Weight of the even joints divided by two modulo two.
    previous = 0
    for x in JOINT:
        yield x, previous
        previous ^= x
    # The group crossings K.
    mat = defaultdict(dict)
    for q in NAME:
        r = next(iter(SRC[q]))
        t = cyclic(r[3]+r[5:])
        mat[t][r[4], r[1]] = NAME[q] ^ ONE
    for table in mat.values():
        assert len(table) == 12
        for (i, j), a in table.items():
            for (k, l), b in table.items():
                if i < k and j > l:
                    yield a, b


def compare():
    m, p = [0]*(N+1), [0]*(N+1)
    for a, b in products():
        for i in indices(a):
            m[i] ^= b
            p[i] ^= b
        for i in indices(b):
            p[i] ^= a
    assert not m[N] & ONE
    eq = basis(EQUATIONS)
    xs = kernel(EQUATIONS, N)
    assert len(xs) == 931
    for x in xs:
        y = x ^ ONE
        assert (combine(y, m) & y).bit_count() % 2 == correction(x)
        assert not reduce_by((combine(x, p) & (ONE-1)) ^ functional(x), eq)
    print("The cube formula agrees on all 931 directions and all cross terms.")


def examples(path):
    checked = []
    for (k, *_), s, _ in read_kinds(path):
        n = counts(s)
        if any((n[q] ^ n[transpose(q)]) & 1 for q in NAME):
            continue
        checked.append(k)
        reflected = {reflect(r) for r in s}
        original, partner = by_cube(s), by_cube(reflected)
        left, right = tables(s)
        a, b = tables(reflected)
        assert left == b and right == a
        total = sum(face_change(original[c], partner[c]) for c in range(70) if c < REVERSE[c])
        z = sum(F[r] in s for r in s)
        assert (z+total) % 2 == count(bob_complete(s)) % 2
    assert {2, 4, 11, 13, 17} <= set(checked)
    print("Symmetric examples checked", checked)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", help="optional pinned kinds60.txt")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    four_bells()
    partition_space()
    transport()
    compare()
    if args.data:
        examples(args.data)


if __name__ == "__main__":
    main()
