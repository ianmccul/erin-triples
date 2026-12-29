"""Check the exact minimum for eight separated cases in near-counts.txt.

Standard Python 3.10+, no solvers or census file. See near-cuts.md.
"""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from check_kinds import summarize
from check_parity import JOINT
from check_parts import BELLS
from four_quarters import exact, join
from near_count_check import selected, verify
from near_extent import reverse_short, short_cases
from near_parity import calls, constraints, forced

# Keys are zero-based indices into near_extent.short_cases().
# For the component with the short group give the number of independent
# switches, number of one-block settings, and bobs in each such setting.
SPLITS = {143: (11, 4, 207), 146: (9, 2, 204),
          148: (11, 15, 204), 152: (11, 17, 207),
          161: (11, 4, 207), 169: (11, 15, 204),
          176: (9, 2, 204), 183: (11, 17, 207)}


def components(graph):
    unseen = set(graph)
    while unseen:
        start = min(unseen)
        path = [start]
        unseen.remove(start)
        for v in path:
            add = graph[v] & unseen
            path.extend(add)
            unseen -= add
        yield sorted(path)


def tests(holes, counts, starts, upper, lower):
    """Propagate equal flips, using every suffix and joint table."""
    assert lower <= starts <= upper
    variable = upper-lower
    assert Counter(r[3:] for r in variable) == {r[3:]: 2 for r in variable}
    together = defaultdict(set)
    adjacent = defaultdict(set)
    tables = []
    for mask, entries in constraints(holes, counts)[1]:
        options = [(s, g) for s, g in entries if mask & lower <= s <= upper]
        assert options
        free = mask & variable
        if len(options) == 2:
            assert options[0][0] ^ options[1][0] == free
            for r in free:
                together[r].update(free)
        for _, match in options:
            for a, b in match.items():
                adjacent[a[3:]].add(b[3:])
                adjacent[b[3:]].add(a[3:])
        tables.append((mask, free, options))
    assert set(together) == variable and set(adjacent) == {r[3:] for r in starts}
    flips = list(components(together))
    assert all(len(z) == 8 and len({r[3:] for r in z}) == 4 for z in flips)
    areas = sorted(components(adjacent), key=len)
    assert list(map(len, areas)) == [414, 420] and BELLS[3:] in areas[0]
    return flips, areas, tables


def binary_choices(flips, tables, starts):
    """Each local option is now indexed by the flips visible at that table."""
    owner = {r: i for i, z in enumerate(flips) for r in z}
    links = defaultdict(set)
    rules = []
    base = {}
    for mask, free, options in tables:
        cols = sorted({owner[r] for r in free})
        for i in cols:
            links[i].update(cols)
        allowed = {}
        for s, match in options:
            different = s ^ (starts & mask)
            assert different <= free
            changed = {owner[r] for r in different}
            assert all((owner[r] in changed) == (r in different) for r in free)
            bits = tuple(i in changed for i in cols)
            # Counts are at most two. Each choice of starts has a
            # unique matching on the joint.
            assert bits not in allowed
            allowed[bits] = {r[3:]: (t[3:], r, 'PB'[calls(r).index(t)])
                             for r, t in match.items()}
        rules.append((cols, allowed))
        initial = allowed[(False,)*len(cols)]
        assert base.keys().isdisjoint(initial)
        base.update(initial)
    assert {r for _, r, _ in base.values()} == starts
    assert set(links) == set(range(len(flips)))

    switches = []
    touched = set()
    for cluster in components(links):
        assert len(cluster) in (1, 5)
        local = [(cols, allowed) for cols, allowed in rules if set(cols) & set(cluster)]
        choices = []
        for bits in product((False, True), repeat=len(cluster)):
            ids = dict(zip(cluster, bits))
            options = [allowed.get(tuple(ids[i] for i in cols)) for cols, allowed in local]
            if None not in options:
                choices.append((bits, options))
        assert len(choices) == 2 and not any(choices[0][0])
        # An alternative may move the source from one joint to another.
        # Check disjointness on the union of domains, including unchanged arcs.
        routes = []
        for _, options in choices:
            table = {}
            for g in options:
                assert table.keys().isdisjoint(g)
                table.update(g)
            routes.append(table)
        assert routes[0].keys() == routes[1].keys()
        assert touched.isdisjoint(routes[0])
        touched.update(routes[0])
        change = {s: v for s, v in routes[1].items() if base[s] != v}
        assert change and {v[0] for v in change.values()} == {base[s][0] for s in change}
        switches.append(change)
    return base, switches


