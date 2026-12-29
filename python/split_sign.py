"""Two ways to compute the asymmetry correction in bobs-only Erin.

The split identities and the two sharp bounds use no cover data. With
kinds60.txt also check both representations on all 34 count families.
See split-sign.md. Python 3.10 or newer, standard library only.
"""
import argparse
from array import array
from collections import Counter
from itertools import combinations, permutations

from boundary_space import basis, combine, kernel, reduce_by
from check_fields import canonical, counts
from check_kinds import read_kinds
from check_parity import INDEX, JOINT, ONES, binary
from check_parts import BELLS
from face_form import values
from face_parity import equations, space
from pair_sign import pair_counts

SETS = [''.join(t) for t in combinations(BELLS, 4)]
PAIRS = [q[0]+x+''.join(y for y in q[1:] if y != x)
         for q in SETS for x in q[1:]]
assert len(PAIRS) == 105


def splits():
    for missing in BELLS:
        six = BELLS.replace(missing, '')
        for i, j in combinations(six[1:], 2):
            a = six[0]+i+j
            yield a, ''.join(x for x in six if x not in a)


SPLITS = list(splits())


def entry(name):
    return 1 << INDEX[name]


def parity_form(q):
    """For ij|kl, parities of all four orders with first pair {i,j}."""
    i, j, k, l = q
    return sum(entry(a+b) for a in (i+j, j+i) for b in (k+l, l+k))


def delta_form(q):
    """For ij|kl, the sum of h_ikl(j) and h_ilk(j)."""
    i, j, k, l = q
    return (entry(i+k+l+j) ^ entry(l+i+j+k) ^
            entry(i+l+k+j) ^ entry(k+i+j+l))


E_FORMS = list(map(parity_form, PAIRS))
D_FORMS = list(map(delta_form, PAIRS))


def separation(a, b):
    """Two bits on each four-set meeting both sides twice, zero elsewhere."""
    def crosses(x, y):
        return (x in a and y in b) or (x in b and y in a)
    return binary(crosses(i, j) and crosses(k, l) for i, j, k, l in PAIRS)


Z = [separation(a, b) for a, b in SPLITS]
W_FORMS = [sum(entry(''.join(p+q)) for p in permutations(a, 2)
               for q in permutations(b, 2)) for a, b in SPLITS]


def split_word(e):
    return binary((e & z).bit_count() for z in Z)


def equations_on_delta():
    index = {q: i for i, q in enumerate(PAIRS)}

    def bit(x, y):
        p, q = sorted((''.join(sorted(x)), ''.join(sorted(y))))
        return 1 << index[p+q]

    eqs = [7 << (3*i) for i in range(35)]
    for a, b, c in permutations(BELLS, 3):
        eqs.append(sum(bit(a+d, b+c) for d in BELLS if d not in (a, b, c)))
    return eqs


def matchings(six):
    if not six:
        yield ()
        return
    for b in six[1:]:
        for rest in matchings(six[1:].replace(b, '')):
            yield (six[0]+b,) + rest


def check_local_words():
    """For each omitted letter the ten answers form a five-dimensional space."""
    for i, letter in enumerate(BELLS):
        block = slice(10*i, 10*i+10)
        options = {0, 1023}
        for pairing in matchings(BELLS.replace(letter, '')):
            w = binary(all((x in a) != (y in a) for x, y in pairing)
                       for a, b in SPLITS[block])
            assert w.bit_count() == 4
            options.update((w, 1023 ^ w))
        assert len(options) == 32
        pivots = basis(binary(row >> j for row in Z[block]) for j in range(105))
        assert len(pivots) == 5 and all(not reduce_by(w, pivots) for w in options)


def check_spaces():
    eqs, _ = equations(space()[1])
    p = basis(eqs)
    for q, d, e in zip(PAIRS, D_FORMS, E_FORMS, strict=True):
        for a, b in ((q[:2], q[2:]), (q[2:], q[:2])):
            for g in (a+b, a[::-1]+b, a+b[::-1], a[::-1]+b[::-1]):
                assert not reduce_by(d ^ delta_form(g), p)
                assert not reduce_by(e ^ parity_form(g), p)
    for j in range(0, 105, 3):
        for f in (D_FORMS, E_FORMS):
            assert not reduce_by(f[j] ^ f[j+1] ^ f[j+2], p)
    for j, (a, b) in enumerate(SPLITS):
        w = sum(entry(''.join(u+v)) for u in permutations(b, 2) for v in permutations(a, 2))
        assert not reduce_by(W_FORMS[j] ^ w, p)
        assert not reduce_by(W_FORMS[j] ^ combine(Z[j], E_FORMS), p)
    pairs = [(values(y, D_FORMS), values(y, E_FORMS)) for y in kernel(eqs, 840)]
    delta_checks = equations_on_delta()
    assert len(basis(delta_checks)) == 105-21
    assert len(basis(Z)) == 21 and len(basis(d for d, _ in pairs)) == 21
    assert all(values(d, delta_checks) == 0 for d in Z + [d for d, _ in pairs])
    assert all(split_word(z) == 0 for z in Z)
    assert len(basis(d | (e << 105) for d, e in pairs)) == 91
    assert len(basis(d | (split_word(e) << 105) for d, e in pairs)) == 42
    assert len(set(Z)) == 70 and all(z.bit_count() == 18 for z in Z)
    check_local_words()
    # Each four-set has two asymmetry graphs x, y. Cyclically shift x
    # forwards and y backwards to get the two contributions to Delta.
    def rotate(x):
        return (x >> 1) | ((x & 1) << 2)
    for x in (0, 3, 5, 6):
        for y in (0, 3, 5, 6):
            d = rotate(x) ^ rotate(rotate(y))
            assert ((x ^ y) & d).bit_count() % 2 == ((x != 0) ^ (y != 0))
    print("Dimensions of Delta, E, W and (Delta,W) are 21, 70, 21 and 42.")


