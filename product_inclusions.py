"""Check the two inclusion implications. See product-inclusions.md.

Python 3.10+. With no census data, verify the tests on families A and B.
Pass --solver /path/to/support_search for the upper bounds and
--loss-solver /path/to/loss_search for the omission tests.
"""

import argparse
from collections import Counter
from itertools import product
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

from boundary import B, D, JOINTS as START_GROUPS, P
from boundary_weights import group
from break_sets import images, possibilities
from check_balances import INCIDENCE, JOINTS, TAU, tables
from check_fields import canonical, components, counts
from check_kinds import BACK, MOVES, SRC, SWAP, TOUCH, TR, read_kinds
from check_parity import decode, geometry, position
from check_parts import EVEN
from local_sign import COURSES, alternatives
from product_counts import clusters
from product_tests import A, BASIC, ROWS, WORDS, check, deduce, options, propagate

# Exceptions here are *additional* labelled count vectors, grouped by kind.
# All counts are recomputed. These tables are checks on the output only.
LARGER = {1: [2], 3: [1, 2, 4, 29, 29, 29, 29, 29], 5: [6], 15: [19], 32: [31]}
SMALLER = {1: [3], 2: [1, 3], 4: [3], 6: [5], 19: [15], 29: [3], 31: [32]}
JOINT_SUBSETS = {1: [2, 3]+[34]*10, 4: [3], 6: [5], 17: [35, 35], 19: [15],
                 28: [15, 19], 29: [3], 31: [32], 37: [3]}
SEEDS = {14: "1235 1247 1253 1264 1276 1432 1467",
         33: "1237 1256 1263 1275 1326 1357 1362 1536"}
NAMES = sorted(SRC)
MOVE_SETS = {a | b: (a, b) for a, b in MOVES}


def bounds(starts, profile=None):
    """Exact intersection and union of the Z sets at fixed counts."""
    base = {r for r in EVEN if alternatives(r, starts)}
    low, high = base.copy(), base.copy()
    groups = list(components(starts))
    n = counts(starts)
    supports, multiplicity = 1, 1
    # Testing a product only involves the two components containing
    # its two factors, which are necessarily in a single cluster.
    for linked in clusters(groups):
        outputs = Counter()
        changes = []
        for change in product(*linked):
            delta = frozenset().union(*change)
            active = starts ^ delta
            z = frozenset(r for r in EVEN if alternatives(r, active))
            low &= z
            high |= z
            outputs[z] += 1
            changes.append(delta)
        if profile is not None:
            supports *= len(outputs)
            assert len(set(outputs.values())) == 1
            multiplicity *= min(outputs.values())
            if len(changes) != len(outputs):
                # The whole fibre consists of two independent exchanges.
                assert len(changes) == 4 and len(outputs) == 1
                a, b = [d for d in changes if d in MOVE_SETS]
                assert not a & b and set(changes) == {frozenset(), a, b, a | b}
                for m in (a, b):
                    u, v = MOVE_SETS[m]
                    assert (m & starts) in (u, v)
                    assert TOUCH[u] == TOUCH[v] and len(TOUCH[u]) == 8
                    assert all(n[q] == 1 for q in TOUCH[u])
    variable = set().union(*(part for g in groups for part in g))
    fixed = starts - variable
    assert low == {r for r in EVEN if alternatives(r, fixed)}
    assert {P[r][:4] for r in high} == {q for q in SRC if n[q] >= 2}
    if profile is not None:
        single = [c for c in COURSES if all(n[r[:4]] == 1 for r in c)]
        possible = {min(c) for c in single if c <= starts | variable and
                    all(any(c & set().union(*g) <= starts ^ d for d in g) for g in groups)}
        forced = {min(c) for c in single if c <= fixed}
        assert forced == possible
        profile.update(supports=supports, multiplicity=multiplicity, singleton=len(forced))
    return low, high


def fixed_counts(d, stats):
    """Branch only while at least one joint still has more than one size."""
    stats['nodes'] += 1
    candidates, n = [], Counter()
    for j, h in enumerate(d[:840]):
        values = {(WORDS[i] & 7).bit_count() for i in options(h)}
        if len(values) == 1:
            n[P[START_GROUPS[j][0]][:4]] = values.pop()
        else:
            candidates.append((h.bit_count(), len(values), j))
    if not candidates:
        stats['leaves'] += 1
        yield n
        return
    j = min(candidates)[2]
    for i in options(d[j]):
        child = d.copy()
        child[j] = 1 << i
        if propagate(child, {j}):
            yield from fixed_counts(child, stats)


def aligned(n, sample):
    """Relabel and, if needed, reverse a known start set to have counts n."""
    for s in (sample, {BACK[r] for r in sample}):
        m = counts(s)
        if Counter((+n).values()) != Counter(m.values()):
            continue
        for g in TR:
            if all(n[q.translate(g)] == m[q] for q in NAMES):
                out = {r.translate(g) for r in s}
                assert counts(out) == n
                return out
    return None


