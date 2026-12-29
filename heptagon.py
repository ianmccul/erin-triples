"""The step-three test for odd block parity. See heptagon.md.

Without input, verify the pairing and the two exceptional families directly.
With kinds60.txt, verify the formula for all covers with those counts.
"""

import argparse
from collections import Counter
from itertools import combinations
from math import comb, prod

from boundary import B, D, P
from break_sets import PAIRS
from check_fields import canonical, components, counts, parity_counts
from check_kinds import BACK, SRC, SWAP, count, matchings, read_kinds
from check_parts import EVEN
from local_sign import COURSES, alternatives, bob_complete, forced_plain
from product_tests import A, BASIC, check
from singleton_sets import diagram, singleton_names


def cycle(r):
    rows = [r]
    for _ in range(6):
        rows.append(P[rows[-1]])
    return rows


def permute(r, word):
    return ''.join(r[int(i)-1] for i in word)


def plain_word(r):
    return permute(r, '2135764')


def forbidden_word(r):
    return permute(r, '2135674')


F = {r: B[D[r]] for r in EVEN}
T = {r: permute(r, '1673254') for r in EVEN}
STEPS = {s: {r: permute(r, w) for r in EVEN}
         for s, w in [(3, '1673254'), (5, '1546732'), (6, '1325467')]}
ORBIT = {r: c for c in COURSES for r in c}
SEQUENCE = {r: cycle(r) for r in sorted(EVEN)}
FACTOR = {r: (T[r], F[T[r]]) for r in EVEN}


def geometry():
    assert len(COURSES) == 360 and set(T.values()) == set(F.values()) == EVEN
    for r in EVEN:
        w, u = plain_word(r), forbidden_word(r)
        assert plain_word(P[r]) == w[1:]+w[:1]
        assert forbidden_word(F[r]) == u[1:]+u[:1]
        for letter, word in ((plain_word, w), (forbidden_word, u)):
            assert letter(BACK[r]).translate(SWAP) == ''.join(word[(2-i) % 7] for i in range(7))
        for step, action in STEPS.items():
            v = action[r]
            assert v in EVEN
            assert forbidden_word(v) == ''.join(w[(1+i*step) % 7] for i in range(-1, 6))
            assert F[v] == action[SEQUENCE[r][step]]
            assert BACK[v] == action[BACK[r]]
        assert T[T[T[r]]] == r
        h = D[T[r]]
        assert FACTOR[r] == (D[D[h]], B[h])
    w = plain_word('1234567')
    even = []
    for d in range(1, 7):
        v = ''.join(w[(1+i*d) % 7] for i in range(-1, 6))
        t = permute(v, '2137456')  # invert the forbidden-word order
        assert forbidden_word(t) == v
        if t in EVEN:
            even.append(d)
    assert even == [3, 5, 6]
    print("360 courses, equivariant steps", even, "and 2520 star identities checked.")


def single_courses(s):
    n = counts(s)
    return [c for c in COURSES if c <= s and all(n[P[r][:4]] == 1 for r in c)]


def score(s, courses, step=3):
    action = STEPS[step]
    return sum(action[r] in s and F[action[r]] in s for c in courses for r in c)


def requirements(s, groups):
    """The settings on which each nonconstant start is present."""
    rows = {}
    for i, g in enumerate(groups):
        scope = set().union(*g)
        assert not rows.keys() & scope
        for r in scope:
            b = sum(1 << j for j, d in enumerate(g) if (r in s) != (r in d))
            assert 0 < b < (1 << len(g))-1
            rows[r] = i, b

    def possible(needed):
        options = {}
        for r in needed:
            if r in rows:
                i, bits = rows[r]
                options[i] = options.get(i, bits) & bits
                if not options[i]:
                    return False
            elif r not in s:
                return False
        return True
    return s - rows.keys(), rows, possible


def shorter_tests(n, possible, fixed_courses, failures):
    """Record every pair and triple of positions admitting a false positive."""
    for r, seq in SEQUENCE.items():
        if ORBIT[r] in fixed_courses or not possible(FACTOR[r]):
            continue
        allowed = [i for i, v in enumerate(seq) if n[P[v][:4]] == 1]
        for size in (2, 3):
            for indices in combinations(allowed, size):
                if indices in failures:
                    continue
                rows = set(FACTOR[r])
                for i in indices:
                    rows.update((seq[i], P[seq[i]]))
                if possible(rows):
                    failures.add(indices)


