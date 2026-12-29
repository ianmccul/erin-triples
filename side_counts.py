"""Which joint counts do the 67,743 divisions of the rows force?

Input is the pinned data and the file made by row_partitions.py --save.
Use side_counts.cpp for the first two passes. The final test (python-sat)
does not use any propagated domains. See row-partitions.md.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from io import StringIO
from itertools import combinations
from pathlib import Path
from subprocess import run
from time import monotonic

from boundary import JOINTS, P
from check_fields import counts
from check_parts import EVEN
from five_bells import joint_clauses
from half_joins import cut_rules, new_counts
from local_sign import TRIPLES
from long_repeat import F
from orbit_classes import Y, cover_clauses
from product_tests import WORDS
from row_partitions import SUFFIXES, partitions, setup
from two_blocks import setting, shorten


def inputs(case, records):
    """Number the rows consecutively at each suffix, in suffix order."""
    order = sorted(EVEN, key=lambda r: (r[3:], r))
    rows = {r: i for i, r in enumerate(order)}
    assert all(r[3:] == SUFFIXES[i//3] for r, i in rows.items())
    out = StringIO()
    print(sum(1 << w for w in WORDS), file=out)
    for joint in JOINTS:
        print(*(rows[u] for u in joint+tuple(P[r] for r in joint)), file=out)
    print(len(case.classes), file=out)
    for m in case.classes:
        starts, fixed = setting(case, m)
        _, slot = shorten(case, fixed)
        d = {r[3:]: r for r in starts}
        print(m, *(slot[d[s]] for s in SUFFIXES), *(rows[d[s]] for s in SUFFIXES),
              file=out)
    print(len(records), file=out)
    for i, (k, a, b, z, w, m, call, mask) in enumerate(records):
        print(i, m, mask, k, file=out)
    return out.getvalue()


def propagation(case, records, program):
    result = run([program.resolve()], input=inputs(case, records),
                 capture_output=True, check=True, text=True)
    return result.stdout


def remaining(records, text):
    first, last = Counter(), defaultdict(list)
    lines = iter(text.splitlines())
    for i in range(len(records)):
        for mode in range(3):
            j, m, before, after = map(int, next(lines).split())
            assert (i, mode) == (j, m) and 0 <= after <= before <= 840
            first[m] += bool(before)
            if after:
                last[m].append(i)
    assert next(lines, None) is None
    for m, name in enumerate(('Shorter', 'Longer', 'Balanced')):
        print(name, 'unsettled after propagation', first[m], 'after probing', len(last[m]))
    assert not last[0]
    return last


@cache
def base(arcs):
    if arcs:
        # In this encoding the suffix constraints occur last in cover_clauses.
        rules = list(cover_clauses(True))
        assert len(rules) == 8*2520+4*840
        return rules[:8*2520]
    # At positions 3,4,5 put the forbidden partners of 0,1,2, respectively.
    patterns = joint_clauses()
    clauses = []
    for c in JOINTS:
        vs = [Y[r] for r in c+tuple(F[r] for r in c)]
        assert all(F[r] == P[c[(i+2) % 3]] for i, r in enumerate(c))
        clauses.extend([-vs[i] if k else vs[i] for i, k in p] for p in patterns)
    return clauses


def formula(side, n, balanced, arcs):
    tests, top = new_counts(n)
    if arcs:
        # Move the count indicators past the 5,040 arc variables.
        hi = max(Y.values())
        tests = [[v+5040 if v > hi else v-5040 if v < -hi else v for v in line]
                 for line in tests]
        top += 5040
    q = base(arcs) + tests
    if balanced:
        # No exceptions allowed.
        flag = top+1
        q.append([-flag])
        q.extend(cut_rules(side, {t: flag for t in TRIPLES}, arcs))
    tri = defaultdict(list)
    for r, v in Y.items():
        tri[r[3:]].append(v)
    for s, bits in tri.items():
        if s in side and not balanced:
            q.extend([-v] for v in bits)
        else:
            q.append(bits)
            q.extend([-u, -v] for u, v in combinations(bits, 2))
    return q


def check(case, records, pending, args):
    from pysat.solvers import Solver
    total = counts(case.starts)
    for mode in args.modes:
        todo = [i for i in pending[mode] if records[i][0] >= args.minimum
                and i % args.slice[1] == args.slice[0]]
        todo.sort(key=lambda i: -records[i][0])
        print('Tests', mode, len(todo), flush=True)
        selection = [records[i] for i in todo]
        completed = 0
        for i, (line, side) in zip(todo, partitions(case, selection), strict=True):
            assert line == records[i]
            t = monotonic()
            if mode == 2:
                n = total
            else:
                starts, _ = setting(case, line[5])
                n = counts({r for r in starts if r[3:] not in side})
            q = formula(side, n, mode == 2, args.arcs)
            with Solver(name=args.solver, bootstrap_with=q) as sat:
                result = sat.solve()
                if result:
                    selected = set(sat.get_model())
                    found = {r for r, v in Y.items() if v in selected}
                    assert counts(found) != n
                    print('Candidate', i, mode, *sorted(found), flush=True)
                    raise RuntimeError('Examine the different counts')
                assert result is False
            completed += 1
            print('UNSAT', mode, i, line[0], round(monotonic()-t, 3), flush=True)
        assert completed == len(todo)
        print('Verified', mode, completed, 'minimum', args.minimum, 'slice', *args.slice)


def main():
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    p.add_argument('records', type=Path)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--program', type=Path, help='Executable compiled from side_counts.cpp')
    g.add_argument('--resume', type=Path, help='Reuse an earlier --save on the same records')
    p.add_argument('--save', type=Path, help='Save the output of the propagation pass')
    p.add_argument('--propagation-only', action='store_true')
    p.add_argument('--minimum', type=int, default=168, help='Shorter length in sixes')
    p.add_argument('--slice', type=int, nargs=2, default=(0, 1), metavar=('INDEX', 'MOD'))
    p.add_argument('--modes', nargs='+', type=int, choices=(1, 2), default=[1, 2])
    p.add_argument('--solver', default='cadical195')
    p.add_argument('--arcs', action='store_true', help='Use individual calls in the SAT test')
    args = p.parse_args()
    assert 0 <= args.slice[0] < args.slice[1] and 0 <= args.minimum <= 420
    case = setup(args.data)
    records = [tuple(map(int, l.split())) for l in args.records.read_text().splitlines()]
    assert len(records) == 67743
    text = (propagation(case, records, args.program) if args.program
            else args.resume.read_text())
    if args.save:
        args.save.write_text(text)
    pending = remaining(records, text)
    if not args.propagation_only:
        check(case, records, pending, args)


if __name__ == '__main__':
    main()
