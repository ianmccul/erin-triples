"""Check all the positive examples in notes/starts/orbit-sections.md.

Only a repeat of the searches checks completeness. This program checks
the 70 choices for each example against the rules of Erin, the action
on joint counts, and the two previous catalogues.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path

from check_kinds import BELLS
from near_actions import (WEEKS, binary, change, image, inverse, known, move,
                          repair, selected, site, verify, word)
from parity_groups import classes, conjugates
from parity_symmetry import action, labelled, normalizer
from start_symmetry import group

TABLE = Path(__file__).resolve().parents[1] / 'data' / 'six-marks.tsv'
HEADER = 'Group\tLength\tGenerators\tShort start\t70 cube choices'
FULL = (11, 13, 0, 0, 75, 0, 0, 0)
SHORT = (35, 23, 0, 0, 75, 0, 0, 0)


def read():
    heading, *body = TABLE.read_text().splitlines()
    assert heading == HEADER
    for line in body:
        key, length, gens, start, choices = line.split('\t')
        yield int(key), int(length), gens.split(), start, list(map(int, choices.split()))


def from_logs(inputs, folder):
    """Export just the positive records of the six fixed-bell cases."""
    jobs = [s.split() for s in (inputs/'jobs').read_text().splitlines()]
    gens = {}
    for i, name, k, d, *g in jobs:
        assert name == 'W' and int(k) in (74, 75, 76, 77, 78, 81)
        gens.setdefault(int(k), g)
    for path in folder.glob('*.done'):
        for line in path.read_text().splitlines():
            op, i, number, *w = line.split()
            if op == 'full':
                yield int(i), 5040, gens[int(i)], '-', list(map(int, w))
            elif op == 'hit':
                n, name, k, d, *g = jobs[int(i)]
                assert n == i
                yield int(k), 5002, g, site(WEEKS)[int(w[0])], list(map(int, w[1:]))
            else:
                assert op == 'result'


def export(records):
    print(HEADER)
    for k, length, gens, start, choices in sorted(records):
        print(k, length, ' '.join(gens), start, ' '.join(map(str, choices)), sep='\t')


def check(data, records):
    groups = {i: g for i, (n, size, g) in enumerate(classes()) if n == 6}
    assert list(groups) == list(range(74, 82))
    conjugacy = {k: conjugates(group(g)) for k, g in groups.items()}
    standard = labelled(str(data))
    sample = known()
    fixed = defaultdict(set)
    short = defaultdict(set)
    reps = Counter()
    for k, length, g, start, code in records:
        h = group(g)
        assert h in conjugacy[k]
        if length == 5040:
            assert g == groups[k] and start == '-'
            counts = verify(5040, (), code)
            p = bytes(v & 1 for v in counts)
            assert standard[p][0] == counts
            assert all(all(p[i] == p[j] for i, j in enumerate(action(t))) for t in g)
            images = {bytes(p[j] for j in action(t)) for t in normalizer(g, 6)}
            assert not fixed[k] & images
            fixed[k].update(images)
            reps[k] += 1
        else:
            assert length == 5002 and start in site(WEEKS)
            starts = selected(WEEKS, code)
            assert start in starts and len(starts) == 834
            tr = str.maketrans(start, BELLS)
            holes = image(WEEKS, inverse(start))
            n = verify(5002, holes, word({r.translate(tr) for r in starts}))
            v = binary(change(n, start))
            corrected = v ^ repair(WEEKS)
            assert all((v ^ move(t, v)).bit_count() <= 12 and
                       move(t, corrected) == corrected for t in g)
            pair = holes, n
            assert all(t in sample[pair] for t in g)
            assert (h, pair) not in short[k]
            short[k].add((h, pair))

    all_short = set()
    for k, g in groups.items():
        maps = [action(t) for t in g]
        expected = {p for p in standard
                    if all(p[i] == p[j] for a in maps for i, j in enumerate(a))}
        assert expected == fixed[k] and len(expected) == FULL[k-74]
        assert len(short[k]) == SHORT[k-74]
        all_short.update(p for h, p in short[k])
        print(k, *g, 'full representatives', reps[k], 'labelled tables', len(expected),
              'short hits', len(short[k]))
    assert sum(reps.values()) == 38 and len(all_short) == 21
    print('Different tables at 5,002 in this direction', len(all_short))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue', type=Path)
    p.add_argument('--compare', nargs=2, type=Path, metavar=('INPUTS', 'LIFTS'))
    args = p.parse_args()
    records = list(read())
    check(args.catalogue, records)
    if args.compare:
        assert sorted(from_logs(*args.compare)) == sorted(records)
        print('All positive records agree with the saved searches.')


if __name__ == '__main__':
    main()
