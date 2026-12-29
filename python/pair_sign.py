"""Recover Erin block parity using five fixed pairs of starting rows.

No input is required for the identities and the rank computations.
With kinds60.txt also test the actual permutations. See pair-sign.md.
"""
import argparse
from collections import Counter
from itertools import combinations, permutations, product

from boundary_space import N, P_ORDER, POS, basis, combine, kernel, reduce_by
from check_kinds import SRC, count, read_kinds
from check_parts import BELLS, EVEN
from check_parity import INDEX, JOINT, ONES, binary, geometry
from face_form import EQUATIONS, q, q_polar, values
from face_parity import equations
from heptagon import F, permute
from local_sign import (TRIPLES, asymmetric, bob_complete, cyclic, cyclic_terms,
                        inversions, tables)

# In this order: forbidden, outgoing, incoming, complementary at the same
# slot, complementary at successive slots. Only the fourth is an involution.
WORDS = ('3152674', '2316574', '2314756', '5324167', '5326174')
PERMS = [{r: permute(r, w) for r in EVEN} for w in WORDS]
assert PERMS[0] == F


def pair_counts(starts):
    result = [sum(op[r] in starts for r in starts) for op in PERMS]
    assert result[3] % 2 == 0
    result[3] //= 2
    return tuple(result)


def check_local():
    """Check both orientations, all parity matrices and all colour sequences."""
    ext = '1234'
    keys = list(permutations(ext, 2))
    checked = 0
    for entries in product(range(2), repeat=12):
        v = dict(zip(keys, entries))
        if any(sum(v[i, j] for j in ext if i != j) % 2 == 0 or
               sum(v[j, i] for j in ext if i != j) % 2 == 0 for i in ext):
            continue
        for parity in (0, 1):
            terms = [(i, j, k, l) for i, j, k, l in permutations(ext)
                     if i < k and inversions((i, j, k, l)) % 2 == parity]
            assert len(terms) == 6
            assert sum(v[i, j]*v[k, l] for i, j, k, l in terms) % 2 == asymmetric(v)
        checked += 1
    assert checked == 32
    for s in product(range(3), repeat=3):
        forward = sum((s[(i+1) % 3]-s[i]) % 3 == 1 for i in range(3))
        backward = sum((s[(i-1) % 3]-s[i]) % 3 == 1 for i in range(3))
        if len(set(s)) == 3:
            assert (forward, backward) == ((0, 3) if inversions(s) % 2 else (3, 0))
        else:
            assert forward == backward == len(set(s))-1
    for r in EVEN:
        a, b, c, d, e, f, g = r
        assert tuple(op[r] for op in PERMS) == (
            c+a+e+b+f+g+d, b+c+a+f+e+g+d, b+c+a+d+g+e+f,
            e+c+b+d+a+f+g, e+c+b+f+a+g+d)
        assert PERMS[3][PERMS[3][r]] == r
    print("Checked both orientations of all 32 binary matrices and 27 corner words.")


