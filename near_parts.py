"""Exact parts and symmetric starts for 5,010 and 5,004 changes.

If no C++ solver is given, check the stabilizers of the omission lists.
With a solver, handle 5,010 by default. See near-parts.md.
"""

import argparse
from collections import Counter
from itertools import product
from pathlib import Path

from check_kinds import BELLS, DST, EVEN, NEXT, SRC, count, matchings, summarize
from check_parity import JOINT
from near_extent import omissions, rename, representatives
from start_symmetry import GROUP, forbidden, joint, operation, solve

THREE = '2315647'
FIRST = ('1452 1463 1562 1543 1642 1653',
         '4152 4163 4362 4351 4253 4261')


def symmetries(missing):
    back = [e+d+g+f for d, e, f, g in missing]
    return sorted(g for g in GROUP if rename(missing if g in EVEN else back, g) == missing)


def cases():
    five = []
    for missing, size in representatives(omissions(5, 0)):
        h = [g for g in symmetries(missing) if g in EVEN]
        assert len(h)*size == 2520
        if len(h) == 3:
            tr = str.maketrans(BELLS, h[1])
            fixed = {r[3:] for r in EVEN if r[3:].translate(tr) == r[3:]}
            assert len(fixed) == 24 and fixed-set(missing)
        else:
            assert len(h) == 5
            five.append(missing)
        print('5,010 omissions', *missing, 'orbit', size, 'even stabilizer', len(h))
    assert len(five) == 2
    # Use two representatives with the same order-three group so that
    # the six slots for the initial split can be given in fixed labels.
    four = [tuple(s.split()) for s in ('1247 2357 3167 4572 5673 6471',
                                      '1274 2375 3176 4527 5637 6417')]
    all_images = set()
    for m in four:
        h = symmetries(m)
        assert THREE in h and len(h) == 6 and len(set(h) & EVEN) == 3
        images = {rename(m, g) for g in EVEN}
        assert len(images) == 840 and all_images.isdisjoint(images)
        all_images.update(images)
        print('5,004 omissions', *m, 'orbit', len(images), 'even stabilizer 3')
    assert all_images == omissions(6, 0)
    return five, four


