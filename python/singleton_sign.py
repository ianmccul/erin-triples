"""Find and verify the shortest invariant quadratic in singleton-plain names.

Run with kinds60.txt. Pass --minimum to check all 2^24 solutions.
See singleton-sign.md. Only the Python standard library is required.
"""

import argparse
from collections import Counter
from itertools import combinations
from math import comb, prod

from check_fields import canonical, components, counts, parity_counts
from check_kinds import SRC, SWAP, TR, read_kinds
from local_sign import exponent
from singleton_sets import singleton_names

ROOT = "1234"
NAMES = sorted(SRC)
PAIRS = """1235 1245 2315 2341 2351 2354 2356 2357
           2435 2457 2536 3456 3574 3576 4357""".split()


def reverse(q):
    return (q[1]+q[0]+q[3]+q[2]).translate(SWAP)


def orbits():
    """Bit 0 is constant, bit 1 linear. The others index pair orbits."""
    # The twelve ways of putting an unordered pair in normal form
    # come from two choices of first name and six maps carrying it to ROOT.
    direct = {}
    to_root = {q: [] for q in NAMES}
    for t in TR:
        direct.setdefault(ROOT.translate(t), t)
        inv = {v: k for k, v in t.items()}
        p = ROOT.translate(inv)
        to_root[p].append((False, t))
        to_root[reverse(p)].append((True, t))
    assert len(direct) == len(to_root) == 840
    assert all(len(v) == 6 for v in to_root.values())

    def candidates(p, q):
        return [(reverse(q) if back else q).translate(t) for back, t in to_root[p]]

    representative = {q: min(candidates(ROOT, q) + candidates(q, ROOT)) for q in NAMES}
    keys = sorted(set(representative.values()))
    assert keys[0] == ROOT and len(keys) == 101
    bits = {q: 2 << keys.index(v) for q, v in representative.items()}
    table = {p: {q.translate(t): b for q, b in bits.items()} for p, t in direct.items()}
    sizes = Counter()
    for p, q in combinations(NAMES, 2):
        b = table[p][q]
        assert b == table[q][p] == table[reverse(p)][reverse(q)] and b != 2
        sizes[b] += 1
    assert len(sizes) == 100 and sum(sizes.values()) == comb(840, 2)
    assert all(b in keys[1:] for b in PAIRS)
    rule = sum(bits[q] for q in PAIRS)
    print("Pair classes", len(sizes), "sizes", dict(sorted(Counter(sizes.values()).items())))
    print("Unordered pairs used", sum(n for b, n in sizes.items() if b & rule))
    return table, keys, rule


def features(table, names):
    z = 1 | (2*(len(names) % 2))
    for a, b in combinations(names, 2):
        z ^= table[a][b]
    return z


def mixed(table, a, b):
    """Polar form of every pair count, on two sets of toggled names."""
    z = 0
    for p in a:
        row = table[p]
        for q in b:
            if p != q:
                z ^= row[q]
    return z


def equations(table, s):
    """The constant, one-component and two-component tests are complete."""
    n = counts(s)
    groups = list(components(s))
    even, odd = parity_counts(s, groups)  # also checks no mixed parity term
    assert even+odd == prod(map(len, groups))
    base = singleton_names(s, n)
    k = exponent(s)
    yield features(table, base), k

    used, previous = set(), []
    for g in groups:
        changes = []
        for delta in g:
            if not delta:
                continue
            e = singleton_names(s ^ delta, n) ^ base
            assert e and not used & e
            z = features(table, e) ^ 1 ^ mixed(table, e, base)
            yield z, k ^ exponent(s ^ delta)
            for d in previous:
                yield mixed(table, e, d), 0
            changes.append(e)
        assert len(changes)+1 == len(g)
        used.update(*changes)
        previous.extend(changes)


def eliminate(data, table, rule):
    pivots = {}
    seen = set()
    total = 0
    for (kind, *_), s, _ in read_kinds(data):
        key, _ = canonical(s)
        if key in seen:
            continue
        seen.add(key)
        for x, k in equations(table, s):
            assert (x & rule).bit_count() % 2 == k, kind
            total += 1
            while x:
                j = x.bit_length()-1
                if j not in pivots:
                    pivots[j] = (x, k)
                    break
                y, b = pivots[j]
                x ^= y
                k ^= b
            assert x or not k
    assert len(seen) == 34 and len(pivots) == 78
    print("Patterns", len(seen), "equations", total, "rank", len(pivots))
    return pivots


def solve(pivots):
    def complete(z):
        for i, (x, k) in sorted(pivots.items()):
            if (z & x).bit_count() % 2 != k:
                z |= 1 << i
        return z
    first = complete(0)
    basis = [complete(1 << i) ^ first for i in range(102) if i not in pivots]
    assert len(basis) == 24
    return first, basis


def minimum(first, basis, rule):
    """Gray code, with both the constant term and the linear term free."""
    best, number, cost = first, 1, (first >> 2).bit_count()
    v = first
    for j in range(1, 1 << len(basis)):
        v ^= basis[(j & -j).bit_length()-1]
        w = (v >> 2).bit_count()
        if w < cost:
            best, number, cost = v, 1, w
        elif w == cost:
            number += 1
    assert cost == 15 and number == 1 and best == rule
    print("Minimum pair classes", cost, "number of optimal rules", number)


def extra_symmetries(table, keys, first, basis):
    """Could one also ignore orientation in the relabelling action?"""
    t = str.maketrans("67", "76")
    rows = {table[ROOT][q] ^ table[ROOT][q.translate(t)] for q in keys}

    def f(z):
        return sum(1 << j for j, r in enumerate(rows) if (z & r).bit_count() % 2)

    pivots = {}
    for z in basis:
        x = f(z)
        while x:
            j = x.bit_length()-1
            if j not in pivots:
                pivots[j] = x
                break
            x ^= pivots[j]
    y = f(first)
    for i in sorted(pivots, reverse=True):
        if (y >> i) & 1:
            y ^= pivots[i]
    assert y
    print("No rule of this form invariant under odd direct relabelling as well.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", help="the pinned kinds60.txt")
    parser.add_argument("--minimum", action="store_true", help="also verify uniqueness and minimality")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    table, keys, rule = orbits()
    first, basis = solve(eliminate(args.data, table, rule))
    print("Free coefficients", len(basis))
    extra_symmetries(table, keys, first, basis)
    if args.minimum:
        minimum(first, basis, rule)


if __name__ == "__main__":
    main()
