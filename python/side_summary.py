"""Check the two length thresholds in notes/round-blocks/row-partitions.md.

Read the census, the independent propagation pass and one terminal solver
record for each required test. This checks coverage and totals. To repeat
the SAT calculations, use side_counts.py as described in the note.
"""
import argparse
import csv
import math
from collections import Counter
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Numbering in the solver reports starts at line zero of this exact file.
CENSUS = '3ed3739e5f63dfdcec7f3e8b220b2903e55e1a54c1e0a00b0d6d9a40d1b2c4a8'
# (minimum shorter length in sixes, left after propagation, after probing)
LIMITS = {'longer': (120, 1979, 440), 'balanced': (147, 5266, 1174)}


def check(test, reason):
    if not test:
        raise ValueError(reason)


def totals(part):
    return (len({r[0] for r in part}), len(part), sum(5040//r[2] for r in part),
            sum(r[4] for r in part), sum(r[3]*(5040//r[2]) for r in part))


def load_reports(path):
    with path.open(newline='') as f:
        reader = csv.reader(f, delimiter='\t')
        check(next(reader) == ['test', 'index', 'shorter_changes', 'result', 'seconds'],
              'unexpected results header')
        for kind, index, length, result, seconds in reader:
            check(kind in LIMITS and result == 'UNSAT', (kind, index, result))
            check(math.isfinite(float(seconds)) and float(seconds) >= 0, index)
            yield kind, int(index), int(length)


def verify(census, propagation, reports):
    raw = census.read_bytes()
    check(sha256(raw).hexdigest() == CENSUS, 'different census or record order')
    rows = [tuple(map(int, x.split())) for x in raw.splitlines()]
    check(totals(rows) == (312, 67743, 340930044, 1883065, 9489104352), 'census totals')
    required = set()
    counts = Counter()
    with propagation.open() as f:
        for i, row in enumerate(rows):
            for mode, name in enumerate(('shorter', 'longer', 'balanced')):
                j, m, a, b = map(int, next(f).split())
                check((j, m) == (i, mode) and 0 <= b <= a <= 840, (j, m))
                if name == 'shorter':
                    check(a == b == 0, ('undecided short side', i))
                elif row[0] >= LIMITS[name][0]:
                    counts[name, 'before'] += int(a > 0)
                    counts[name, 'after'] += int(b > 0)
                    if b:
                        required.add((name, i, 6*row[0]))
        check(next(f, None) is None, 'extra propagation records')
    for name, (_, before, after) in LIMITS.items():
        check((counts[name, 'before'], counts[name, 'after']) == (before, after), name)
    for record in load_reports(reports):
        check(record in required, ('unexpected or duplicate report', record))
        required.remove(record)
    check(not required, ('missing solver results', len(required)))
    print('All 67,743 short sides forced by propagation.')
    print('Test, minimum changes, solver results, splits, divisions, labelled divisions, pairs, labelled pairs')
    for name, (minimum, _, tests) in LIMITS.items():
        answer = totals([r for r in rows if r[0] >= minimum])
        print(name, minimum * 6, tests, *answer)
        expected = {'longer': (288, 67690, 340686864, 425401, 2143510992),
                    'balanced': (269, 67563, 340058376, 369745, 1863026424)}
        check(answer == expected[name], name)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('census', type=Path, help='row_partitions.py --save output')
    p.add_argument('propagation', type=Path, help='side_counts.py --save output')
    p.add_argument('--reports', type=Path, default=ROOT/'data'/'side-counts.tsv')
    args = p.parse_args()
    verify(args.census, args.propagation, args.reports)
