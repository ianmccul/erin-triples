"""Sharp degree bounds for a parity proof with singleton errors.

No outside input. The starting examples are stored in pair-probes.txt.
See seven-degree.md for the scope of the lower bound.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import prod

from boundary import D, P, PREV
from boundary_space import basis, mask, span
from check_balances import CUBES, ROW
from check_fields import counts, cube, fillings
from check_kinds import SRC, count, matchings
from face_form import q
from heptagon import FACTOR, F, cycle, score, single_courses
from local_sign import COURSES, bob_complete
from pair_minimum import probes
from pair_sign import pair_counts


def check_joint():
    """The illegal-singleton indicators are cubic on balanced subsets."""
    ranks = {}
    for legal_only in (False, True):
        tests = [[], [], [], []]
        for bits in product((0, 1), repeat=6):
            a, b = bits[:3], bits[3:]  # b_i is the forbidden target of a_i
            if sum(a) != sum(b):
                continue
            errors = [int(sum(a) == 1 and a[i] and b[i]) for i in range(3)]
            for i in range(3):
                assert errors[i] == (a[i]*b[i]*sum(a)+prod(a)) % 2
            if legal_only and any(errors):
                continue
            monomials = []
            for j in range(4):
                monomials.extend(prod(t) for t in combinations(bits, j))
                tests[j].append(sum(v << k for k, v in enumerate(monomials)))
        ranks[len(tests[0])] = [len(basis(z)) for z in tests]
    assert ranks == {20: [1, 6, 15, 20], 17: [1, 6, 15, 17]}
    print("Joint evaluation ranks in degrees 0 through 3", ranks)


def domains(s):
    groups = defaultdict(set)
    for r in s:
        groups[cube(r)].add(r)
    return {c: fillings(sample) for c, sample in sorted(groups.items())}


def bit_column(rows, r):
    return sum((r in x) << i for i, x in enumerate(rows))


def check_cycle(s, family, possibilities, fixed):
    """For each free cube check its six settings and the linear error tests."""
    n = counts(s)
    for r in family:
        opts = possibilities[cube(r)]
        assert len(opts) == 6
        base, = (j for j, u in enumerate(opts) if u <= s)
        # At the joint ahead read the source in D order. At the joint
        # behind read the target in the corresponding P order.
        p = PREV[r]
        out = [r, D[r], D[D[r]]]
        inc = [r, P[D[p]], P[D[D[p]]]]
        offsets = Counter()
        for w in opts:
            a, = (j for j, z in enumerate(out) if z in w)
            b, = (j for j, z in enumerate(inc) if z in w)
            offsets[a, b] += 1
        assert offsets == {(0, 0): 2, (1, 2): 2, (2, 1): 2}

        # These particular singleton errors have one end in a fixed cube.
        # Their span is every six-bit function vanishing at the legal choice.
        columns = []
        for u in SRC:
            if n[u] != 1:
                continue
            for start in SRC[u]:
                end = F[start]
                if start in fixed and cube(end) == cube(r):
                    columns.append(bit_column(opts, end))
                if end in fixed and cube(start) == cube(r):
                    columns.append(bit_column(opts, start))
        assert all(not (v >> base & 1) for v in columns)
        assert len(basis(columns)) == 5
        assert set(span(basis(columns).values())) == {x for x in range(64) if not (x >> base & 1)}


def check_triple():
    """Three consecutive positions suffice to reduce a product modulo errors."""
    for a, b, c in product(range(3), repeat=3):
        h, j, k = int(a == 0), int(b == 0), int(c == 0)
        v, z, t = int(b == 1), int(b == 2), int(c == 2)
        d0, d1, d2 = h*v, j*int(c == 1), z*t
        assert h*j*k == (h*(j+t) + h*(d1+d2) + t*d0) % 2
    print("Three-position reduction checked on 27 words.")


def degree_witness(s):
    n = counts(s)
    assert all(matchings(s, u) for u in SRC)
    assert count(bob_complete(s)) == 79
    assert q(mask(s)) == 1
    families = sorted((cycle(min(c)) for c in single_courses(s)))
    assert [c[0] for c in families] == ["1475236", "1526374", "1634725"]
    opts = domains(s)
    assert Counter(map(len, opts.values())) == {1: 49, 6: 21}
    possible = set().union(*(w for group in opts.values() for w in group))
    fixed = set().union(*(set.intersection(*(set(w) for w in v)) for v in opts.values()))
    assert {c for c in COURSES if c <= possible} == {frozenset(c) for c in families}
    assert {cube(r) for c in families for r in c} == {x for x in opts if len(opts[x]) == 6}
    assert all(set(FACTOR[r]) <= fixed for c in families for r in c)
    for c in families:
        check_cycle(s, c, opts, fixed)

    # One switch at each of three disjoint cubes. Different switches use
    # different cubes and remove one start on each of the three courses.
    switches = []
    for i in range(7):
        change = set()
        for family in families:
            r = family[i]
            v = opts[cube(r)]
            original, = (w for w in v if w <= s)
            replacements = [w for w in v if r not in w]
            assert len(replacements) == 4
            change.update(original ^ replacements[0])
        switches.append(change)
    assert sum(map(len, switches)) == len(set().union(*switches))
    for bits in product((0, 1), repeat=7):
        x = s ^ set().union(*(v for b, v in zip(bits, switches) if b))
        assert len(x) == len({r[3:] for r in x}) == 840 and counts(x) == n
        complete = [c for c in COURSES if c <= x]
        assert len(complete) == (0 if any(bits) else 3)
        assert score(x, complete) == (0 if any(bits) else 21)
        assert sum(pair_counts(x)) % 2 == q(mask(x))
        assert any(not matchings(x, u) for u in SRC) == any(bits)
    print("Family A has 49 fixed cubes, 21 six-way cubes, three possible courses.")
    print("Every nonempty subset of the seven switches removes all three courses.")
    print("All 128 choices, all 21 local error spans and all paired positions checked.")


def same_errors():
    """The complete list of bad pairs cannot make the sign affine."""
    base = [
        192328, 222040, 365536, 325323, 201418, 274852, 141852, 403346, 52066, 370187,
        142008, 112676, 378200, 418764, 378200, 342931, 22301, 427496, 250741, 515649,
        16457, 457500, 299418, 251566, 322982, 97488, 338451, 227656, 166144, 11312,
        227968, 201418, 297274, 287739, 421880, 418764, 378200, 103944, 97488, 303784,
        168774, 8734, 229051, 427340, 516951, 212677, 315511, 146374, 286714, 210872,
        378200, 112676, 142008, 421880, 322982, 251566, 299418, 11312, 480964, 427496,
        212833, 515649, 141852, 385066, 104100, 421880, 389588, 309400, 229032, 299966,
    ]
    assert len(base) == 70
    parities, xor = [], 0
    for a, b in product(range(2), repeat=2):
        codes = base.copy()
        if a:
            codes[CUBES.index("236")] = 308506
        if b:
            codes[CUBES.index("256")] = 404966
        s = {r for r, (i, j) in ROW.items() if (codes[i] // 3**(j//3)) % 3 == j % 3}
        assert len(s) == len({r[3:] for r in s}) == 840
        assert not any(c <= s for c in COURSES)
        if not (a or b):
            n = counts(s)
            errors = {r for r in s if F[r] in s and n[F[r][:4]] == 1}
        assert counts(s) == n and len(errors) == 26
        assert errors == {r for r in s if F[r] in s and n[F[r][:4]] == 1}
        xor ^= mask(s)
        parities.append(q(mask(s)))
        assert parities[-1] == sum(pair_counts(s)) % 2
    assert not xor and parities == [0, 1, 0, 0]
    print("The same 26 illegal singleton pairs in four selections with parities", parities)


def main():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    check_joint()
    check_triple()
    same_errors()
    degree_witness(list(probes())[2])


if __name__ == "__main__":
    main()
