"""Can an extent follow a given division of the rows in just a few stretches?

See row-partitions.md. Python 3.10+ and python-sat, with assertions.
"""
import argparse
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
from time import monotonic

from boundary import JOINTS, P
from check_fields import counts
from local_sign import TRIPLES, cyclic
from orbit_classes import Y, cover_clauses
from product_tests import WORDS
from row_partitions import partitions, setup


def imbalance(word, mask):
    a = word & mask
    return (a & 7).bit_count() - (a >> 3).bit_count()


@cache
def restrictions(mask):
    """Forbid the minimal partial words which force an imbalance here."""
    allowed = [w for w in WORDS if imbalance(w, mask) == 0]
    clauses = []
    for h in range(1, 64):
        eliminated = {w & h for w in WORDS} - {w & h for w in allowed}
        for bits in sorted(eliminated):
            if all(any(((w ^ bits) & h) == 1 << i for w in allowed)
                   for i in range(6) if h >> i & 1):
                clauses.append(tuple(-i-1 if bits >> i & 1 else i+1
                                     for i in range(6) if h >> i & 1))
    def passed(w):
        return all(any((w >> (abs(x)-1) & 1) == (x > 0) for x in c) for c in clauses)
    assert [w for w in WORDS if passed(w)] == allowed
    return clauses


def new_counts(n):
    """Forbid the reference vector, allowing every other count vector."""
    out, differences, top = [], [], max(Y.values())
    for c in JOINTS:
        k = n[P[c[0]][:4]]
        bits = [Y[r] for r in c]
        if k in (0, 3):
            differences.extend(-v if k else v for v in bits)
        else:
            top += 1
            differences.append(top)
            for chosen in combinations(bits, k):
                out.append([-top, *(-v if v in chosen else v for v in bits)])
    return out + [differences], top


def direct(q, rows, side):
    # With |u| positive and |v| negative literals, the total number of
    # true literals must be |v|, so the number of false ones must be |u|.
    u = [Y[r] for r in rows[:3] if r[3:] in side]
    v = [-Y[r] for r in rows[3:] if r[3:] in side]
    for group in combinations(u+v, len(u)+1):
        yield [q, *group]
    for group in combinations(u+v, len(v)+1):
        yield [q, *(-x for x in group)]


def cut_rules(side, flags, alternate):
    for c in JOINTS:
        rows = c + tuple(P[r] for r in c)
        triple = cyclic(rows[3][4:])
        assert all(cyclic(r[3]+r[5:]) == triple for r in c)
        assert all(cyclic(r[4:]) == triple for r in rows[3:])
        q = flags[triple]
        mask = sum(1 << i for i, r in enumerate(rows) if r[3:] in side)
        if not mask or mask == 63:
            continue
        if alternate:
            yield from direct(q, rows, side)
        else:
            v = [Y[r] for r in rows]
            for cl in restrictions(mask):
                yield [q, *(v[abs(x)-1] * (1 if x > 0 else -1) for x in cl)]


def base(case, limit, alternate):
    from pysat.card import CardEnc, EncType
    n = counts(case.starts)
    wrong, top = new_counts(n)
    flags = {t: top+i+1 for i, t in enumerate(TRIPLES)}
    assert len(flags) == 70
    cap = CardEnc.atmost(list(flags.values()), limit, top_id=max(flags.values()),
                         encoding=EncType.seqcounter if alternate else EncType.totalizer)
    return list(cover_clauses(False)) + wrong + cap.clauses, flags


def check(case, data, args):
    from pysat.solvers import Solver
    base_clauses, flags = base(case, args.limit, args.alternate)
    start = monotonic()
    checked = 0
    for i, (row, side) in enumerate(partitions(case, data, True)):
        if i < args.start or i % args.slice[1] != args.slice[0]:
            continue
        # The supplied partition supports a pair of closed circuits.
        # The 12 incoming and 12 outgoing suffixes have fixed ownership.
        assert Counter(cyclic(s[1:]) for s in side) == Counter(
            cyclic(s[0]+s[2:]) for s in side)
        clauses = base_clauses + list(cut_rules(side, flags, args.alternate))
        t = monotonic()
        with Solver(name=args.solver, bootstrap_with=clauses) as sat:
            result = sat.solve()
            if result:
                model = set(sat.get_model())
                selected = {r for r in Y if Y[r] in model}
                n = counts(selected)
                assert n != counts(case.starts) and len({r[3:] for r in selected}) == 840
                a = Counter(P[r][:4] for r in selected if r[3:] in side)
                b = Counter(r[:4] for r in selected if r[3:] in side)
                keys = {cyclic(P[c[0]][4:]) for c in JOINTS if
                        a[P[c[0]][:4]] != b[P[c[0]][:4]]}
                assert len(keys) <= args.limit
                print('Candidate', i, row, sorted(keys), *sorted(selected), flush=True)
                raise ValueError('Found a different count vector. Check connectivity.')
            assert result is False
        checked += 1
        print('UNSAT', i, len(clauses), round(monotonic()-t, 3), flush=True)
    assert i+1 == 787
    assert checked == sum(j >= args.start for j in range(args.slice[0], 787, args.slice[1]))
    print('Verified', checked, 'partitions to', args.limit, 'exceptions in',
          round(monotonic()-start, 1), 'seconds')


def main():
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    p.add_argument('records', type=Path)
    p.add_argument('--limit', type=int, required=True)
    p.add_argument('--solver', default='cadical195')
    p.add_argument('--alternate', action='store_true')
    p.add_argument('--slice', type=int, nargs=2, default=(0, 1), metavar=('INDEX', 'MOD'))
    p.add_argument('--start', type=int, default=0, help='Resume at this zero-based index')
    args = p.parse_args()
    assert 0 <= args.start < 787
    assert 0 <= args.slice[0] < args.slice[1] <= 787
    assert 0 <= args.limit < 70
    table = [tuple(map(int, line.split())) for line in args.records.read_text().splitlines()]
    check(setup(args.data), table, args)


if __name__ == '__main__':
    main()
