"""Characterize the set of avoidable plains in the two product tests.

Use Python 3.10+ with assertions enabled. No census input. See boundary.md.
"""

from collections import Counter, defaultdict
from itertools import combinations
from math import comb

from boundary import JOINTS, P, breakable, marks, quadratic
from boundary_weights import group
from check_fields import arrows
from check_kinds import count
from local_sign import alternatives, bob_complete
from product_tests import (A, BASIC, DOMAINS, POSITION, ROWS, WORDS, components,
                           deduce, enumerate_choices, options, propagate, stars)

COMMON = ("1254376", "1256347", "1257364", "1325746")
EXTRA = ("1524673", "1527634")
PROBES = {"2631745", "1567243", "1523647", "3712546"}

# Incoming arrows to each point are ordered by their source. Compare
# them in pairs (first, second), (first, third), (second, third).
# Each triple contains the original star and the two possible new ones.
PAIRS = (
    (("2631745", "2634751", "2635714"), ("5163247", "5167234", "5164273"),
     ("7316542", "7314526", "7312564")),
    (("1567243", "1563274", "1564237"), ("2675341", "2674315", "2671354"),
     ("3756142", "3752164", "3754126")),
    (("7352146", "7354162", "7356124"), ("6235741", "6231754", "6234715"),
     ("1523647", "1524673", "1527634")),
    (("3712546", "3716524", "3714562"), ("5127643", "5124637", "5123674"),
     ("6271345", "6275314", "6274351")),
)


def images(seeds, transforms):
    return {r.translate(t) for t in transforms for r in seeds}


# Three-bit indicator of the 11 stars in a joint word.
Y_MASK = [word & (word >> 3) & stars(word) for word in WORDS]


def interval(low, high):
    d = DOMAINS.copy()
    for j, rows in enumerate(JOINTS):
        required = sum((r in low) << t for t, r in enumerate(rows))
        possible = sum((r in high) << t for t, r in enumerate(rows))
        d[j] = sum(1 << i for i, m in enumerate(Y_MASK)
                   if not (m & ~possible) and not (required & ~m))
    assert propagate(d, set(range(840)))
    return d


def star_requirements(required):
    out = defaultdict(int)
    for r in required:
        j, i = POSITION[r]
        out[j] |= sum(1 << k for k, w in enumerate(WORDS) if not (stars(w) >> i & 1))
    return list(out.items())


def prove(d, excluded, counters, depth=0):
    """Prove every completion contains all required stars, or return a witness."""
    counters[depth] += 1
    while any(d[j] & mask for j, mask in excluded):
        # Try each individual state. A contradiction excludes it. In a
        # stable pass, branch where the alternatives have strong effects.
        again = False
        best = -1
        choice = None
        for j in range(1680):
            if d[j].bit_count() <= 1:
                continue
            impact = []
            for i in options(d[j]):
                child = d.copy()
                child[j] = 1 << i
                touched = [0]
                if not propagate(child, {j}, touched):
                    d[j] ^= 1 << i
                    if not propagate(d, {j}):
                        return
                    again = True
                else:
                    impact.append(1 + touched[0])
            if not again and len(impact) > 1:
                # Heuristic only. All surviving states are visited.
                score = (max(impact)+1) / sum(1/(10+t) for t in impact)**2
                if score > best:
                    choice = j
                    best = score
        if again:
            continue
        if choice is None:
            raise AssertionError(("Counterexample to the star implication",
                                  sorted(ROWS[k][d[k].bit_length()-1] for k in range(840, 1680))))
        for i in options(d[choice]):
            child = d.copy()
            child[choice] = 1 << i
            if propagate(child, {choice}):
                prove(child, excluded, counters, depth+1)
        return


def possibilities(required):
    """Generate precisely the Y and Z sets allowed by the product test."""
    d = deduce(required)
    fixed = {ROWS[j][d[j].bit_length()-1] for j in range(840, 1680) if d[j].bit_count() == 1}
    # The 12 small components change neither Z nor Y. This applies to
    # every choice of the other components because joints are disjoint.
    mult = 1
    big = []
    for vertices, joints in components(d):
        choices = list(enumerate_choices(d, vertices))
        if len(choices) == 2:
            for j in joints:
                assert len({Y_MASK[i] for i in options(d[j])}) == 1
                assert len({stars(WORDS[i]) for i in options(d[j])}) == 1
            fixed.update(choices[0])
            mult *= 2
        else:
            assert len(choices) == 163
            big = choices
    if not big:
        big = [set()]
    result, products = defaultdict(Counter), {}
    for change in big:
        starts = fixed | change
        assert len(starts) == 840
        y = frozenset(breakable(starts))
        z = frozenset(r for r in POSITION if alternatives(r, starts))
        p = quadratic(marks(starts))
        assert p == count(bob_complete(starts)) % 2
        assert z not in products and y <= z
        products[z] = (y, p)
        result[y][p] += mult
    return result, products


