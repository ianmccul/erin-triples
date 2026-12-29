"""Local counts on triples of bells, in Erin and Stedman.

Run without options to check the 425, the four open extents and the
examples in six-finishes.tsv. With --rows DIR also check Andrew
Johnson's Complib 66636 and 66793 against the downloaded rows.
See singles-mod3.md. Python 3.10+, standard library only.
"""
import argparse
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path
import re
import subprocess

HOME = Path(__file__).resolve().parents[1]
R = '1234567'
ROWS = {''.join(r) for r in permutations(R)}
TRIPLES = {''.join(r) for r in permutations(R, 3)}
GROUPS = [''.join(r) for r in combinations(R, 3)]
# Each operation gives the indices of the bells in the next row.
ACTION = {'1': '1325476', '3': '2135476', 'P': '2143657',
          'B': '2143576', 'S': '2143567'}


def step(r, c):
    return ''.join(r[int(i)-1] for i in ACTION[c])


def read_call(x, y):
    c, = (c for c in ACTION if step(x, c) == y)
    return c


def key(t):
    return ''.join(sorted(t))


def score(t):
    return -t.index(min(t)) % 3


def local_test():
    """Check the end pairs on each group of six rows in both directions."""
    labels = set()
    for r in ROWS:
        a, b, c, d, e, f, g = r
        for w in ['31313', '13131']:
            y = r
            for j, pn in enumerate(w):
                assert y[3:] == (d+e+f+g if j % 2 == 0 else e+d+g+f)
                y = step(y, pn)
            assert y[3:] == e+d+g+f
            if sum(i>j for i,j in combinations(r,2))%2 == 0:
                labels.add((d+e+f+g, e+d+g+f))
    assert len(labels) == 840
    for t in TRIPLES:
        x, y, z = t
        assert step('1234'+t, 'B')[-3:] == x+z+y
        assert step('1234'+t, 'P')[-3:] == y+x+z
        assert step('1234'+t, 'S')[-3:] == t
        assert (score(t)+score(x+z+y)) % 3 == 0
        assert (score(t)+score(y+x+z)) % 3 == 2
        assert (score(t)+score(t)) % 3 == -score(t) % 3


def inspect(rows, word, closed, verbose=False):
    """Start at a six boundary, include the closing row when present."""
    assert len(rows) == 5040+int(closed) and set(rows[:5040]) == ROWS
    assert len(word) == 839+int(closed) and set(word) <= set('PBS')
    if closed:
        assert rows[0] == rows[-1]
    endpairs = Counter()
    for i in range(0, 5040, 6):
        x, y = rows[i], rows[i+5]
        assert y[3:] == x[4]+x[3]+x[6]+x[5]
        endpairs.update((x[-3:], y[-3:]))
    assert endpairs == dict.fromkeys(TRIPLES, 8)

    b, p, s = Counter(), Counter(), Counter()
    singles = []
    for j, t in enumerate(word, 1):
        x, y = rows[6*j-1:6*j+1]
        assert step(x, t) == y and key(x[4:]) == key(y[4:])
        a = x[4:]
        if t == 'P':
            p[key(a), a[2]] += 1
        elif t == 'B':
            b[key(a), a[0]] += 1
        else:
            s[a] += 1
            singles.append((j, x, y))
    loose = Counter([rows[0][-3:], rows[-1][-3:]] if not closed else [])
    defects = {t: 2*s[t]+loose[t] for t in TRIPLES}
    for t in TRIPLES:
        x, y, z = t
        g = key(t)
        assert b[g, x]+p[g, z]+defects[t] == 8
        assert b[g, x]-b[g, y] == defects[y+x+z]-defects[t]
    sums = {}
    for g in GROUPS:
        x, y, z = g
        cyclic = [x+y+z, y+z+x, z+x+y]
        assert sum(defects[t]-defects[t[::-1]] for t in cyclic) == 0
        h = tuple(b[g, k] for k in g)
        sums[g] = h
        if closed:
            assert (sum(h)-sum(s[t]*(score(t)-1)
                               for t in cyclic+[t[::-1] for t in cyclic])) % 3 == 0
    assert sum(map(sum, sums.values())) == word.count('B')
    if not closed and len(singles) == 1:
        assert rows[0] == R and rows[-1][-3:] in ('567', '675', '756')
        assert singles[0][1][-3:] in ('576', '657', '765')
    if closed:
        contribution = 0
        for x,y,z in GROUPS:
            u = [t for t in (x+y+z, y+z+x, z+x+y) for j in range(s[t])]
            v = [t for t in (y+x+z, z+y+x, x+z+y) for j in range(s[t])]
            for a,bk in zip(u,v,strict=True):
                k, = [i+5 for i in range(3) if a[i] == bk[i]]
                contribution += {7:0, 5:1, 6:2}[k]
        assert (word.count('B')-contribution) % 3 == 0
    if closed and len(singles) == 2:
        u, v = (r[4:] for _, r, _ in singles)
        assert key(u) == key(v)
        place, = [i+5 for i in range(3) if u[i] == v[i]]
        assert word.count('B') % 3 == {7: 0, 5: 1, 6: 2}[place]
    if verbose:
        print('Bobs', word.count('B'), 'singles', singles, 'on 467', sums['467'])
    return singles, sums


def ring(w, closed=False, verbose=False):
    rows = [R]
    for c in w:
        for op in '31313'+c:
            rows.append(step(rows[-1], op))
    if not closed:
        for op in '31313':
            rows.append(step(rows[-1], op))
    singles, counts = inspect(rows, w, closed, verbose)
    return rows, singles, counts


