"""Exhaust face patterns supported on few of the 70 front cubes.

The first solver is face_support.cpp. With --solver add parity_search.cpp
to run all the resulting tests. No census data are needed.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from math import comb
from pathlib import Path
from subprocess import PIPE, run
from tempfile import TemporaryFile

from boundary_space import basis, kernel, reduce_by, solve
from check_balances import CUBES
from check_parity import ONES, binary, relabellings
from check_parts import BELLS, EVEN, ROWS
from face_parity import equations, move, solve_faces, space, write_header, write_test
from local_sign import cyclic

BASIC, FACES = equations(space()[1])
SPLIT = 6


def cube_action(g):
    t = str.maketrans(BELLS, g)
    return bytes(CUBES.index(cyclic((c if g in EVEN else c[::-1]).translate(t)))
                 for c in CUBES)


def face_value(x):
    return binary((x & a).bit_count() for a in FACES)


def description():
    """The 5040 actions and a parity check with 216 rows and 420 columns."""
    output = StringIO()
    actions = [cube_action(g) for g in sorted(ROWS)]
    assert len(set(actions)) == 5040
    for a in actions:
        print(*a, file=output)
    image = [face_value(w) for w in kernel(BASIC, 840)]
    dual = kernel(image, 420)
    assert len(dual) == 216
    for j in range(420):
        h = binary(v >> j for v in dual)
        print(*((h >> (64*i)) & ((1 << 64)-1) for i in range(4)), file=output)
    return output.getvalue()


def combine_runs(limit, parts, logs):
    result = {}
    counts, labels = Counter(), Counter()
    for part, log in enumerate(logs):
        hits, done = Counter(), set()
        for line in log.splitlines():
            kind, *data = line.split()
            k, h, *row = map(int, data)
            assert 1 <= k <= limit
            if kind == 'support':
                *s, hi, lo = row
                assert len(s) == k and s == sorted(set(s)) and 0 <= s[0] <= s[-1] < 70
                assert h > 0 and 5040 % h == 0
                v = (hi << 64) | lo
                assert 0 <= v < (1 << (6*k))
                groups = [(v >> (6*i)) & 63 for i in range(k)]
                assert all(groups)
                d = sum(z << (6*j) for z, j in zip(groups, s))
                hits[k] += 1
                if not part or k > SPLIT:
                    assert d not in result
                    result[d] = h, tuple(s)
                else:
                    assert result[d] == (h, tuple(s))
            else:
                assert kind == 'orbits' and k not in done
                done.add(k)
                n, t = row
                assert hits[k] == t
                if not part or k > SPLIT:
                    counts[k] += h
                    labels[k] += n
                else:
                    assert (counts[k], labels[k]) == (h, n)
        assert len(done) == limit
    assert part+1 == parts
    for k in range(1, limit+1):
        assert labels[k] == comb(70, k)
        print("Size", k, "support orbits", counts[k], "labelled", labels[k],
              "nonzero words on representatives", sum(len(s) == k for _, s in result.values()),
              flush=True)
    return result


def words(helper, limit, jobs):
    data = description()
    parts = 1 if jobs == 1 else 8*jobs

    def run_part(i):
        task = [helper.resolve(), str(limit), str(i), str(parts)]
        return run(task, input=data, text=True, stdout=PIPE, check=True).stdout

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return combine_runs(limit, parts, pool.map(run_part, range(parts)))


def lift(d):
    """Find one joint parity vector with these face sums, in homogeneous coordinates."""
    m = basis([a << 1 for a in BASIC] +
              [(a << 1) | (d >> j & 1) for j, a in enumerate(FACES)])
    assert 0 not in m
    y = solve(m, 1) >> 1
    assert all(not (y & a).bit_count() % 2 for a in BASIC) and face_value(y) == d
    return y


def tests(result):
    p = space()[3]
    group = {g: tr for g, (_, tr) in zip(sorted(ROWS), relabellings(), strict=True)}
    seen, labelled = set(), Counter()
    # Retain the case numbers of the first run through nine cubes.
    def order(d):
        s = result[d][1]
        return max(9, len(s)), s, d

    k = 100
    for d in sorted(result, key=order):
        h, s = result[d]
        y = lift(d)
        key = reduce_by(y, p)
        if key in seen:
            continue
        k += 1
        stabilizer = {}
        orbit = set()
        for name, g in group.items():
            x = reduce_by(move(y, g), p)
            orbit.add(x)
            if x == key:
                stabilizer[name] = g
        assert not seen & orbit
        seen.update(orbit)
        assert h % len(stabilizer) == 0 and len(stabilizer)*len(orbit) == 5040
        labelled[len(s)] += len(orbit)
        print("Test", k, "size", len(s), "orbit", len(orbit), "cubes",
              " ".join(f"{CUBES[j]}={d >> (6*j) & 63}" for j in s), flush=True)
        yield k, y ^ ONES, stabilizer
    print("Labelled face patterns by support size", dict(sorted(labelled.items())), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('helper', type=Path, help='compiled face_support.cpp')
    parser.add_argument('--limit', type=int, default=13, choices=range(1, 14))
    parser.add_argument('--jobs', type=int, default=1, help="threads for support enumeration")
    parser.add_argument('--solver', type=Path, help='compiled parity_search.cpp')
    parser.add_argument('--cases', type=int, nargs='+', help='run selected parity tests only')
    args = parser.parse_args()
    if not __debug__ or args.jobs < 1:
        parser.error("Keep assertions enabled and use at least one job.")
    candidates = words(args.helper, args.limit, args.jobs)
    cases = {k: (v, group) for k, v, group in tests(candidates)}
    if args.solver:
        keys = args.cases or list(cases)
        if not set(keys) <= cases.keys() or len(set(keys)) != len(keys):
            parser.error(f"Choose distinct numbers among {sorted(cases)}")
        with TemporaryFile(mode='w+') as f:
            write_header(f)
            for k in keys:
                write_test(f, k, *cases[k], {})
            print(0, file=f)
            solve_faces(f, args.solver, keys)


if __name__ == '__main__':
    main()
