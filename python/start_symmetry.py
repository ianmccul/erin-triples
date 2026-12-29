"""Direct enumeration of symmetric choices of Erin six starts.

See start-symmetry.md. Only the comparison of the *answers* uses kinds60.txt.
The solver expects suffix orbits, joint constraints, then weighted subproblems.
"""

import argparse
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from itertools import product
from operator import itemgetter
from pathlib import Path
from subprocess import run

from check_fields import forbidden
from check_kinds import BELLS, EVEN, NEXT, SRC, DST
from parity_groups import GROUP, INDEX, generated, conjugates, classes
from parity_symmetry import JOINT, action, labelled, normalizer
from two_blocks import reversed_start

# The numbering of parity_groups.py. In 90 use a conjugate with 7 fixed.
GENERATORS = {
    66: '1235476 1452376', 67: '1235476 1324657', 68: '1234576 1345267',
    69: '1234576 1326745', 70: '1234576 1325467 1452367',
    71: '1234576 1236745', 72: '1234576 1235467 1324567',
    73: '2345671', 74: '1345672', 75: '1235476 1462537',
    78: '1325476 1462735', 82: '1245673', 83: '1325674',
    84: '1235476 1326745', 85: '1234576 1325467', 86: '1235674',
    87: '1235476 1324576', 88: '1234576 1235467', 89: '1235476 1236745',
    90: '2315647', 92: '1325476',
}
# The chosen orbit of suffixes under the normalizer, specified by a member.
FIRST = {83: '1234', 84: '1234', 85: '1234', 86: '1245', 87: '2345',
         88: '1245', 89: '4567', 90: '1426', 92: '2467'}


def group(words):
    return generated([INDEX[g] for g in words])


def coverage():
    """A permutation moving just three bells fixes a suffix but no start there."""
    types = classes()
    small = {k: conjugates(group(GENERATORS[k].split())) for k in GENERATORS}
    for k, copies in small.items():
        assert group(types[k][2]) in copies and len(copies) == types[k][1]
    for k, (n, _, gens) in enumerate(types):
        if n < 3:
            continue
        h = group(gens)
        assert len(h) == n
        if any(sum(a != b for a, b in zip(BELLS, GROUP[i])) == 3 for i in h):
            assert k not in small
            continue
        inside = {j for j, copies in small.items() if n % types[j][0] == 0
                  and any(s <= h for s in copies)}
        assert any(j != 92 and (j == 90) == (n == 3) for j in inside), k
        if all(GROUP[i] in EVEN for i in h):
            if n >= 5:
                assert inside & {67, 73, 75, 82, 87, 89}, (k, inside)
            if n >= 4:
                assert inside & {67, 73, 75, 82, 83, 87, 89}, (k, inside)
    print('Subgroup coverage checked for orders at least four, and separately for three.')


def operation(g):
    t = str.maketrans(BELLS, g)
    if g in EVEN:
        return lambda r: r.translate(t)
    return lambda r: reversed_start(r).translate(t)


def legal(pattern):
    """The two sides are ordered so that the three forbidden pairs line up."""
    x, y = pattern & 7, pattern >> 3
    return x.bit_count() == y.bit_count() and (x.bit_count() != 1 or x != y)


PERMITTED = tuple(z for z in range(64) if legal(z))
assert len(PERMITTED) == 17