def make_425():
    original = (HOME / 'callings' / 'erin-5039-callings.txt').read_text()
    words = {int(k): ''.join(txt.split())[:-1] for k, txt in
             re.findall(r'(?m)^(\d+) bobs[^\n]+\n\n([PB \n]+-)', original)}
    assert set(words) == {391, 394, 406, 424}
    for n, w in words.items():
        assert n == w.count('B')
        rows, ss, counts = ring(w)
        assert rows[-1] == '2143765' and not ss
        x, y, z = counts['567']
        assert y == x+1 == z+1
        # Count both cyclic orders. Wren's original question used one.
        assert (x,y,z) == ((3,4,3) if n in (391,424) else (1,2,1))
        cols = Counter(r[3]+r[5:] for r, op in zip(rows[::6], w) if op == 'B')
        forward = tuple(cols[t] for t in ('567', '675', '756'))
        reverse = tuple(cols[t] for t in ('576', '657', '765'))
        assert forward == ((1,2,1) if n in (391,424) else (0,1,0))
        assert len(set(reverse)) == 1
        assert tuple(a+b for a,b in zip(forward,reverse)) == (x,y,z)
        assert all(len(set(v)) == 1 for k,v in counts.items() if k != '567')
    w = words[424]
    # All ranges inclusive. Use letters 305..360, 303..1, 419..362,
    # 546..421, 839..702 and 548..700 in that order.
    t = ('P'+w[304:360]+'S'+w[:303][::-1]+'B'+w[361:419][::-1]+'B'+
         w[420:546][::-1]+'B'+w[701:839][::-1]+'S'+w[547:700])
    assert (t.count('B'), t.count('P'), t.count('S')) == (425,413,2)
    rows, ss, counts = ring(t, True, True)
    assert ss == [(58, '3152764', '1325764'), (687, '3152467', '1325467')]
    assert rows[2520] == '1236547' and counts['467'] == (3,5,3)
    return t


def public_rows(folder, k):
    data = json.loads((folder/f'{k}rows.json').read_text())
    assert data['id'] == k and data['methodid'] == (27985 if k == 66793 else 27984)
    rows = [x[0] for x in data['rows'][1:]]
    assert len(rows) == 5041 and rows[0] == rows[-1] == R
    pn = ''.join(read_call(x, y) for x,y in zip(rows, rows[1:]))
    offset = (next(i for i,t in enumerate(pn) if t in 'PBS')+1) % 6
    calls = pn[offset:]+pn[:offset]
    q = rows[offset:-1]+rows[:offset+1]
    bodies = [calls[i:i+5] for i in range(0, 5040, 6)]
    assert set(bodies) == ({'31313','13131'} if k == 66793 else {'31313'})
    if k == 66793:
        assert all(bodies[j] != bodies[j-1] for j in range(840))
    w = calls[5::6]
    ss, c = inspect(q, w, True, k in (66636,66793))
    if k in (23769,23770):
        assert (w.count('B'),len(ss)) == {23769:(231,126),23770:(160,180)}[k]
        print('Newton',k,'bobs', w.count('B'), 'singles', len(ss))
        return
    actual = [(j+1, rows[j][4:]) for j,t in enumerate(pn) if t == 'S']
    if k == 66636:
        assert actual == [(4843, '746'), (5035, '476')]
        assert w.count('B') == 393 and c['467'] == (2,2,2)
    else:
        assert actual == [(2517, '467'), (5037, '476')]
        assert w.count('B') == 508 and c['467'] == (0,2,2)


def listing(t):
    lines = ['5040 Erin Triples with 425 bobs and two singles', '',
             'Start from rounds at the beginning of a six.',
             'P = 3.1.3.1.3.7    B = 3.1.3.1.3.5    S = 3.1.3.1.3.567', '',
             'First    Letters in groups of ten'+' '*42+'Last row']
    a, _, _ = ring(t, True)
    for i in range(0, 840, 60):
        v = ' '.join(t[k:k+10] for k in range(i, i+60, 10))
        lines.append(f'{i+1:5}    {v}    {a[6*(i+60)]}')
    return '\n'.join(lines)+'\n'


def main():
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rows', type=Path)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--pdf', action='store_true')
    args = parser.parse_args()
    local_test()
    t = make_425()
    dest = HOME / 'callings' / '5040-425-two-singles.txt'
    if args.write:
        dest.write_text(listing(t), encoding='ascii')
    assert dest.read_text() == listing(t)
    if args.pdf:
        pdf = subprocess.check_output(['pdftotext','-layout',str(HOME / 'pdf' / 'singles-mod3.pdf'),'-'],
                                      encoding='utf8')
        groups = re.findall(r'(?m)^[ \t]*(\d+)[ \t]+([PBS ]{65})[ \t]*$',pdf)
        assert [int(k) for k, _ in groups] == list(range(1, 840, 60))
        assert ''.join(''.join(s.split()) for _,s in groups) == t
        print('All 840 letters in the PDF agree.')
    rows = (HOME / 'data' / 'six-finishes.tsv').read_text().splitlines()[1:]
    assert len(rows) == 28
    for line in rows:
        n, length, final, closer, b, s, w = line.split('\t')
        a, _, _ = ring(w, int(length) == 5040)
        assert a[-1] == final and w.count('B') == int(b) and w.count('S') == int(s)
    print('Checked all 28 callings in six-finishes.tsv.')
    if args.rows:
        for k in [66636,66793]:
            public_rows(args.rows, k)
        for k in [23769,23770]:
            if (args.rows/f'{k}rows.json').is_file():
                public_rows(args.rows, k)


if __name__ == '__main__':
    main()