def check_family(s, kind, failures):
    n = counts(s)
    groups = list(components(s))
    even, odd = parity_counts(s, groups)
    assert even+odd == prod(map(len, groups))
    assert odd == {14: 1, 33: 311296}.get(kind, 0)
    fixed, variables, possible = requirements(s, groups)
    # No variable course is silently dropped. Test simultaneous presence,
    # even when several starts depend on the same component.
    courses = {c for c in COURSES if all(n[P[r][:4]] == 1 for r in c) and possible(c)}
    assert all(c <= fixed for c in courses)
    assert len(courses) == {14: 3, 32: 12, 33: 12}.get(kind, 0)
    shorter_tests(n, possible, courses, failures)
    if not courses:
        assert not odd
        return even, odd

    stars = {D[T[r]] for c in courses for r in c}
    profile = Counter(n[P[h][:4]] for h in stars)
    assert len(stars) == 7*len(courses)
    if kind == 14:
        assert not groups and profile == {2: 21}
        assert all(alternatives(h, s) and h not in s and P[h] not in s for h in stars)
        assert score(s, courses) == 21 and not even
    if kind == 32:
        assert profile == {0: 12, 1: 72}
        assert score(s, courses) == 0 and not odd
    if kind == 33:
        assert profile == {1: 72, 2: 12}
        old = {h for h in stars if n[P[h][:4]] == 2}
        assert old == {o for row in PAIRS for o, _, _ in row}
        assert all(sum(D[T[r]] in old for r in c) == 1 for c in courses)
        i = next(i for i, g in enumerate(groups) if len(g) == 163)
        assert sorted(map(len, groups)) == [4]*6 + [163]
        # Only this component can change the twelve products.
        assert all(variables[r][0] == i for h in old for r in (B[h], D[D[h]]) if r in variables)
        parity = count(bob_complete(s)) % 2
        for j, g in enumerate(groups):
            if j != i:
                assert all(count(bob_complete(s ^ d)) % 2 == parity for d in g)
        totals = Counter()
        seen = set()
        for delta in groups[i]:
            u = s ^ delta
            arrows = diagram(singleton_names(u, n))
            assert arrows not in seen
            seen.add(arrows)
            degrees = Counter(j for x, j in arrows)
            for j, row in enumerate(PAIRS):
                incoming = [(x, j) in arrows for x in range(4) if x != j]
                for (a, b), (o, _, _) in zip(combinations(incoming, 2), row):
                    assert alternatives(o, u) == (not a and not b)
            k = count(bob_complete(u))
            z = score(u, courses)
            assert z == sum(comb(3-degrees[j], 2) for j in range(4))
            assert z % 2 == sum(comb(h, 2) for h in degrees.values()) % 2 == k % 2
            if k % 2:
                assert score(u, courses, 5) % 2 == score(u, courses, 6) % 2 == 0
            totals[z] += 1
        assert totals == {4: 6, 5: 24, 6: 32, 7: 36, 8: 36, 9: 16, 10: 12, 12: 1}
        print("B diagrams by score", dict(sorted(totals.items())))
    print("Pattern", kind, "courses", len(courses), "paired joint counts", dict(sorted(profile.items())))
    return even, odd


def four_changes(s):
    """The seven joint names can all occur with the course completely absent."""
    old = set("1246537 1247356 2416375 2417563".split())
    new = set("1246375 1247563 2416537 2417356".split())
    assert old <= s and not new & s
    u = (s - old) | new
    assert u <= EVEN and len(u) == len({r[3:] for r in u}) == 840
    assert counts(u) == counts(s) and all(matchings(u, q) for q in SRC)
    names = singleton_names(u, counts(u))
    apparent = [c for c in COURSES if all(P[r][:4] in names for r in c)]
    assert apparent == [ORBIT['1234567']] and not apparent[0] & u
    assert score(u, apparent) == 1 and not forced_plain(u)
    assert count(bob_complete(u)) == 52
    print("Changed kind 23, one apparent course, no forced course, 52 blocks.")


def check_examples(path):
    seen, failures = set(), set()
    total = odd = examples = 0
    for (kind, *_), s, _ in read_kinds(path):
        examples += 1
        q = single_courses(s)
        k = count(bob_complete(s))
        assert k % 2 == score(s, q) % 2
        if kind == 23:
            four_changes(s)
        if kind == 50:
            assert k == 47 and [score(s, q, d) for d in STEPS] == [7, 36, 0]
        if kind == 36:
            f = forced_plain(s)
            assert k == 32 and not q and len(f) == 1 and score(s, f) == 3
        key, size = canonical(s)
        if key in seen:
            continue
        seen.add(key)
        a, b = check_family(s, kind, failures)
        total += (a+b)*(5040//size)
        odd += b*(5040//size)
    assert len(seen) == 34 and examples == 60
    assert (total, odd) == (28_658_395_895_718, 65_372_400)
    assert all(i in failures for i in combinations(range(7), 2))
    good = [i for i in combinations(range(7), 3) if i not in failures]
    assert good == [(0, 1, 3), (1, 2, 6)]
    print("Exact three-position tests", good, "no two-position test.")
    print("Labelled start sets", total, "odd", odd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", help="optional pinned kinds60.txt")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    geometry()
    if args.data:
        check_examples(args.data)
    else:
        failures = set()
        for k, spec in [(14, A), (33, BASIC)]:
            check_family(check(spec, k), k, failures)


if __name__ == "__main__":
    main()