# The generator for the single test of partition j on Delta is the
# image of a triple with a zero at j and ones in the other two places.
SINGLE = [split_word((7 << (3*(j//3))) ^ (1 << j)) for j in range(105)]


class Table:
    """Exact distances from zero in a binary space of dimension 21."""
    def __init__(self, generators, layers):
        assert len(set(generators)) == len(generators) < 255
        self.generators = generators
        self.pivots = {}
        steps = [self.code(g, True) for g in generators]
        assert len(self.pivots) == 21
        parent = self.parent = bytearray([255])*(1 << 21)
        parent[0] = len(steps)
        here = array('I', [0])
        visits = [1]
        moves = list(enumerate(steps))
        while here:
            new = array('I')
            for x in here:
                for j, s in moves:
                    y = x ^ s
                    if parent[y] == 255:
                        parent[y] = j
                        new.append(y)
            if new:
                visits.append(len(new))
            here = new
        assert sum(visits) == 1 << 21 and visits == layers
        print("Distance layers", *visits, flush=True)

    def code(self, x, extend=False):
        y = 0
        p = self.pivots
        while x:
            i = x.bit_length()-1
            if i not in p:
                assert extend
                p[i] = x, 1 << len(p)
            u, v = p[i]
            x ^= u
            y ^= v
        return y

    def decompose(self, word):
        result = []
        while word:
            j = self.parent[self.code(word)]
            result.append(j)
            word ^= self.generators[j]
        assert len(result) <= 7
        return sorted(result)


def decoders():
    assert len(set(SINGLE)) == 105 and all(z.bit_count() == 12 for z in SINGLE)
    dz = Table(Z, [1, 70, 2100, 34272, 288057, 882330, 758418, 131904])
    we = Table(SINGLE, [1, 105, 4725, 105441, 859026, 1089567, 38286, 1])
    assert len(we.decompose((1 << 70)-1)) == 7
    assert combine(sum(1 << j for j in [0, 4, 17, 44, 86, 100, 102]), SINGLE) == (1 << 70)-1
    return dz, we


def samples(data, tables):
    seen = set()
    both, tally = [], Counter()
    for (k, *_), s, _ in read_kinds(data):
        key, _ = canonical(s)
        if key in seen:
            continue
        seen.add(key)
        n = counts(s)
        y = binary(n[q] for q in JOINT) ^ ONES
        d, e, w = (values(y, rows) for rows in (D_FORMS, E_FORMS, W_FORMS))
        assert split_word(e) == w
        direct = binary(sum(r[0] in a and r[1] in a and r[2] in b and r[3] in b
                            for r in s) for a, b in SPLITS)
        assert direct == w
        _, _, _, l, m = pair_counts(s)
        assert (e & d).bit_count() % 2 == (l+m) % 2 == 0
        tally[bool(d), bool(w)] += 1
        if d and w:
            both.append(k)
        if tables:
            az = tables[0].decompose(d)
            aw = tables[1].decompose(w)
            assert sum(w >> i & 1 for i in az) % 2 == sum(d >> i & 1 for i in aw) % 2 == 0
            print("Kind", k, "splits", ' '.join('|'.join(SPLITS[i]) for i in az),
                  "partitions", ' '.join(PAIRS[i][:2]+'|'+PAIRS[i][2:] for i in aw))
    assert both == [5, 6, 20, 29, 37, 60] and len(seen) == 34
    print("Families by nonzero Delta and W", dict(tally))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", nargs="?", help="optional pinned kinds60.txt")
    ap.add_argument("--bounds", action="store_true", help="also prove both sharp bounds of seven")
    args = ap.parse_args()
    if not __debug__:
        ap.error("Keep assertions enabled.")
    check_spaces()
    tables = decoders() if args.bounds else None
    if args.data:
        samples(args.data, tables)


if __name__ == "__main__":
    main()