def check_cover(s):
    """Compare each triple separately and the sum against an actual cycle count."""
    out, inc = tables(s)
    source = {t: [] for t in TRIPLES}
    target = {t: [] for t in TRIPLES}
    for r in s:
        source[cyclic(r[3]+r[5:])].append(r)
        target[cyclic(r[4:])].append(r)
    total = Counter()
    for t in TRIPLES:
        z, u, v, l, m = [sum(op[r] in s for r in (target[t] if i == 2 else source[t]))
                         for i, op in enumerate(PERMS)]
        alpha, c, mixed = cyclic_terms(t, out[t], inc[t])
        assert l % 2 == 0 and (l//2+m) % 2 == alpha
        assert (z+u+v) % 2 == (c+mixed) % 2
        total.update(alpha=alpha, z=z, u=u, v=v, l=l//2, m=m)
    assert pair_counts(s) == tuple(total[a] for a in "zuvlm")
    assert sum(pair_counts(s)) % 2 == count(bob_complete(s)) % 2
    return total["alpha"]


def transpose(qname):
    a, b, c, d = qname
    return b+a+d+c


def alpha_rows():
    """Two coordinates each of a and b on the 35 four-sets. Their sum is Delta."""
    def asymmetry_bit(name):
        return (1 << INDEX[name]) ^ (1 << INDEX[transpose(name)])

    for letters in combinations(BELLS, 4):
        pairs = {}
        for a, b, c, d in permutations(letters):
            # Label the matching by the partner of the least bell.
            key = next(y for x, y in [(a, d), (d, a), (b, c), (c, b)] if x == letters[0])
            even = inversions(a+b+c+d) % 2 == 0
            forms = (asymmetry_bit(a+b+c+d), asymmetry_bit(a+c+b+d))
            if not even:
                forms = forms[::-1]
            pairs.setdefault(key, []).append(forms)
        yield pairs


LOW = ((1 << 70)-1)//3


def norm(x):
    return ((x | (x >> 1)) & LOW).bit_count()


def swap_bits(x):
    return ((x & LOW) << 1) ^ ((x >> 1) & LOW)


def check_alpha():
    basic, _ = equations(geometry()[1])
    eq = basis(basic)
    left, right = [], []
    for pairs in alpha_rows():
        for side, rows in enumerate((left, right)):
            triple = []
            for key in sorted(pairs):
                vals = {reduce_by(t[side], eq) for t in pairs[key]}
                assert len(vals) == 1
                triple.append(vals.pop())
            assert triple[0] ^ triple[1] == triple[2]
            rows.extend(triple[:2])
    xs = kernel(basic, 840)
    pairs = [(values(x, left), values(x, right)) for x in xs]
    all_pairs = basis(a | (b << 70) for a, b in pairs)
    delta = basis(a ^ b for a, b in pairs)
    assert (len(xs), len(all_pairs), len(delta)) == (231, 91, 21)
    polar = [binary((swap_bits(a) & c).bit_count() + (swap_bits(b) & d).bit_count()
                    for c, d in pairs) for a, b in pairs]
    assert len(basis(polar)) == 42
    print("Asymmetry image 91, difference rank 21, polar rank 42.")
    return left, right


def check_form():
    """Verify the five counts on every diagonal and cross term of the formal space."""
    eq = basis(EQUATIONS)
    xs = kernel(EQUATIONS, N)
    assert len(xs) == 931
    # For each directed pair take the starting vertex. Orient matching
    # edges just once, from the lesser to the greater index.
    to = [0]*N
    near = [0]*N
    for j, op in enumerate(PERMS):
        for i, r in enumerate(P_ORDER):
            k = POS[op[r]]
            if j != 3 or i < k:
                to[i] ^= 1 << k
                near[i] ^= 1 << k
                near[k] ^= 1 << i
    for x in xs:
        assert q(x) == (x & combine(x, to)).bit_count() % 2
        assert not reduce_by(q_polar(x) ^ combine(x, near), eq)
    print("Five pair counts agree on all diagonals and cross terms in dimension 931.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', nargs='?', help='optional pinned kinds60.txt')
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    check_local()
    left, right = check_alpha()
    check_form()
    if args.data:
        hist = Counter()
        for (kind, k, *_), s, _ in read_kinds(args.data):
            alpha = check_cover(s)
            fields = binary(len(SRC[qname] & s) for qname in JOINT) ^ ONES
            a, b = values(fields, left), values(fields, right)
            assert norm(a)+norm(b) == alpha
            assert (norm(a ^ b) + (swap_bits(a) & b).bit_count()) % 2 == alpha % 2
            assert k % 2 == sum(pair_counts(s)) % 2
            hist[alpha] += 1
        assert sum(hist.values()) == 60
        print("Asymmetric triples in the 60 examples", dict(sorted(hist.items())))


if __name__ == "__main__":
    main()
