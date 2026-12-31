"""Hold the sixty common rows and allow all three turns on the other sixty.

Python 3.10+, standard library. No SAT solver is used. The 34 known
tables and the family of all single-mark rules are checked separately.
"""
import argparse
import csv
from collections import Counter, defaultdict, deque
from itertools import product
from operator import itemgetter
from pathlib import Path
from subprocess import run

from combined_marks import (ALL, BITS, COMMON, DATA, DST, FIVE, GROUP, NEXT, OPTIONS,
                            ORDER, OWNER, RULES, SIX, SRC, TOUCHED, even, forced,
                            pair, rows, turn)

HEADS = sorted(DST)
INDEX = {q: i for i, q in enumerate(HEADS)}
QUESTIONS = sorted(turn(y) for q in ORDER for y, z, _ in OPTIONS[q])
assert len(QUESTIONS) == len(set(QUESTIONS)) == 60
TURNS = {x: (x, turn(x), turn(turn(x))) for x in QUESTIONS}


def pairing(x):
    return ' '.join(sorted(pair(x[i], x[j]) for i, j in ((0, 2), (1, 3), (4, 6))))


def position(x, mark):
    if mark in SIX:
        return 'abcdeg'.index('abcdefg'[x.index(mark)])
    j, = [i for i, a in enumerate(x) if a != x[1] and pair(x[1], a) in mark.split()]
    return 'acdeg'.index('abcdefg'[j])


def choose(mark, rule):
    answers = [int(rule[position(x, mark)]) for x in QUESTIONS]
    return frozenset(COMMON | {TURNS[x][k] for x, k in zip(QUESTIONS, answers)})


def ring(start, word):
    # Use places, independently of the position permutations in combined_marks.
    def change(row, fixed):
        r = list(row)
        j = 0
        while j < 7:
            if str(j+1) in fixed:
                j += 1
            else:
                assert j+1 < 7 and str(j+2) not in fixed
                r[j], r[j+1] = r[j+1], r[j]
                j += 2
        return ''.join(r)

    assert word and set(word) <= {'P', 'B'}
    row = start
    for letter in word:
        x = row
        for place in ('3', '1', '3', '1', '3', '7' if letter == 'P' else '5'):
            yield row
            row = change(row, place)
        assert row == NEXT[x][letter == 'B']
    assert row == start


def examples():
    groups = defaultdict(list)
    with (DATA/'common-blocks.tsv').open() as f:
        header, *records = csv.reader(f, delimiter='\t')
    assert header == ['Table', 'Start', 'Calls']
    for k, start, word in records:
        groups[int(k)].extend(ring(start, word))
    assert set(groups) == {3, 5, 7, 27, 30, 31, 32}
    counts, parts = {}, defaultdict(set)
    for k, extent in sorted(groups.items()):
        assert sorted(extent) == ALL
        starts = extent[::6]
        first = frozenset(x for x in starts if x[5] == '7')
        assert COMMON <= first and len(first) == 120
        mark, rule = {3: ('5', '000000'), 5: ('5', '000000'), 7: ('5', '122212'),
                      27: (FIVE[0], '22111'), 30: (FIVE[0], '22111'),
                      31: (FIVE[0], '22012'), 32: (FIVE[0], '22002')}[k]
        assert first == choose(mark, rule)
        for t, _ in GROUP:
            renamed = [x.translate(t) for x in starts]
            n = Counter(x[:4] for x in renamed)
            vector = bytes(n[q] for q in HEADS)
            part = frozenset(x for x in renamed if x[5] == '7')
            assert COMMON <= part and len(part) == 120
            assert counts.setdefault(vector, (k, part)) == (k, part)
            parts[part].add(k)
    assert Counter(k for k, p in counts.values()) == {3: 1, 5: 6, 7: 6, 27: 5, 30: 5, 31: 5, 32: 5}
    assert len(counts) == 33 and len(parts) == 22
    assert Counter(tuple(sorted(k)) for k in parts.values()) == {
        (3, 5): 1, (7,): 6, (27, 30): 5, (31,): 5, (32,): 5}
    dist = Counter(pairing(x) for x in COMMON)
    assert len(dist) == 10 and set(dist.values()) == {6} and not set(FIVE) & set(dist)
    number = {p: len({pairing(x) for x in p}) for p in parts}
    assert Counter(number.values()) == {10: 11, 11: 5, 15: 6}
    assert {p for p in parts if number[p] == 10} == {frozenset(rows(z)) for z in BITS}
    print('Seven examples rung, giving 33 labelled tables and 22 lists.')
    return counts, parts


def tables():
    with (DATA/'first-four-counts.tsv').open() as f:
        header, *records = csv.reader(f, delimiter='\t')
    assert [q for q, *other in records] == HEADS and len(header) == 35
    columns = {int(k.split()[1]): bytes(int(z[j]) for z in records)
               for j, k in enumerate(header[1:], 1)}
    # Read every relabelling. Odd permutations include reversal of the cover.
    labels = {}
    for s in ALL:
        tr = str.maketrans('1234567', s)
        if even(s):
            read = itemgetter(*(INDEX[q.translate(tr)] for q in HEADS))
        else:
            read = itemgetter(*(INDEX[(b+a+d+c).translate(tr)] for a, b, c, d in HEADS))
        for k, col in columns.items():
            word = bytes(read(col))
            assert labels.setdefault(word, k) == k
    assert len(labels) == 8301
    return labels


