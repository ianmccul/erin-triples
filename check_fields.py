"""Enumerate starts for fixed joint counts, independently of the census moves.

Run with the path to kinds60.txt as documented in local-sign.md.
Only standard Python and the local checkers are required.
"""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import comb, prod
from sys import argv

from check_kinds import BACK, DST, NEXT, SRC, TR, count, matchings, read_kinds
from check_parts import EVEN
from local_sign import COURSES, INV_B, alternatives, cyclic, exponent


def cube(r):
    return cyclic(r[:3])


def counts(starts):
    """Index an outgoing joint by its target prefix, the convention of check_kinds."""
    n = Counter(r[:4] for r in starts)
    assert n == Counter(NEXT[r][0][:4] for r in starts)
    return n


def canonical(starts):
    """Canonical count pattern and order of its stabilizer, including reversal."""
    candidates = []
    for s in (starts, {BACK[r] for r in starts}):
        n = counts(s)
        candidates.extend((n, g) for g in TR)
    for key in sorted(SRC):
        best = max(n[key.translate(g)] for n, g in candidates)
        candidates = [(n, g) for n, g in candidates if n[key.translate(g)] == best]
        if len(candidates) == 1:
            break
    n, g = candidates[0]
    return tuple(n[k.translate(g)] for k in sorted(SRC)), len(candidates)


def fillings(sample):
    """All colourings of one cube with given incoming and outgoing counts."""
    out = defaultdict(list)
    for r in sample:
        out[r[4]].append(r)
    incoming = Counter(r[:4] for r in sample)
    choices = []
    for edges in out.values():
        assert len(edges) == 3
        suffixes = sorted(r[3:] for r in edges)
        colours = {p for p in permutations(r[:3] for r in edges)}
        choices.append([tuple(a + b for a, b in zip(p, suffixes)) for p in colours])
    possible = []
    for assignment in product(*choices):
        rows = frozenset(sum(assignment, ()))
        if Counter(r[:4] for r in rows) == incoming:
            assert len(rows) == 12 and rows <= EVEN
            possible.append(rows)
    return sorted(possible, key=sorted)


def restrictions(n, options):
    """Only singleton joints can forbid a pair of otherwise balanced fillings."""
    bad = defaultdict(set)
    for key, size in n.items():
        if size != 1:
            continue
        x = cube(next(iter(SRC[key])))
        y = cube(next(iter(DST[key])))
        assert x != y
        for i, a in enumerate(options[x]):
            u, = a & SRC[key]
            for j, b in enumerate(options[y]):
                v, = b & DST[key]
                if v not in NEXT[u]:
                    bad[x, y].add((i, j))
                    bad[y, x].add((j, i))
    return bad


def prune(domain, bad):
    """Remove a choice only if forcing it would empty some domain."""
    neighbors = defaultdict(set)
    for u, v in bad:
        neighbors[u].add(v)

    def possible(c, i):
        d = domain.copy()
        d[c] = {i}
        todo = [c]
        while todo:
            u = todo.pop()
            for v in neighbors[u]:
                allowed = {b for b in d[v] if any((a, b) not in bad[u, v] for a in d[u])}
                if not allowed:
                    return False
                if d[v] != allowed:
                    d[v] = allowed
                    todo.append(v)
        return True

    while True:
        before = sum(map(len, domain.values()))
        for c in domain:
            domain[c] = {i for i in domain[c] if possible(c, i)}
            assert domain[c]
        if sum(map(len, domain.values())) == before:
            break
    for x, y in list(bad):
        bad[x, y].intersection_update(product(domain[x], domain[y]))
        if not bad[x, y]:
            del bad[x, y]


def assignments(group, d, bad):
    """Enumerate the remaining compatible choices in a connected component."""
    if not group:
        yield {}
        return
    u = min(group, key=lambda c: (len(d[c]), c))
    rest = group - {u}
    for a in sorted(d[u]):
        new = d.copy()
        for v in rest:
            if (u, v) in bad:
                new[v] = d[v] - {b for i, b in bad[u, v] if i == a}
        if all(new[v] for v in rest):
            for choices in assignments(rest, new, bad):
                yield {u: a, **choices}