def joint(ids, forced):
    """Project the 17 local choices onto the distinct available literals."""
    cols = sorted(set(ids) - {-1})
    sizes = Counter(x//3 for x in cols)
    allowed = 0
    for z in PERMITTED:
        bits = {-1: 0}
        for i, x in enumerate(ids):
            b = z >> i & 1
            if bits.setdefault(x, b) != b or (x in forced and not b):
                break
        else:
            # Some joint positions can concern the same suffix orbit.
            counts = Counter(x//3 for x in cols if bits[x])
            if any(counts[i] > 1 or (size == 3 and counts[i] != 1)
                   for i, size in sizes.items()):
                continue
            allowed |= 1 << sum(bits[x] << i for i, x in enumerate(cols))
    return ' '.join(map(str, [len(cols), allowed, *cols]))


class Problem:
    def __init__(self, k):
        self.k = k
        gens = GENERATORS[k].split()
        h = sorted(group(gens))
        self.order = len(h)
        actions = [operation(GROUP[i]) for i in h]
        by_suffix = {}
        for r in sorted(EVEN):
            by_suffix.setdefault(r[3:], []).append(r)

        options, owner, forced = [], {}, set()
        seen, unavailable = set(), set()
        for s in sorted(by_suffix):
            if s in seen:
                continue
            rows = by_suffix[s]
            orbit = {f(rows[0])[3:] for f in actions}
            assert not orbit & seen and len(rows) == 3
            seen.update(orbit)
            alive = []
            for i, r in enumerate(rows):
                copy = {f(r) for f in actions}
                assert {x[3:] for x in copy} == orbit
                if len(copy) > len(orbit):
                    unavailable.update(copy)
                    continue
                label = 3*len(options)+i
                alive.append(label)
                assert not copy & owner.keys()
                owner.update((x, label) for x in copy)
            assert len(alive) in (1, 3)
            if len(alive) == 1:
                forced.add(alive[0])
            options.append(rows)
        assert len(seen) == 840 and set(EVEN) == unavailable | owner.keys()
        assert unavailable.isdisjoint(owner)
        self.rows = [[] for _ in range(3*len(options))]
        for r, i in owner.items():
            self.rows[i].append(r)
        self.n = len(options)

        seen = set()
        constraints = []
        for q in sorted(SRC):
            if q in seen:
                continue
            # Odd elements reverse the arcs and exchange sources with targets.
            orbit = set()
            for g, f in zip(h, actions):
                sides = [set(map(f, u)) for u in (SRC[q], DST[q])]
                if GROUP[g] not in EVEN:
                    sides.reverse()
                a = min(sides[1])[:4]
                assert sides == [SRC[a], DST[a]]
                orbit.add(a)
            assert not seen & orbit
            seen.update(orbit)
            src = sorted(SRC[q])
            dst = list(map(forbidden, src))
            assert set(dst) == DST[q]
            constraints.append(joint([owner.get(r, -1) for r in src+dst], forced))
        assert seen == set(JOINT)
        header = [f'{self.n} {len(constraints)} {len(forced)}',
                  ' '.join(map(str, sorted(forced)))]
        self.data = ('\n'.join(header+constraints)+'\n').encode()

        self.seeds = {(): [BELLS]}
        if k in FIRST:
            maps = {}
            for g in normalizer(gens, self.order):
                f = operation(g)
                move = tuple(owner.get(f(r), -1) for rows in options for r in rows)
                assert sorted(i for i in move if i >= 0) == sorted(set(owner.values()))
                maps[g] = move
            start = next(i for i, rows in enumerate(options) if rows[0][3:] == FIRST[k])
            places = sorted({m[3*start]//3 for m in maps.values()})
            assert all(self.rows[3*i+j] for i in places for j in range(3))
            self.seeds = {}
            seen = set()
            for v in product(range(3), repeat=len(places)):
                z = tuple(3*i+j for i, j in zip(places, v))
                if z in seen:
                    continue
                images = {}
                for g, m in maps.items():
                    y = tuple(sorted(m[x] for x in z))
                    assert [x//3 for x in y] == places
                    images.setdefault(y, g)
                assert z == min(images) and not seen & images.keys()
                self.seeds[z] = list(images.values())
                seen.update(images)
            assert len(seen) == 3**len(places)
        self.roots = ''.join(' '.join(map(str, [len(g), len(z), *z]))+'\n'
                             for z, g in self.seeds.items()).encode()

    def verify(self, lines, reference=None):
        """Lift every answer to 840 suffixes and check it without the solver tables."""
        words, vectors, kinds = set(), Counter(), Counter()
        if self.k == 90:
            from three_blocks import Blocks
            blocks = Blocks()
        places = [x//3 for x in next(iter(self.seeds))]
        for line in lines:
            weight, word = line.split()
            assert len(word) == self.n and word not in words
            words.add(word)
            picked = [3*i+v-48 for i, v in enumerate(word)]
            assert set(word) <= set(b'012')
            seed = tuple(picked[i] for i in places)
            copies = self.seeds[seed]
            assert len(copies) == int(weight)
            rows = {r for i in picked for r in self.rows[i]}
            assert len({r[3:] for r in rows}) == len(rows) == 840
            n = Counter(r[:4] for r in rows)
            assert n == Counter(NEXT[r][0][:4] for r in rows)
            for r in rows:
                p, b = NEXT[r]
                assert n[p[:4]] > 1 or p in rows or b in rows
            if self.k == 90:
                blocks.add(rows, n, len(copies))
            a = bytes(n[q] for q in JOINT)
            for g in copies:
                # Use the inverse images of the 840 names to transport counts.
                v = bytes(readback(g)(a))
                vectors[v] += 1
                if reference is not None:
                    kinds[reference[v]] += 1
        print(f'group {self.k} order {self.order} suffixes {self.n} '
              f'seeds {len(self.seeds)} representatives {len(words)} '
              f'starts {sum(vectors.values())} counts {len(vectors)}', flush=True)
        if reference is not None:
            print('By reference kind', dict(sorted(kinds.items())), flush=True)
        if self.k == 90:
            low, hist = blocks.summary()
            assert sum(vectors.values()) == sum(low.values())
            assert sum(c * 2**(v.count(3)//3) for v, c in vectors.items()) == sum(hist.values())
        return vectors


@cache
def readback(g):
    perm = action(g)
    return itemgetter(*sorted(range(840), key=perm.__getitem__))


def solve(problem, solver, jobs, depth):
    def search(batch, split=False):
        cmd = [solver, '--split', str(depth)] if split else [solver]
        r = run(cmd, input=problem.data+batch, capture_output=True, check=True)
        nodes, found, branches = map(int, r.stderr.split())
        lines = r.stdout.splitlines(keepends=True)
        if split:
            assert not found and len(lines) == branches
        else:
            assert not branches and sum(int(x.split()[0]) for x in lines) == found
        return lines

    if not depth:
        yield from search(problem.roots)
        return
    parts = search(problem.roots, True)
    random.Random(191229).shuffle(parts)
    print('Subproblems', len(parts), flush=True)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for answers in pool.map(search, parts):
            yield from answers


def main():
    if not __debug__:
        raise ValueError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solver', nargs='?')
    parser.add_argument('--groups', action='store_true')
    parser.add_argument('--cases', nargs='+', type=int, choices=GENERATORS,
                        default=[73, 74, 75, 78, 82, *range(83, 90)])
    parser.add_argument('--compare', type=Path, help='path to kinds60.txt')
    parser.add_argument('--jobs', type=int, default=1)
    parser.add_argument('--split', type=int, default=0)
    args = parser.parse_args()
    if args.groups:
        coverage()
    if not args.solver:
        if not args.groups:
            parser.error('provide a solver or use --groups')
        return
    if args.jobs < 1 or args.split < 0:
        parser.error('use a positive job count and nonnegative split depth')
    reference = None
    if args.compare:
        reference = {v: k for v, k in labelled(args.compare).values()}
    for k in args.cases:
        p = Problem(k)
        p.verify(solve(p, args.solver, args.jobs, args.split), reference)


if __name__ == '__main__':
    main()
