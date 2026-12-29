"""Distance to the two families capable of odd parity.

No census input. See singleton-sets.md. Use --solver with a compiled
copy of singleton_distance.cpp for the omission tests.
"""

import argparse
from itertools import combinations
from math import comb
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

from check_fields import canonical, counts
from check_kinds import TR
from check_parts import BELLS, EVEN, ROWS as NAMES
from product_tests import A, BASIC, ROWS, check
from singleton_plains import AROUND, action, rear, row_index, write_joints
from singleton_sets import encode, family, write_local


def symmetries(s, low, high):
    """Take only transformations fixing both bounds and the target counts."""
    n = counts(s)
    keep = []
    for g in NAMES:
        tr = str.maketrans(BELLS, g)

        def name(q):
            return (q if g in EVEN else q[1]+q[0]+q[3]+q[2]).translate(tr)

        if ({name(q) for q in low} == low and {name(q) for q in high} == high and
                all(n[name(q)] == n[q] for q in n)):
            keep.append(g)
    assert canonical(s)[1] == len(keep)
    return sorted(keep)


def omit_five(transforms):
    seen = set()
    for c in combinations(range(30), 5):
        if c not in seen:
            orbit = {tuple(sorted(tr[i] for i in c)) for tr in transforms}
            assert c in orbit and not seen.intersection(orbit)
            seen.update(orbit)
            yield sum(1 << i for i in c)
    assert len(seen) == comb(30, 5) == 142506


def emit(stream, label, s, low, high, masks):
    """Transport the distinguished bell to 1 and identify each joint."""
    bell = str(label % 10)
    g = next(tr for tr in TR if bell.translate(tr) == '1')
    u = {r.translate(g) for r in s}
    n = counts(u)
    print(label, len(masks), file=stream)
    required, possible = ({q.translate(g) for q in bounds} for bounds in (low, high))
    a, b = encode(required, 1), encode(possible, 1)
    for x, y in zip(a[:30], b[:30]):
        print(x, y, file=stream)
    for row in ROWS[:840]:
        r = row[0]
        t = rear(r)
        outside = [x for x in BELLS if x not in t]
        slot = 4*outside.index(r[4])+outside.index(r[1])
        if '1' in t:
            for masks_at_bell, names in ((a, required), (b, possible)):
                assert bool(masks_at_bell[AROUND.index(t)] >> slot & 1) == (row[3][:4] in names)
        print(slot, n[row[3][:4]], file=stream)
    # Skipping probes at these positions only affects the search order.
    reference = sorted(row_index(r) for r in u)
    assert [v//3 for v in reference] == list(range(840))
    print(*(v % 3 for v in reference), file=stream)
    print(*masks, file=stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", required=True, type=Path, help="compiled singleton_distance.cpp")
    parser.add_argument("--family", choices=("A", "B"), help="check a single family")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    tasks = {}
    with TemporaryFile(mode="w+") as stream:
        write_local(stream)
        write_joints(stream)
        for name, k, spec in (("B", 33, BASIC), ("A", 14, A)):
            if args.family and args.family != name:
                continue
            s = check(spec, k)
            low, high, _, _ = family(s, k)
            group = symmetries(s, low, high)
            orbit = {g[0] for g in group}
            assert orbit == set(BELLS if k == 14 else "123567")
            fix = [action(g) for g in group if g[0] == '1']
            assert len(fix) == (3 if k == 14 else 4)
            masks = list(omit_five(fix))
            assert len(masks) == (47502 if k == 14 else 35672)
            tasks[10*k+1] = len(masks)
            emit(stream, 10*k+1, s, low, high, masks)
            if k == 33:
                tasks[334] = 1
                emit(stream, 334, s, low, high, [0])
        print(0, file=stream)
        stream.seek(0)
        with Popen([args.solver.resolve()], stdin=stream, stdout=PIPE, text=True) as p:
            for label, total in tasks.items():
                while True:
                    row = p.stdout.readline().split()
                    assert row and int(row[1]) == label, (label, row)
                    if row[0] == "progress":
                        print("Pattern", label//10, "bell", label % 10, "checked", row[2], "of", total,
                              flush=True)
                        continue
                    assert row[0] == "complete" and int(row[2]) == total
                    print("Pattern", label//10, "bell", label % 10, "cases", total,
                          "branches", row[3], "propagation tests", row[4], flush=True)
                    break
            assert not p.stdout.read() and p.wait() == 0


if __name__ == "__main__":
    main()
