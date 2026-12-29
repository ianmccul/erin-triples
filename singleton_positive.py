"""Verify that 84 required singleton plains force A or B. No example file.

Use --solver with a compiled copy of singleton_positive.cpp.
Optionally --upper-a with a compiled copy of singleton_support.cpp.
See singleton-sets.md.
"""

import argparse
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

from boundary import P
from boundary_weights import group
from break_sets import images
from check_fields import components, counts
from check_kinds import SRC
from heptagon import single_courses
from product_tests import A, BASIC, ROWS, check
from singleton_plains import write_joints
from singleton_sets import check_intervals, diagram, family, singleton_names

# In B the seven seeds generate all the names on the twelve courses.
SEEDS = {14: "1456 1465 1475 1476", 33: "1234 1247 1253 1276 1437 1532 4126"}
EXTRA = {"1354", "1347"}


def test_b(s, n):
    """The last two names test two specified arrows into point three."""
    groups = list(components(s))
    large = max(groups, key=len)
    assert len(large) == 163
    accepted = 0
    for delta in large:
        v = singleton_names(s ^ delta, n)
        arrows = diagram(v)
        assert ("1354" in v) == ((0, 3) in arrows)
        assert ("1347" in v) == ((1, 3) in arrows)
        if EXTRA <= v:
            accepted += 1
    for g in groups:
        if g != large:
            assert all(not EXTRA & (singleton_names(s ^ d, n) ^ singleton_names(s, n)) for d in g)
    assert accepted == 7
    print("Two extra names accept", accepted, "diagrams,", accepted * 4096, "start sets.")


def build(stream, kind, spec):
    s = check(spec, kind)
    n = counts(s)
    low, _, _, _ = family(s, kind)
    need = images(SEEDS[kind].split(), group(spec[0]))
    assert need <= low and len(need) == 84
    course_names = {P[r][:4] for c in single_courses(s) for r in c}
    if kind == 33:
        assert need == course_names
        test_b(s, n)
    else:
        assert need == low and len(course_names) == 21 and course_names < need

    print(kind, file=stream)
    for row in ROWS[:840]:
        q = P[row[0]][:4]
        print(n[q], int(q in need), file=stream)
    return s, need


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", required=True, type=Path, help="compiled singleton_positive.cpp")
    parser.add_argument("--upper-a", type=Path, help="also check the separate upper bound for A")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    with TemporaryFile(mode="w+") as stream:
        write_joints(stream)
        s, required = build(stream, 14, A)
        build(stream, 33, BASIC)
        print(0, file=stream)
        stream.seek(0)
        with Popen([args.solver.resolve()], stdin=stream, stdout=PIPE, text=True) as p:
            for k in (14, 33):
                fields = p.stdout.readline().split()
                assert fields[:3] == ["checked", str(k), "84"] and len(fields) == 7
                nodes, probes, settled, depth = map(int, fields[3:])
                assert nodes >= settled > 0
                print("Positive test", k, "nodes", nodes, "probes", probes,
                      "settled", settled, "depth", depth, flush=True)
            assert not p.stdout.read() and p.wait() == 0
    if args.upper_a:
        assert required < set(SRC)
        check_intervals(args.upper_a.resolve(), {14: s}, {14: (set(), required, None, None)})


if __name__ == "__main__":
    main()
