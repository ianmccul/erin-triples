"""Ring four separate 1,260s, then replace two of them by one 2,482.

See four-quarters.md for the search proving that period 42 is optimal.
Use --pairs with the output of quarter_search.cpp --full to check
the exceptional pairs. The example itself needs only standard Python.
"""
import argparse
from collections import Counter
from itertools import chain
from pathlib import Path

from check_parts import BELLS, EVEN, ROWS, SLOW, ring
from weeks_5002 import weeks

D = 'PPBBPPBPPBPPBPPPBPBBBPPPBBPBPPBBPBBBPBBBPB'
BLOCKS = [('3167524', D), ('1234567', D[::-1]),
          ('1346572', D), ('3216754', D[::-1])]
E = 'BBBBPBPBPBBBBPBPBPBBPPBPBBBBPPPPBPBBPPBPBP'
OTHER = [('1234567', E), ('1432576', E), ('2375461', E[::-1]), ('6315427', E[::-1])]


def closed(start, word):
    notation = ''.join((SLOW if v.isupper() else '313') +
                       ('5' if v.upper() == 'B' else '7') for v in word)
    rows = list(ring(start, notation))
    assert rows.pop() == start and len(set(rows)) == len(rows)
    return rows


def subgroup(g):
    tr = str.maketrans(BELLS, g)
    values = [BELLS]
    while (v := values[-1].translate(tr)) != BELLS:
        values.append(v)
    return values


def part_end(start, following):
    return BELLS.translate(str.maketrans(start, following))


def exact(blocks=BLOCKS):
    word = blocks[0][1]
    assert len(word) == 42 and word.count('B') == (21 if blocks == BLOCKS else 24)
    assert all(word[i:]+word[:i] != word for i in range(1, len(word)))
    assert Counter(w for _, w in blocks) == {word: 2, word[::-1]: 2}
    quarters = [closed(r, w*5) for r, w in blocks]
    assert all(len(a) == 1260 for a in quarters) and set(chain(*quarters)) == ROWS
    group = subgroup('1437256' if blocks == BLOCKS else '7436512')
    assert len(group) == 5
    powers = []
    for rows in quarters:
        g = part_end(rows[0], rows[252])
        tr = str.maketrans(BELLS, g)
        assert [r.translate(tr) for r in rows] == rows[252:]+rows[:252]
        powers.append(group.index(g))
        print('1,260', rows[0], 'to', rows[252], 'under', g, 'power', powers[-1])
    assert powers == [1, 4, 3, 2]
    return quarters


def join(quarters):
    a, b, c, d = quarters
    w = (D*5)[:203]
    assert w+'BPBBBPB' == D*5
    plan = 'pBBPB' + w + 'PPB' + w[::-1]
    t = closed(BELLS, plan)
    assert len(t) == 2482 and plan.count('B') == 204
    assert (t[28], t[1246], t[1264]) == (a[0], '7412365', '5361742')
    # The two 203-call runs are retained intact down to their end rows.
    assert t[28:28+6*203+1] == a[:6*203+1]
    assert t[-6*203:]+[BELLS] == b[42:]+[BELLS]
    assert set(t) < set(a+b)
    starts = {BELLS, *t[4::6], *c[::6], *d[::6]}
    before = set((a+b+c+d)[::6])
    assert starts < before and len(starts) == 834
    holes = sorted(r[3:] for r in before-starts)
    assert holes == '1726 2467 3126 4265 5326 7546'.split()
    assert len(t+c+d) == 5002 and set(t+c+d) == set(weeks()[1])
    deleted = {r for h in before-starts for r in ring(h, SLOW)}
    assert len(deleted) == 36
    assert ROWS-set(t+c+d) == deleted | {'3124567', '1325476'}
    print('2,482 with 204 bobs, plus two 1,260s with 105 bobs each.')
    print('The 5,002 in three blocks omits exactly the 38 rows omitted by Weeks.')
    return plan, starts


