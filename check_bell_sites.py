"""An independent last test of the 480 prescribed joint counts.

The input has one line per witness from bell_sites.py --save. Reconstruct
the 480 counts, then discard the colouring. The test on all 840 sixes
uses arcs computed directly by ringing, with no joint matching tables.
Requires python-sat. Run with assertions.
"""
import argparse
import lzma
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from operator import itemgetter

from bell_gap import read_witness
from check_parts import EVEN, SLOW, ring


def formula():
    # An even row is selected if and only if exactly one call enters
    # and exactly one call leaves it. Give each directed arc a variable.
    rows = {r: i for i, r in enumerate(sorted(EVEN), 1)}
    n = len(rows)
    clauses = []
    entry, exit_ = defaultdict(list), defaultdict(list)
    starts, prefixes = defaultdict(list), defaultdict(list)
    for r, v in rows.items():
        for call in '75':
            t = list(ring(r, SLOW + call))[-1]
            n += 1
            exit_[r].append(n)
            entry[t].append(n)
        starts[r[3:]].append(v)
        if '1' in r[:4]:
            prefixes[r[:4]].append(v)
    assert n == 7560 and len(starts) == 840 and len(prefixes) == 480
    for r, v in rows.items():
        for a, b in (entry[r], exit_[r]):
            clauses.extend([(-v, a, b), (v, -a), (v, -b), (-a, -b)])
    for s in starts.values():
        assert len(s) == 3
        clauses.append(tuple(s))
        clauses.extend((-a, -b) for a, b in combinations(s, 2))

    # One assumption per prefix. If k starts are required, rule out
    # any k+1 selected or 4-k unselected among the three neighbours.
    choice = {}
    for q, vs in prefixes.items():
        assert len(vs) == 3
        for k in range(4):
            n += 1
            choice[q, k] = n
            first = len(clauses)
            for s in combinations(vs, k+1):
                clauses.append((-n, *(-v for v in s)))
            for s in combinations(vs, 4-k):
                clauses.append((-n, *s))
            for flags in product((0, 1), repeat=3):
                true = {v if flag else -v for v, flag in zip(vs, flags)}
                true.add(n)
                holds = all(true.intersection(c) for c in clauses[first:])
                assert holds == (sum(flags) == k)
    return choice, clauses


def actions():
    names = [''.join(q) for q in permutations('1234567', 4) if '1' in q]
    assert len(names) == 480
    for p in permutations('234567'):
        tr = str.maketrans('234567', ''.join(p))
        reverse = sum(i > j for i, j in combinations(p, 2)) % 2
        def image(q):
            a, b, c, d = q
            return (b+a+d+c if reverse else q).translate(tr)
        yield itemgetter(*(image(q) for q in names))


def check(file, solver, orbits):
    from pysat.solvers import Solver
    choice, clauses = formula()
    totals = Counter()
    seen = defaultdict(set)
    maps = list(actions()) if orbits else []
    with Solver(name=solver, bootstrap_with=clauses) as sat, lzma.open(file, 'rt') as stream:
        for line in stream:
            t, witness = line.split(maxsplit=1)
            t = int(t)
            n = read_witness(witness, t)
            assumptions = [choice[q, k] for q, k in sorted(n.items())]
            assert len(assumptions) == 480
            if sat.solve(assumptions=assumptions) is not False:
                raise RuntimeError(('possible cover', t, witness))
            totals[2*t] += 1
            if maps:
                seen[2*t].add(min(bytes(f(n)) for f in maps))
    assert totals
    for w, total in sorted(totals.items()):
        extra = ('orbits', len(seen[w])) if maps else ()
        print('Weight', w, 'excluded', total, *extra)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('file', nargs='?', default='bell-witnesses.xz')
    p.add_argument('--solver', default='cadical195')
    p.add_argument('--orbits', action='store_true')
    args = p.parse_args()
    check(args.file, args.solver, args.orbits)
