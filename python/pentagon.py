"""Three joints, a triangle and the forced blocks of five bobs.

See pentagon.md. Without an argument construct the two exceptional
families. Supply kinds60.txt to check all 34 known patterns.
"""
import argparse
from collections import Counter
from itertools import combinations, product
from math import prod

from boundary import B, BOBS, D, P, PREV, ordered_cycles
from check_fields import canonical, components, counts, parity_counts
from check_kinds import BACK, count, matchings, read_kinds, SRC
from check_parts import EVEN
from heptagon import F, T, permute, requirements
from local_sign import COURSES, bob_complete
from product_tests import A, BASIC, check
from singleton_sets import diagram, singleton_names


def opposite(x):
    """Source of a particular bob at the reverse of x's incoming joint."""
    return permute(x, '3147256')


G = {x: P[F[x]] for x in EVEN}
TRIANGLES = ordered_cycles(G, 3)
PENTAGON = {r: c for c in BOBS for r in c}


def geometry():
    assert len(TRIANGLES) == 840 and len(BOBS) == 504
    for x in EVEN:
        z = opposite(x)
        assert B[z] == permute(x, '4321756')
        assert B[z][:4] == x[:4][::-1]
        assert z == permute(PREV[x], '5326174')
        assert G[x] == permute(x, '5361427')
        assert B[opposite(G[x])][:4] == P[F[x]][:4][::-1]
        # Reversal swaps the two tested bobs, reversing each step.
        v = BACK[F[x]]
        assert F[v] == BACK[x]
        assert opposite(v) == BACK[B[opposite(G[x])]]
        assert opposite(G[v]) == BACK[B[z]]
        assert T[BACK[x]] == BACK[T[x]]
    print('Checked reversal and all 840 triangles.')


def forced(s, z):
    return z in s and B[z] in s and not (P[z] in s and D[z] in s)


def observed(s, n, x):
    """The three-joint test, without computing any courses."""
    h = D[x]
    return (x in s and F[x] in s and h not in s and P[h] not in s
            and all(n[B[z][:4]] == 2 and forced(s, z)
                    for z in (opposite(x), opposite(G[x]))))


def check_bob_rule(s):
    """Compare the formula for a forced bob with every matching."""
    for q in SRC:
        choices = matchings(s, q)
        assert choices
        for z in s & SRC[q]:
            assert forced(s, z) == all(d[z[3:]] == B[z][3:] for d in choices)


def test_positions(s, groups, kind):
    n = counts(s)
    fixed, rows, possible = requirements(s, groups)

    def can(have, miss):
        """Simultaneously require the starts in have and forbid those in miss."""
        allowed = {}
        for wanted, tests in ((True, have), (False, miss)):
            for r in tests:
                if r not in rows:
                    if (r in s) != wanted:
                        return False
                else:
                    j, b = rows[r]
                    if not wanted:
                        b ^= (1 << len(groups[j]))-1
                    allowed[j] = allowed.get(j, b) & b
                    if not allowed[j]:
                        return False
        return True

    def fixed_bob(z):
        return {z, B[z]} <= fixed and not possible((P[z], D[z]))

    # Determine all possible singleton courses and ask for the exact
    # support of the corresponding forbidden-edge monomials.
    courses = [c for c in COURSES if all(n[P[r][:4]] == 1 for r in c) and possible(c)]
    assert all(c <= fixed for c in courses)
    expected = {T[r] for c in courses for r in c if possible((T[r], F[T[r]]))}
    assert len(expected) == {14: 21, 33: 12}.get(kind, 0)
    assert {x for x in EVEN if observed(s, n, x)} == {
        x for x in expected if {x, F[x]} <= s}

    # Every possible positive result agrees with the paired-heptagon
    # test at THIS position, for all settings, including reversals.
    found = set()
    for x in EVEN:
        z, w = opposite(x), opposite(G[x])
        if not all(n[B[t][:4]] == 2 for t in (z, w)):
            continue
        have = [x, F[x], z, B[z], w, B[w]]
        h = D[x]
        if any(can(have, [h, P[h], v, u])
               for v, u in product((P[z], D[z]), (P[w], D[w]))):
            found.add(x)
    assert found == expected

    # Conversely, any two selected ends in the expected set suffice.
    # Both specified bobs are fixed throughout the family.
    for x in expected:
        h = D[x]
        assert not any(possible([x, F[x], u]) for u in (h, P[h]))
        for z in (opposite(x), opposite(G[x])):
            assert fixed_bob(z) and n[B[z][:4]] == 2
            if kind == 14:
                assert (P[z] in fixed) + (D[z] in fixed) == 1  # two bobs
            else:
                assert not possible([P[z]]) and not possible([D[z]])  # mixed

    if expected:
        whole = {c for c in BOBS if all(map(fixed_bob, c))}
        first = {PENTAGON[opposite(x)] for x in expected}
        second = {PENTAGON[opposite(G[x])] for x in expected}
        assert first == whole and len(first) == len(second) == len(expected)
        if kind == 14:
            assert not groups and whole.isdisjoint(second)
            assert all(sum(forced(s, z) for z in c) == 4 for c in second)
            assert all(sum(forced(s, z) for z in c) < 5 for c in BOBS if c not in whole)
            assert count(bob_complete(s)) % 2 == 1
        else:
            assert second == whole
            assert sum(set(c) <= expected for c in TRIANGLES) == 4
        print('Kind', kind, 'eligible positions', len(found),
              'common five-bob blocks', len(whole))
    return expected