def lower(samples, data):
    stats = Counter()
    for k, s in samples.items():
        low, high = data[k]
        n = counts(s)
        labels = []
        seen = set()
        for m in fixed_counts(deduce(low), stats):
            key = tuple(m[q] for q in NAMES)
            if key in seen:
                continue
            seen.add(key)
            if n == m:
                labels.append(k)
                continue
            for other, sample in samples.items():
                t = aligned(m, sample)
                if t is not None:
                    # Also proves that the candidate counts really occur.
                    f, u = bounds(t)
                    assert low < f and high < u
                    labels.append(other)
                    break
            else:
                raise AssertionError(("Unclassified counts", k, key))
        assert sorted(labels) == sorted([k] + LARGER.get(k, []))
        print("Positive test", k, len(low), "common", len(high), "possible", sorted(labels))
    print("Positive search", dict(stats), flush=True)


def basics():
    """Construct the two families directly. No file of covers is read."""
    samples = {k: check(spec, k) for k, spec in ((14, A), (33, BASIC))}
    data = {}
    for k, spec in ((14, A), (33, BASIC)):
        transforms = group(spec[0])
        _, z = possibilities(images(spec[1], transforms))
        h = images(SEEDS[k].split(), transforms)
        assert {P[r][:4] for r in set.union(*map(set, z))} == h
        assert len(h) == (147 if k == 14 else 96)
        edges = [(a, b) for a in z for b in z if a < b]
        if k == 14:
            assert len(z) == 1 and not edges
        else:
            assert len(z) == 163 and len(edges) == 12
            assert all((len(a), len(b), z[a][1], z[b][1]) == (157, 159, 1, 1)
                       for a, b in edges)
            assert Counter(Counter(a for a, b in edges).values()) == {1: 12}
            assert Counter(Counter(b for a, b in edges).values()) == {3: 4}
            changes = Counter((len(a-b), len(b-a)) for a in z for b in z
                              if z[a][1] == 0 and z[b][1] == 1)
            assert min(i+j for i, j in changes) == 3 and changes[1, 2] == 144
        low, high = bounds(samples[k])
        assert low == set.intersection(*map(set, z)) and high == set.union(*map(set, z))
        data[k] = low, high
    print("Only 12 strict inclusions in B. All go from 157 to 159.", flush=True)
    return samples, data


