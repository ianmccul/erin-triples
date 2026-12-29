"""Count the covers in two round blocks. See two-blocks.md.

The input is the list of 60 kinds. Use --solver /path/to/two-blocks
for the full census, or omit it for just the smaller symmetry tests.
"""

import argparse
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from io import StringIO
from itertools import product
from math import prod
from pathlib import Path

import check_kinds as ck
from check_fields import canonical, components, counts
from check_parts import BELLS, EVEN
from near_blocks import change, examples, ring, single_cuts, singles, symmetric_cuts


def reversed_start(r):
    return ck.BACK[r].translate(ck.SWAP)


def stabilizer(active, free, union):
    """Return the relabellings preserving the union, including odd ones with reversal."""
    fixed = active - set().union(*(a for a, b in free))
    owner = {r: i for i, (a, b) in enumerate(free) for r in a | b}
    group = {}
    for rev, tr in product((False, True), ck.TR):
        def act(r):
            return (ck.BACK[r] if rev else r).translate(tr)

        if not all(act(r) in union for r in union):
            continue
        g = act(BELLS) if not rev else BELLS.translate(ck.SWAP).translate(tr)
        assert {act(r) for r in fixed} == fixed
        action = []
        for a, b in free:
            i = owner[act(min(a))]
            image = {act(r) for r in a}
            assert image in free[i] and {act(r) for r in b} == set().union(*free[i]) - image
            action.append((i, int(image == free[i][1])))
        assert sorted(i for i, _ in action) == list(range(len(free)))
        group[g] = action
    return group