class Problem:
    """Remove the omitted suffixes before forming the quotient by the even group."""
    def __init__(self, missing, first=None):
        self.missing = missing
        all_maps = symmetries(missing)
        self.h = [g for g in all_maps if g in EVEN]
        maps = [str.maketrans(BELLS, g) for g in self.h]
        by_suffix = {}
        for r in sorted(EVEN):
            if r[3:] not in missing:
                by_suffix.setdefault(r[3:], []).append(r)
        seen, owner = set(), {}
        self.rows = []
        for s, opts in by_suffix.items():
            if s in seen:
                continue
            orbit = {s.translate(g) for g in maps}
            assert len(orbit) == len(maps) and not orbit & seen
            assert orbit <= by_suffix.keys() and len(opts) == 3
            seen |= orbit
            for r in opts:
                members = {r.translate(g) for g in maps}
                assert not members & owner.keys() and {t[3:] for t in members} == orbit
                owner.update((x, len(self.rows)) for x in members)
                self.rows.append(members)
        assert seen == by_suffix.keys()
        self.n = len(self.rows)//3
        assert self.n*len(self.h) == 840-len(missing)

        seen, constraints = set(), []
        for q in sorted(SRC):
            if q in seen:
                continue
            orbit = {q.translate(g) for g in maps}
            assert not seen & orbit and len(orbit) == len(maps)
            seen |= orbit
            a = sorted(SRC[q])
            b = list(map(forbidden, a))
            assert set(b) == DST[q]
            constraints.append(joint([owner.get(t, -1) for t in a+b], set()))
        assert seen == SRC.keys()
        self.data = ('\n'.join([f'{self.n} {len(constraints)} 0', '', *constraints])+'\n').encode()
        self.slots = []
        self.seeds = {(): 1}
        if first:
            # The other coset reads the sixes backwards and relabels.
            rev = operation(next(g for g in all_maps if g not in EVEN))
            transform = []
            for rows in self.rows:
                targets = {owner[rev(r)] for r in rows}
                i, = targets
                transform.append(i)
            assert all(transform[v] == i for i, v in enumerate(transform))
            self.slots = sorted({owner[by_suffix[s][0]]//3 for s in first.split()})
            assert len(self.slots) == 6
            assert all(sorted(transform[3*i+j]//3 for i in self.slots) == self.slots
                       for j in range(3))
            self.seeds.clear()
            for values in product(range(3), repeat=6):
                z = tuple(3*i+j for i, j in zip(self.slots, values))
                t = tuple(sorted(transform[v] for v in z))
                if z <= t:
                    self.seeds[z] = 1 + int(z < t)
            assert sum(self.seeds.values()) == 3**6
        self.roots = ''.join(' '.join(map(str, [w, len(z), *z]))+'\n'
                             for z, w in self.seeds.items()).encode()

    def decode(self, line):
        mult, word = line.split()
        assert len(word) == self.n and set(word) <= set(b'012')
        ids = [3*i+j-48 for i, j in enumerate(word)]
        assert int(mult) == self.seeds[tuple(ids[i] for i in self.slots)]
        starts = {r for i in ids for r in self.rows[i]}
        used = {s[3:] for s in starts}
        assert len(used) == len(starts) == 840-len(self.missing)
        assert used.isdisjoint(self.missing)
        return int(mult), word, starts


def circuits(starts, h):
    """Lower bound with arbitrary calls and exact histogram with symmetric calls."""
    fixed, complete = {}, set()
    for q, positions in SRC.items():
        sources = starts & positions
        if len(sources) == 3:
            assert DST[q] <= starts
            complete.add(q)
        else:
            only, = matchings(starts, q)
            fixed.update(only)
    assert len(fixed)+3*len(complete) == len(starts)
    frozen, _ = summarize(fixed)
    base = fixed.copy()
    switches = []
    while complete:
        seed = min(complete)
        orbit = {seed.translate(str.maketrans(BELLS, g)) for g in h}
        assert len(orbit) == len(h) and orbit <= complete
        complete -= orbit
        switches.append([{r[3:]: NEXT[r][j][3:] for q in orbit for r in SRC[q]}
                         for j in range(2)])
    histogram = Counter()
    for choices in product(*switches):
        for step in choices:
            base.update(step)
        assert len(base) == len(starts) and set(base) == set(base.values())
        histogram[count(base)] += 1
    parity, = {k%2 for k in histogram}
    bound = frozen+bool(switches)
    bound += int(bound%2 != parity)
    assert min(histogram) >= bound
    return frozen, bound, histogram


def audit_three(p, size, vectors, low, hist):
    # Compare totals independently of branch order or solver settings.
    expected = {
        '1247': (1112, 12, 19872, {
            (0, 1): (256, 2048, 52, 57, 23, 59),
            (1, 0): (496, 1059840, 13, 36, 14, 36),
            (1, 1): (448, 5312, 28, 39, 17, 39),
        }),
        '1274': (12033, 39, 1536, {
            (0, 0): (5168, 7078656, 4, 26, 10, 26),
            (1, 0): (14546, 1081221312, 0, 24, 10, 24),
            (1, 1): (2240, 66528, 36, 43, 17, 43),
        }),
    }
    reps, profiles, sharp, summary = expected[p.missing[0]]
    assert (size, len(vectors)) == (reps, profiles)
    assert {k[:2] for k in low} == {k[:2] for k in hist} == summary.keys()
    for flags, totals in summary.items():
        a = {k[2:]: v for k, v in low.items() if k[:2] == flags}
        b = {k[2:]: v for k, v in hist.items() if k[:2] == flags}
        assert (sum(a.values()), sum(b.values()), *map(min, zip(*a)),
                *map(min, zip(*b))) == totals
    best = min(k[3] for k in hist)
    assert sum(w for k, w in hist.items() if k[3] == best) == sharp


def verify_three(p, answers):
    from three_blocks import Blocks
    from start_symmetry import readback

    reverse = next(g for g in symmetries(p.missing) if g not in EVEN)
    blocks = Blocks(p.missing)
    seen, vectors = set(), Counter()
    for line in answers:
        w, word, starts = p.decode(line)
        assert word not in seen
        seen.add(word)
        n = Counter(r[:4] for r in starts)
        assert n == Counter(NEXT[r][0][:4] for r in starts)
        v = bytes(n[q] for q in JOINT)
        vectors[v] += 1
        if w == 2:
            vectors[bytes(readback(reverse)(v))] += 1
        blocks.add(starts, n, w)
    print('Representatives', len(seen), 'vectors', len(vectors))
    low, hist = blocks.summary()
    assert sum(vectors.values()) == sum(low.values())
    assert sum(c * 2**(v.count(3)//3) for v, c in vectors.items()) == sum(hist.values())
    audit_three(p, len(seen), vectors, low, hist)
    assert set(vectors) == stored(p.missing)
    return vectors, low, hist


def stored(missing):
    from near_symmetric import records
    return {n for m, n in records() if m == missing}


def verify(p, answers):
    if len(p.h) == 3:
        return verify_three(p, answers)
    seen, profiles = set(), set()
    classes = Counter()
    total, histogram, forced, bounds = 0, Counter(), Counter(), Counter()
    for line in answers:
        w, word, starts = p.decode(line)
        assert word not in seen
        seen.add(word)
        total += w
        n = Counter(r[:4] for r in starts)
        assert n == Counter(NEXT[r][0][:4] for r in starts)
        profiles.add(bytes(n[q] for q in JOINT))
        f, b, hist = circuits(starts, p.h)
        classes[sum(hist.values()), f, b, min(hist)] += w
        forced[f] += w
        bounds[b] += w
        for k, num in hist.items():
            histogram[k] += w*num
    print('Starts', total, 'symmetric calls', sum(histogram.values()))
    if total:
        print('Least forced', min(forced), 'lower bound on blocks', min(bounds))
        print('Symmetric choices by blocks', dict(sorted(histogram.items())))
    if len(p.h) == 5:
        assert profiles == stored(p.missing)
        if p.missing[2] == '5634':
            assert (total, len(profiles), sum(histogram.values())) == (145, 7, 2185)
            assert min(forced) == 23 and min(bounds) == min(histogram) == 25
            assert histogram[25] == 56
            assert classes == {(1, k, k, k): n for k, n in [
                (27, 2), (35, 4), (43, 2), (73, 128), (143, 1)
            ]} | {(256, 23, 25, 25): 2, (256, 28, 29, 31): 4, (256, 33, 35, 37): 2}
            assert p.data.startswith(b'167 168 0')
            extension = {r.translate(str.maketrans(BELLS, g))
                         for g in p.h for r in ['6751234']}
            assert {r[3:] for r in extension} == set(p.missing)
            assert all(NEXT[r][1] in extension for r in extension)
        else:
            assert total == 0


def main():
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('solver', nargs='?', type=Path)
    ap.add_argument('--length', type=int, default=5010, choices=[5010, 5004])
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--split', type=int, default=0)
    args = ap.parse_args()
    five, four = cases()
    if args.solver:
        for j, missing in enumerate(five if args.length == 5010 else four):
            print('Testing', *missing, flush=True)
            p = Problem(missing, FIRST[j] if args.length == 5004 else None)
            verify(p, solve(p, args.solver.resolve(), args.jobs, args.split))


if __name__ == '__main__':
    main()