def catalogue(path):
    samples, data, keys = {}, {}, set()
    profiles = Counter()
    singleton = {}
    for (k, *_), s, _ in read_kinds(path):
        key, order = canonical(s)
        if key in keys:
            continue
        keys.add(key)
        samples[k] = s
        info = {}
        data[k] = bounds(s, info)
        profiles[info['multiplicity']] += info['supports'] * (5040 // order)
        if info['singleton']:
            singleton[k] = info['singleton']
    assert len(keys) == 34
    assert sum(profiles.values()) == 1_626_376_863_693
    assert sum(k*v for k, v in profiles.items()) == 28_658_395_895_718
    assert singleton == {14: 3, 32: 12, 33: 12}
    print("Star sets by number of starts per set", dict(profiles), flush=True)
    print("Plain courses using only singleton joints", singleton, flush=True)
    return samples, data


def write_geometry(stream):
    links, slots = geometry()
    for j, corners in enumerate(INCIDENCE):
        for c, u, p in corners:
            other = [TAU[v] for v in p]
            assert [JOINTS[j][v] for v in p] == slots[c][u*3:u*3+3]
            assert [JOINTS[j][v] for v in other] == slots[c][12+u*3:15+u*3]
            print(c, u, *p, *other, file=stream)
    for i in range(70):
        for j in range(24):
            print(*links[i, j], file=stream)
    for t in tables():
        print(*t, file=stream)


def write_case(stream, k, allowed):
    print(k, file=stream)
    # A star at r uses source D^(-1)r and its forbidden target.
    for row in JOINTS:
        print(*(sum(1 << position(D[D[r]], True)[2] for r in SRC[q] if r in allowed)
                for q in row), file=stream)


def run_upper(solver, samples, data, joints, mirrors=False):
    joints = joints or mirrors
    by_key = {canonical(s)[0]: k for k, s in samples.items()}
    allowed = {k: high for k, (low, high) in data.items()}
    if joints:
        for k in list(allowed):
            n = counts(samples[k])
            allowed[k] = {r for r in EVEN
                          if n[P[r][:4].translate(SWAP) if mirrors else P[r][:4]] >= 2}
        if 1 in samples:
            # The two lists of joints coincide up to relabelling.
            def indicator(s):
                return Counter({q: 1 for q, v in counts(s).items() if v >= 2})
            first = indicator(samples[1])
            second = [indicator(samples[2]), indicator({BACK[r] for r in samples[2]})]
            assert any(all(next_set[q] == first[q.translate(g)] for q in SRC)
                       for next_set in second for g in TR)
            del allowed[2]

    with TemporaryFile(mode="w+") as stream:
        write_geometry(stream)
        for k, bound in allowed.items():
            write_case(stream, k, bound)
        print(0, file=stream)
        stream.seek(0)
        with Popen([solver], stdin=stream, stdout=PIPE, text=True) as proc:
            totals = [0]*4
            for k, bound in allowed.items():
                seen = set()
                labels = []
                while True:
                    line = proc.stdout.readline()
                    assert line, ("Incomplete search", k)
                    word, kind, *tail = line.split()
                    assert int(kind) == k
                    if word == "done":
                        figures = list(map(int, tail))
                        assert len(figures) == 4 and figures[3] == len(seen)
                        totals = [x+y for x, y in zip(totals, figures)]
                        break
                    assert word == "field"
                    s = decode("field " + " ".join(tail))
                    assert all(not alternatives(r, s) or r in bound for r in EVEN)
                    n = counts(s)
                    key = tuple(n[q] for q in NAMES)
                    assert key not in seen
                    seen.add(key)
                    other = by_key.get(canonical(s)[0])
                    assert other is not None, ("New count pattern", k, sorted(s))
                    labels.append(other)
                    if n != counts(samples[k]) and not joints:
                        low, high = bounds(s)
                        assert low < data[k][0] and high < data[k][1]
                if mirrors:
                    assert not seen
                else:
                    counts_of_sample = counts(samples[k])
                    assert tuple(counts_of_sample[q] for q in NAMES) in seen
                    extra = JOINT_SUBSETS if joints else SMALLER
                    assert sorted(labels) == sorted([k]+extra.get(k, []))
                print("Upper test", k, "nodes, leaves, checks, fields", *figures,
                      "kinds", sorted(labels), flush=True)
            assert not proc.stdout.read() and proc.wait() == 0
    assert totals[3] == (0 if mirrors else 2 if len(samples) == 2 else 55 if joints else 42)
    print("Totals", *totals, flush=True)


def run_losses(solver, data):
    """Prove the lower implications even after any t common stars are omitted."""
    index = dict.fromkeys(r for row in ROWS for r in row)
    index = {r: i for i, r in enumerate(index)}
    assert set(index) == EVEN
    limits = {k: 12 if k in (14, 33) else 8 for k in data}
    with TemporaryFile(mode="w+") as stream:
        print(*WORDS, file=stream)
        for j, row in enumerate(ROWS):
            assert len(row) == (6 if j < 840 else 3)
            print(*(index[r] for r in row), file=stream)
        for k, (low, _) in data.items():
            print(k, len(low), limits[k], file=stream)
            for r in sorted(low):
                a, b = D[D[r]], B[r]
                assert B[a] == P[r] and alternatives(r, {a, b})
                print(index[a], index[b], file=stream)
        print(0, file=stream)
        stream.seek(0)
        with Popen([solver], stdin=stream, stdout=PIPE, text=True) as proc:
            totals = Counter()
            for k, limit in limits.items():
                kind, t, tested, cases, depth, probes = map(int, proc.stdout.readline().split())
                assert (kind, t) == (k, limit)
                assert tested == (173_740 if k == 15 else 2*(2**t-1))
                assert cases >= tested
                totals[t] += tested
                print("Omissions", k, "limit", t, "flats, cases, depth, probes",
                      tested, cases, depth, probes, flush=True)
            assert not proc.stdout.read() and proc.wait() == 0
        print("Omissions checked", dict(totals), flush=True)


def main(args):
    samples, data = basics()
    if args.data:
        known, limits = catalogue(args.data)
        for k in samples:
            assert counts(samples[k]) == counts(known[k]) and data[k] == limits[k]
        samples, data = known, limits
    lower(samples, data)
    if args.loss_solver:
        run_losses(args.loss_solver.resolve(), data)
    if args.solver:
        run_upper(args.solver.resolve(), samples, data, args.joints or not args.data, args.mirrors)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", help="path to kinds60.txt")
    parser.add_argument("--solver", type=Path, help="compiled support_search.cpp")
    parser.add_argument("--loss-solver", type=Path, help="compiled loss_search.cpp")
    parser.add_argument("--joints", action="store_true", help="allow all three positions at each named joint")
    parser.add_argument("--mirrors", action="store_true",
                        help="test the high joints after an odd relabelling without reversal")
    args = parser.parse_args()
    if args.mirrors and not args.solver:
        parser.error("--mirrors requires --solver")
    main(args)
