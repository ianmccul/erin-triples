"""Which last rows are possible in 5,039 on Plain Bob Triples?

Checks every witness from the lead-end notation and all lower bounds.
Python 3.10 or later. No non-standard packages or downloaded data.
See plain-bob-ends.md. Use --end 1432657 to look up one calling.
"""
import argparse
from collections import Counter
from csv import DictReader
from heapq import heappop, heappush
from itertools import combinations, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
R = '1234567'
ALL = {''.join(s) for s in permutations(R)}
LEAD = sorted(r for r in ALL if r[0] == '1')
CALLS = dict(P='127', B='147', S='12347', C='123')
BODY = '7171717171717'


def places():
    """All changes with 1 made. Exclude no change and plain hunt back home."""
    for n in (1, 2):
        for starts in combinations(range(2, 7), n):
            swaps = {x for i in starts for x in (i, i+1)}
            if len(swaps) == 2*n:
                yield ''.join(c for c in R if int(c) not in swaps)


def swap(r, mark):
    a = list(r)
    i = 0
    while i < 7:
        if str(i+1) in mark:
            i += 1
        else:
            assert i+1 < 7 and str(i+2) not in mark
            a[i], a[i+1] = r[i+1], r[i]
            i += 2
    return ''.join(a)


OPTIONS = sorted(places())
STEP = {p: {r: swap(r, p) for r in (ALL if len(p) == 1 else LEAD)}
        for p in OPTIONS+['1', '7']}
FIRST_END = STEP['1'][R]
TARGETS = set(LEAD) - {R, FIRST_END}


def even(r):
    return sum(a > b for i, a in enumerate(r) for b in r[i+1:])%2 == 0


def ring(word, codes):
    assert len(word) == 359 and set(word) <= set(codes)
    rows = [R]
    for c in word+'!':
        for p in BODY:
            rows.append(STEP[p][rows[-1]])
        if c != '!':
            rows.append(STEP[codes[c]][rows[-1]])
    assert rows[13] == FIRST_END == '1325476'
    assert len(rows) == 5040 and set(rows) == ALL
    return rows[-1]


def lower(codes):
    """Alternate a plain with a lead end of our choice, carrying costs.

    From rounds the first edge is plain. The last is also plain. Walking
    from rounds to the other exposed vertex is necessary for ANY calling.
    Minimize the number of C calls first, then the number of S calls.
    """
    plain = STEP[codes['P']]
    d = {}
    waiting = [(0, 0, plain[R])]
    while waiting:
        c, s, x = heappop(waiting)
        if x in d:
            continue
        d[x] = (c, s)
        for mark, pn in codes.items():
            y = plain[STEP[pn][x]]
            if y not in d:
                heappush(waiting, (c+(mark == 'C'), s+(mark == 'S'), y))
    return d


def two_choices():
    """Classify all pairs of last changes after the 13 plain-hunt changes."""
    flags = {}
    for a, b in combinations(OPTIONS, 2):
        # At each of the 360 leads the first 13 changes take the lead
        # head to the row related by 1. All 720 rows must be accessible.
        pending = [R]
        seen = {R}
        for x in pending:
            for p in ('1', a, b):
                y = STEP[p][x]
                if y not in seen:
                    pending.append(y)
                    seen.add(y)
        if len(seen) < 720:
            continue
        possible = lower({'P': a, 'B': b})
        assert len(possible) <= 6 and set(possible) <= TARGETS
        flags[a, b] = set(possible)
    assert len(OPTIONS) == 11 and len(flags) == 8
    return flags


def records(name):
    with (HERE / 'data' / name).open(encoding='ascii') as f:
        yield from DictReader(f, delimiter='\t')


def check_two():
    allowed = two_choices()
    assert sum(map(len, allowed.values())) == 40
    for row in records('two-lead-ends.tsv'):
        a, b = row['A'], row['B']
        end = ring(row['Calling'], {'A': a, 'B': b})
        assert end == row['Finish']
        allowed[a, b].remove(end)
    assert not any(allowed.values())
    print('Two choices per lead, 55 pairs. Eight pairs give 40 possible finishes in total.')


def check_table():
    price = lower(CALLS)
    assert set(price) == set(LEAD)
    # Rounds and the end of lead one have already occurred.
    assert len(TARGETS) == 718
    words = {}
    for row in records('plain-bob-ends.tsv'):
        w = row['Calling']
        t = ring(w, CALLS)
        assert t == row['Finish'] and t in TARGETS and t not in words
        assert row['Parity'] == ('even' if even(t) else 'odd')
        assert row['Closes with'] == next((c for c, p in CALLS.items()
                                           if STEP[p][t] == R), '-')
        assert tuple(map(int, (row['123'], row['Singles']))) == price[t]
        assert (w.count('C'), w.count('S')) == price[t]
        assert w.count('S') == int(not even(t))
        assert w.count('B') == int(row['Bobs'])
        words[t] = w
    assert set(words) == TARGETS
    for choices, n in [('PB', 3), ('PBS', 6), ('PBC', 359), ('PBSC', 718)]:
        codes = {c: CALLS[c] for c in choices}
        candidates = set(lower(codes)) & TARGETS
        assert len(candidates) == n
        assert candidates == {t for t, w in words.items() if set(w) <= set(choices)}
        closing = {STEP[m][R] for m in codes.values()}
        assert closing <= candidates
        print(choices, 'ends', n, 'non-closing', len(candidates-closing))
    for odd, expected in enumerate(([3, 9, 27, 81, 108, 99, 32],
                                    [3, 9, 27, 80, 108, 99, 33])):
        hist = Counter(w.count('C') for t, w in words.items() if int(not even(t)) == odd)
        assert hist == dict(enumerate(expected))
        print('odd' if odd else 'even', 'by minimum uses of 123', expected)
    return words


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--end', help='Look up a final row with 1 leading')
    args = ap.parse_args()
    if not __debug__:
        raise RuntimeError('Run without -O so that all checks are active.')
    for x in LEAD:
        y = x
        for p in BODY:
            y = STEP[p][y]
        assert y == STEP['1'][x]
    check_two()
    words = check_table()
    if args.end:
        if args.end not in words:
            ap.error('Expected a row with 1 leading, other than rounds and '+FIRST_END)
        w = words[args.end]
        print('Start', R, 'last row', args.end, 'lead ends', CALLS)
        for i in range(0, 359, 60):
            print(str(i+1).rjust(3), ' '.join(w[j:j+10] for j in range(i, i+60, 10)))


if __name__ == '__main__':
    main()