def components(starts):
    """Each component is a list of possible symmetric differences from starts."""
    samples = defaultdict(set)
    for r in starts:
        samples[cube(r)].add(r)
    opts = {c: fillings(sample) for c, sample in samples.items()}
    domain = {c: set(range(len(v))) for c, v in opts.items()}
    bad = restrictions(counts(starts), opts)
    prune(domain, bad)
    assert all(len(domain[x]) > 1 and len(domain[y]) > 1 for x, y in bad)
    todo = {x for x in domain if len(domain[x]) > 1}
    while todo:
        group = {min(todo)}
        queue = list(group)
        while queue:
            u = queue.pop()
            more = {v for x, v in bad if x == u} - group
            group.update(more)
            queue.extend(more)
        todo -= group
        original = set().union(*(samples[u] for u in group))
        diffs = [original ^ set().union(*(opts[u][j] for u, j in choice.items()))
                 for choice in assignments(group, domain, bad)]
        assert set() in diffs
        yield diffs


def forbidden(row):
    """The unique target in this joint excluded by both calls."""
    a, b, c, d, e, f, g = row
    return c + a + e + b + f + g + d


def parity_counts(starts, groups):
    """Count sign classes without expanding the Cartesian product."""
    base = exponent(starts)
    signed = (-1) ** base
    total = prod(map(len, groups))
    for choices in groups:
        signed *= sum((-1) ** (base ^ exponent(starts ^ change)) for change in choices)
    # For disjoint cubes only the forbidden source-target pairs can interact.
    # The mixed differences are all zero BETWEEN the enumerated components
    # for these inputs. The assertion is essential to the product formula.
    pairs = [[(a, {forbidden(r) for r in a}) for a in g] for g in groups]
    for left, right in combinations(pairs, 2):
        for (a, fa), (b, fb) in product(left, right):
            assert (len(fa & b) + len(fb & a)) % 2 == 0
    return (total + signed) // 2, (total - signed) // 2


def forced_courses(starts, groups):
    """Exhibit plain courses whose bobbed exits are absent in every setting."""
    variable = set().union(*(delta for group in groups for delta in group))
    fixed, possible = starts - variable, starts | variable
    return [min(c) for c in COURSES if c <= fixed and
            all(NEXT[r][1] not in possible for r in c)]


def without_plain(starts, groups):
    """Count start sets admitting a choice of calls with no plain course."""
    support = [set().union(*g) for g in groups]
    variable = set().union(*support)
    fixed, possible = starts - variable, starts | variable
    tests = []
    for c in COURSES:
        if not c <= possible or any(alternatives(r, fixed) for r in c):
            continue  # At least one missing start or one guaranteed break.
        needed = set(c)
        for r in c:
            p, b = NEXT[r]
            if alternatives(r, possible):
                needed.update((b, INV_B[p]))
        deps = {i for i, v in enumerate(support) if v & needed}
        if not deps:
            return 0  # Forced regardless of any remaining choices.
        tests.append((c, deps))

    # Join only components that a surviving course test reads together.
    todo, total = set(range(len(groups))), 1
    while todo:
        part = {min(todo)}
        while True:
            extra = set().union(*(d for c, d in tests if part & d)) - part
            if not extra:
                break
            part.update(extra)
        todo -= part
        orbits = [c for c, d in tests if d <= part]
        good = 0
        for changes in product(*(groups[i] for i in sorted(part))):
            s = starts ^ set().union(*changes)
            if all(not c <= s or any(alternatives(r, s) for r in c) for c in orbits):
                good += 1
        total *= good
    return total


# Each arrow is the simultaneous change of two cubes from the kind 33 sample.
ARROWS = {
    (0, 1): ("126", "267"), (0, 2): ("357", "367"), (0, 3): ("125", "135"),
    (1, 0): ("263", "265"), (1, 2): ("152", "157"), (1, 3): ("137", "376"),
    (2, 0): ("173", "273"), (2, 1): ("153", "156"), (2, 3): ("256", "276"),
    (3, 0): ("165", "175"), (3, 1): ("237", "375"), (3, 2): ("162", "236"),
}


