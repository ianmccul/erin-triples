"""Check Wren's mod-3 scores and the 70 groups in Saddleton's proof.

Python 3.10+, standard library only. No access to email or the network.
All row checks are independent of the search. The last test checks the
published frequency table, not the generation of the 97 million words.
"""
from collections import Counter
from itertools import permutations
from pathlib import Path
import re

BASE = Path(__file__).resolve().parents[1]
R = '1234567'
ALL = {''.join(x) for x in permutations(R)}
LABELS = {''.join(p) for p in permutations(R, 4)}
VALUE = (3, 2, 4, 1, 0, 0, 0)
BOOK = {'3': 3, '1': 1, 'P': 7, 'B': 5}


def shift(x, c):
    place = BOOK[c] - 1
    y = list(x)
    for k in (*range(0, place, 2), *range(place+1, 7, 2)):
        y[k], y[k+1] = x[k+1], x[k]
    return ''.join(y)


def ring(x, pn):
    rows = [x]
    for c in pn:
        rows.append(shift(rows[-1], c))
    return rows


def s(x):
    """Number of the first bell in x, with the smallest numbered 0."""
    return -x.index(min(x)) % 3


def turns(x):
    return (x, x[1:]+x[0], x[2:]+x[0:2])


def term(defg):
    d, e, f, g = defg
    return s(d+f+g) - s(e+f+g)


def local_check():
    for body in ('31313', '13131', '313'):
        for x in ALL:
            a, b, c, d, e, f, g = x
            for call in 'PB':
                rows = ring(x, body+call)
                assert all(z[3:] == x[3:] for z in rows[:-1:2])
                y = rows[-1]
                assert y[-3:] == (g+d+f if call == 'P' else d+f+g)
                assert (s(y[-3:])-s(x[-3:])-term(x[3:])+(call == 'P')) % 3 == 0
                if body != '13131':
                    assert set(y[:4]) == set(a+b+c+e)
                    base = [-1, -1, -1, -1, 4, 0, 0]
                    if body == '313':
                        base[:3] = [-2, 1, -2]
                    assert [VALUE[y.index(k)]-VALUE[j] for j, k in enumerate(x)] == base
        print(body, 'checked both calls on all', len(ALL), 'rows')
    assert sum(map(term, LABELS)) == 0


def open_example(w):
    assert len(w) == 839 and set(w) == set('PB')
    n = w.count('B')
    rows = ring(R, '31313'+'31313'.join(w)+'31313')
    assert len(rows) == 5040 and set(rows) == ALL and rows[-1] == '2143765'
    trial = shift(rows[-1], 'P')
    assert trial == '1234675' and (s(trial[-3:])-s(R[-3:])) % 3 == n % 3 == 1
    starts = rows[::6]
    assert {x[3:] for x in starts} == LABELS
    assert starts[-1] == '2417356'
    cols = Counter(x[3]+x[5:] for x, c in zip(starts, w) if c == 'B')
    assert sum(cols.values()) == n
    groups = {min(turns(x[3]+x[5:])) for x in starts}
    assert len(groups) == 70
    for triple in groups:
        u, v, z = (cols[y] for y in turns(triple))
        assert u == z and v == u+(triple == '567')
    result = tuple(cols[y] for y in turns('567'))
    print(n, 'bobs, 69 equal triples. For 567, 675 and 756', result)
    return result


def verify_open():
    text = (BASE / 'callings' / 'erin-5039-callings.txt').read_text()
    entries = re.findall(r'(?m)^(\d+) bobs[^\n]+\n\n([PB \n]+-)', text)
    assert len(entries) == 4
    examples = {}
    for count, body in entries:
        w = ''.join(body.split())[:-1]
        assert w.count('B') == int(count)
        examples[int(count)] = open_example(w)
    assert examples == {394: (0, 1, 0), 424: (1, 2, 1), 391: (1, 2, 1), 406: (0, 1, 0)}


def closed_example(w):
    assert len(w) == 834 and set(w) == set('PB')
    rows = ring(R, '31313'.join(w)+'313')
    assert len(rows) == 5003 and rows[-1] == R and len(set(rows)) == 5002
    # Start the short group first, then the 833 entire sixes.
    starts = [rows[-4]]+rows[1:-4:6]
    labels = {x[3:] for x in starts}
    assert len(labels) == len(starts) == 834
    missing = sorted(LABELS-labels)
    assert missing == '1362 2456 3562 4276 5764 7162'.split()
    assert [term(x) % 3 for x in missing] == [2, 0, 0, 0, 0, 1]
    assert all('6' in x[-2:] for x in missing)
    trans = str.maketrans('16', '61')
    assert all(term(x.translate(trans)) == 0 for x in missing)
    assert w.count('B') % 3 == sum(map(term, missing)) % 3 == 0
    print('Round 5,002, bobs', w.count('B'), 'missing labels', *missing)


def verify_closed():
    text = (BASE / 'callings' / '5002-393.txt').read_text().strip().split('\n\n')[-1]
    w = ''.join(text.split())
    assert w.count('B') == 393
    closed_example(w)
    text = (BASE / 'callings' / '5002-sources-462.txt').read_text()
    u = ''.join(re.findall(r'(?m)^\s*\d+\s+[1-7]{7}\s+([PB]+)\s+', text))
    assert u.count('B') == 462
    closed_example(u)


def frequency():
    lines = (BASE / 'data' / '5039-twenty-counts.tsv').read_text().splitlines()
    data = [tuple(map(int, row.split())) for row in lines[1:-1]]
    assert [v[0] for v in data] == list(range(391, 479, 3))
    assert all(b % 3 == 1 and x+y+z == k and a+k == total > 0
               for b, a, x, y, z, k, total in data)
    sums = [sum(col) for col in zip(*data)][1:]
    assert sums == list(map(int, lines[-1].split()[1:]))
    assert sums[-1] == 97374548
    print('All', len(data), 'bob totals are 1 mod 3, covering', sums[-1], 'callings')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled.')
    local_check()
    verify_open()
    verify_closed()
    frequency()
