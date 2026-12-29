"""Ring the examples of reverse-runs.md and reverse-halves.md.

No census file needed. Use --show to print the expanded callings.
"""
import argparse
from pathlib import Path
from textwrap import wrap

from call_reflections import mul
from check_parts import BELLS, ROWS, SLOW, ring
from repeat_distance import notation, verify


def words():
    _, *parts = (Path(__file__).resolve().parents[1] / 'callings' / 'reverse-calls.txt').read_text().strip().split('\n\n')
    result = {}
    for part in parts:
        desc, *lines = part.splitlines()
        name, length, _, bobs, *_ = desc.split()
        w = ''.join(''.join(lines).split())
        assert name not in result and set(w) == {'B', 'P'}
        assert len(w) == int(length) and w.count('B') == int(bobs)
        result[name] = w
    assert set(result) == set('AQUCDE')
    return result


def pair(start, a, b):
    assert len(a) == len(b) == 420
    x, y = [list(ring(h, notation(w))) for h, w in ((BELLS, a), (start, b))]
    assert x[0] == x[-1] and y[0] == y[-1]
    assert set(x[:-1]+y[:-1]) == ROWS and len(x)+len(y) == 5042
    return x[:-1], y[:-1]


def backwards(x, y, g, offset):
    assert len(x) == len(y) == 2520
    assert all(mul(g, r) == y[(offset-i) % 2520] for i, r in enumerate(x))


def first(a):
    assert a[:6] == 'PBBPPP' and a[-1] == 'P'
    b = a[:5][::-1]+a[5:][::-1]
    assert b[5:]+b[:5] == a[::-1]
    x, y = pair('1234675', a, b)
    assert a.count('B') == b.count('B') == 207
    assert (x[-1], y[-1], y[30], y[35]) == ('2143657', '2143765', '1735462', '1374526')
    backwards(x, y, '1374526', 35)
    assert pair('1735462', a, a[::-1]) == (x, y[30:]+y[:30])
    # Exchange the destination of A's last plain and the blank.
    opened = a[:-1]+'B'+b[:-1]
    assert opened.count('B') == 415 and verify(opened, 839) == x+y
    assert opened[6:419] == opened[426:][::-1]
    assert (x+y).index('1234675') == 2520 and (x+y).index('1234756') == 1390
    assert opened[419:426] == 'BPPBBPP'
    assert all(mul('1374526', r) == s for r, s in zip(x[36:], y[36:][::-1], strict=True))
    print('Two reversed 2,520s, 207 bobs each. The open 5,039 has 415 bobs.')
    return b, opened


def quarters(q):
    a = q*2
    x, y = pair('1326547', a, a[::-1])
    assert q.count('B') == 105
    assert (x[1260], y[1260]) == ('1236745', '1324765')
    backwards(x, y, '1235674', 5)
    backwards(y, x, '1235674', 1265)
    for rows in (x, y):
        assert all(mul('1236745', r) == s
                   for r, s in zip(rows[:1260], rows[1260:], strict=True))
    print('Four quarters of 1,260. Two reversed 2,520s, 210 bobs each.')


def shorter(u):
    a = u+'PPBPPBPBPPBBPB'+u
    word = 'PPPBPBPPBBPB'+a+'BPBPBPPBPP'+a[::-1]
    assert len(a) == 406 and len(word) == 834 and word.count('B') == 417
    rows = verify(word, 834)
    assert rows[70] == '1265374' and rows[1330] == '1435672'
    assert all(mul('1462537', r) == s for r, s in
               zip(rows[70:1252], rows[1330:2512], strict=True))
    cycle = rows[:-1]*2
    assert all(mul('1346527', r) == s for r, s in
               zip(rows[72:2512], cycle[2566:5006][::-1], strict=True))
    print('Round 5,002, 417 bobs. 196 letters used four times.')
    return word


def mismatch(w, k):
    """The reflection sends i to k-1-i, counting i from zero."""
    n = 840 if len(w) == 839 else 834
    assert 0 <= k < n
    return [(i+1, j+1) for i, x in enumerate(w) for j in [(k-i-1) % n]
            if i < j < len(w) and x != w[j]]


def records(data, opened, small):
    for name, w, k, expected in [
        ('Open cut', data['D'], 839, 27),
        ('Short group', data['E'], 0, 68),
        ('Open circle', data['C'], 830, 3),
        ('Open circle', opened, 5, 3),
        ('Short circle', small, 12, 5),
    ]:
        verify(w, len(w))
        diff = mismatch(w, k)
        assert len(diff) == expected
        print(name, w.count('B'), 'bobs, mismatched pairs', len(diff),
              diff if expected < 10 else '')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--show', action='store_true')
    args = p.parse_args()
    d = words()
    a = d['A']
    b, opened = first(a)
    quarters(d['Q'])
    small = shorter(d['U'])
    records(d, opened, small)
    if args.show:
        for h, w, title in [
            (BELLS, a, 'First 2,520'),
            ('1234675', b, 'Second 2,520'),
            (BELLS, opened, 'Open 5,039. Finish with '+SLOW),
            (BELLS, small, 'Round 5,002. First P is 3.1.3.7'),
        ]:
            print('\n'+title, 'from', h)
            print(*wrap(w, 70), sep='\n')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