def deduce(n):
    # Legal selections at each joint must have the specified count on each side.
    rules = list(RULES[:840])
    for k, (t, good) in zip(n, RULES[840:], strict=True):
        choices = tuple(m for m in good if m.bit_count() == 2*k)
        assert choices
        rules.append((t, choices))
    yes, no = set(COMMON), set()
    queue = deque(range(len(rules)))
    while queue:
        t, good = rules[queue.popleft()]
        a = sum(1 << i for i, x in enumerate(t) if x in yes)
        b = sum(1 << i for i, x in enumerate(t) if x in no)
        opts = [z for z in good if z & a == a and not z & b]
        if not opts:
            return None
        for i, x in enumerate(t):
            if x in yes or x in no:
                continue
            if all(z >> i & 1 for z in opts):
                yes.add(x)
            elif not any(z >> i & 1 for z in opts):
                no.add(x)
            else:
                continue
            queue.extend(TOUCHED[x])
    return frozenset(x for x in yes if x[5] == '7')


def known_tables(positive):
    locked = {x[3:] for x in COMMON}
    bounds = []
    for side in DST, SRC:
        for i, q in enumerate(HEADS):
            a = set(side[q])
            lo = len(a & COMMON)
            hi = 3 - sum(y[3:] in locked and y not in COMMON for y in a)
            if lo or hi < 3:
                bounds.append((i, lo, hi))
    assert Counter((a, b) for i, a, b in bounds) == {(1, 3): 120, (0, 2): 240}
    labels = tables()
    kept = {n: k for n, k in labels.items() if all(a <= n[i] <= b for i, a, b in bounds)}
    assert len(kept) == 113
    remaining = {}
    for n, k in kept.items():
        p = deduce(n)
        if p is not None:
            assert len(p) == 120
            remaining[n] = k, p
    assert remaining == positive
    print('8,301 labelled tables, 113 after the bounds, 33 after forced choices.')
    print('Every remaining table forces all 120 starts and has a complete example.')


def single_mark(positives, exe):
    # Try arbitrary ternary functions on six or five places.
    # Use a fixed mark in each family. Verify the full orbit under
    # relabelling and count the different lists before any testing.
    test = {}
    all_words = set()
    action = [[QUESTIONS.index(x.translate(t)) for x in QUESTIONS] for t, _ in GROUP]
    for marks, places in ((SIX, 6), (FIVE, 5)):
        for v in product('012', repeat=places):
            rule = ''.join(v)
            first = marks[0]
            word = ''.join(rule[position(x, first)] for x in QUESTIONS)
            orbit = {''.join(word[i] for i in g) for g in action}
            others = {''.join(rule[position(x, m)] for x in QUESTIONS) for m in marks}
            assert orbit == others
            if word in test:
                assert len(set(rule)) == 1 and len(orbit) == 1
                continue
            assert not orbit & all_words
            all_words.update(orbit)
            test[word] = first, rule, len(orbit)
    assert len(test) == 969 and len(all_words) == 5559
    hard, wins = [], set()
    counts, weighted = Counter(), Counter()
    for mark, rule, weight in test.values():
        p = choose(mark, rule)
        if p in positives:
            label = 'examples'
            for t, _ in GROUP:
                wins.add(frozenset(x.translate(t) for x in p))
        elif not forced(p):
            label = 'forced'
        else:
            label = 'search'
            hard.append(p)
        counts[label] += 1
        weighted[label] += weight
    assert wins == set(positives)
    assert counts == {'examples': 5, 'forced': 912, 'search': 52}
    assert weighted == {'examples': 22, 'forced': 5252, 'search': 285}
    print('Classes', dict(counts))
    print('Lists', dict(weighted))
    if exe is None:
        print('Supply --solver to repeat the exclusions in the last 52 cases.')
        return
    # The completion problem has no fixed count table or symmetry.
    lines = ['840 840 0', '']
    for t, good in RULES[840:]:
        lines.append(' '.join(map(str, [len(t), sum(1 << m for m in good), *[OWNER[x] for x in t]])))
    for p in hard:
        assert len(p) == len({x[3:] for x in p}) == 120
        lines.append('1 120 '+' '.join(map(str, sorted(OWNER[x] for x in p))))
    v = run([str(exe.resolve())], input=('\n'.join(lines)+'\n').encode(),
            capture_output=True, check=True)
    nodes, leaves, tasks = map(int, v.stderr.split())
    assert nodes >= 52 and leaves == tasks == 0 and not v.stdout
    print(f'All 52 further exclusions repeated in {nodes:,} nodes.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solver', type=Path, help='compiled start_symmetry.cpp with ERIN_ALL_SUFFIXES')
    p.add_argument('--examples', action='store_true', help='only ring the seven sets of blocks')
    a = p.parse_args()
    if not __debug__:
        p.error('Enable Python assertions')
    counts, parts = examples()
    if not a.examples:
        known_tables(counts)
        single_mark(parts, a.solver)


if __name__ == '__main__':
    main()
