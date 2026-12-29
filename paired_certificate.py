"""Local tests for the step-three parity rule, given the joint counts.

No enumeration of covers or global components. Each input solution
supplies just a vector of 840 counts. See paired-certificate.md.
"""
import argparse
from collections import Counter
from functools import cache
from itertools import permutations, product
from math import prod

from boundary import P
from check_balances import CUBES, OUTSIDE, ROW
from check_fields import canonical, counts
from check_kinds import DST, SRC, count, read_kinds
from check_parts import EVEN
from heptagon import FACTOR, F
from local_sign import COURSES, bob_complete
from pair_sign import pair_counts

AT = {r: i for r, (i, _) in ROW.items()}
START = {(i, j): r for r, (i, j) in ROW.items()}
SOURCE = {q: AT[next(iter(SRC[q]))] for q in SRC}
TARGET = {q: AT[next(iter(DST[q]))] for q in SRC}
assert all({AT[r] for r in SRC[q]} == {SOURCE[q]} and
           {AT[r] for r in DST[q]} == {TARGET[q]} and SOURCE[q] != TARGET[q]
           for q in SRC)


@cache
def settings(out, inc):
    """All cube fillings with the prescribed twelve input and output counts."""
    groups = []
    for i in range(4):
        colours = tuple(j for j in range(3) for _ in range(out[3*i+j]))
        assert len(colours) == 3
        groups.append(sorted(set(permutations(colours))))
    columns = [3*d for e in range(4) for d in range(4) if e != d]
    valid = []
    for assignment in product(*groups):
        check = [0]*12
        word = sum(assignment, ())
        for offset, x in zip(columns, word):
            check[offset+x] += 1
        if tuple(check) == inc:
            valid.append(word)
    return valid


def domains(n):
    options = []
    for i in range(70):
        a = tuple(n[P[START[i, 9*e+j]][:4]] for e in range(4) for j in range(3))
        b = tuple(n[CUBES[i][j:]+CUBES[i][:j]+d] for d in OUTSIDE[i] for j in range(3))
        opt = [frozenset(START[i, 3*h+x] for h, x in enumerate(word)) for word in settings(a, b)]
        if not opt:
            raise ValueError(f"No colouring for cube {CUBES[i]}")
        assert all(len(w) == 12 for w in opt)
        options.append(opt)
    sample = set().union(*(v[0] for v in options))
    assert counts(sample) == n
    return options


def digits(word):
    while word:
        b = word & -word
        yield b.bit_length()-1
        word ^= b


def relations(n, options):
    """Pairs of fillings must avoid every forbidden singleton between them."""
    bits = {r: sum(1 << j for j, z in enumerate(v) if r in z)
            for v in options for r in set().union(*v)}
    allowed = [(1 << len(v))-1 for v in options]
    restrictions = {}
    for q in SRC:
        if n[q] != 1:
            continue
        i, j = SOURCE[q], TARGET[q]
        for r in SRC[q]:
            a, b = bits.get(r, 0), bits.get(F[r], 0)
            if not a or not b:
                continue
            if (i, j) not in restrictions:
                restrictions[i, j] = [allowed[j]]*len(options[i])
                restrictions[j, i] = [allowed[i]]*len(options[j])
            for u in digits(a):
                restrictions[i, j][u] &= ~b
            for v in digits(b):
                restrictions[j, i][v] &= ~a
    links = [[] for _ in options]
    for (i, j), masks in restrictions.items():
        links[j].append((i, masks))
    return allowed, links


def propagate(d, links, changed):
    queue = set(changed)
    while queue:
        j = queue.pop()
        for i, compatible in links[j]:
            keep = sum(1 << k for k in digits(d[i]) if compatible[k] & d[j])
            if not keep:
                return False
            if keep != d[i]:
                d[i] = keep
                queue.add(i)
    return True


def local_test(d, links):
    """Arc consistency, also tested conditional on each individual setting."""
    if not propagate(d, links, range(len(d))):
        return False
    while True:
        old = d.copy()
        for i, opts in enumerate(d):
            if opts.bit_count() < 2:
                continue
            for j in digits(opts):
                if not (d[i] >> j & 1):
                    continue
                new = d.copy()
                new[i] = 1 << j
                if not propagate(new, links, [i]):
                    d[i] ^= 1 << j
                    if not d[i] or not propagate(d, links, [i]):
                        return False
        if d == old:
            return True


def bounds(lists):
    fixed = set().union(*(v[0].intersection(*v[1:]) for v in lists))
    possible = set().union(*(z for v in lists for z in v))
    return fixed, possible


