"""Check the two multipart examples by Nigel J Newton directly from rows.

Use --rows DIR for previously downloaded 23769.json and 23770.json
from the public /composition/{id}/rows endpoint. Otherwise use HTTPS.
No calling parser or method library is needed. Keep assertions on.
"""
import argparse
import json
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
from urllib.request import urlopen

BELLS = '1234567'
ALL = {''.join(p) for p in permutations(BELLS)}
CASES = {23770: (5, '2345167', 160, 180), 23769: (7, '7123456', 231, 126)}


def change(row, places):
    a = list(row)
    j = 0
    while j < 7:
        if str(j+1) in places:
            j += 1
        else:
            assert j < 6 and str(j+2) not in places
            a[j], a[j+1] = a[j+1], a[j]
            j += 2
    return ''.join(a)


def odd(row):
    return sum(a > b for a, b in combinations(row, 2)) % 2


def labels(p, shift):
    table = {}
    a = '1'
    for j in range(p):
        assert a not in table
        table[a] = j
        a = a.translate(shift)
    assert a == '1' and all(x in table or x.translate(shift) == x for x in BELLS)
    return table


def mean(row, values):
    front = [values[x] for x in row[:4] if x in values]
    assert 2 <= len(front) <= 4
    return sum(front)*pow(len(front), -1, len(values)) % len(values)


def check(data):
    p, g, bobs, singles = CASES[data['id']]
    shift = str.maketrans(BELLS, g)
    values = labels(p, shift)
    raw = [r[0] for r in data['rows']]
    # Go, initial rounds, 5,040 changes. Start each six just AFTER its
    # preceding call, so the last six of the circle ends at the first call.
    assert raw[0] == raw[1] == raw[-1] == BELLS and len(raw) == 5042
    rows = raw[2:]
    assert set(rows) == ALL and len(rows) == 5040
    length = 5040//p
    assert all(r.translate(shift) == rows[(j+length) % 5040] for j, r in enumerate(rows))
    calls, signs, actual, oriented = [], [], [], []
    families = set()
    for j in range(0, len(rows), 6):
        start = r = rows[j]
        for i, pn in enumerate('31313', 1):
            r = change(r, pn)
            assert r == rows[j+i]
        end = rows[(j+6) % len(rows)]
        call, = [x for x in ('5', '7', '567') if change(r, x) == end]
        calls.append(call)
        assert odd(start) != odd(r)
        assert (odd(start) != odd(end)) == (call == '567')
        assert set(end[:4]) == set(start[:3]+start[4])
        if j < length:
            s = (r if odd(start) else start)[3:]
            for _ in range(p):
                assert s not in families
                families.add(s)
                s = s.translate(shift)
            d = (mean(end, values)-mean(start, values)) % p
            signs.append(odd(start))
            actual.append(d)
            oriented.append(-d % p if odd(start) else d)
    assert len(families) == 840
    assert calls == calls[:840//p]*p
    assert calls.count('5') == bobs and calls.count('567') == singles
    assert sum(oriented) % p == 0 and sum(actual) % p == 1
    print(data['id'], data['title'], p, 'exact parts of', length, 'changes')
    print('  one part', dict(Counter(calls[:840//p])), 'even / odd starts',
          len(signs)-sum(signs), sum(signs))
    for name, v in [('even entry for each six', oriented), ('actual entries', actual)]:
        print(' ', name, [v.count(i) for i in range(p)], 'sum mod', p, '=', sum(v) % p)


def main():
    if not __debug__:
        raise ValueError("Keep assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', type=Path)
    args = parser.parse_args()
    for idx in CASES:
        if args.rows:
            data = json.loads((args.rows / f'{idx}.json').read_bytes())
        else:
            with urlopen(f'https://api.complib.org/composition/{idx}/rows', timeout=40) as f:
                data = json.load(f)
        assert data['id'] == idx
        check(data)


if __name__ == '__main__':
    main()
