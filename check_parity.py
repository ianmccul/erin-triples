"""Enumerate small changes in joint-count parities. See joint-parity.md.

Run with Python 3.10+ and a compiled copy of parity_search.cpp. Without
kinds60.txt, check only the census-independent lower bound.
"""

import argparse
from array import array
from collections import Counter, defaultdict
from functools import cache
from itertools import chain, combinations
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from check_balances import EDGES, FACES, JOINTS, ROW, SETS, balances, tables
from check_fields import canonical, counts, forbidden
from check_kinds import DST, NEXT, SRC, SWAP, matchings, read_kinds
from check_parts import BELLS, EVEN, ROWS

RADIUS = 46
WEIGHTS = {16: 105, 24: 1680, 32: 15435, 36: 4480, 40: 300384, 42: 53760,
           44: 287280, 46: 161280}
ORBIT_COUNTS = {16: 1, 24: 2, 32: 12, 36: 3, 40: 103, 42: 16, 44: 68, 46: 36}
JOINT = sum(JOINTS, [])
INDEX = {q: j for j, q in enumerate(JOINT)}
ONES = (1 << 840) - 1
TRIPLES = sorted(set(sum(FACES, [])))
FACE_MASKS = [sum(1 << TRIPLES.index(f) for f in faces) for faces in FACES]


def bits(word):
    while word:
        bit = word & -word
        yield bit.bit_length()-1
        word ^= bit


def binary(seq):
    return sum((x & 1) << i for i, x in enumerate(seq))


def local_options():
    # The all-ones pattern is an affine origin. A difference has even
    # row and column sums on both oriented triples at this four-set.
    opts = defaultdict(set)
    for table in tables():
        delta = tuple((x+1) % 2 for x in table)
        h = tuple(binary(w) for w in balances(delta))
        opts[h].add(binary(delta))
    assert len(opts) == 256 and all(len(m) == 4 for m in opts.values())
    empty = opts.pop((0,)*4)
    assert sorted(x.bit_count() for x in empty) == [0, 16, 16, 16]
    minimum = {}
    for h, choices in opts.items():
        n = sum(bool(x) for x in h)
        minimum[n] = min(minimum.get(n, 24), *(m.bit_count() for m in choices))
    assert minimum == {2: 8, 3: 6, 4: 4}
    return sorted(empty - {0}), opts


NEUTRAL, ACTIVE = local_options()