def residual(s, n, pairs, direct=False):
    """Sign allowing a forced forbidden singleton, plus the retained score."""
    wrong = {r for r in s if n[F[r][:4]] == 1 and F[r] in s}
    exponent = (sum(pair_counts(s)) + len(wrong)) % 2
    if direct:
        assert counts(s) == n
        succ = bob_complete(s)
        succ.update({r: F[r] for r in wrong})
        assert set(succ.values()) == s
        assert count(succ) % 2 == exponent
    return (exponent + sum(a in s and b in s for a, b in pairs)) % 2


def holes(q, options):
    i, j = SOURCE[q], TARGET[q]
    a = set().union(*(SRC[q]-v for v in options[i]))
    b = {r for r in SRC[q] if any(F[r] not in v for v in options[j])}
    return a, b


def certificate(k, n):
    original = domains(n)
    fixed0, _ = bounds(original)
    d, links = relations(n, original)
    assert local_test(d, links)
    options = [[v[j] for j in digits(m)] for v, m in zip(original, d)]
    fixed, possible = bounds(options)
    # For the known inputs each relevant course is already settled.
    courses = [c for c in COURSES if c <= possible and all(n[P[r][:4]] == 1 for r in c)]
    assert all(c <= fixed for c in courses)
    assert len(courses) == {14: 3, 32: 12, 33: 12}.get(k, 0)
    pairs = set()
    degree = Counter()
    for c in courses:
        for r in c:
            a, b = FACTOR[r]
            if n[b[:4]] < 2 or a not in possible or b not in possible:
                continue
            pairs.add((a, b))
            degree[len((c | {a, b}) - fixed0)] += 1
    assert degree == {14: {7: 21}, 33: {7: 12}}.get(k, {})
    assert len(pairs) == sum(degree.values())
    # Mixed differences vanish joint by joint. For matching two-element
    # hole lists, any two nonzero changes overlap in exactly two positions.
    live = Counter()
    for q in SRC:
        if n[q] != 2:
            continue
        a, b = holes(q, options)
        if min(len(a), len(b)) == 1:
            continue
        assert len(a) == len(b) == 2
        common = a & b
        remove = {r for r in SRC[q] if (r, F[r]) in pairs}
        if a == b:
            assert not remove
            live["equal"] += 1
        else:
            assert remove == common and len(common) == 1
            live["different"] += 1
    assert live == {8: {"equal": 20}, 11: {"equal": 21}, 23: {"equal": 8},
                    33: {"different": 12}}.get(k, {})
    # A reference point and changes in one cube finish the quadratic test.
    base = set().union(*(v[0] for v in options))
    assert not residual(base, n, pairs, direct=True)
    singles = 0
    for v in options:
        for w in v[1:]:
            assert not residual((base-v[0]) | w, n, pairs, direct=True)
            singles += 1
    total = prod(map(len, options))
    print("Kind", k, "selections", total, "single changes", singles,
          "variable doubles", dict(live), "paired terms", len(pairs), flush=True)
    return total, singles


def obstruction():
    """A consistent list of individual options can still have no joint solution."""
    qs = [''.join(p) for p in permutations("1234")]
    n = Counter({q: 1 for q in SRC})
    n.update({q: int(x)-1 for q, x in zip(qs, "101202010212212010202101", strict=True)})
    assert Counter(n[q] for q in SRC) == {1: 824, 0: 8, 2: 8}
    opts = domains(n)
    d, links = relations(n, opts)
    assert local_test(d, links)
    rest = [[v[i] for i in digits(b)] for v, b in zip(opts, d)]
    fixed, possible = bounds(rest)
    assert (len(fixed), len(possible)) == (0, 2472)
    assert sum(c <= possible and all(n[P[r][:4]] == 1 for r in c) for c in COURSES) == 312
    # There is an odd auxiliary permutation with no complete plain course.
    base = set().union(*(v[0] for v in rest))
    for v in rest:
        for z in v:
            s = (base-v[0]) | z
            if not any(c <= s for c in COURSES) and residual(s, n, (), direct=True):
                print("One-site test passes individual checks and permits odd auxiliary sign.")
                return
    raise AssertionError("Missing auxiliary witness")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", help="pinned kinds60.txt")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    obstruction()
    if not args.data:
        return
    seen = set()
    total = changes = 0
    for (k, *_), s, _ in read_kinds(args.data):
        name, stabilizer = canonical(s)
        if name in seen:
            continue
        seen.add(name)
        choices, single = certificate(k, counts(s))
        total += choices*(5040//stabilizer)
        changes += single
    assert len(seen) == 34
    print("Labelled selections", total, "single changes across representatives", changes)


if __name__ == "__main__":
    main()