def circuits(routing):
    """Return the actual call words in each round block."""
    unused = set(routing)
    result = []
    while unused:
        start = s = min(unused)
        word = ''
        while s in unused:
            unused.remove(s)
            t, r, c = routing[s]
            assert calls(r)[c == 'B'] == routing[t][1]
            word += c
            s = t
        assert s == start
        result.append(word)
    return result


def period(w):
    return next(i for i in range(1, len(w)+1) if len(w) % i == 0 and w[:i]*(len(w)//i) == w)


def distribution(area, base, choices, low):
    hist, best = Counter(), Counter()
    for setting in product((False, True), repeat=len(choices)):
        p = {s: base[s] for s in area}
        for bit, change in zip(setting, choices):
            if bit:
                p.update(change)
        words = circuits(p)
        hist[len(words)] += 1
        if len(words) == low:
            best[tuple(sorted((len(w), w.count('B'), period(w)) for w in words))] += 1
    assert min(hist) == low and sum(hist.values()) == 2**len(choices)
    return best


def verify_cut(j, holes, counts, starts, upper, lower):
    flips, areas, tables = tests(holes, counts, starts, upper, lower)
    base, switches = binary_choices(flips, tables, starts)
    parts = [[s for s in switches if s.keys() <= area] for area in map(set, areas)]
    assert len(switches) == sum(map(len, parts))
    n, one, bobs = SPLITS[j]
    assert list(map(len, parts)) == [n, 12]
    assert len(flips) == (29 if n == 9 else 39)
    a = distribution(areas[0], base, parts[0], 1)
    b = distribution(areas[1], base, parts[1], 2)
    assert all(k[0][:2] == (414, bobs) for k in a) and sum(a.values()) == one
    assert b == {((27, 14, 27), (393, 196, 393)): 80,
                 ((75, 55, 15), (345, 155, 69)): 4,
                 ((210, 105, 42), (210, 105, 42)): 2}
    print('Case', j, 'choices', 2**n, 'and 4096, three blocks',
          one*sum(b.values()), 'at', bobs+210, 'bobs')
    return 2**(n+12), bobs+210, one*sum(b.values())


def main():
    omissions = short_cases()
    assert len(omissions) == 184
    _, example = join(exact())
    v = Counter(r[:4] for r in example)
    target = bytes(v[q] for q in JOINT)
    seen = {}
    best = Counter()
    total = 0
    for line in (Path(__file__).resolve().parents[1] / 'data' / 'near-counts.txt').read_text().splitlines():
        if not line.startswith('5002 '):
            continue
        fields = line.split()[1:]
        holes = tuple(fields[:-70])
        j = omissions.index(holes)
        if j not in SPLITS:
            continue
        digits = list(map(int, fields[-70:]))
        counts = verify(5002, holes, digits)
        upper, lower, required = forced(holes, counts)
        if 3 in counts or summarize(required)[0]:
            continue
        assert j not in seen
        seen[j] = counts
        if j == 176:
            assert counts == target and all(r[3:] not in holes for r in example)
        n, price, count = verify_cut(j, holes, counts, selected(holes, digits), upper, lower)
        total += n
        best[price] += count
    assert seen.keys() == SPLITS.keys()
    for j, summary in SPLITS.items():
        assert SPLITS[omissions.index(reverse_short(omissions[j]))] == summary
    print(total, 'labelled settings,', sum(best.values()), 'with three blocks', dict(best))
    assert total == 54_525_952 and best == {414: 2924, 417: 3612}


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    main()
