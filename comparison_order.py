"""Chronological comparison and crossing parities for bobs-only Erin Triples.

No catalogue is needed for the identities or dimensions. Supply kinds60.txt
to check the table of values on the 34 count patterns. See comparison-order.md.
"""
import argparse
from collections import Counter
from functools import reduce
from itertools import combinations, permutations
from operator import xor

from additive_counters import PAIRS, basis_values
from boundary import B, D, JOINTS, P, PLAINS
from boundary_space import (N, P_ORDER, POS, SIX, basis, combine, indices,
                            kernel, mask, reduce_by)
from check_fields import canonical, counts
from check_kinds import DST, read_kinds
from check_parity import JOINT
from check_parts import BELLS, EVEN, SLOW
from face_form import EQUATIONS, FULL, NAME
from mixed_lattice import GENERATORS, fixed_fives, read_examples
from split_sign import D_FORMS, E_FORMS, PAIRS as PARTITIONS, SETS

EQ = basis(EQUATIONS)
PREFIX = {q: mask(DST[q]) for q in JOINT}
P_LEAD = {s: sum(PREFIX[s[0]+''.join(t)] for t in permutations(s[1:])) for s in SETS}
SIGMA = reduce(xor, P_LEAD.values())
TAU = sum(PREFIX[a+c+b+d] + PREFIX[d+b+c+a] for a, b, c, d in SETS)
E, DELTA = [[combine(w, [PREFIX[q] for q in JOINT]) for w in forms]
            for forms in (E_FORMS, D_FORMS)]
FANO = '126 134 157 235 247 367 456'.split()


def same(x, y=0):
    """Equality on balanced binary vectors with one (mod 2) per suffix."""
    z = x ^ y
    assert not reduce_by(z, EQ) and not ((z & FULL).bit_count() % 2)


def dimension(forms):
    return len(basis([*EQUATIONS, *forms])) - len(EQ)


def translate(g):
    """An odd change of names also reverses each six."""
    tr = str.maketrans(BELLS, g)

    def act(r):
        if g not in EVEN:
            a, b, c, d, e, f, h = r
            r = a+c+b+e+d+h+f
        return r.translate(tr)

    return [1 << POS[act(r)] for r in P_ORDER]


def invariants():
    assert N == 2520 and len(EQ) == 1589
    assert all(PREFIX[q] ^ NAME[q] in EQUATIONS for q in JOINT)
    for s in SETS:
        orders = [''.join(q) for q in permutations(s)]
        for i in (0, 1):
            for a in s:
                same(P_LEAD[s], sum(PREFIX[q] for q in orders if q[i] == a))
    for a in BELLS:
        same(reduce(xor, (p for s, p in P_LEAD.items() if a in s)))
    assert dimension(P_LEAD.values()) == 29
    same(SIGMA ^ TAU, reduce(xor, DELTA[1::3]))
    assert dimension([SIGMA, TAU]) == 2
    space = kernel(EQUATIONS, N)
    diffs = []
    for g in GENERATORS:
        t = translate(g)
        assert sorted(x.bit_length() for x in t) == list(range(1, N+1))
        for x in (SIGMA, TAU):
            same(x, combine(x, t))
        if g in EVEN:
            diffs.extend(x ^ combine(x, t) for x in space)
    assert len(space) == 931 and len(basis(diffs)) == 929
    print('Four-set leader parities have rank 29. Invariant dimension 931 - 929 = 2.')


def comparisons():
    v = {r: basis_values(r) for r in P_ORDER}
    z = [mask(r for r in P_ORDER if v[r][i] % 2) for i in range(22)]
    d = [mask(r for r in P_ORDER if (v[r][i]-v[P[r]][i]) % 2) for i in range(22)]
    for i in range(22):
        assert d[i] == mask(r for r in P_ORDER if (v[r][i]-v[B[r]][i]) % 2)
        assert all((d[i] & t).bit_count() in (0, 3) for t in SIX)
    assert all(w.bit_count() == 720 for w in d[:21])
    pairs = [''.join(e) for e in PAIRS]

    def area(a, b):
        return z[pairs.index(a)] & d[pairs.index(b)]

    disjoint, overlaps = [], []
    for k, (a, b, c, e) in enumerate(PARTITIONS):
        q = ''.join(sorted(a+b+c+e))
        f = area(a+b, c+e)
        same(f, P_LEAD[q] ^ E[k])
        same(f, PREFIX[b+c+e+a] ^ PREFIX[b+e+c+a] ^ PREFIX[e+a+b+c] ^ PREFIX[c+a+b+e])
        disjoint.append(f)
    for i, j in combinations(range(21), 2):
        letters = set(pairs[i]+pairs[j])
        assert (d[i] & d[j]).bit_count() == 3 * (96 if len(letters) == 3 else 24)
        same(z[i] & d[j], z[j] & d[i])
        if len(letters) == 3:
            f = z[i] & d[j]
            same(f, reduce(xor, (p for s, p in P_LEAD.items() if letters <= set(s))))
            same(f, sum(u for q, u in PREFIX.items() if set(q[0]+q[2:]) == letters))
            overlaps.append(f)
    assert len(overlaps) == len(disjoint) == 105
    same(reduce(xor, disjoint), SIGMA)
    assert dimension(overlaps) == 14 and dimension(disjoint) == 85
    assert dimension([*disjoint, *overlaps]) == 85
    forms = [u & w for u in z for w in d]
    assert dimension(forms) == 105 and dimension(forms + [TAU]) == 106
    print('Comparison parities have ranks 14 overlapping, 85 disjoint, 85 combined,')
    print('105 with the extra integral counter. The second invariant is independent.')
    return forms


