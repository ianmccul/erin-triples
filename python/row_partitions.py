"""Count partitions of the rows. See row-partitions.md.

Use with the pinned kinds60.txt and the executable from row_partitions.cpp.
"""
import argparse
from collections import Counter
from functools import cache
from io import StringIO
from pathlib import Path
import subprocess

from check_kinds import read_kinds
from check_parts import EVEN, ROWS
from two_blocks import image, prepare, q_cycles, setting, shorten

SUFFIXES = sorted({r[3:] for r in EVEN})


def setup(data):
    return prepare({t[0][0]: t for t in read_kinds(data)})


def slots(case, m):
    starts, fixed = setting(case, m)
    steps, slot = shorten(case, fixed)
    counts = Counter(slot.values())
    assert all(counts[i] == k for line in steps for i, k, _ in line)
    assignment = {s[3:]: slot[s] for s in starts}
    assert len(assignment) == 840
    return steps, assignment


def inputs(case):
    buf = StringIO()
    for m, w in case.classes.items():
        steps, assignment = slots(case, m)
        print(m, w, file=buf)
        print(*(assignment[s] for s in SUFFIXES), file=buf)
        for line in steps:
            print(*(i for i, _, _ in line), file=buf)
        group = [q_cycles(case, g) for g, a in case.group.items() if image(m, a) == m]
        assert len(group)*w == 20
        print(len(group), file=buf)
        for cycles in group:
            print(len(cycles), *cycles, file=buf)
    return buf.getvalue()


def records(case, solver):
    s = subprocess.run([solver.resolve()], input=inputs(case), text=True,
                       capture_output=True, check=True)
    return [tuple(map(int, line.split())) for line in s.stdout.splitlines()]


def partitions(case, data, halves=False):
    @cache
    def one(m):
        return slots(case, m)[1]

    for line in data:
        n, a, b, choices, inequivalent, m, calls, selected = line
        if halves and n != 420:
            continue
        owner = one(m)
        side = frozenset(s for s in SUFFIXES if selected >> owner[s] & 1)
        if len(side) > 420:
            side = frozenset(SUFFIXES)-side
        assert len(side) == n
        yield line, side


def examples(case, data):
    """Identify the three five-part partitions and the two shortest splits."""
    from five_part_pairs import read
    from near_blocks import examples as earlier, ring
    from suffix_symmetry import action
    special = [r for r in data if r[0] == 30 or r[1] >= 4]
    actual = {r[0]: (r, s) for r, s in partitions(case, special)}
    assert len(actual) == len(special) == 5
    key = lambda w: frozenset(x.start[3:] for x in w)
    a = key(ring(*earlier()[0][1])[1])
    b = key(ring('1234756', 'PBPBBBBPPPBBBBPB'*2)[1])
    wanted = [a, b]
    for pair in read().values():
        head, word, _, _ = pair[0]
        wanted.append(key(ring(head, word*5)[1]))
    assert wanted[-1] == wanted[-2]
    assert list(map(len, wanted)) == [30, 32, 130, 210, 215, 215]
    for t in wanted[:-1]:
        r, side = actual[len(t)]
        perms = [g for g in sorted(ROWS) if all(action(g, s) in side for s in t)]
        assert len(perms) == r[1] == r[2]
        print('Matched', r[:5], 'through', perms[0])


def summary(data):
    assert len(data) == 67743 and sum(5040//r[2] for r in data) == 340_930_044
    assert sum(r[3] == 1 for r in data) == 21765
    assert len({r[0] for r in data}) == 312
    assert sum(r[0] == 420 for r in data) == 787
    assert max(r[3] for r in data) == 3992974
    for size, distinct, labelled in [(0, 1_883_065, 9_489_104_352),
                                      (30, 259_155, 1_305_921_960),
                                      (420, 1809, 8_835_120)]:
        part = [r for r in data if not size or r[0] == size]
        assert sum(r[4] for r in part) == distinct
        assert sum(r[3]*(5040//r[2]) for r in part) == labelled
        print(size or 'All', 'partitions', len(part), 'labelled',
              sum(5040//r[2] for r in part), 'ways', sum(r[3] for r in part))
        print('Symmetries', sorted(Counter(r[1:3] for r in part).items()))
        print('Most choices', max(part, key=lambda r: r[3]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    p.add_argument('solver', type=Path)
    p.add_argument('--save', type=Path)
    args = p.parse_args()
    case = setup(args.data)
    result = records(case, args.solver)
    summary(result)
    examples(case, result)
    if args.save:
        args.save.write_text(''.join(' '.join(map(str, r))+'\n' for r in result))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
