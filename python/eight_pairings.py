"""Check the classification and replay the exclusions in eight-pairings.md.

Only the optional --rerun uses the other ringing programs and python-sat.
The ordinary check starts from the six bell names and the results table.
"""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
from time import process_time

BELLS = '123456'
DATA = Path(__file__).resolve().parents[1] / 'data' / 'eight-pairings.tsv'
COLUMNS = ('length', 'bell', 'index', 'mask', 'weight', 'result', 'conflicts', 'cpu_seconds')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def pairing(word):
    return tuple(sorted(''.join(sorted(word[i:i+2])) for i in (0, 2, 4)))


def even(word):
    return sum(a > b for i, a in enumerate(word) for b in word[i+1:]) % 2 == 0


def mask(t):
    return sum(1 << i for i in t)


def multiplicities(t):
    return Counter(pair for i in t for pair in MATCH[i])


def selections(k):
    return [t for t in combinations(range(15), k) if len(multiplicities(t)) == 15]


MATCH = sorted({pairing(''.join(p)) for p in permutations(BELLS)})
FIVE = [frozenset(t) for t in selections(5)]
EIGHT = selections(8)
WREN = frozenset(MATCH.index(pairing(q)) for q in
                 ('152436', '251634', '561423', '351246', '451326'))
SHAPES = {(1, 2, 2, 2, 4, 5): 'A', (1, 1, 3, 3, 3, 5): 'B', (0, 2, 3, 3, 4, 4): 'C'}


def six_systems():
    check(len(MATCH) == 15 and len(FIVE) == 6 and WREN in FIVE, 'systems of five')
    dual = [tuple(j for j, f in enumerate(FIVE) if i in f) for i in range(15)]
    check(sorted(dual) == list(combinations(range(6), 2)), 'pairings as edges')
    triples = [tuple(i for i, m in enumerate(MATCH) if a+b in m)
               for a, b in combinations(BELLS, 2)]
    check(len(set(triples)) == 15, 'duplicate triple')
    for t in triples:
        check(sorted(j for i in t for j in dual[i]) == list(range(6)),
              'a pair of bells must match up the six systems')
    systems = set()
    for p in permutations(BELLS):
        centre, ring = p[0], p[1:]
        f = set()
        for j in range(5):
            word = (centre + ring[j] + ring[j-1] + ring[(j+1) % 5]
                    + ring[j-2] + ring[(j+2) % 5])
            f.add(MATCH.index(pairing(word)))
        systems.add(frozenset(f))
        if centre == '5' and ''.join(ring) == '12634':
            check(f == WREN, 'pentagon labels')
    check(systems == set(FIVE), 'pentagon construction')


def classify(t):
    d = multiplicities(t)
    check(len(d) == 15, 'all pairs needed')
    if 3 in d.values():
        return 'triple'
    check(Counter(d.values()) == {1: 6, 2: 9}, 'six single pairs')
    edges = sorted(p for p in d if d[p] == 1)
    check(Counter(''.join(edges)) == Counter(BELLS*2), 'two neighbours per bell')
    reached = {'1'}
    for _ in range(6):
        for p in edges:
            if reached.intersection(p):
                reached.update(p)
    sig = tuple(sorted(len(f.intersection(t)) for f in FIVE))
    check(sig in SHAPES and sig.count(0) + sig.count(5) == 1, 'system intersections')
    shape = SHAPES[sig]
    check(len(reached) == (3 if shape == 'B' else 6), 'wrong cycles')
    return shape


def orbits():
    """Representatives match the order and naming used in pairing_open.py."""
    maps = []
    for p in permutations(BELLS):
        if even(p):
            sub = str.maketrans(BELLS, ''.join(p))
            maps.append([MATCH.index(pairing(''.join(m).translate(sub))) for m in MATCH])
    check(len(maps) == 360, 'wrong action')
    unused = set(EIGHT)
    while unused:
        t = min(unused)
        orbit = {tuple(sorted(a[j] for j in t)) for a in maps}
        check(orbit <= unused, 'overlapping orbits')
        unused -= orbit
        best = max(orbit, key=lambda b: (len(WREN.intersection(b)), b))
        yield best, orbit


def row_check():
    """Check the number of forced rows at sixths directly on even rows."""
    by_suffix = defaultdict(set)
    for p in permutations(BELLS):
        row = ''.join(p[:5]) + '7' + p[5]
        if even(row):
            a, b, c, d, e, _, g = row
            by_suffix[row[3:]].add(MATCH.index(pairing(a+c+b+d+e+g)))
    check(len(by_suffix) == 120 and all(len(s) == 3 for s in by_suffix.values()),
          'three choices at each ordered back four')
    for t in EIGHT:
        shape = classify(t)
        if shape == 'triple':
            continue
        system, = [f for f in FIVE if f <= set(t) or f.isdisjoint(t)]
        choices = [s.intersection(t) for s in by_suffix.values()]
        check(Counter(map(len, choices)) == {1: 48, 2: 72}, 'row counts')
        fixed = Counter(next(iter(s)) for s in choices if len(s) == 1)
        groups = {'A': [8, 8, 8, 24], 'B': [16, 16, 16], 'C': [8, 8, 8, 8, 16]}
        check(sorted(fixed.values()) == groups[shape], 'groups of forced rows')
        check(all(bool(s & system) == (shape != 'C') for s in choices),
              'comparison with the rows of the system')