def arrow_table(products, low, transforms):
    """Match the product table to all 163 settings without an example file."""
    joint_names = {"1357".translate(t) for t in transforms}
    fixed = set.intersection(*map(set, products))
    variable = set.union(*map(set, products)) - fixed
    assert len(fixed) == 144 and len(variable) == 36 and low <= fixed
    assert variable == {r for group_ in PAIRS for triple in group_ for r in triple}
    assert {P[r][:4] for r in variable} == joint_names
    assert all(len({POSITION[r][0] for r in triple}) == 1
               for group_ in PAIRS for triple in group_)
    seen = set()
    for arcs in arrows():
        z, y = fixed.copy(), low.copy()
        degree = Counter(t for s, t in arcs)
        pairs = sum(comb(n, 2) for n in degree.values())
        for t, triples in enumerate(PAIRS):
            incoming = [(s, t) in arcs for s in range(4) if s != t]
            for (x, w), (old, left, right) in zip(combinations(incoming, 2), triples):
                if not x and not w:
                    z.add(old)
                if x:
                    z.add(left)
                if w:
                    z.add(right)
                if x != w:
                    y.add(left if x else right)
        assert len(z) == 156 + pairs
        assert len(y) == 48 + 2*sum(n in (1, 2) for n in degree.values())
        if y != low:
            assert pairs == sum(n == 2 for n in degree.values())
        key = frozenset(z)
        assert key not in seen and products[key] == (y, pairs % 2)
        seen.add(key)
    assert seen == products.keys()


def four_probes(products, low):
    """At the exceptional Y there are four disjoint ways to change sign."""
    even, = [z for z, (y, p) in products.items() if y == low and not p]
    odd = [z for z, (y, p) in products.items() if y == low and p]
    assert len(even) == 156 and len(odd) == 4 and PROBES <= even
    changes = set()
    for z in odd:
        assert len(even-z) == 3 and len(z-even) == 6
        assert len(PROBES-z) == 1 and not changes & (even ^ z)
        changes.update(even ^ z)
    assert len(changes) == 36
    print("At the common 48 breaks exactly four further product queries suffice in the worst case.")


def main():
    a = images(A[1], group(A[0]))
    a_result, a_products = possibilities(a)
    y_a, = a_result
    assert len(y_a) == 105 and a <= y_a
    assert a_result[y_a] == {1: 1} and len(next(iter(a_products))) == 210
    print("A has 105 avoidable plains. The 42 specified positions suffice.", flush=True)
    transforms = group(BASIC[0])
    required = images(BASIC[1], transforms)
    low = images(COMMON, transforms)
    high = low | images(EXTRA, transforms)
    by_y, products = possibilities(required)
    assert not required & high
    assert Counter(map(len, products)) == {156: 87, 157: 72, 159: 4}
    arrow_table(products, low, transforms)
    four_probes(products, low)
    assert len(by_y) == 159
    assert set.intersection(*map(set, by_y)) == low and len(low) == 48
    assert set.union(*map(set, by_y)) == high and len(high) == 72
    assert by_y[frozenset(low)] == {0: 4096, 1: 16384}
    assert all(len(v) == 1 and sum(v.values()) == 4096 for y, v in by_y.items() if y != low)
    print("B has 159 possible sets. Distributions by size and sign", flush=True)
    table = Counter((len(y), n[0], n[1]) for y, n in by_y.items())
    assert table == {(48, 4096, 16384): 1, (50, 0, 4096): 12, (50, 4096, 0): 12,
                     (52, 0, 4096): 36, (52, 4096, 0): 36, (54, 0, 4096): 24,
                     (54, 4096, 0): 32, (56, 4096, 0): 6}
    print(table, flush=True)
    totals = Counter()
    prove(interval(low, high), star_requirements(required), totals)
    print("Proved the converse for the interval, nodes by depth", sorted(totals.items()),
          "total", sum(totals.values()))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use assertions for the proof checks")
    main()