def relabellings():
    for g in sorted(ROWS):
        tr = str.maketrans(BELLS, g)
        sets = tuple(SETS.index(''.join(sorted(s.translate(tr)))) for s in SETS)
        # Odd relabellings are accompanied by reversal.
        def name(q):
            return (q if g in EVEN else q[1]+q[0]+q[3]+q[2]).translate(tr)
        perm = array('H', (INDEX[name(q)] for q in JOINT))
        assert all(sets[i//24] == j//24 for i, j in enumerate(perm))
        yield sets, perm


def support_orbits(solver, group, radius=RADIUS):
    # The helper enumerates every subset of 3 to 11 sites obeying the
    # necessary face-sharing and weight bounds, before taking orbits.
    expected, classes = {46: (135142, 84), 48: (273287, 166)}[radius]
    text = " ".join(map(str, [radius, *FACE_MASKS]))
    result = run([solver, "--supports"], input=text, text=True, check=True, capture_output=True)
    candidates = {tuple(map(int, s.split())) for s in result.stdout.splitlines()}
    assert len(candidates) == expected
    total = 0
    for support in sorted(candidates):
        if support not in candidates:
            continue
        orbit = {tuple(sorted(s[k] for k in support)) for s, g in group}
        assert orbit <= candidates
        candidates.difference_update(orbit)
        total += 1
        yield support, len(orbit)
    assert total == classes and not candidates
    print(f"Checked {expected:,} nonempty supports in {classes} orbits.", flush=True)


@cache
def allowed(shared, fixed):
    """Group by the values on faces where all other changes are already known."""
    result = defaultdict(list)
    for h, changes in ACTIVE.items():
        if any(x and not (shared >> i & 1) for i, x in enumerate(h)):
            continue
        key = tuple(h[i] for i in fixed)
        for m in changes:
            result[key].append((h, m))
    return result


def active_changes(support, radius=RADIUS):
    remaining = set(support)
    seen = shared = 0
    for k in support:
        shared |= seen & FACE_MASKS[k]
        seen |= FACE_MASKS[k]
    plan = []
    while remaining:
        def forced(k):
            others = 0
            for j in remaining - {k}:
                others |= FACE_MASKS[j]
            return tuple(i for i, f in enumerate(FACES[k])
                         if (shared & ~others) >> TRIPLES.index(f) & 1)
        k = max(remaining, key=lambda k: (len(forced(k)), -(FACE_MASKS[k] & shared).bit_count()))
        fixed = forced(k)
        available = binary(shared >> TRIPLES.index(f) for f in FACES[k])
        assert available.bit_count() >= 2
        plan.append((k, fixed, allowed(available, fixed), 12 - 2*available.bit_count()))
        remaining.remove(k)

    parity = dict.fromkeys(TRIPLES, 0)

    def visit(i, extra, mask):
        if i == len(plan):
            assert not any(parity.values())
            yield mask
            return
        k, fixed, options, low = plan[i]
        key = tuple(parity[FACES[k][a]] for a in fixed)
        for h, m in options.get(key, ()):
            if m.bit_count() > extra + low:
                continue
            for f, val in zip(FACES[k], h):
                parity[f] ^= val
            yield from visit(i+1, extra + low - m.bit_count(), mask | (m << (24*k)))
            for f, val in zip(FACES[k], h):
                parity[f] ^= val

    yield from visit(0, radius - sum(u[-1] for u in plan), 0)


def changes(solver, group, radius=RADIUS):
    totals = Counter()
    for support, size in chain([((), 1)], support_orbits(solver, group, radius)):
        choices = set(active_changes(support, radius))
        if not choices:
            continue
        # Outside this support a changed four-set costs 16. Three fit
        # at radius 48. Distinct neutral masks at one site overlap.
        more = [m << (24*k) for k in range(35) if k not in support for m in NEUTRAL]
        assert all(x & y for x, y in combinations(NEUTRAL, 2))
        for mask in tuple(choices):
            budget = radius - mask.bit_count()
            if budget >= 16:
                choices.update(mask | x for x in more)
            if budget >= 32:
                choices.update(mask | x | y for x, y in combinations(more, 2) if not x & y)
            if budget >= 48:
                choices.update(mask | x | y | z for x, y, z in combinations(more, 3)
                               if not (x & y or y & z or z & x))
        choices.discard(0)
        stabilizer = [g for s, g in group if tuple(sorted(s[k] for k in support)) == support]
        assert size * len(stabilizer) == 5040
        totals.update({w: n*size for w, n in Counter(m.bit_count() for m in choices).items()})
        while choices:
            m = next(iter(choices))
            pos = list(bits(m))
            orbit = {sum(1 << g[i] for i in pos) for g in stabilizer}
            assert orbit <= choices
            choices.difference_update(orbit)
            yield min(orbit)
    assert totals == (WEIGHTS if radius == 46 else WEIGHTS | {48: 4160205})
    print("Nonzero changes by weight", dict(sorted(totals.items())), flush=True)


def position(r, outgoing):
    """Cube, slot and position in that slot, for the indicated end of a joint."""
    c, j = ROW[r]
    e, d = EDGES[j//3]
    if outgoing:
        return c, 3*e + j%3, d - (d > e)
    return c, 12 + 3*d + j%3, e - (e > d)


def geometry():
    links, names = {}, {}
    for q in JOINT:
        for r in SRC[q]:
            v = forbidden(r)
            assert v in DST[q] and v not in NEXT[r]
            c, i, u = position(r, True)
            d, j, w = position(v, False)
            for a, p, b, t, x, y in ((c, i, d, j, u, w), (d, j, c, i, w, u)):
                assert names.setdefault((a, p), q) == q
                rec = links.setdefault((a, p), [b, t, -1, -1, -1])
                assert rec[:2] == [b, t] and rec[2+x] == -1
                rec[2+x] = y
    assert len(links) == len(names) == 70*24
    assert all(sorted(v[2:]) == [0, 1, 2] for v in links.values())
    return links, [[names[c, i] for i in range(24)] for c in range(70)]


def pack(m, slots, delta=False):
    """First two colours of seven corners determine all 24 parities."""
    keys = []
    for row in slots:
        a = [(m >> INDEX[q]) & 1 for q in row]
        assert all(sum(a[i:i+3]) % 2 == 1 - delta for i in range(0, 24, 3))
        assert all(sum(a[i::3]) % 2 == 0 for i in range(3))
        keys.append(binary(a[i] for i in range(21) if i % 3 < 2))
    return keys


def references(path, group, mirrors=False):
    if not path:
        return
    seen = set()
    overlap = set()
    for (k, *_), starts, _ in read_kinds(path):
        name, _ = canonical(starts)
        if name in seen:
            continue
        seen.add(name)
        n = counts(starts)
        original = None
        for mirror in range(1+mirrors):
            # Odd name relabelling without reversing the joint prefix.
            # A negative kind instructs the helper to exclude nothing,
            # including at zero distance from this new reference.
            base = binary(n[q.translate(SWAP) if mirror else q] for q in JOINT)
            flip = list(bits(ONES ^ base))
            images = {ONES ^ sum(1 << g[i] for i in flip) for s, g in group}
            assert base in images
            if not mirror:
                original = images
            elif not original.isdisjoint(images):
                assert original == images
                overlap.add(k)
                continue
            yield -k if mirror else k, n, base, sorted(images)
    assert len(seen) == 34
    if mirrors:
        assert overlap == {2, 4, 11, 13, 17, 33, 36, 38}
        print("Mirror parity orbits already tested", sorted(overlap), flush=True)


def decode(line):
    code = list(map(int, line.split()[1:]))
    assert len(code) == 70
    starts = {r for r, (c, j) in ROW.items() if code[c] // (3**(j//3)) % 3 == j%3}
    assert len(starts) == len({r[3:] for r in starts}) == 840
    assert all(matchings(starts, q) for q in JOINT)
    return starts


def main(path, solver, mirrors=False):
    group = list(relabellings())
    shifts = sorted(changes(solver, group))
    assert Counter(m.bit_count() for m in shifts) == ORBIT_COUNTS
    print("Orbits of nonzero changes by weight", ORBIT_COUNTS, flush=True)
    centers = [(0, None, ONES, [ONES]), *references(path, group, mirrors)]
    links, slots = geometry()
    with TemporaryFile(mode="w+") as stream:
        def emit(row):
            print(*row, file=stream)
        for c in range(70):
            for i in range(24):
                emit(links[c, i])
        emit([len(shifts), len(centers)])
        for v in shifts:
            emit(pack(v, slots, delta=True))
        for k, n, base, images in centers:
            emit([k, len(images)])
            emit(pack(base, slots))
            if k > 0:
                for row in slots:
                    emit(n[q] for q in row[:12])
            for image in images:
                emit(pack(image, slots))
        stream.seek(0)
        result = run([solver], stdin=stream, text=True, capture_output=True, check=True)
    lines = result.stdout.splitlines()
    if lines and lines[-1].startswith("witness"):
        raise AssertionError(("Unexpected cover", sorted(decode(lines[-1]))))
    assert len(lines) == len(centers)
    total = nodes = 0
    for line, (kind, _, _, images) in zip(lines, centers):
        label, name, cases, n = line.split()
        assert label == "complete" and int(name) == kind
        assert int(cases) == len(images)*len(shifts)
        total += 1+int(cases)
        nodes += int(n)
        print(line)
    assert total == 242 + (2_000_575 + 1_687_508*mirrors if path else 0)
    print("Total tests", total, "search nodes", nodes)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", help="optional path to kinds60.txt")
    parser.add_argument("--solver", required=True, type=Path)
    parser.add_argument("--mirrors", action="store_true", help="also exclude odd relabellings without reversal")
    args = parser.parse_args()
    main(args.data, args.solver.resolve(), args.mirrors)
