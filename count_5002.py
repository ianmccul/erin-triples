"""Count all round 5,002s with the same rows and start counts as Weeks.

Uses check_393.py to find the two choices at each of nine groups
and the ten pairs of Q-sets. The C++ program works on just 60 starts.
"""
import argparse
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryFile

from check_393 import cheapest, options, read_table, reduction, route, structure, weeks


def emit(stream):
    first = route(weeks()[1])
    last = route(read_table()[1])
    base, pairs = reduction(first, last)
    groups = structure(first, last)
    sources = [r for p in pairs for j in p for r in sorted(base) if base[r][:4] == j]
    assert len(set(sources)) == len(sources) == 60
    index = {r: i for i, r in enumerate(sources)}
    def number(route_map):
        # The original calls and the printed minimum use opposite
        # settings on every exchange group.
        mask = 0
        for i, group in enumerate(groups):
            flag = group[0][1] in route_map
            assert all((b in route_map) == flag and (a in route_map) != flag
                       for a, b in group)
            mask += flag << i
        code = mask*3**10
        for i in range(10):
            def call(j):
                a = 6*i+3*j
                v, = {options(r).index(route_map[r]) for r in sources[a:a+3]}
                return v
            d = call(0)+2*call(1)
            assert 1 <= d <= 3
            code += (d-1)*3**i
        return code

    labels = number(first), number(last)
    # Store the change to the plain permutation for each exchange separately.
    remove, insert = [], []
    for pairs in groups:
        starts = set(base) - {a for a, b in pairs} | {b for a, b in pairs}
        other, cost = cheapest(starts)
        assert cost == 369
        remove.append(base.items() - other.items())
        insert.append(other.items() - base.items())
    assert len(set().union(*remove)) == len(set().union(*insert)) == 90

    for mask in range(512):
        edges = set(base.items())
        for i in range(9):
            if mask >> i & 1:
                edges -= remove[i]
                edges |= insert[i]
        g = dict(edges)
        assert len(g) == 834 and g.keys() == set(g.values()) and g.keys() >= index.keys()
        assert all(g[r] == base[r] for r in sources)
        arcs = []
        for call in (0, 1):
            seen = set()
            for r in sources:
                v = options(r)[call]
                while v not in index:
                    assert v not in seen
                    seen.add(v)
                    v = g[v]
                arcs.append(index[v])
            # A circuit avoiding all 60 sources could never be joined.
            if call == 0:
                fixed = len(seen) < 774
            else:
                assert fixed == (len(seen) < 774)
            assert sorted(arcs[60*call:]) == list(range(60))
        print(mask, int(fixed), *arcs, file=stream)
    return labels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("solver", type=Path, help="compiled count_5002.cpp")
    parser.add_argument("--links", action="store_true",
                        help="study paths between single circuits using one switch at a time")
    args = parser.parse_args()
    with TemporaryFile(mode="w+") as stream:
        first, last = emit(stream)
        cmd = [args.solver.resolve()]
        if args.links:
            cmd.extend(["--links", str(first), str(last)])
        stream.seek(0)
        result = subprocess.run(cmd, stdin=stream, text=True,
                                capture_output=True, check=True)
    hist, at_minimum = Counter(), 0
    for line in result.stdout.splitlines():
        if args.links and not line[0].isdigit():
            print(line)
            continue
        b, n = map(int, line.split())
        hist[b] += n
        if b == 393:
            at_minimum += n
    assert set(hist) == set(range(393, 475, 3))
    assert at_minimum == 40 and hist[468] == 400 and hist[423] == 176_306
    assert sum(hist.values()) == 2_670_882
    print("Bobs   Callings")
    for b in sorted(hist):
        print(f"{b:4}   {hist[b]:8,}")
    print("Total", f"{sum(hist.values()):,}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
