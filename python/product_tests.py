"""Two sufficient tests for odd parity and forced courses in bobs-only Erin.

The proof needs no census input. An optional kinds60.txt file identifies
the resulting two patterns in the previously supplied examples.
"""

from collections import Counter, defaultdict
from itertools import product
from math import prod
from sys import argv

from boundary import B, D, JOINTS, P, PLAINS, marks, quadratic
from boundary_weights import group
from check_fields import canonical, counts
from check_kinds import SRC, count, matchings, read_kinds
from check_parts import EVEN
from local_sign import alternatives, bob_complete, forced_plain

# Each listed permutation gives the successive images of 1,...,7.
A = ("2347156", "1375642"), ("1425637", "1452367")
BASIC = ("2314675", "1674523"), ("1273645", "1364752", "1365724", "1532746")
EXTRA = ("3714562", "3716524")


def joint_states():
    """Bits 0..2 select sources, bits 3..5 select their plain targets."""
    choices = set()
    for calls in product((None, 0, 1), repeat=3):
        src = [i for i, call in enumerate(calls) if call is not None]
        dst = [(i+calls[i]) % 3 for i in src]
        if len(set(dst)) == len(src):
            choices.add(sum(1 << i for i in src) | sum(8 << j for j in dst))
    assert len(choices) == 17
    return sorted(choices)


def stars(word):
    return sum(1 << i for i in range(3)
               if word & (1 << ((i-1) % 3)) and word & (8 << ((i+1) % 3)))


def condition(word, i):
    return (word >> i & 1)*2 + (word >> (3+i) & 1)


WORDS = joint_states()
SUFFIX = defaultdict(list)
for r in sorted(EVEN):
    SUFFIX[r[3:]].append(r)
SIXES = list(SUFFIX.values())
assert len(SIXES) == len(JOINTS) == 840
POSITION = {r: (j, i) for j, c in enumerate(JOINTS) for i, r in enumerate(c)}
ROWS = [tuple(c) + tuple(P[r] for r in c) for c in JOINTS] + SIXES
# A domain is a bit set of surviving joint states or suffix choices.
DOMAINS, TESTS = [], []
OCCURS = defaultdict(list)
for j, rows in enumerate(ROWS):
    words = WORDS if j < 840 else (1, 2, 4)
    DOMAINS.append((1 << len(words))-1)
    tests = []
    for pos, r in enumerate(rows):
        mask = sum(1 << i for i, w in enumerate(words) if w >> pos & 1)
        tests.append((r, mask))
        OCCURS[r].append((j, mask))
    TESTS.append(tests)
assert all(len(v) == 3 for v in OCCURS.values())


