"""Recover all missing rows of a true bobs-only 5,002 of Erin Triples.

Count the bells in 4th, 5th and 6th places on every second row.
For even changes include rounds exactly once. For odd changes include
the first and penultimate rows after the start. Python 3.10+, no packages.
Use with --read, --marks, --example or --table. No options runs all tests.
"""
import argparse
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path

from back_calls import ALL, BELLS, CLASSES, TWO
from odd_places import EXAMPLES, OTHER_TWO, distance, example, possibilities

READINGS = frozenset(r[3:6] for r in ALL)
EVEN = frozenset(r for r in ALL if sum(a > b for a, b in combinations(r, 2)) % 2 == 0)
STROKES = ('even', 'odd')
FULL = (EVEN, ALL - EVEN)
SHORT = ('456', '547')


def reconstruct(marks, odd=False):
    """Turn six triples into 38 rows without consulting a candidate list."""
    if len(marks) != 6 or not marks <= READINGS:
        raise ValueError("Expected six different three-bell orders")
    head = {d: e for d, e, f in marks}
    sixth = {d: f for d, e, f in marks}
    if len(head) != 6 or head.keys() != set(head.values()):
        raise ValueError("The first and second columns must each omit the same bell")
    t, = set(BELLS)-head.keys()
    mixed = [x for x in '12' if x in head and head[x] in '4567' and head[head[x]] == x]
    if len(mixed) != 1 or t in '123':
        raise ValueError("No unique low and high pair")
    x, = mixed
    v = head[x]
    # The companions follow x -> u -> v -> k -> x. The common bell t
    # alternates between 6th and 7th place on these four arrows.
    high = set('4567')-{t, v}
    possible = {y for y in high if sixth[y] == v} if sixth[x] == t else {sixth[x]}
    if len(possible) != 1 or not possible <= high:
        raise ValueError("Cannot identify the companion at "+x)
    u, = possible
    k, = high-{u}
    companion = {**dict.fromkeys('123', x), x: u, u: v, v: k, k: x}
    rows = set(TWO if x == '2' else OTHER_TWO)
    for d, e, f in marks:
        if f != t and f != companion[d]:
            raise ValueError("Unexpected bell in sixth place at "+d)
        g = t if f != t else companion[d]
        label = e+d+g+f if odd else d+e+f+g
        if label not in CLASSES:
            raise ValueError("Repeated bell in "+label)
        rows.update(CLASSES[label])
    if len(rows) != 38:
        raise ValueError("The missing groups overlap")
    return frozenset(rows)


def deficit(rows, j):
    return Counter(r[3:6] for r in rows & FULL[j])


@cache
def tables(j):
    return {r: deficit(r, j) for r in possibilities()}


def exact(counts):
    tick = [w for w, n in counts.items() if n % 3]
    if len(tick) != 1 or tick[0] not in SHORT:
        raise ValueError("Cannot tell which set of changes was recorded")
    j = SHORT.index(tick[0])
    rows = reconstruct({w for w, n in counts.items() if n >= 3}, j)
    if deficit(rows, j) != counts:
        raise ValueError("The rows do not account for these readings")
    return rows, j


def decode(seq, stroke=None):
    freq = Counter(seq)
    if not freq.keys() <= READINGS:
        raise ValueError("Bad reading")
    counts = Counter({r: 12-freq[r] for r in READINGS if freq[r] != 12})
    if len(seq) == 2501 and min(counts.values(), default=0) > 0:
        try:
            rows, j = exact(counts)
        except ValueError:
            pass
        else:
            if (stroke is None or j == stroke) and rows in tables(j):
                return rows, j, 0
    if stroke is None:
        raise ValueError("No exact match. If the readings contain errors, specify --stroke")
    errors, rows = min(((distance(counts, v), r) for r, v in tables(stroke).items()),
                       key=lambda x: x[0])
    if errors >= 6:
        raise ValueError("Outside the correction guarantee. Check the input readings")
    return rows, stroke, errors


def readings(name, j):
    rows = example(name)
    # example() includes initial rounds and omits final rounds.
    return [r[3:6] for r in (rows[1:]+rows[:1])[1-j::2]]