def five_groups():
    """Orbit masks for every possible order-five group on seven bells."""
    positions = {s: 1 << i for i, s in enumerate(sorted({r[3:] for r in EVEN}))}
    masks = {}
    for g in sorted(EVEN):
        h = subgroup(g)
        if len(h) != 5 or g != min(h[1:]):
            continue
        tr = [str.maketrans(BELLS, k) for k in h]
        orbits = {sum(positions[s.translate(t)] for t in tr) for s in positions}
        assert len(orbits) == 168 and all(n.bit_count() == 5 for n in orbits)
        assert sum(orbits) == (1 << 840)-1
        masks[frozenset(h)] = tuple(orbits)
    assert len(masks) == 126
    return positions, masks


def rules(positions):
    """Three choices of start at a suffix, each with two exits and entrances."""
    from check_kinds import NEXT

    incoming = {r: [] for r in EVEN}
    for r in sorted(EVEN):
        for t in NEXT[r]:
            incoming[t].append(r)
    options = {p: [] for p in positions.values()}
    for r, prev in incoming.items():
        assert len(prev) == 2
        a, b, c, d = (positions[x[3:]] for x in (*NEXT[r], *prev))
        options[positions[r[3:]]].append((a | b, c | d))
    assert all(len(choices) == 3 for choices in options.values())
    return options


def trim(free, masks, options):
    """Delete a whole orbit if even one member has no possible start."""
    while free.bit_count() >= 210:
        left = free
        for m in masks:
            if m & left:
                # The other four suffixes are relabellings, so it suffices
                # to check one representative of each intact orbit.
                if not any(p & left and q & left for p, q in options[m & -m]):
                    left ^= m
        if left == free:
            return free
        free = left
    return 0


def members(r, word):
    from check_kinds import NEXT

    starts = []
    for c in word*5:
        starts.append(r)
        r = NEXT[r][c == 'B']
    assert r == starts[0]
    return starts


def check_pairs(path):
    positions, groups = five_groups()
    options = rules(positions)
    second = set(subgroup('2345167'))
    count = enough = split = 0
    summary = Counter()
    for line in path.read_text().splitlines():
        u, h, v, r = line.split()
        assert h in ROWS and r in EVEN and len(u) == len(v) == 42
        x = members(BELLS, u)
        y = members(r, v)
        tr = str.maketrans(BELLS, h)
        if h not in EVEN:
            # On reversing, the start is the row after the first five changes.
            x = [s[0]+s[2]+s[1]+s[4]+s[3]+s[6]+s[5] for s in x]
        starts = [s.translate(tr) for s in x]
        assert set(starts) <= EVEN
        first = frozenset(subgroup(part_end(starts[0], starts[42])))
        assert first in groups and first != second
        assert set(subgroup(part_end(y[0], y[42]))) == second
        used = sum(positions[s[3:]] for s in starts+y)
        assert used.bit_count() == 420
        leftover = ((1 << 840)-1) ^ used

        # The two remaining subgroups might coincide. Allow this both
        # before and after deleting locally impossible orbits.
        available = {}
        for group, masks in groups.items():
            free = sum(m for m in masks if not m & used)
            if free.bit_count() >= 210:
                available[group] = free
        viable = {g: a for g, a in available.items()
                  if any(a | b == leftover for b in available.values())}
        trimmed = [trim(a, groups[g], options) for g, a in viable.items()]
        assert all(a | b != leftover for a in trimmed for b in trimmed)
        summary[len(available), len(viable), sum(map(bool, trimmed))] += 1
        count += 1
        enough += len(available) >= 2 or leftover in available.values()
        split += bool(viable)
    assert (count, enough, split) == (6678, 3694, 2188)
    assert summary == {(0, 0, 0): 944, (1, 0, 0): 2040, (2, 0, 0): 1506, (2, 2, 0): 2188}
    print('Disjoint pairs', count, 'enough orbits', enough, 'cover all suffixes', split)
    print('Groups before, after coverage test, after trimming', sorted(summary.items()))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pairs', type=Path)
    parser.add_argument('--show', action='store_true')
    options = parser.parse_args()
    exact(OTHER)
    plan, _ = join(exact())
    if options.show:
        print(plan)
    if options.pairs:
        check_pairs(options.pairs)