def flow_equations():
    # Use one X_r and one outgoing bob bit Y_r per row. A plain is X_r + Y_r.
    def x(r):
        return 1 << POS[r]

    def y(r):
        return x(r) << N

    return SIX + [x(r) ^ x(P[r]) ^ y(r) ^ y(D[D[r]]) for r in P_ORDER]


def with_calls(forms):
    flow = flow_equations()
    suffix = [z << N for z in SIX]
    assert len(basis(flow)) == 2*N-1771
    assert len(basis(flow+suffix)) == 2*N-1771+700
    both = basis(flow + suffix + forms)
    assert len(both) == 2*N-1771+790
    assert not reduce_by(SIGMA, both) and not reduce_by(FULL << N, both)
    assert reduce_by(TAU, both)
    print('Ordered tails with calls give rank 790. Still no second start invariant.')
    return both


def partition(x, y, a, b):
    return ''.join(sorted((''.join(sorted(x+y)), ''.join(sorted(a+b)))))


def crossing_labels(r, call, code):
    """105 parities at once. Also retain pairs of swaps in a common change."""
    start = r
    past = 0
    together = []
    for fixed in map(int, SLOW+call):
        swaps = []
        simultaneous = 0
        for i in (*range(0, fixed-1, 2), *range(fixed, 7, 2)):
            a, b = r[i:i+2]
            for x, y in combinations([q for q in r if q not in (a, b)], 2):
                if x > y and x > max(a, b):
                    past ^= code[partition(x, y, a, b)]
            for x, y in swaps:
                simultaneous ^= code[partition(x, y, a, b)]
            swaps.append((a, b))
            r = r[:i]+b+a+r[i+2:]
        together.append(simultaneous)
    assert r == (P if call == '7' else B)[start]
    return past, *together


def crossings(both):
    code = {q: 1 << i for i, q in enumerate(PARTITIONS)}
    cols = [[0]*105 for _ in range(7)]
    for i, r in enumerate(P_ORDER):
        for call, bit in (('7', (1 << i) | (1 << (i+N))), ('5', 1 << (i+N))):
            for row, label in zip(cols, crossing_labels(r, call, code)):
                for j in indices(label):
                    row[j] ^= bit
    flow = flow_equations()
    total = reduce(xor, cols[0])
    assert not reduce_by(total ^ SIGMA, basis(flow))
    assert not ((total ^ SIGMA) & FULL).bit_count() % 2
    assert len(basis(flow + cols[0])) - len(basis(flow)) == 99
    for f in cols:
        # No dependence on which way any complete Q-set is called.
        for t in JOINTS:
            u = mask(t) << N
            assert all(not (a & u).bit_count() % 2 for a in f)
    assert len(basis(flow+sum(cols, []))) - len(basis(flow)) == 237
    extra = basis([*both.values(), *sum(cols, [])])
    assert len(extra) - len(basis(flow)) == 915 and reduce_by(TAU, extra)
    print('Physical crossing pairs have rank 99. Their sum equals the leader test.')
    print('With simultaneous swaps and ordered counters the rank is 915. Tau remains independent.')


def plane(examples):
    arcs = {}
    for k in (11, 14):
        s = set(examples[k])
        lines = [''.join(x for x in BELLS if x not in q)
                 for q, f in P_LEAD.items() if (mask(s) & f).bit_count() % 2]
        assert sorted(lines) == FANO
        assert sorted(e for t in lines for e in combinations(t, 2)) == PAIRS
        fives = fixed_fives(s)
        assert all(len({r[-2:] for r in c}) == 1 for c in fives)
        arcs[k] = {c[0][-2:] for c in fives}
        assert len(fives) == 21 and sorted(tuple(sorted(e)) for e in arcs[k]) == PAIRS
        for a, b, c in lines:
            assert len(arcs[k] & {a+b, b+c, c+a}) in (0, 3)
        print('Kind', k, 'has directed tails', ' '.join(sorted(arcs[k])))
    assert arcs[11] == {e[::-1] for e in arcs[14]}


def census(path):
    seen, table, odd = set(), Counter(), []
    for (kind, *_), s, _ in read_kinds(path):
        key = canonical(s)[0]
        if key in seen:
            continue
        seen.add(key)
        u, v = ((mask(s) & q).bit_count() % 2 for q in (SIGMA, TAU))
        table[u, v] += 1
        if u:
            odd.append(kind)
        n = counts(s)
        # A course made wholly of singleton joints, if possible, is fixed
        # at these counts. Check here on the supplied representatives.
        plain = sum(set(c) <= s and all(n[r[:4]] == 1 for r in c) for c in PLAINS)
        assert plain % 2 == u * (u ^ v)
    assert table == {(0, 0): 21, (0, 1): 11, (1, 0): 1, (1, 1): 1}
    assert len(seen) == 34 and odd == [11, 14]
    print('Count patterns by (sigma,tau)', sorted(table.items()))


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', nargs='?', help='pinned kinds60.txt')
    args = parser.parse_args()
    invariants()
    crossings(with_calls(comparisons()))
    plane(read_examples())
    if args.data:
        census(args.data)


if __name__ == '__main__':
    main()