def arrows():
    """All partial functions on four points with neither loops nor two-cycles."""
    for targets in product(range(5), repeat=4):
        arcs = frozenset((i, j) for i, j in enumerate(targets) if j != 4)
        if all((j, i) not in arcs for i, j in arcs):
            yield arcs


def arrow_parity(arcs):
    return sum(comb(n, 2) for n in Counter(j for i, j in arcs).values()) % 2


def all_plain_q(starts):
    """Recover an actual block permutation using plains on every complete Q-set."""
    trans = {}
    for key, sources in SRC.items():
        if sources <= starts:
            trans.update({u[3:]: NEXT[u][0][3:] for u in sources})
        else:
            only, = matchings(starts, key)
            trans.update(only)
    assert len(trans) == 840
    return trans


def verify_arrows(starts, groups):
    assert sorted(map(len, groups)) == [4] * 6 + [163]
    special = max(groups, key=len)
    by_cube = {}
    for delta in special:
        for c in {cube(x) for x in delta}:
            part = {x for x in delta if cube(x) == c}
            assert by_cube.setdefault(c, part) == part and len(part) == 8
    assert len(by_cube) == 24
    changes = {a: by_cube[u] | by_cube[v] for a, (u, v) in ARROWS.items()}
    seen, tally = set(), Counter()
    for arcs in arrows():
        delta = frozenset().union(*(changes[a] for a in arcs))
        active = starts ^ delta
        assert counts(active) == counts(starts)
        parity = arrow_parity(arcs)
        assert exponent(active) == count(all_plain_q(active)) % 2 == parity
        seen.add(delta)
        tally[len(arcs), parity] += 1
    assert len(seen) == sum(tally.values()) == 163 and seen == set(map(frozenset, special))
    print("Arrows, even and odd", [(i, tally[i, 0], tally[i, 1]) for i in range(5)])
    a, b = changes[0, 3], changes[1, 3]
    assert not a & b
    example = [count(all_plain_q(starts ^ x)) for x in (set(), a, b, a | b)]
    assert example == [64, 58, 58, 55]
    print("Two disjoint changes, all complete Q-sets plain", example)


def main(path):
    fields = {}
    for (kind, *_), starts, _ in read_kinds(path):
        key, stabilizer = canonical(starts)
        if key not in fields:
            fields[key] = ([], starts, stabilizer)
        assert fields[key][2] == stabilizer
        fields[key][0].append(kind)
    assert len(fields) == 34
    totals, covers = [0, 0], [0, 0]
    surviving = 0
    odd_fields = {}
    for key, (kinds, starts, stabilizer) in fields.items():
        groups = list(components(starts))
        ways = parity_counts(starts, groups)
        forced = forced_courses(starts, groups)
        free = without_plain(starts, groups)
        print(f"Kinds {kinds}  starts by parity {ways}  common forced courses {len(forced)}"
              f"  admitting no plain course {free}", flush=True)
        assert 0 <= free <= sum(ways) and not (forced and free)
        if ways[1]:
            assert forced
            odd_fields[kinds[0]] = forced
        if kinds[0] == 33:
            verify_arrows(starts, groups)
        assert 5040 % stabilizer == 0
        surviving += free * (5040 // stabilizer)
        for parity in (0, 1):
            labelled = ways[parity] * (5040 // stabilizer)
            totals[parity] += labelled
            covers[parity] += labelled * 2**key.count(3)
    assert {k: len(v) for k, v in odd_fields.items()} == {14: 3, 33: 12}
    assert totals == [28_658_330_523_318, 65_372_400]
    assert surviving == 907_813_141_722
    assert covers[1] == 268_267_683_840
    print("Forced plain courses in the two patterns admitting odd parity", odd_fields)
    print("Labelled start sets by parity", totals)
    print("Labelled start sets admitting no plain course", surviving)
    print("Labelled covers with calls by parity", covers)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    main(argv[1])