def check_cases():
    both = set()
    supports = set()
    for j, stroke in enumerate(STROKES):
        full = Counter(r[3:6] for r in FULL[j])
        assert len(full) == 210 and set(full.values()) == {12}
        z = tables(j)
        sig = set()
        for rows, counts in z.items():
            assert sum(counts.values()) == 19 and set(counts.values()) <= {1, 3, 4}
            assert counts[SHORT[j]] in (1, 4)
            marks = frozenset(w for w, n in counts.items() if n >= 3)
            assert len(marks) == 6 and reconstruct(marks, j) == rows
            assert exact(counts) == (rows, j)
            sig.add(marks)
            supports.add(frozenset(counts))
        assert len(sig) == 368
        both.update(sig)
        hist = Counter(distance(a, b) for a, b in combinations(z.values(), 2))
        assert sum(hist.values()) == 67528 and min(hist) == 12
        print(stroke, len(sig), 'lists, minimum distance', min(hist),
              'pairs attaining it', hist[12], 'short triple frequency',
              sorted(Counter(12-v[SHORT[j]] for v in z.values()).items()))
        data = {}
        for i, k in combinations(range(7), 2):
            data[str(i+1)+str(k+1)] = len({
                tuple(sorted(r[i]+r[k] for r in rows & FULL[j])) for rows in z})
        assert max(data.values()) == 184
        print('Two places, best number distinguished', max(data.values()))
        for name in EXAMPLES:
            a = readings(name, j)
            answer = frozenset(ALL-set(example(name)))
            assert len(a) == 2501 and decode(a) == decode(a, j) == (answer, j, 0)
            assert decode(a[5:], j) == (answer, j, 5)
            changed = a.copy()
            changed[:2] = ['765', '123']
            rows, jj, score = decode(changed, j)
            assert rows == answer and jj == j and score <= 4
            print(name, ' '.join(sorted(k for k, v in Counter(a).items() if v < 10)))
    assert len(supports) == 736 and len(both) == 384
    print('Without knowing the stroke, six marks have', len(both),
          'patterns. Counting every shortage gives', len(supports))


def read_orders(path):
    result = []
    for no, raw in enumerate(path.read_text().splitlines(), 1):
        word = ''.join(raw.split())
        if not word:
            continue
        if word in ALL:
            word = word[3:6]
        if word not in READINGS:
            raise ValueError(f"Invalid order at line {no}")
        result.append(word)
    return result


def table():
    columns = {(k, n): Counter(readings(n, j)) for j, k in enumerate(STROKES) for n in EXAMPLES}
    print('Places 456', *(' '.join(pair) for pair in columns), sep='\t')
    for k in sorted(READINGS):
        print(k, *(t[k] for t in columns.values()), sep='\t')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--read', type=Path, help='2,501 rows or triples, one per line')
    mode.add_argument('--marks', type=Path, help='six triples with a tally below ten, one per line')
    mode.add_argument('--example', choices=EXAMPLES)
    mode.add_argument('--table', action='store_true')
    p.add_argument('--stroke', choices=STROKES,
                   help='defaults to even for --marks or --example, automatic for --read')
    a = p.parse_args()
    if not __debug__:
        p.error('Use Python without -O')
    j = STROKES.index(a.stroke) if a.stroke else 0
    if a.example:
        print(*readings(a.example, j), sep='\n')
        return
    if a.table:
        table()
        return
    if not (a.read or a.marks):
        check_cases()
        return
    try:
        if a.read:
            rows, j, score = decode(read_orders(a.read), j if a.stroke else None)
            print('Changes', STROKES[j], '   Total absolute correction to the tallies', score)
        else:
            marks = set(read_orders(a.marks))
            rows = reconstruct(marks, j)
            if rows not in tables(j) or marks != {w for w, n in deficit(rows, j).items() if n >= 3}:
                raise ValueError("No candidate list has these marks")
    except ValueError as err:
        p.error(str(err))
    print('Missing rows')
    print(*sorted(rows), sep='\n')


if __name__ == '__main__':
    main()
