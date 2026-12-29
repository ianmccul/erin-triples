"""Ring each side of the 787 divisions into two equal blocks from scratch.

No start, joint count or call is prescribed in a side. See row-partitions.md.
"""
import argparse
from collections import Counter
from itertools import product
from long_repeat import play
from pathlib import Path

from boundary import B, JOINTS, P
from check_fields import counts
from check_kinds import SRC
from check_parts import BELLS, EVEN, ROWS
from local_sign import bob_complete
from near_blocks import ring
from product_tests import DOMAINS, SIXES, WORDS, enumerate_choices, options, propagate
from row_partitions import SUFFIXES, partitions, setup
from suffix_symmetry import action


def as_word(route):
    """Return the calling for a single round block, or None for several."""
    r = start = min(route)
    word = []
    while True:
        word.append('B' if route[r] == B[r] else 'P')
        r = route[r]
        if r == start:
            break
    if len(word) == len(route):
        return start, ''.join(word)


def routes(side):
    """Fix the suffixes alone. Return all ways of getting a single circuit."""
    d = DOMAINS.copy()
    chosen = []
    for j, chunk in enumerate(SIXES, 840):
        if chunk[0][3:] in side:
            chosen.append(j)
        else:
            # A fourth option, state 000, contributes no bit to any of the
            # three supports 001,010,100 used in propagation.
            d[j] = 8
    assert len(chosen) == len(side)
    assert propagate(d, set(range(840, 1680)))
    n = Counter()
    for c, domain in zip(JOINTS, d[:840], strict=True):
        k, = {(WORDS[i] & 7).bit_count() for i in options(domain)}
        if k:
            n[P[c[0]][:4]] = k
    full = sorted(q for q, k in n.items() if k == 3)
    changing = [j for j in chosen if d[j].bit_count() > 1]
    assert all(d[j].bit_count() == 2 for j in changing)
    settings = list(enumerate_choices(d, chosen))
    # Give each varying six the column of zeros and ones recording
    # departures from its first start. The four sixes in a switch have
    # identical columns. Check all combinations of switches occur.
    columns = Counter()
    for j in changing:
        first, = settings[0].intersection(SIXES[j-840])
        columns[tuple(int(first not in s) for s in settings)] += 1
    assert all(n == 4 and any(col) for col, n in columns.items())
    if columns:
        assert set(zip(*columns)) == set(product((0, 1), repeat=len(columns)))
    assert len(settings) == 2**len(columns)
    found = []
    for s in settings:
        assert {r[3:] for r in s} == side and counts(s) == n
        step = bob_complete(s)
        assert set(step.values()) == s
        assert all(step[r] == P[r] or step[r] == B[r] for r in s)
        for bits in product((0, 1), repeat=len(full)):
            for q, b in zip(full, bits):
                for r in SRC[q]:
                    step[r] = B[r] if b else P[r]
            word = as_word(step)
            if word:
                found.append(word)
    assert found and len(set(found)) == len(found)
    return n, sorted(found), (len(changing)//4, len(full))


def show(side, words):
    """Choose the least expensive word and list the ways to ring its rows."""
    best = min(words, key=lambda p: p[1].count('B'))
    r, w = best
    label = str.maketrans(r, BELLS)
    s = {k.translate(label) for k in side}
    assert r in EVEN
    sym = [g for g in sorted(ROWS) if
           all(action(g, k) not in s for k in s)]
    print('To the other half', *sym)
    assert len(sym) == 2
    a, ends = ring(BELLS, w)
    assert len(a) == 2520 and {e.start[3:] for e in ends} == s
    for g in sym:
        other = {u.translate(str.maketrans(BELLS, g)) for u in a}
        assert other == ROWS-a
    print('First word', BELLS, w.count('B'), w)
    for v, u in words:
        head = v.translate(label)
        b, steps = ring(head, u)
        assert b == a
        if any(e.start == BELLS for e in steps):
            i, = [j for j, e in enumerate(steps) if e.start == BELLS]
            head, u = BELLS, u[i:]+u[:i]
        print('Option', head, u.count('B'), u)


def check(case, records, example=False):
    cases = list(partitions(case, records, halves=True))
    assert len(cases) == 787
    hist, freedom, bobs, orders = Counter(), Counter(), Counter(), Counter()
    settings, groups = Counter(), Counter()
    ref = counts(case.starts)
    all_settings = paired = 0
    for i, (row, side) in enumerate(cases):
        if example and row[3] != 36:
            continue
        a, x, s = routes(side)
        b, y, t = routes(set(SUFFIXES)-side)
        assert a+b == ref
        assert len(x)*len(y) == row[3]
        hist[tuple(sorted([len(x), len(y)]))] += 1
        ways = [len({frozenset(play(r, w)[0]) for r, w in block}) for block in (x, y)]
        settings.update(ways)
        groups[ways[0]*ways[1]] += 1
        freedom[s] += 1
        freedom[t] += 1
        all_settings += 2**sum(s) + 2**sum(t)
        paired += 2**(sum(s)+sum(t))
        for (_, u), (_, v) in product(x, y):
            bobs[(u+v).count('B')] += 1
        orders[row[1:3]] += 1
        if row[3] == 36:
            assert len(x) == len(y) == 6
            print('Most choices', row, s, t)
            show(side, x)
        if not example and i % 100 == 99:
            print('Checked', i+1)
    if not example:
        assert sum(hist.values()) == 787 and hist[1, 1] == 362
        assert sum(a*b*f for (a, b), f in hist.items()) == 1938
        assert sum(row[4] for row, _ in cases) == 1809
        assert max(a*b for a, b in hist) == 36
        print('Sides by independent switches and full joints', sorted(freedom.items()))
        assert settings == {1: 1425, 2: 142, 3: 6, 4: 1}
        assert groups == {1: 660, 2: 103, 3: 1, 4: 20, 6: 1, 9: 2}
        assert (all_settings, paired) == (14736, 90532)
        print('Start sets per side', sorted(settings.items()))
        print('Ways by side', sorted(hist.items()))
        print('Orders', sorted(orders.items()))
        print('All routings', all_settings, 'paired', paired)
        print('Bobs', sorted(bobs.items()))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    p.add_argument('records', type=Path)
    p.add_argument('--example', action='store_true')
    args = p.parse_args()
    data = [tuple(map(int, line.split())) for line in args.records.read_text().splitlines()]
    check(setup(args.data), data, args.example)