def options(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit


def propagate(domains, todo, touched=None):
    """Remove states that disagree on any start already forced present or absent."""
    while todo:
        j = todo.pop()
        current = domains[j]
        if not current:
            return False
        for r, yes in TESTS[j]:
            if current & yes and current & ~yes:
                continue
            for k, mask in OCCURS[r]:
                new = domains[k] & (mask if current & yes else ~mask)
                if not new:
                    return False
                if new != domains[k]:
                    domains[k] = new
                    todo.add(k)
                    if touched is not None:
                        touched[0] += 1
    return True


def deduce(required):
    d = DOMAINS.copy()
    for r in required:
        j, i = POSITION[r]
        d[j] &= sum(1 << k for k, w in enumerate(WORDS) if stars(w) >> i & 1)
    assert propagate(d, set(range(840)))
    # Discard a local state only when assuming it produces a contradiction.
    while True:
        before = d.copy()
        for j in range(840):
            if d[j].bit_count() < 2:
                continue
            for i in options(d[j]):
                test = d.copy()
                test[j] = 1 << i
                if not propagate(test, {j}):
                    d[j] ^= 1 << i
                    assert propagate(d, {j})
        if d == before:
            return d


def fixed_plain(d):
    """Certify entire courses using only the surviving joint states."""
    forced = set()
    for r, (j, i) in POSITION.items():
        if all(condition(WORDS[k], i) == 3 and not (stars(WORDS[k]) >> i & 1)
               for k in options(d[j])):
            forced.add(r)
    return {min(c) for c in PLAINS if set(c) <= forced}


def components(d):
    """Join two undecided suffixes if a joint reads a varying bit from both."""
    incident = {}
    for j in range(840, 1680):
        if d[j].bit_count() > 1:
            incident[j] = {k for r, mask in TESTS[j] if mask & d[j]
                           for k, _ in OCCURS[r] if k < 840}
    pending = set(incident)
    while pending:
        vertices = {min(pending)}
        while True:
            joints = set().union(*(incident[j] for j in vertices))
            larger = {j for j in pending if incident[j] & joints}
            if larger == vertices:
                break
            vertices = larger
        pending -= vertices
        yield sorted(vertices), joints


def enumerate_choices(d, vertices):
    j = next((v for v in vertices if d[v].bit_count() > 1), None)
    if j is None:
        yield {ROWS[v][d[v].bit_length()-1] for v in vertices}
        return
    for i in options(d[j]):
        child = d.copy()
        child[j] = 1 << i
        if propagate(child, {j}):
            yield from enumerate_choices(child, vertices)


def test_cover(s, n, required):
    assert len(s) == len({r[3:] for r in s}) == 840
    assert all(alternatives(r, s) for r in required)
    assert counts(s) == n
    actual = bob_complete(s)
    assert set(actual.values()) == s
    assert all(t == P[r] or t == B[r] for r, t in actual.items())
    k = count(actual)
    assert k % 2 == quadratic(marks(s))
    return k


def check(spec, name):
    generators, seeds = spec
    transforms = group(generators)
    required = {r.translate(g) for r in seeds for g in transforms}
    assert len(transforms) == (21 if name == 14 else 12)
    assert len(required) == (42 if name == 14 else 48)
    assert len({B[r] for r in required} | {D[D[r]] for r in required}) == 2*len(required)
    d = deduce(required)
    n = Counter()
    for j, c in enumerate(JOINTS):
        v, = {(WORDS[i] & 7).bit_count() for i in options(d[j])}
        n[P[c[0]][:4]] = v
    assert len(n) == 840
    types = Counter()
    for r in required:
        j, i = POSITION[r]
        state, = {condition(WORDS[k], i) for k in options(d[j])}
        types[f"{state:02b}"] += 1
    fixed = {rows[m.bit_length()-1] for rows, m in zip(SIXES, d[840:]) if m.bit_count() == 1}
    forced = fixed_plain(d)
    print(f"Test {name}  stars {dict(sorted(types.items()))}  fixed starts {len(fixed)}")
    print("Forced course heads", *sorted(forced))
    print("Counts at 840 joints", dict(sorted(Counter(n.values()).items())))
    if name == 14:
        assert len(fixed) == 840 and len(forced) == 3 and types == {"11": 42}
        assert Counter(n.values()) == {0: 168, 1: 525, 2: 126, 3: 21}
        assert all(matchings(fixed, q) for q in SRC)
        k = test_cover(fixed, n, required)
        assert k & 1 and len(forced_plain(fixed)) == 3
        print("Unique starts. Blocks with the complete Q-sets bobbed", k)
        return fixed

    assert len(fixed) == 696 and len(forced) == 12 and types == {"00": 24, "01": 12, "10": 12}
    assert Counter(n.values()) == {0: 108, 1: 636, 2: 84, 3: 12}
    assert Counter(m.bit_count() for m in d[840:]) == {1: 696, 2: 144}
    groups = []
    used = set()
    for vertices, joints in components(d):
        assert not used & joints
        used.update(joints)
        choices = list(enumerate_choices(d, vertices))
        groups.append((len(vertices), joints, choices))
    groups.sort(key=lambda g: g[0], reverse=True)
    assert [(a, len(b), len(c)) for a, b, c in groups] == [(96, 144, 163)] + [(4, 8, 2)]*12
    base = fixed | set().union(*(choices[0] for _, _, choices in groups))
    assert len(base) == 840 and all(matchings(base, q) for q in SRC)
    parity = test_cover(base, n, required) % 2
    probes = {"1357".translate(g): tuple(r.translate(g) for r in EXTRA) for g in transforms}
    assert len(probes) == 12 and not required.intersection(EXTRA)
    assert all(set(pair) <= SRC[q] and n[q] == 2 for q, pair in probes.items())
    assert set(probes) <= {P[JOINTS[j][0]][:4] for j in groups[0][1]}

    # Every change in a small component preserves the sign. Its affected
    # joints and therefore its successor changes are independent of the rest.
    for _, incident, choices in groups[1:]:
        alt = (base - choices[0]) | choices[1]
        assert test_cover(alt, n, required) % 2 == parity
        assert all(P[JOINTS[j][0]][:4] not in probes for j in incident)

    tally = Counter()
    hits = Counter()
    large = groups[0][2]
    for choice in large:
        s = (base - large[0]) | choice
        k = test_cover(s, n, required)
        matches = {q for q, pair in probes.items() if all(alternatives(r, s) for r in pair)}
        # At each of these joints the two specified stars characterize a mixed pair.
        assert matches == {q for q in probes if sum(alternatives(r, s) for r in SRC[q]) == 2}
        assert k % 2 == bool(matches)
        tally[len(matches)] += 1
        hits.update(matches)
    ways = prod(len(c) for _, _, c in groups[1:])
    assert tally == {0: 87, 1: 72, 3: 4}
    assert set(hits) == set(probes) and set(hits.values()) == {7}
    assert (tally[0]*ways, (tally[1]+tally[3])*ways, hits["1357"]*ways) == (356352, 311296, 28672)
    print("Large component by number of mixed test joints", dict(sorted(tally.items())))
    print("Independent settings", ways, "even", tally[0]*ways, "odd", (163-tally[0])*ways)
    print("With both extra products at joint 1357", hits["1357"]*ways, "all odd")
    return base


def compare(path, result):
    """Check the correspondence with the original examples in the same labelling."""
    known = {kind: s for (kind, *_), s, _ in read_kinds(path)}
    labelled = 0
    for kind, number in ((14, 1), (33, 311296)):
        s = result[kind]
        assert counts(known[kind]) == counts(s)
        key, order = canonical(s)
        assert order == (21 if kind == 14 else 24)
        # For the converse, the required product factors are present in
        # every setting of these exact counts, including all exchange choices.
        from check_fields import components as count_components
        groups = list(count_components(known[kind]))
        assert sorted(map(len, groups)) == ([] if kind == 14 else [4]*6+[163])
        variable = set().union(*(part for g in groups for part in g))
        fixed = known[kind] - variable
        generators, seeds = A if kind == 14 else BASIC
        assert all(alternatives(r.translate(g), fixed) for r in seeds for g in group(generators))
        same = [i for i, t in known.items() if canonical(t)[0] == key]
        assert same == ([14] if kind == 14 else [33, *range(49, 60)])
        labelled += 5040 // order * number
    assert labelled == 65372400
    print("Odd labelled starts recognized in the two count patterns", labelled)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use assertions for the proof checks")
    result = {k: check(spec, k) for k, spec in ((14, A), (33, BASIC))}
    if len(argv) > 1:
        compare(argv[1], result)