def required():
    """Return the exact labelled tests with some pair used three times."""
    six_systems()
    row_check()
    check(len(EIGHT) == 1380, 'all sets of eight')
    sizes = Counter()
    jobs = {}
    for t, orbit in orbits():
        shape, = {classify(u) for u in orbit}
        sizes[shape] += len(orbit)
        if shape == 'triple':
            jobs[5039, 7, EIGHT.index(t)] = mask(t), len(orbit)
        else:
            check(len(orbit) == {'A': 120, 'B': 60, 'C': 180}[shape], 'orbit size')
    check(sizes == {'triple': 1020, 'A': 120, 'B': 60, 'C': 180}, 'wrong distribution')
    check(len(jobs) == 6, 'six tests at 5039')
    for i, t in enumerate(EIGHT):
        if classify(t) == 'triple':
            for bell in range(1, 8):
                jobs[5002, bell, i] = mask(t), 1
    check(len(jobs) == 7146, 'number of cases')
    return jobs


def verify(path, jobs):
    waiting = jobs.copy()
    totals = Counter()
    with path.open(newline='') as f:
        reader = csv.reader(f, delimiter='\t')
        check(tuple(next(reader)) == COLUMNS, 'results header')
        for row in reader:
            check(len(row) == len(COLUMNS), 'unexpected fields')
            length, bell, i, bits, weight = map(int, row[:5])
            result, conflicts, seconds = row[5:]
            check(result == 'UNSAT' and int(conflicts) >= 0 and
                  math.isfinite(float(seconds)) and float(seconds) >= 0, row)
            key = length, bell, i
            check(key in waiting and waiting.pop(key) == (bits, weight),
                  ('unexpected or repeated case', row))
            totals[length] += weight
    check(not waiting, ('missing solver records', len(waiting)))
    print('5,039. Six negative tests cover', totals[5039], 'labelled sets for a specified bell.')
    print('5,002.', totals[5002], 'negative tests over all seven bells.')
    for shape in 'ABC':
        t = next(t for t in EIGHT if classify(t) == shape
                 and len(WREN.intersection(t)) == (0 if shape == 'C' else 5))
        d = multiplicities(t)
        print(shape, 'pairs occurring once', *sorted(x for x in d if d[x] == 1))
        print('  ', ' / '.join(' '.join(MATCH[i]) for i in sorted(t, key=lambda i: (i not in WREN, i))))
    print('All 360 remaining sets have 48 forced rows and 72 binary choices at sixths.')


def rerun(jobs, args):
    from pysat.solvers import Solver
    import pairing_open
    import pairing_sat
    import pairing_supports as original
    check(original.MATCH == MATCH and original.supports(8) == EIGHT, 'ordering')
    output = csv.writer(sys.stdout, delimiter='\t', lineterminator='\n')
    output.writerow(COLUMNS)
    for bell in sorted({b for k, b, _ in jobs if k == args.rerun}):
        if args.bell is not None and args.bell != bell:
            continue
        cases = sorted(i for k, b, i in jobs if (k, b) == (args.rerun, bell))
        if args.rerun == 5039:
            f, keys = pairing_open.problem()
        else:
            f, keys = pairing_sat.problem(bell-1)
        with Solver(name=args.solver, bootstrap_with=f.clauses) as sat:
            for i in cases:
                bits, weight = jobs[args.rerun, bell, i]
                choice = [v if bits >> j & 1 else -v for j, v in enumerate(keys)]
                start = process_time()
                before = sat.accum_stats()['conflicts']
                result = sat.solve(assumptions=choice)
                if result:
                    print('Inspect model', args.rerun, bell, i, sat.get_model(), file=sys.stderr)
                check(result is False, ('not excluded', args.rerun, bell, i))
                elapsed = round(process_time() - start, 6)
                conflicts = sat.accum_stats()['conflicts'] - before
                output.writerow((args.rerun, bell, i, bits, weight, 'UNSAT', conflicts, elapsed))
                sys.stdout.flush()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=DATA)
    parser.add_argument('--rerun', type=int, choices=(5002, 5039))
    parser.add_argument('--bell', type=int, choices=range(1, 8))
    parser.add_argument('--solver', default='cadical195')
    options = parser.parse_args()
    if options.bell is not None and options.rerun != 5002:
        parser.error('--bell is only for --rerun 5002')
    tests = required()
    if options.rerun:
        rerun(tests, options)
    else:
        verify(options.results, tests)
