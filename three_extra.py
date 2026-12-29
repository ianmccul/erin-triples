"""Three more plains than the local minimum. See bob-runs.md."""
import argparse
from collections import Counter
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from bob_runs import (AT, HEIGHT, ORBIT, PAIRS, TRIANGLES, geometry,
                      intervals, lookup, orientation, pack, permute, profile, regular,
                      regular_slices, six_runs, write_domains)
from check_parts import BELLS, ROWS
from local_sign import cyclic

EXTRA = TRIANGLES[AT['123']]
SIDE = {j for j, t in enumerate(TRIANGLES) if len(set(t) & set(EXTRA)) == 1}
FIRST = {}


def maps():
    answer = []
    assert len(SIDE) == 12
    for v, fg in enumerate(PAIRS):
        special = {0} if v in EXTRA else SIDE
        choices = [x for x in BELLS if x not in fg and AT[cyclic(x+fg)] in special]
        assert len(choices) <= 1
        g = orientation(fg, choices[0] if choices else None)
        FIRST[v] = 2 if v in EXTRA else int(bool(choices))
        answer.append(g)
    assert Counter(FIRST.values()) == {0: 15, 1: 24, 2: 3}
    return answer


def seven_runs():
    """An exact partition into seven runs, allowing two runs on one pentagon."""
    by_bit = [[] for _ in range(20)]
    for pentagon in ORBIT:
        for item in intervals(pentagon):
            for j in range(20):
                if item[0] >> j & 1:
                    by_bit[j].append(item)
    for ls in by_bit:
        ls.sort(key=lambda item: -item[0].bit_count())
    a = [0]*10
    out = []

    def choose(left, k, nexts, prevs):
        if not left:
            if not k:
                out.append(pack(a))
            return
        n = left.bit_count()
        if n < k or n > 5*k:
            return
        lo, hi = n-5*(k-1), n-k+1
        for m, y, z, i, x, j, w in by_bit[(left & -left).bit_length()-1]:
            size = m.bit_count()
            if size < lo:
                break
            if size > hi or m & left != m or y & nexts or z & prevs:
                continue
            a[i] ^= x
            a[j] ^= w
            choose(left ^ m, k-1, nexts | y, prevs | z)
            a[i] ^= x
            a[j] ^= w

    choose((1 << 20)-1, 7, 0, 0)
    assert len(out) == len(set(out)) == 518820
    return sorted(out)


def compatible(first, second):
    """A word (out, in) can be completed by (in, z) and (z, out)."""
    left, right = [set() for _ in range(len(HEIGHT))], [set() for _ in range(len(HEIGHT))]
    for i, j in first:
        left[i].add(j)
    for i, j in second:
        right[j].add(i)
    return {(a, b) for a in range(len(HEIGHT)) for b in range(len(HEIGHT))
            if left[b] & right[a]}


def lists():
    words = six_runs()
    ports = regular_slices(words)
    core = regular(words, ports)
    more = seven_runs()
    six = {(w[0], w[1]) for w in words}
    seven = {(w[0], w[1]) for w in more}
    assert compatible(six, six) & six == ports[0]
    for i in range(5):
        twist = lookup((0, 1, 3, 2) if i%2 else (0, 1, 2, 3))
        assert {(twist[w[2*i]], twist[w[2*i+1]]) for w in more} == seven
    assert max(HEIGHT[x] for x, _ in seven) <= 3
    possible = compatible(six, seven) | compatible(seven, six)
    near = [w for w in words if (w[0], w[1]) in possible and
            all((w[2*i], w[2*i+1]) in ports[i] for i in range(1, 5))]
    # Other than the distinguished slot a seven-run pair has two
    # six-run partners. Its own letter pair may be absent from 'six'.
    ok = compatible(six, six)
    swap = lookup((0, 1, 3, 2))
    odd = {(swap[a], swap[b]) for a, b in ok}
    same = compatible(seven, seven)
    extra = [w for w in more if (w[0], w[1]) in same and
             all((w[2*i], w[2*i+1]) in (odd if i%2 else ok) for i in range(1, 5))]
    assert (len(core), len(near), len(extra)) == (22620, 23256, 423468)
    print("Regular, adjacent, exceptional", len(core), len(near), len(extra), flush=True)
    return [core, near] + [[w for w in extra if HEIGHT[w[0]] == h] for h in range(4)]


def generate(f):
    names = maps()
    data = lists()
    geometry(f, names)
    print(*(FIRST[i] for i in range(42)), file=f)
    for records in data:
        print("Local distributions", len(set(map(profile, records))), flush=True)
        write_domains(f, records)
    actions = [permute(g) for g in sorted(ROWS)]
    group = [a for a in actions if a[0] == 0]
    assert len(group) == 72
    print(*sorted(SIDE), file=f)
    for a in group:
        print(*a, file=f)


def verify(files):
    """Check that a set of logs covers the full search, with no repetitions."""
    expected = [(345, 4108215, 295705700), (844, 13584192, 977867922),
                (966, 15644383, 1126236468), (124, 6303524, 453728163)]
    sizes = [28, 38, 40, 19]
    seen = {}
    for path in files:
        for line in path.read_text().splitlines():
            if not line.startswith("anchor "):
                continue
            key, h, stab, raw, classes, labelled, branched, nodes, depth = map(int, line.split()[1:])
            assert key not in seen and 1 <= key <= 2279
            assert 0 <= h < 4 and 72 % stab == 0 and stab > 0
            assert classes <= raw <= classes*stab and labelled*stab == 72*raw
            assert 0 <= branched <= classes and nodes >= classes + branched
            assert (depth > 0) == (branched > 0)
            seen[key] = h, 72//stab, raw, classes, labelled, branched, nodes, depth
    assert set(seen) == set(range(1, 2280)), f"Completed {len(seen)} of 2279 cases"
    first = 1
    print("height sections input orbits labelled branched nodes depth")
    for h, (count, orbits, total) in enumerate(expected):
        records = [seen[key] for key in range(first, first+count)]
        assert all(row[0] == h for row in records)
        _, ordered, raw, classes, labelled, branched, nodes, depth = zip(*records)
        assert sum(ordered) == sizes[h]**3
        assert sum(classes) == orbits and sum(labelled) == total
        print(h, count, sum(raw), orbits, total, sum(branched), sum(nodes), max(depth))
        first += count
    print("All", sum(x[1] for x in expected), "orbits checked.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--solver', type=Path, help='compiled three_extra.cpp')
    mode.add_argument('--verify', type=Path, nargs='+', help='combine completed logs')
    ap.add_argument('--cases', type=int, nargs='+')
    args = ap.parse_args()
    if not __debug__:
        ap.error("Keep assertions enabled.")
    if args.verify:
        if args.cases:
            ap.error("--cases requires --solver")
        verify(args.verify)
        return
    with TemporaryFile('w+') as f:
        generate(f)
        f.seek(0)
        cmd = [args.solver.resolve(), *map(str, args.cases or [])]
        run(cmd, stdin=f, check=True)


if __name__ == '__main__':
    main()
