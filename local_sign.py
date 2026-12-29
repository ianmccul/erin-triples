"""Sign of an Erin cover from its selected starts alone. See local-sign.md."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from sys import argv

from check_kinds import BACK, DST, NEXT, SRC, count, matchings, read_kinds
from check_parts import BELLS, EVEN


def cyclic(s):
    """Name a cycle of three letters, keeping its direction."""
    return min(s, s[1:] + s[0], s[2] + s[:2])


TRIPLES = sorted({cyclic(r[4:]) for r in EVEN})
OUTSIDE = {t: tuple(b for b in BELLS if b not in t) for t in TRIPLES}
INV_B = {b: r for r, (p, b) in NEXT.items()}


def alternatives(r, starts):
    """Both ends of the forbidden pair Z_r are selected."""
    p, b = NEXT[r]
    return b in starts and INV_B[p] in starts


def bob_complete(starts):
    """For feasible starts, choose bobs at all complete joints at once."""
    return {r: p if p in starts and not alternatives(r, starts) else b
            for r in starts for p, b in (NEXT[r],)}


def plain_courses():
    """The 360 orbits of the plain on all even entries."""
    remaining = EVEN.copy()
    while remaining:
        head = min(remaining)
        r, course = head, set()
        while r in remaining:
            course.add(r)
            remaining.remove(r)
            r = NEXT[r][0]
        assert len(course) == 7 and r == head
        yield frozenset(course)


COURSES = tuple(plain_courses())


def forced_plain(starts):
    """Exactly the plain courses that cannot be broken for these starts."""
    return [c for c in COURSES if c <= starts and not any(alternatives(r, starts) for r in c)]


def test_contraction(succ):
    """Independently compute block parity by contracting the runs of plains."""
    beta = {r for r, s in succ.items() if s == NEXT[r][1]}
    inv_p = {p: r for r, (p, b) in NEXT.items()}
    turn = {r: inv_p[NEXT[r][1]] for r in beta}
    before = set(turn.values())
    order, link, wrapped = {}, {}, 0
    plain_only, rebuilt = 0, set()
    for course in COURSES:
        head = min(course)
        rows = [head]
        for _ in range(6):
            rows.append(NEXT[rows[-1]][0])
        for r in rows:
            order[r] = len(order)
        exits = [i for i, r in enumerate(rows) if r in beta]
        marks = [i for i, r in enumerate(rows) if r in before]
        assert len(exits) == len(marks)
        wrapped += (len(exits) + 1) * (head in succ)
        if not exits:
            if head in succ:
                plain_only += 1
                rebuilt.update(course)
            continue
        for i in marks:
            j = next((u for u in exits if u > i), exits[0] + 7)
            link[rows[i]] = rows[j % 7]
            for step in range(i+1, j+1):
                r = rows[step % 7]
                assert r not in rebuilt
                rebuilt.add(r)
    assert rebuilt == succ.keys()
    k = count(succ)
    assert count({r: link[turn[r]] for r in beta}) + plain_only == k
    # Each set bit records a previously visited output. Count the higher ones.
    seen = inv = 0
    for r in sorted(beta, key=order.get):
        pos = order[turn[r]]
        inv += (seen >> pos).bit_count()
        seen |= 1 << pos
    assert (len(beta) + inv + wrapped) % 2 == k % 2


def tables(starts):
    """At triple T, out[e,d] = b and inc[b,x] = e for an arc d,e -> b,x."""
    out = {t: {} for t in TRIPLES}
    inc = {t: {} for t in TRIPLES}
    for row in starts:
        if row not in EVEN:
            raise ValueError(f"Not an even row: {row}")
        a, b, c, d, e, f, g = row
        t = cyclic(d + f + g)
        if (e, d) in out[t]:
            raise ValueError(f"Repeated six {row[3:]}")
        out[t][e, d] = b
        inc[cyclic(e + f + g)][d, e] = c
    if any(len(out[t]) != 12 for t in TRIPLES):
        raise ValueError("Need exactly one start per six")
    return out, inc


def crossings(n):
    """Count crossings when four groups of three slots are regrouped by target."""
    return sum(n[e, b] * n[u, v] for e, b in n for u, v in n if e < u and b > v)


def inversions(seq):
    return sum(a > b for a, b in combinations(seq, 2))


def corner(values):
    """Only corners using all three colours contribute."""
    return int(len(set(values)) == 3 and inversions(values) % 2 == 1)


def joint(t, src, dst):
    """Return 1 for a mixed double joint. The allowed steps are 0 and -1."""
    n = len(src)
    if n != len(dst):
        raise ValueError("Unbalanced joint")
    if n in (0, 3):
        return 0
    # For a double joint look at the two missing positions.
    if n == 2:
        src, dst = set(t) - src, set(t) - dst
    d, = src
    x, = dst
    forbidden = (t.index(x) - t.index(d)) % 3 == 1
    if n == 1 and forbidden:
        raise ValueError("Incompatible singleton")
    return int(forbidden)


def terms(t, out, inc):
    """Return the three local contributions K, R, M for one oriented triple."""
    ext = OUTSIDE[t]
    src, dst = defaultdict(set), defaultdict(set)
    for (e, d), b in out.items():
        src[e, b].add(d)
    for (b, x), e in inc.items():
        dst[e, b].add(x)
    n = {key: len(v) for key, v in src.items()}
    mixed = sum(joint(t, src[key], dst[key]) for key in src.keys() | dst.keys())
    rain = sum(corner([tab[i, d] for d in t]) for i in ext for tab in (out, inc))
    return crossings(n), rain, mixed


def reversed_row(values, suffix):
    """At a three-colour corner, compare the colours with the cyclic front."""
    return int(len(set(values)) == 3 and "".join(values) + suffix not in EVEN)


def asymmetric(n):
    """Test symmetry of the count matrix modulo two."""
    return int(any((v - n.get((b, e), 0)) % 2 for (e, b), v in n.items()))


def cyclic_terms(t, out, inc):
    """The same exponent using natural cyclic orders instead of sorted colours."""
    n = Counter((e, b) for (e, d), b in out.items())
    reverse = 0
    for i in OUTSIDE[t]:
        reverse += reversed_row([out[i, x] for x in t], t[0] + i + t[1:])
        reverse += reversed_row([inc[i, x] for x in t], i + t)
    # Count mixed doubles by the two missing positions.
    mixed = 0
    for (e, b), size in n.items():
        if size == 2:
            d, = (x for x in t if out[e, x] != b)
            y, = (x for x in t if inc[b, x] != e)
            mixed += (t.index(y) - t.index(d)) % 3 == 1
    return asymmetric(n), reverse, mixed


def exponent(starts):
    """0 for even block count, 1 for odd. Reject infeasible starts."""
    out, inc = tables(starts)
    return sum(sum(terms(t, out[t], inc[t])) for t in TRIPLES) % 2


def sign(starts):
    return (-1) ** exponent(starts)


def test_joint():
    """Compare the closed formula to every partial matching of a six-cycle."""
    t = "123"
    subsets = [set(p) for k in range(4) for p in combinations(t, k)]
    valid = 0
    for src in subsets:
        for dst in subsets:
            opts = [p for p in permutations(dst)
                    if len(p) == len(src) and all((int(x) - int(d)) % 3 != 1
                                                 for d, x in zip(sorted(src), p))]
            try:
                mixed = joint(t, src, dst)
            except ValueError:
                assert not opts
                continue
            valid += 1
            assert opts
            for p in opts:
                # The removed terms are precisely the extra corner inversions.
                extra = sum(len(v) == 2 and v == {"1", "3"} for v in (src, dst))
                assert inversions(p) % 2 == (mixed + extra) % 2
                # Mixed is also a quadratic function on feasible subsets.
                blocked = sum((int(x) - int(d)) % 3 == 1 for d in src for x in dst)
                assert mixed == (blocked + len(src) * (len(src) - 1) // 2) % 2
    assert valid == 17
    assert len(INV_B) == 2520 and len(COURSES) == 360
    for r, (p, b) in NEXT.items():
        j = p[:4]
        assert SRC[j] - {r} >= {INV_B[p]}
        assert DST[j] - set(NEXT[INV_B[p]]) == {b}


def test_matrices():
    """All 138 local count matrices, both signs of the order of the seven bells."""
    ext = "1234"
    rows = [p for p in product(range(4), repeat=3) if sum(p) == 3]
    seen = Counter()
    for entries in product(rows, repeat=4):
        n = Counter({(e, b): v for e, row in zip(ext, entries)
                     for b, v in zip(ext.replace(e, ""), row)})
        if not all(sum(n[e, b] for e in ext) == 3 for b in ext):
            continue
        for t in ("567", "576"):
            correction = 0
            for e in ext:
                colours = ext.replace(e, "")
                if all(n[e, b] for b in colours):
                    correction += reversed_row(colours, t[0] + e + t[1:])
                if all(n[b, e] for b in colours):
                    correction += reversed_row(colours, e + t)
            assert (crossings(n) + correction) % 2 == asymmetric(n)
        seen[tuple(v % 2 for v in n.values())] += 1
    assert sum(seen.values()) == 138 and len(seen) == 32


def test_bobs(starts):
    """Test the forced-plain criterion independently by listing local matchings."""
    succ = bob_complete(starts)
    assert starts == set(succ.values())
    test_contraction(succ)
    forced = set()
    for j in SRC:
        opts = matchings(starts, j)
        local = {r[3:]: succ[r][3:] for r in SRC[j] & starts}
        assert local in opts
        for r in SRC[j] & starts:
            if all(opt[r[3:]] == NEXT[r][0][3:] for opt in opts):
                forced.add(r)
    assert forced == {r for r in starts if succ[r] == NEXT[r][0]}
    assert forced_plain(starts) == [c for c in COURSES if c <= forced]
    return count(succ), len(forced_plain(starts))


def test_cover(starts, base):
    """Cross-check each of the 70 signs against the actual given calls."""
    out, inc = tables(starts)
    blocks = defaultdict(dict)
    by_suffix = {r[3:]: r for r in starts}
    test_contraction({r: by_suffix[base[r[3:]]] for r in starts})
    for r in starts:
        a, b, c, d, e, f, g = r
        target = base[r[3:]]
        assert any(s[3:] == target and s in starts for s in NEXT[r])
        t = cyclic(d + f + g)
        assert cyclic(target[1:]) == t
        blocks[t][e, d] = (target[0], target[1])
    totals = Counter()
    for t in TRIPLES:
        block = blocks[t]
        assert set(block) == set(block.values()) and len(block) == 12
        plains = [sum(block[e, d][1] != d for e in OUTSIDE[t]) for d in t]
        assert len(set(plains)) == 1
        k, r, m = terms(t, out[t], inc[t])
        assert (k + r + m) % 2 == inversions([block[p] for p in sorted(block)]) % 2
        a, c, u = cyclic_terms(t, out[t], inc[t])
        assert m == u and (k + r) % 2 == (a + c) % 2
        totals.update(K=k, R=r, M=m)
    doubles = sum(len(SRC[j] & starts) == 2 for j in SRC)
    triples = sum(len(SRC[j] & starts) == 3 for j in SRC)
    assert totals["M"] % 2 == (doubles + 3*triples +
                               sum(alternatives(r, starts) for r in EVEN)) % 2
    return totals


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    test_joint()
    test_matrices()
    odd = {}
    for (kind, blocks, *_), starts, base in read_kinds(argv[1]):
        totals = test_cover(starts, base)
        assert sum(totals.values()) % 2 == exponent(starts) == blocks % 2
        assert exponent({BACK[x] for x in starts}) == blocks % 2
        with_bobs, forced = test_bobs(starts)
        assert with_bobs % 2 == blocks % 2
        if blocks % 2:
            odd[kind] = forced
    assert odd == {14: 3, 50: 13, 51: 13, 53: 14, 54: 14, 56: 13}
    print("All joint tests passed. Forced plain courses for odd representatives", odd)