def census(data):
    """Prove that all 34 fixed-count searches are exhausted by the 60 kinds."""
    seen, by_counts = set(), {}
    zero = []
    for k, (header, starts, base) in sorted(data.items()):
        free, union, changes = ck.switches(starts, base)
        assert len(free) == header[3] and len(changes) == header[2] + header[3]
        key = ck.canonical(union)
        assert key not in seen
        seen.add(key)
        n = counts(starts)
        for a, b in free:
            assert counts((starts - a) | b) == n
        pattern, order = canonical(starts)
        h = len(stabilizer(starts, free, union))
        assert order % h == 0
        if pattern not in by_counts:
            by_counts[pattern] = [k, prod(map(len, components(starts))), 0, order]
        total = by_counts[pattern]
        assert total[3] == order
        total[2] += (order // h) << len(free)

        assert all(ck.distance({u: base[u] for u in c}, c) % 2 == 0 for c in changes)
        fixed, reduced, kept = ck.reduce_switches(base, changes)
        minimum = fixed + sum(ck.minimum(p, c) for p, c in ck.components(reduced, kept))
        assert minimum == header[1]
        assert minimum >= 14 or (k, minimum) in {(6, 2), (21, 4)}
        # For each bell count even joints with this bell third or fourth.
        weights = [sum(n[q] % 2 == 0 and b in q[2:] for q in ck.SRC) for b in BELLS]
        assert sum(weights) == 2 * sum(v % 2 == 0 for v in pattern)
        assert weights.count(0) <= 1
        if 0 in weights:
            volume = (5040 // h) << len(free)
            assert volume % 7 == 0
            zero.append((k, minimum, volume//7, (volume//7) << header[2], pattern))
    assert len(by_counts) == 34 and len(seen) == 60
    labelled = 0
    for k, possible, reached, order in by_counts.values():
        assert possible == reached, (k, possible, reached)
        labelled += (5040 // order) * possible
        print("pattern", k, possible, "starts per labelling, stabilizer", order)
    assert labelled == 28_658_395_895_718
    print("All 60 minima verified, accounting for", labelled, "labelled starts")
    assert len({r[4] for r in zero}) == 23 and len(zero) == 35
    assert [(k, m) for k, m, *_ in zero if m <= 20] == [(23, 20), (24, 20)]
    assert min(m for _, m, *_ in zero if m % 2) == 39
    evens = [(sum(v % 2 == 0 for v in pattern), k) for k, _, _, _, pattern in zero]
    assert sorted(evens)[:2] == [(144, 15), (192, 16)]
    print('With w=0 at a specified bell, 23 patterns and 35 kinds, minimum 20 blocks')
    print('Fewest even counts at w=0 is 144, attained only by kind 15')
    for parity in (0, 1):
        items = [r for r in zero if r[1] % 2 == parity]
        starts = sum(r[2] for r in items)
        calls = sum(r[3] for r in items)
        assert (starts, calls) == [(4_084_541_615_616, 7_427_925_827_570_153_362_440_961_536),
                                   (9_338_880, 38_252_052_480)][parity]
        print('Block parity', parity, 'starts', starts, 'with calls', calls)
    # No word of one to four sixes can close, in any labelling.
    reachable = {BELLS}
    for i in range(1, 6):
        reachable = {y for x in reachable for y in ck.NEXT[x]}
        assert (BELLS in reachable) == (i == 5)


def image(mask, action):
    return sum(((mask >> i & 1) ^ flip) << j for i, (j, flip) in enumerate(action))


@dataclass
class KindSix:
    starts: set
    free: list
    joints: list
    group: dict
    classes: dict
    sources: list
    pos: dict


def prepare(data):
    _, starts, base = data[6]
    free, union, _ = ck.switches(starts, base)
    free.sort(key=lambda p: min(p[0]))
    joints = sorted(j for j, n in counts(starts).items() if n == 3)
    group = stabilizer(starts, free, union)
    assert len(free) == 10 and len(joints) == len(group) == 20
    assert canonical(starts)[1] == 20
    classes, seen = {}, set()
    for mask in range(1024):
        if mask in seen:
            continue
        orbit = {image(mask, a) for a in group.values()}
        assert mask in orbit and not orbit & seen
        seen.update(orbit)
        classes[mask] = len(orbit)
    assert len(seen) == 1024 and Counter(classes.values()) == {1: 2, 2: 1, 5: 6, 10: 27, 20: 36}
    sources = [r for j in joints for r in sorted(ck.SRC[j])]
    return KindSix(starts, free, joints, group, classes, sources,
                   {r: i for i, r in enumerate(sources)})


def setting(case, mask):
    starts = case.starts.copy()
    for i, (a, b) in enumerate(case.free):
        if mask >> i & 1:
            starts = (starts - a) | b
    assert counts(starts) == counts(case.starts) and case.pos.keys() <= starts
    chosen = {r[3:]: r for r in starts}
    fixed = {}
    for j in {ck.NEXT[r][0][:4] for r in starts} - set(case.joints):
        only, = ck.matchings(starts, j)
        fixed.update((chosen[r], chosen[s]) for r, s in only.items())
    assert len(fixed) == 780 and not fixed.keys() & case.pos.keys()
    return starts, fixed


def shorten(case, fixed):
    """Record the next Q-source, length and bob cost of the path from each Q-source."""
    data, slot = [], case.pos.copy()
    for c in (0, 1):
        edges, seen = [], set()
        for x in case.sources:
            y = ck.NEXT[x][c]
            cost, length, path = c, 1, []
            while y not in case.pos:
                assert y not in seen and fixed[y] in ck.NEXT[y]
                seen.add(y)
                path.append(y)
                cost += int(fixed[y] == ck.NEXT[y][1])
                length += 1
                y = fixed[y]
            target = case.pos[y]
            edges.append((target, length, cost))
            for r in path:
                assert slot.setdefault(r, target) == target
        assert seen == fixed.keys() and sorted(e[0] for e in edges) == list(range(60))
        data.append(edges)
    assert len(slot) == 840
    return data, slot


def splice_options(case, starts, fixed, slot, pn):
    """Test both possible orders. A 567 single can only join after reversal."""
    turns = pn == "567"
    before = {reversed_start(r): r for r in starts}
    assert len(before) == 840
    for a, r in before.items():
        for c, y in enumerate(ck.NEXT[r]):
            if fixed.get(r, y) != y:
                continue
            target = change(a, pn)
            for d, place in enumerate("75"):
                b = target if turns else change(target, place)
                if b <= a or b not in before:
                    continue
                s = before[b]
                z = ck.NEXT[s][d]
                if fixed.get(s, z) != z:
                    continue
                if change(y, pn) != (z if turns else b):
                    continue
                assert c == d and y in starts and z in starts
                mask = sum(1 << i for i in {case.pos[u]//3 for u in (r, s) if u in case.pos})
                yield slot[y], slot[z], mask, c * mask


def double_cuts(starts, fixed, slot):
    """Only doubles with two plains or two bobs have exactly one crossed F."""
    for c in (0, 1):
        cuts = []
        for j in sorted(ck.SRC):
            src = starts & ck.SRC[j]
            if len(src) == 2:
                x, y = sorted(src)
                if fixed[x] == ck.NEXT[x][c] and fixed[y] == ck.NEXT[y][c]:
                    assert (fixed[y] in ck.NEXT[x]) != (fixed[x] in ck.NEXT[y])
                    cuts.append((slot[x], slot[y]))
        yield cuts


def write_six(case, stream, alternate):
    classes = dict.fromkeys(range(1024), 1) if alternate else case.classes
    print(len(classes), file=stream)
    for mask, copies in classes.items():
        starts, fixed = setting(case, mask)
        steps, slot = shorten(case, fixed)
        print(mask, copies, file=stream)
        for edges in steps:
            for e in edges:
                print(*e, file=stream)
        if not alternate:
            for pn in ("567", "12567", "34567"):
                cuts = list(splice_options(case, starts, fixed, slot, pn))
                print(len(cuts), file=stream)
                for rec in cuts:
                    print(*rec, file=stream)
            for cuts in double_cuts(starts, fixed, slot):
                print(len(cuts), file=stream)
                for rec in cuts:
                    print(*rec, file=stream)


def write_twenty_one(data, stream):
    _, starts, base = data[21]
    free, _, changes = ck.switches(starts, base)
    assert len(free) == len(changes) == 20 and all(len(m) == 10 for m in changes)
    sources = [r for m in changes for r in sorted(m)]
    pos = {r: i for i, r in enumerate(sources)}
    for c in (0, 1):
        seen = set()
        for i, x in enumerate(sources):
            y = changes[i//10][x] if c else base[x]
            length = 1
            while y not in pos:
                assert y not in seen
                seen.add(y)
                y, length = base[y], length+1
            print(pos[y], length, 0, file=stream)
        assert len(seen) == 640


def blocks(case, mask, qmask, fixed=None):
    """Read off the actual words. Rotate each to its least start."""
    if fixed is None:
        _, fixed = setting(case, mask)
    step = fixed.copy()
    for i, r in enumerate(case.sources):
        step[r] = ck.NEXT[r][qmask >> (i//3) & 1]
    assert len(step) == 840 and set(step.values()) == step.keys()
    seen, words = set(), []
    for r in sorted(step):
        if r in seen:
            continue
        x, part, word = r, set(), []
        while x not in seen:
            part.add(x)
            seen.add(x)
            y = step[x]
            word.append("PB"[ck.NEXT[x].index(y)])
            x = y
        assert x == r
        words.append((r, "".join(word), part))
    return sorted(words, key=lambda w: (-len(w[1]), w[0]))


def examples_from_masks(case):
    settings = [(107, 30359), (37, 995141), (180, 710330), (41, 735495)]
    for pair, (mask, qmask) in zip(examples(), settings, strict=True):
        first, second = blocks(case, mask, qmask)
        restore = str.maketrans(BELLS, first[0])
        for (head, calls), (_, word, part) in zip(pair, (first, second)):
            _, ends = ring(head, calls)
            assert len(word) == len(calls)
            assert {e.start.translate(restore) for e in ends} == part
            assert all(ck.NEXT[e.start.translate(restore)][e.call == "B"] ==
                       e.after.translate(restore) for e in ends)
        if mask in (37, 180):
            tr = str.maketrans(BELLS, "1674523")
            assert {r.translate(tr) for r in first[2]} == (second if mask == 37 else first)[2]


def q_cycles(case, g):
    """Orbit bit masks on Q-sets, with the reversal on prefixes for odd g."""
    tr = str.maketrans(BELLS, g)
    perm = [case.joints.index((q if g in EVEN else q[1]+q[0]+q[3]+q[2]).translate(tr))
            for q in case.joints]
    left, cycles = set(range(20)), []
    while left:
        x = min(left)
        bits = 0
        while x in left:
            bits |= 1 << x
            left.remove(x)
            x = perm[x]
        cycles.append(bits)
    return cycles


def two_cycles(steps, pattern):
    unseen = (1 << 60) - 1
    for _ in range(2):
        if not unseen:
            return False
        i = (unseen & -unseen).bit_length() - 1
        while unseen >> i & 1:
            unseen ^= 1 << i
            i = steps[pattern >> (i//3) & 1][i][0]
    return not unseen


def fixed_by(case, g):
    """Count fixed two-block settings. Record joins for exchanged halves."""
    tr = str.maketrans(BELLS, g)
    masks = [m for m in range(1024) if m == image(m, case.group[g])]
    orbits = q_cycles(case, g)
    order, t = 1, g
    while t != BELLS:
        t = t.translate(tr)
        order += 1
        assert order <= 5
    assert order in {2, 4, 5} and all(s.bit_count() == order for s in orbits)
    assert (g in EVEN) == (order != 4)
    assert len(masks) == {2: 64, 4: 8, 5: 4}[order]
    patterns = [sum(b*c for b, c in zip(bits, orbits))
                for bits in product((0, 1), repeat=len(orbits))]
    total = longest = equal = exchanged = 0
    bridges, singles = Counter(), Counter()
    for m in masks:
        starts, forced = setting(case, m)
        def move(r):
            return (r if g in EVEN else reversed_start(r)).translate(tr)
        assert {move(r) for r in starts} == starts
        edges, _ = shorten(case, forced)
        for q in patterns:
            if not two_cycles(edges, q):
                continue
            a, b = blocks(case, m, q, forced)
            total += 1
            longest += len(a[1]) == 810
            if len(a[1]) != 420:
                continue
            equal += 1
            other = {move(r) for r in a[2]}
            assert other == a[2] or other == b[2]
            if other == a[2]:
                continue
            exchanged += 1
            if order == 2:
                left = ring(a[0], a[1])[1]
                right = ring(move(a[0]), a[1])[1]
                assert {e.start for e in right} == b[2]
                cuts = Counter((c, pn) for i, c, pn in symmetric_cuts(left, right))
                assert cuts["P", "12567"] == cuts["B", "12567"] == 2
                assert sum(cuts.values()) == 4 + cuts["B", "34567"]
                bridges[sum(cuts.values())] += 1
                singles[len(list(single_cuts(left, right)))] += 1
    assert (total, longest, equal, exchanged) == {
        2: (1192, 174, 204, 192), 4: (10, 0, 10, 10), 5: (16, 0, 0, 0)
    }[order]
    if order == 2:
        assert bridges == {4: 20, 5: 100, 6: 72}
    return order, (total, longest, equal, exchanged), bridges, singles


def orbit_counts(case):
    copies = Counter()
    totals = Counter({"all": 37_655_176, "longest": 5_182_230, "equal": 35_060})
    cuts, turns = Counter(), Counter()
    for g in case.group:
        if g == BELLS:
            continue
        order, (n, long, eq, ex), a, b = fixed_by(case, g)
        copies[order] += 1
        totals.update({"all": n, "longest": long, "equal": eq})
        if order == 2:
            totals["swapped_twice"] += 2*ex
        cuts.update(a)
        turns.update(b)
    assert copies == {2: 5, 4: 10, 5: 4}
    # Two different involutions have product of order five.
    inv = [g for g in case.group if g != BELLS and g.translate(str.maketrans(BELLS, g)) == BELLS]
    for a, b in product(inv, repeat=2):
        if a != b:
            p = a.translate(str.maketrans(BELLS, b))
            assert len(q_cycles(case, p)) == 4
    assert totals == {k: 20*n for k, n in
                      dict(all=1_883_065, longest=259_155, equal=1809, swapped_twice=96).items()}
    print("Orbits", {k: n//20 for k, n in totals.items()})
    for name, table in [("Corresponding cuts", cuts), ("Pairs of singles", turns)]:
        assert sum(table.values()) == 960 and all(n % 10 == 0 for n in table.values())
        print(name, {k: n//10 for k, n in sorted(table.items())})


def equal_words(case, halves):
    """Compare the words up to cyclic shifts without presuming a symmetry."""
    assert len(halves) == 2827 and len(set(halves)) == len(halves)
    forced = {m: setting(case, m)[1] for m in case.classes}
    # Act on the Q-settings by the stabilizer of each exchange setting.
    stabilizers = {m: [q_cycles(case, g) for g, a in case.group.items() if image(m, a) == m]
                   for m in case.classes}
    weighted, labelled = Counter(), Counter()
    prices, shapes = Counter(), Counter()
    for m, q, n in halves:
        assert n == case.classes[m]
        left, right = blocks(case, m, q, forced[m])
        x, y = left[1], right[1]
        assert len(x) == len(y) == 420
        keep = sum(all(q & c in (0, c) for c in perm) for perm in stabilizers[m])
        if x in y+y:
            typ = "same"
            assert x[::-1] not in y+y and (x+x).find(x, 1) == 420
            # Confirm explicitly that the matching relabelling is an involution.
            r = right[0]
            for c in y[:(y+y).find(x)]:
                r = ck.NEXT[r][c == "B"]
            g = BELLS.translate(str.maketrans(left[0], r))
            assert g in case.group and g.translate(str.maketrans(BELLS, g)) == BELLS
        elif x[::-1] in y+y:
            typ = "reverse"
            a, b = ring(left[0], x)[1], ring(right[0], y)[1]
            for i, j in single_cuts(a, b):
                word = singles(x, y, i, j)
                assert word[:420] != word[420:]
        elif x.count("B") == y.count("B"):
            typ = "same bobs"
        else:
            typ = "different bobs"
        if typ in ('same', 'reverse'):
            prices[typ, x.count('B')] += n * keep
            if typ == 'reverse':
                # A reversed six begins with the last internal row.
                # Try all cyclic placements of the second calling.
                label = reversed_start(left[0])
                periods = [k for k in range(1, 421) if (x+x)[k:k+420] == x]
                matches = []
                for i, start in enumerate(b):
                    if y[i:]+y[:i] != x[::-1]:
                        continue
                    g = BELLS.translate(str.maketrans(label, start.start))
                    # Three fixed bells and order four imply one 4-cycle.
                    assert sum(s == t for s, t in zip(BELLS, g)) == 3
                    square = g.translate(str.maketrans(BELLS, g))
                    assert square != BELLS and square.translate(str.maketrans(BELLS, square)) == BELLS
                    halfturn = left[0].translate(str.maketrans(BELLS, square)) == a[210].start
                    assert halfturn == (periods[0] == 210)
                    matches.append(g)
                assert len(matches) == len(periods)
                period = min(periods)
                assert (period, keep) in ((420, 1), (210, 4))
                shapes[period, x.count('B')] += n * keep
        labelled[typ] += n
        weighted[typ] += n * keep
    assert labelled == {"same": 960, "reverse": 390, "same bobs": 10590, "different bobs": 23120}
    expected = {"same": 96, "reverse": 27, "same bobs": 530, "different bobs": 1156}
    assert weighted == {k: 20*n for k, n in expected.items()}
    print("Equal-block orbits by cyclic word", expected)
    for typ, row in [('same', [4, 0, 14, 10, 12, 20, 12, 10, 10, 4]),
                     ('reverse', [1, 5, 3, 2, 5, 2, 2, 5, 2, 0])]:
        assert sum(row) == expected[typ]
        assert all(prices[typ, 207 + 3*i] == 20*v for i, v in enumerate(row))
        print('Pairs at 207 to 234 bobs per block', typ, row)
    assert {k: v for (p, k), v in shapes.items() if p == 210} == {210: 80, 222: 40, 228: 80}
    print('Of 27 reversed pairs, 10 use four quarters of 210 calls')


def verify(case, output):
    """Check the totals, and reconstruct an actual cover at each reported length."""
    cases, blocks_by_count, lengths, bobs = {}, {}, {}, {}
    joined, chances = defaultdict(dict), defaultdict(dict)
    opened, cuts, same = {}, {}, {}
    check21, halves = [], []
    for line in output.splitlines():
        typ, *fields = line.split()
        key, *v = map(int, fields)
        if typ == "kind21":
            check21.append((key, *v))
        elif typ == "same":
            assert key not in same
            same[key], = v
        elif typ == "open":
            assert key not in opened
            opened[key] = v
        elif typ == "cuts":
            assert key not in cuts
            cuts[key] = v
        elif typ == "chance":
            n, count = v
            assert n not in chances[key]
            chances[key][n] = count
        elif typ == "half":
            halves.append((key, *v))
        elif typ == "joins":
            which, n, count = v
            assert n not in joined[key, which]
            joined[key, which][n] = count
        else:
            table = {"case": cases, "blocks": blocks_by_count, "length": lengths, "bobs": bobs}[typ]
            assert key not in table
            table[key] = v
    assert check21 == [(4, 393, 80320, 4)]
    equal_words(case, halves)
    assert {m: v[0] for m, v in cases.items()} == case.classes
    masks = Counter()
    for m, (copies, least, top, pairs) in cases.items():
        assert (least == 2) == (pairs > 0)
        masks[least, top] += copies
    assert masks == {(2, 810): 902, (2, 808): 121, (4, 390): 1}
    assert cases[363] == [1, 4, 390, 0]
    paired_classes = sum(pairs > 0 for _, _, _, pairs in cases.values())
    assert (paired_classes, len(cases)) == (71, 72)
    total = 37_655_176
    assert sum(n*pairs for n, _, _, pairs in cases.values()) == total
    assert sum(n for n, top in blocks_by_count.values()) == 1 << 30
    assert set(blocks_by_count) == set(range(2, 21, 2))
    assert blocks_by_count[2] == [total, 810]
    assert max(top for n, top in blocks_by_count.values()) == 810
    assert lengths[30][0] == 5_182_230 and lengths[420][0] == 35_060
    assert min(lengths) == 30 and max(lengths) == 420 and len(lengths) == 312
    assert set(bobs) == set(range(393, 478, 3))

    for table in (lengths, bobs):
        assert sum(v[0] for v in table.values()) == total
        for key, (n, mask, qmask, best, cost) in table.items():
            left, right = blocks(case, mask, qmask)
            assert n > 0
            short, calls = len(right[1]), left[1].count("B") + right[1].count("B")
            assert (key, best) == ((short, calls) if table is lengths else (calls, short))
            assert cost in {w.count("B") for r, w, part in (left, right) if len(w) == short}

    summaries = [
        [(0, 18, 88625640), (2, 52, 467002000), (0, 43, 271923360), (6, 91, 827551000)],
        [(0, 16, 242000), (20, 52, 1252800), (9, 38, 805420), (42, 85, 2300220)],
        [(0, 0, 0), (2, 4, 16737360), (4, 4, 20728920), (6, 8, 37466280)],
    ]
    assert len(joined) == 12
    for i, size in enumerate([total, 35_060, 5_182_230]):
        for j in range(4):
            counts_by_size = joined[i, j]
            assert sum(counts_by_size.values()) == size
            assert (min(counts_by_size), max(counts_by_size),
                    sum(n*m for n, m in counts_by_size.items())) == summaries[i][j]
    assert joined[0, 0][0] == 13_267_974 and joined[1, 0][0] == 60
    assert cuts == {0: [264903720, 535686800, 173154960, 173154960],
                    1: [908120, 1677460, 380120, 646480],
                    2: [51822300, 10364460, 0, 20728920]}
    for i, (lo, hi, n) in enumerate([(10, 136, total), (80, 136, 35060), (16, 16, 5182230)]):
        t = chances[i]
        assert (min(t), max(t), sum(t.values())) == (lo, hi, n)
        assert sum(k*v for k, v in t.items()) == sum(cuts[i])
    assert set(opened) == set(range(391, 479, 3))
    assert sum(opened[391]) == 15_200 and sum(opened[424]) == 79_568_080
    assert all(x % 20 == 0 for v in opened.values() for x in v)
    assert sum(x for x, _ in opened.values()) == sum(cuts[0][:2])
    assert sum(y for _, y in opened.values()) == cuts[0][2] == cuts[0][3]
    assert sum(map(sum, opened.values())) == 973_745_480
    # Older saved runs lack the breakdown by initial row.
    if same:
        assert sum(same.values()) == 200 * 1024 and same[0] == 1020
        assert all(n % 10 == 0 for n in same.values())
        del same[0]
        assert sum(k*n for k, n in same.items()) == sum(map(sum, opened.values()))
        assert (min(same), max(same), same[182]) == (4, 22544, 480)
        assert all(k % 2 == 0 for k in same)
        print("Distinct sets of six starts from rounds", sum(same.values()) // 10,
              "with", min(same), "to", max(same), "callings each")
    print("Open 5,039s from rounds", sum(map(sum, opened.values())) // 10)
    print("Sets of six starts giving two blocks, up to relabelling and reversal",
          paired_classes, "of", len(cases))
    print("Kind 6, numbers of starts by (minimum blocks, longest block)", dict(masks))
    print("Kind 6, counts and maxima by number of blocks", blocks_by_count)
    print("Two blocks", total, "shorter lengths", len(lengths), "equal", lengths[420][0])
    print("Kind 21, minimum 4, longest 393 sixes")
    print("All pairs admit a join using two 12567 changes")
    return blocks_by_count, lengths


def alternate_check(case, solver, totals, lengths):
    data = StringIO()
    write_six(case, data, True)
    raw = subprocess.run([solver], input=data.getvalue(), capture_output=True,
                         check=True, text=True).stdout
    freq = defaultdict(dict)
    for line in raw.splitlines():
        cycles, longest, count = map(int, line.split())
        assert longest not in freq[cycles]
        freq[cycles][longest] = count
    assert {k: [sum(v.values()), max(v)] for k, v in freq.items()} == totals
    assert freq[2] == {840-short: x[0] for short, x in lengths.items()}
    print("Second traversal of all 2^30 settings agrees")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data")
    ap.add_argument("--census", action="store_true", help="prove coverage and minima for all 60 kinds")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--solver", help="compiled two_blocks.cpp")
    src.add_argument("--verify", type=Path, help="check a previous --save table")
    ap.add_argument("--save", type=Path, help="save the solver output including the length spectrum")
    ap.add_argument("--alternate", help="also check using the compiled two_paths.cpp")
    opt = ap.parse_args()
    if opt.save and not opt.solver:
        ap.error("--save requires --solver")
    if opt.alternate and not (opt.solver or opt.verify):
        ap.error("--alternate requires --solver or --verify")
    data = {h[0]: (h, s, b) for h, s, b in ck.read_kinds(opt.data)}
    assert set(data) == set(range(1, 61))
    if opt.census:
        census(data)
    case = prepare(data)
    examples_from_masks(case)
    orbit_counts(case)
    if opt.solver or opt.verify:
        if opt.solver:
            buf = StringIO()
            write_six(case, buf, False)
            write_twenty_one(data, buf)
            output = subprocess.run([opt.solver], input=buf.getvalue(), stdout=subprocess.PIPE,
                                    check=True, text=True).stdout
            if opt.save:
                opt.save.write_text(output, encoding="utf8")
        else:
            output = opt.verify.read_text(encoding="utf8")
        if opt.solver:
            assert "same " in output, "Recompile two_blocks.cpp to count each gap separately"
        totals, lengths = verify(case, output)
        if opt.alternate:
            alternate_check(case, opt.alternate, totals, lengths)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