def check_arrows(s, groups, expected):
    """All 163 diagrams, retaining the other six independent choices."""
    n = counts(s)
    i, = [j for j, g in enumerate(groups) if len(g) == 163]
    assert sorted(map(len, groups)) == [4]*6 + [163]
    _, rows, possible = requirements(s, groups)
    # No other component can change the paired edges or the
    # five-singleton-bob blocks.
    pentagons = [c for c in BOBS if all(n[P[r][:4]] == 1 for r in c) and possible(c)]
    assert len(pentagons) == 12
    relevant = {u for c in pentagons for u in c}
    relevant.update(u for x in expected for u in (x, F[x]))
    assert all(rows[u][0] == i for u in relevant & rows.keys())
    arrows = [diagram(singleton_names(s ^ d, n)) for d in groups[i]]
    pairs = {}
    for c in pentagons:
        kills = {next(iter(a)) for a, d in zip(arrows, groups[i])
                 if len(a) == 1 and not set(c) <= s ^ d}
        (u, v), (w, z) = sorted(kills)
        assert (u, v) == (z, w)
        pairs[c] = frozenset(kills)
    assert Counter(pairs.values()) == {frozenset([(a, b), (b, a)]): 2
                                       for a, b in combinations(range(4), 2)}
    triangles = [c for c in TRIANGLES if set(c) <= expected]
    by_arrow = {}
    for a, d in zip(arrows, groups[i]):
        if len(a) == 1:
            x, = expected - (s ^ d)
            by_arrow[next(iter(a))] = x
    assert set(by_arrow.values()) == expected
    assert {frozenset(c) for c in triangles} == {
        frozenset(x for (u, v), x in by_arrow.items() if v == p) for p in range(4)}
    base = count(bob_complete(s)) % 2
    for j, group in enumerate(groups):
        if j != i:
            assert all(count(bob_complete(s ^ d)) % 2 == base for d in group)
    table = Counter()
    for a, d in zip(arrows, groups[i]):
        t = s ^ d
        for c in pentagons:
            assert (set(c) <= t) == pairs[c].isdisjoint(a)
        extra = sum(set(c) <= t for c in pentagons)
        assert extra == 12-2*len(a)
        assert all((F[x] in t) == (G[x] in t) for x in expected)
        assert expected - t == {by_arrow[e] for e in a}
        scores = [sum(x in t for x in c) for c in triangles]
        incoming = Counter(v for u, v in a)
        assert sorted(scores) == sorted(3-incoming[p] for p in range(4))
        hits = sum(x in t and F[x] in t for x in expected)
        assert hits == sum(j*(j-1)//2 for j in scores)
        assert hits % 2 == count(bob_complete(t)) % 2
        if hits % 2:
            table[12+extra] += 1
    print('Odd diagrams by guaranteed five-bob blocks', dict(sorted(table.items())))
    assert table == {16: 24, 18: 40, 20: 12}


def verify(kind, s):
    check_bob_rule(s)
    groups = list(components(s))
    even, odd = parity_counts(s, groups)
    assert even+odd == prod(map(len, groups))
    assert odd == {14: 1, 33: 311296}.get(kind, 0)
    candidates = test_positions(s, groups, kind)
    if kind == 33:
        check_arrows(s, groups, candidates)
        assert not any(x in d or F[x] in d for x in candidates
                       for g in groups if len(g) != 163 for d in g)
    return even+odd, odd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', nargs='?', help='pinned kinds60.txt')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Keep assertions enabled')
    geometry()
    if not args.data:
        for k, spec in [(14, A), (33, BASIC)]:
            verify(k, check(spec, k))
        return
    seen = set()
    total = odd = 0
    for (k, *_), s, _ in read_kinds(args.data):
        if k == 56:
            assert sum(all(forced(s, z) for z in c) for c in BOBS) == 16
            assert count(bob_complete(s)) % 2 == 1
        key, size = canonical(s)
        if key in seen:
            continue
        seen.add(key)
        a, b = verify(k, s)
        total += (5040//size)*a
        odd += (5040//size)*b
    assert len(seen) == 34 and (total, odd) == (28_658_395_895_718, 65_372_400)
    print('Labelled start sets', total, 'odd', odd)


if __name__ == '__main__':
    main()
