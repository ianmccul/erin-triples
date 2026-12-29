"""Independent check of the arc version of the five-bell test.

The reference graph uses the calls obtained by ringing in check_five.
The check compares complete clause multisets. It does not solve the CNF.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import product

import five_edges
from check_five import G, H, audit_cases, fb, moves, prime_clauses, signs


@cache
def active(n):
    """Truth table for n bits summing to a final bit."""
    good = [signs(q) for q in product((0, 1), repeat=n+1) if sum(q[:-1]) == q[-1]]
    return prime_clauses(n+1, frozenset(good))


def polarities(clauses, names):
    for clause in clauses:
        yield tuple(sorted((1 if i > 0 else -1)*names[abs(i)-1] for i in clause))


def project(layer, s):
    return layer, s if layer else min(s, s.translate(G))


@cache
def reference():
    labels = set()
    rotations = defaultdict(set)
    cover = defaultdict(set)
    arrows = {}
    for side in (0, 1):
        for r, (p, b, _) in moves.items():
            u = project(side, r)
            a = project(side, r[3:])
            labels.update([u, a])
            rotations[a].add(u)
            for s in (r[3:], r[3:].translate(H if side else G)):
                cover[s].add(a)
            for call, v in enumerate((p, b)):
                w = project(side, v)
                assert w == arrows.setdefault((u, call), w)
                labels.add((u, w))
    ids = {label: i for i, label in enumerate(sorted(labels, key=repr), 1)}
    assert len(ids) == 12600
    base = Counter()
    good = frozenset(signs(a) for a in product((0, 1), repeat=3) if sum(a) == 1)
    assert len(cover) == 840 and len(rotations) == 1260
    for group in cover.values():
        assert len(group) == 3
        base.update(polarities(prime_clauses(3, good), list(map(ids.get, group))))
    for label, group in rotations.items():
        assert len(group) == 3
        base.update(polarities(active(3), [*map(ids.get, group), ids[label]]))

    # Work with actual edges (source, destination) here. Each vertex
    # has one predecessor and successor of each type before the cuts.
    adj = defaultdict(dict)
    circles = {}
    for (u, call), v in arrows.items():
        edge = ids[u, v]
        adj[ids[u], 1][edge] = ids[v]
        adj[ids[v], -1][edge] = ids[u]
        length = (7, 5)[call]
        orbit = []
        x = u
        for _ in range(length):
            y = arrows[x, call]
            orbit.append(-ids[x, y])
            x = y
        assert x == u and len(set(orbit)) == length
        circles[edge] = tuple(sorted(orbit))
    assert len(adj) == len(arrows) == len(circles) == 7560
    assert len(set(circles.values())) == 540 + 756
    base.update(set(circles.values()))
    touches = defaultdict(list)
    for where, table in adj.items():
        assert len(table) == len(set(table.values())) == 2
        for e in table:
            touches[e].append(where)
        base.update(degrees(where[0], table))
    return ids, base, adj, touches, circles


def degrees(v, neighbours):
    # Sum of incident edge bits = selection of v. There is also a
    # redundant clause requiring one of the neighbouring vertices.
    yield from polarities(active(len(neighbours)), [*neighbours, v])
    yield tuple(sorted([-v, *neighbours.values()]))


def audit_formula(case):
    ids, base, adj, touches, circles = reference()
    v, clauses = five_edges.formula(case)
    endpoints = set()
    for j, r in enumerate(fb.starts(case)[:4]):
        endpoints.add((ids[project(j//2, r)], 1 if j % 2 else -1))
    assert len(endpoints) == 4
    off = {edge for p in endpoints for edge in adj[p]}
    assert len(off) == 8
    expected = base.copy()
    expected.subtract({circles[edge] for edge in off})
    for p in {p for edge in off for p in touches[edge]}:
        expected.subtract(degrees(p[0], adj[p]))
        if p in endpoints:
            expected[p[0],] += 1
        else:
            rest = {e: u for e, u in adj[p].items() if e not in off}
            expected.update(degrees(p[0], rest))
    # Rename the generated variables. An arc is named by its call
    # in the generator and by its two endpoints in the reference.
    renumber = {}
    for (side, r, call), i in v.items():
        key = (side, r)
        if call != -1:
            assert call in (0, 1)
            key = key, project(side, moves[r][call])
        renumber[i] = ids[key]
        renumber[-i] = -ids[key]
    assert set(renumber.values()) == {j for i in ids.values() if i not in off for j in (i, -i)}
    assert len(renumber) == 2*len(v) == 2*12592
    actual = Counter(tuple(sorted(map(renumber.__getitem__, row))) for row in clauses)
    assert expected == actual, case
    return len(clauses)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gap', action='store_true')
    parser.add_argument('--all', action='store_true')
    args = parser.parse_args()
    batch = fb.cases(args.gap)
    audit_cases(batch, args.gap)
    tests = batch if args.all else batch[:3]+batch[-3:]
    totals = Counter()
    for i, c in enumerate(tests):
        totals[audit_formula(c)] += 1
        if i % 200 == 199:
            print('Progress', i+1, flush=True)
    print('Checked arc formulas in', len(tests), 'instances by clause count', dict(totals))
