"""Rule out a single forbidden singleton on a spanning path at the 34 known counts.

See open-extent.md. Uses the fixed-count front-cube routines, with the
one forbidden arc prescribed at both ends before checking the remaining
singleton constraints.
"""

from collections import Counter, defaultdict
from itertools import product
from math import prod
import sys

from check_fields import assignments, canonical, counts
from check_kinds import BACK, NEXT, SRC, TR, read_kinds
from local_sign import bob_complete
from paired_certificate import F, SOURCE, TARGET, bounds, digits, domains, local_test, relations


def representatives(starts, n, expected):
    """Representatives of arcs r -> Fr whose joint is a singleton."""
    backward = counts({BACK[r] for r in starts})
    group = [(rev, g) for rev, tab in enumerate((n, backward))
             for g in TR if all(tab[q] == n[q.translate(g)] for q in tab)]
    assert len(group) == expected
    seen = set()
    for q in sorted(SRC):
        if n[q] != 1:
            continue
        for r in sorted(SRC[q]):
            if r in seen:
                continue
            # Reversing an arc interchanges its two ends.
            orbit = {(BACK[F[r]] if rev else r).translate(g) for rev, g in group}
            assert r in orbit and not orbit & seen and all(n[F[z][:4]] == 1 for z in orbit)
            seen.update(orbit)
            yield r, len(orbit)
    assert len(seen) == 3 * sum(t == 1 for t in n.values())


def permitted(options, n, r):
    q = F[r][:4]
    i, j = SOURCE[q], TARGET[q]
    reduced = options.copy()
    reduced[i] = [a for a in reduced[i] if r in a]
    reduced[j] = [a for a in reduced[j] if F[r] in a]
    if not reduced[i] or not reduced[j]:
        return None
    rest = n.copy()
    del rest[q]
    d, links = relations(rest, reduced)
    if not local_test(d, links):
        return None
    return [[v[j] for j in digits(m)] for v, m in zip(reduced, d)]


def reachable(graph, x):
    seen, queue = {x}, [x]
    for v in queue:
        for y in graph[v]:
            if y not in seen:
                seen.add(y)
                queue.append(y)
    return seen


def possibly_connected(options, r):
    """Allow even starts belonging to incompatible choices on other cubes."""
    _, possible = bounds(options)
    forward, backward = defaultdict(set), defaultdict(set)
    for x in possible:
        for y in ((F[r],) if x == r else NEXT[x]):
            if y not in possible or (y == F[r] and x != r):
                continue
            forward[x[3:]].add(y[3:])
            backward[y[3:]].add(x[3:])
    return all(len(reachable(g, r[3:])) == 840 for g in (forward, backward))


def components(options, n, r):
    """Enumerate the compatible choices in each connected set of variable cubes."""
    rest = n.copy()
    del rest[F[r][:4]]
    choices, links = relations(rest, options)
    domain = {i: set(digits(v)) for i, v in enumerate(choices)}
    bad = defaultdict(set)
    for j, neighbours in enumerate(links):
        for i, allowed in neighbours:
            for k, v in enumerate(allowed):
                for h in digits(choices[j] ^ v):
                    bad[i, j].add((k, h))
    todo = {i for i, v in domain.items() if len(v) > 1}
    assert all(i in todo and j in todo for i, j in bad)
    while todo:
        group = [min(todo)]
        todo.remove(group[0])
        for i in group:
            new = [j for j in todo if (i, j) in bad]
            todo.difference_update(new)
            group.extend(new)
        yield [set().union(*(options[i][k] for i, k in trial.items()))
               for trial in assignments(set(group), domain, bad)]


def permutation(s, n, r):
    assert counts(s) == n and {r, F[r]} <= s
    step = bob_complete(s)
    step[r] = F[r]
    assert step.keys() == s == set(step.values())
    assert all(step[x] in NEXT[x] for x in s if x != r)
    a = {x[3:]: y[3:] for x, y in step.items()}
    assert len(a) == 840 and a.keys() == set(a.values())
    return a


def refine(options, n, r):
    """At the last two positions there are no full joints."""
    assert max(n.values()) == 2
    fixed = set().union(*(v[0] for v in options if len(v) == 1))
    groups = list(components(options, n, r))
    binary = [g for g in groups if len(g) == 2]
    large = [g for g in groups if len(g) != 2]
    assert len(binary) == 20 and len(large) == 2
    assert sorted(map(len, large)) == {"4712356": [4, 4], "5243167": [4, 8]}[r]
    touched = set()
    for a, b in binary:
        assert len(a ^ b) == 8 and {x[3:] for x in a} == {x[3:] for x in b}
        contacts = {q for x in a ^ b for q in (x[:4], F[x][:4])}
        assert not contacts & touched
        touched.update(contacts)
    summary = Counter()
    for choice in product(*large):
        s = fixed.union(*choice, *(g[0] for g in binary))
        graph = defaultdict(set)
        for starts in [s] + [(s - a) | b for a, b in binary]:
            for x, y in permutation(starts, n, r).items():
                graph[x].add(y)
        # Independent switches touch disjoint joints. Every possible edge
        # occurs at the base setting or on one of the twenty single changes.
        seen = set()
        sizes = []
        for x in sorted(graph):
            if x in seen:
                continue
            block = reachable(graph, x)
            assert not block & seen and len(block) <= 420
            seen.update(block)
            sizes.append(len(block))
        assert len(seen) == 840
        summary[tuple(sorted(sizes))] += 1
    assert sum(summary.values()) == prod(map(len, large))
    assert summary[420, 420] == {"4712356": 4, "5243167": 8}[r]
    print("Disconnected", r, sum(summary.values()), "cases, maximum component 420 sixes")


def main(path):
    seen, tally, last = set(), Counter(), []
    for (k, *_), s, _ in read_kinds(path):
        key, h = canonical(s)
        if key in seen:
            continue
        seen.add(key)
        n = counts(s)
        initial = domains(n)
        for r, size in representatives(s, n, h):
            tally["orbits"] += 1
            lists = permitted(initial, n, r)
            if lists is None:
                continue
            tally["survivors"] += 1
            tally["positions"] += size
            if possibly_connected(lists, r):
                last.append((k, r))
                refine(lists, n, r)
    assert len(seen) == 34
    assert tally == {"orbits": 2326, "survivors": 24, "positions": 308}
    assert last == [(8, "4712356"), (8, "5243167")]
    print("No open extent with a singleton failure at any of the 34 count patterns")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main(sys.argv[1])
