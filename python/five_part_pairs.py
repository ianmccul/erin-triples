"""Verify five-part pairs and the three-quarter join. See two-periods.md.

No data file of complete covers is used. Supply --solver with an
executable compiled from start_symmetry.cpp to enumerate common groups.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from check_kinds import BELLS, EVEN, NEXT, SRC, count
from check_parts import ROWS
from four_quarters import OTHER, closed, part_end, subgroup
from quarter_common import GENERATORS, Problem, choices, moved, normalizer, solve


def arcs(start, w):
    """Ring five copies from the given start, recording the chosen arcs."""
    route, r = {}, start
    for c in w*5:
        assert r not in route
        t = NEXT[r][c == 'B']
        route[r] = t
        r = t
    assert r == start
    return route


def read():
    entries = defaultdict(list)
    raw = (Path(__file__).resolve().parents[1] / 'callings' / 'five-part-pairs.txt').read_text()
    for chunk in raw.strip().split('\n\n')[1:]:
        header, *body = chunk.splitlines()
        name, length, bobs, head, mark = header.split()
        w = ''.join(''.join(body).split())
        assert set(w) == {'P', 'B'}
        assert (int(length), int(bobs)) == (30*len(w), 5*w.count('B'))
        assert all(w[i:]+w[:i] != w for i in range(1, len(w)))
        rows = closed(head, w*5)
        assert rows[len(rows)//5] == mark
        entries[name].append((head, w, mark, rows))
    assert set(entries) == set('ABCD')
    return entries


def examples():
    found = {}
    for key, pair in read().items():
        (r, u, s, a), (t, v, z, b) = pair
        assert r == BELLS and len(a)+len(b) == len(set(a+b)) == 5040
        assert set(a+b) == ROWS
        g, h = part_end(r, s), part_end(t, z)
        assert len(subgroup(g)) == 5 and h == subgroup(g)[-1]
        route = arcs(r, u) | arcs(t, v)
        assert count(route) == 2 and len({r[3:] for r in route}) == 840
        data = frozenset(route.items())
        assert moved(data, g) == data
        found[key] = g, data
        print(key, len(a), '+', len(b), 'bobs', (u+v).count('B')*5, 'generator', g)
    return found


def join(ex):
    """Test all ways to keep one quarter intact and change the other three."""
    who, index, fixed = {}, {}, {}
    for j, (r, w) in enumerate(OTHER):
        quarter = arcs(r, w)
        for i, u in enumerate(quarter):
            who[u], index[u] = j, i+1
        fixed.update(quarter)
    assert len(fixed) == 840 and count(fixed) == 4
    sets = defaultdict(list)
    for k, src in sorted(SRC.items()):
        if not src <= fixed.keys():
            continue
        assert all(NEXT[r][1] == fixed[r] for r in src)
        leave, = set(range(4))-{who[r] for r in src}
        sets[leave].append(k)
    assert dict(sets) == {0: '1247 2614 4176 6721 7462'.split(),
                         1: '1426 2167 4712 6274 7641'.split(),
                         2: '1742 2416 4671 6127 7264'.split(),
                         3: '1624 2761 4217 6472 7146'.split()}
    assert sorted((who[r], index[r]) for r in SRC['1247']) == [(1, 107), (2, 196), (3, 44)]
    for leave, keys in sorted(sets.items()):
        orders, rotations = defaultdict(list), set()
        for k in keys:
            block = {fixed[r]: who[r] for r in SRC[k]}
            turns = []
            for r in SRC[k]:
                turns.append((who[r], block[NEXT[r][0]]))
                orders[who[r]].append((index[r], k))
            assert all(a != b for a, b in turns)
            rotations.add(tuple(sorted(turns)))
        assert len(rotations) == 1
        circles = []
        for pairs in orders.values():
            visits, seq = zip(*sorted(pairs))
            assert all(b-a == 42 for a, b in zip(visits, visits[1:]))
            i = seq.index(keys[0])
            circles.append(seq[i:]+seq[:i])
        assert len(set(circles)) == 3
        assert any((s[0], *s[:0:-1]) in circles for s in circles)
        others = {r: t for r, t in fixed.items() if who[r] != leave}
        for bits in product((False, True), repeat=5):
            route = others.copy()
            for selected, k in zip(bits, keys):
                if selected:
                    route.update({r: NEXT[r][0] for r in SRC[k]})
            assert route.keys() == set(route.values()) and len(route) == 630
            assert count(route) == (1 if any(bits) else 3)
            bobs = sum(t == NEXT[r][1] for r, t in route.items())
            assert bobs == 360-3*sum(bits)
            if leave == 0 and all(bits):
                assert fixed | route == dict(ex['B'][1])
        print('Keep block', leave+1, 'and use any nonempty subset of', *keys)


def two(fixed, switches):
    """Reject any branch already carrying too many closed circuits."""
    unseen = set(fixed)
    for s in fixed.keys()-set(fixed.values()):
        u = s
        while u in fixed:
            unseen.remove(u)
            u = fixed[u]
    closed_count = 0
    while unseen:
        u = next(iter(unseen))
        while u in unseen:
            unseen.remove(u)
            u = fixed[u]
        closed_count += 1
        if closed_count + bool(switches) > 2:
            return
    if not switches:
        if closed_count == 2:
            yield frozenset(fixed.items())
        return
    for change in switches[0]:
        yield from two(fixed | change, switches[1:])


def simultaneous(k, lines, problem, ex):
    problem.verify(lines)
    generator = GENERATORS[k]
    tr = str.maketrans(BELLS, generator)
    total = 0
    answers = set()
    for line in lines:
        weight, digits = line.split()
        starts = {r for i, c in enumerate(digits) for r in problem.rows[3*i+c-48]}
        fixed, switches = choices(starts, tr)
        total += int(weight) << len(switches)
        for route in two(fixed, switches):
            assert int(weight) == 1 and route not in answers and moved(route, generator) == route
            answers.add(route)
    print('Group', k, 'invariant covers', total, 'in two blocks', len(answers), flush=True)
    assert (total, len(answers)) == {73: (50, 0), 83: (106646, 0), 82: (527113, 32)}[k]
    if k != 82:
        return
    reps = normalizer([generator], 5)
    assert len(reps) == 8
    for key, (g, sample) in ex.items():
        # Send the subgroup to the one fixed in this enumeration.
        rename = next(f for f in sorted(ROWS)
                      if g.translate(str.maketrans(BELLS, f)) == f.translate(tr))
        standard = moved(sample, rename)
        copies = {moved(standard, t) for t in reps}
        assert len(copies) == 8 and copies <= answers
        answers -= copies
        print(key, 'accounts for', len(copies), 'images')
    assert not answers


def check(solver, cases):
    ex = examples()
    join(ex)
    if solver:
        for k in cases:
            p = Problem(k)
            simultaneous(k, list(solve(p, solver, 1, 0)), p, ex)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--solver')
    parser.add_argument('--cases', type=int, nargs='+', choices=(73, 82, 83),
                        default=[73, 82, 83])
    args = parser.parse_args()
    check(args.solver, args.cases)
