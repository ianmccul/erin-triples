"""Check the three-block 5,040 and the shared starts for 312, 314, 316.

Python 3.10+, standard library. No catalogue or solver required.
Use --print for the full callings and --rows for a row-by-row TSV.
"""

import argparse
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

BELLS = '1234567'
ROWS = {''.join(p) for p in permutations(BELLS)}
CALL = dict(P='7', B='5', S='567')
X = 'BBBBPBBBPB BBPBP'.replace(' ', '')
Y = ('BBBPBBPPBP BBPPPBBBPB PPPBPPBPPB PPBBPPBPPP '
     'BPBBPPPBBB PBPPPBPPBP PBPPBBPBP').replace(' ', '')
FOUR = [('7524316', X*5), ('6415372', X*5),
        ('4531267', Y*5), ('5473162', Y*5)]

# Each entry describes a round block. Apply the 24 even renamings
# preserving the partition 14 | 23 | 56 | 7, then discard duplicates.
FIVE = [('1256734', 'B'*5), ('1245673', 'P'*7),
        ('1243765', 'BBPPPPP'*2), ('1425763', 'BBBBPPP'*3),
        ('1254376', 'BPBPPPPPP'*3)]


def even(r):
    return sum(a > b for a, b in combinations(r, 2)) % 2 == 0


def change(row, places):
    p = list(row)
    i = 0
    while i < 7:
        if str(i+1) in places:
            i += 1
        else:
            assert i+1 < 7 and str(i+2) not in places
            p[i], p[i+1] = p[i+1], p[i]
            i += 2
    return ''.join(p)


def end(x):
    """The row at the other end of the six containing this end."""
    a, b, c, d, e, f, g = x
    return a+c+b+e+d+g+f


def single(r):
    return change(r, '567')


def ring(head, word):
    """Yield the rows *before* each change. Omit the repeated closing row."""
    r = head
    for k, c in enumerate(word, 1):
        for j, p in enumerate(('3', '1', '3', '1', '3', CALL[c]), 1):
            before = r
            r = change(r, p)
            yield k, j, before, p, r
    assert r == head


def edges(blocks):
    """Read a set of P/B blocks as calls between pairs of six ends."""
    after = {}
    for head, word in blocks:
        for k, j, r, p, z in ring(head, word):
            if j == 6:
                assert not even(r) and even(z) and word[k-1] in 'PB'
                assert r not in after
                after[r] = z, word[k-1]
    assert len(after) == len({v for v, c in after.values()}) == 840
    assert set(map(end, after)) == {v for v, c in after.values()}
    return after


def verify(name, blocks, sizes, bobs, tails, output=None, show=False):
    seen = set()
    even_ends = set()
    singles = []
    count = Counter()
    for block, (head, word) in enumerate(blocks, 1):
        if show:
            print(head, word)
        count.update(word)
        for k, j, r, p, z in ring(head, word):
            assert r not in seen
            seen.add(r)
            if output:
                print(name, block, 6*(k-1)+j, k, j, r, p, z, sep='\t', file=output)
            if j == 1:
                start = r
            if j == 6:
                assert r == end(start) and even(r) != even(start)
                even_ends.add(start if even(start) else r)
                if p == '567':
                    singles.append(r[4:])
    assert seen == ROWS and len(even_ends) == 840
    assert len({r[3:] for r in even_ends}) == 840
    assert sorted(singles) == sorted(tails) and count['B'] == bobs
    assert count['P'] + count['S'] + bobs == 840
    actual = Counter(6*len(w) for _, w in blocks)
    if sizes is not None:
        assert actual == Counter(sizes), actual
    print(name, len(blocks), 'blocks,', bobs, 'bobs,',
          'singles', ' '.join(singles) or 'none', ' | ',
          ' + '.join(f'{n} x {s}' if n > 1 else str(s)
                     for s, n in sorted(actual.items(), reverse=True)))
    return even_ends


def cut(a, b, i, j):
    """Two bobs out, two singles in. Count calling positions from one."""
    (head, left), (other, right) = a, b
    assert left[i-1] == right[j-1] == 'B'
    before, after = [], []
    for r, w, pos in ((head, left, i), (other, right, j)):
        e, = [(x, y) for k, t, x, p, y in ring(r, w) if k == pos and t == 6]
        before.append(e[0])
        after.append(e[1])
    assert single(before[0]) == before[1] and single(after[0]) == after[1]
    backwards = (right[j:] + right[:j-1])[::-1]
    return head, left[:i-1] + 'S' + backwards + 'S' + left[i:]


def cuts(blocks):
    """Count every pair of bob cuts, whether or not it joins two blocks."""
    lookup = {r: (i, z) for i, (h, w) in enumerate(blocks)
              for k, j, r, p, z in ring(h, w) if p == '5'}
    pairs = Counter()
    for r, (i, t) in lookup.items():
        s = single(r)
        if r < s and s in lookup:
            j, u = lookup[s]
            assert single(t) == u
            pairs[tuple(sorted((i, j)))] += 1
    assert sum(pairs.values()) == 50
    assert {k: n for k, n in pairs.items() if k[0] != k[1]} == {(0, 1): 5, (2, 3): 5}
    return pairs



def take(word, first, count):
    """Count from one. Wrap from the last letter to the first."""
    return ''.join(word[(first-1+i) % len(word)] for i in range(count))


A = ('PB' + take(Y, 59, 76) + 'P' + take(Y, 51, 195) +
     'BB' + take(Y, 68, 42) + 'PP' + take(X, 3, 73))
C = 'BBBPPPBBPB BPBBPPPBBB PBPPPBP'.replace(' ', '')
LONG = [('3514267', A), ('6415372', A), ('1324765', C), ('1635274', C)]


def longest():
    assert len(A) == 393 and A.count('B') == 196
    assert len(C) == 27 and C.count('B') == 14
    tr = str.maketrans(BELLS, '1365472')
    for (x, u), (y, v) in (LONG[:2], LONG[2:]):
        assert x.translate(tr) == y and u == v
    def at(block, i):
        return next((r, z) for k, j, r, p, z in ring(*block)
                    if k == i and j == 6 and p == '5')
    assert at(LONG[1], 283) == at(FOUR[2], 5) == ('5417263', '4571236')
    assert at(LONG[0], 204) == at(FOUR[3], 37) == ('4571263', '5417236')
    return [cut(LONG[0], LONG[1], 204, 283)] + LONG[2:]


def generate():
    """Construct the 312-bob set without any files."""
    pairs = {'14', '23', '56'}
    group = [str.maketrans(BELLS, p) for p in sorted(ROWS)
             if even(p) and p[-1] == '7' and
             {''.join(sorted(p[int(i)-1] for i in t)) for t in pairs} == pairs]
    assert len(group) == 24
    result = []
    for (start, w), n in zip(FIVE, [24, 24, 12, 8, 8], strict=True):
        # Cyclically equal blocks have precisely the same calls.
        seen = set()
        for g in group:
            x = start.translate(g)
            key = frozenset((r, z) for k, j, r, p, z in ring(x, w) if j == 6)
            if key not in seen:
                seen.add(key)
                result.append((x, w))
        assert len(seen) == n
    return result


def altered(blocks, calls, leftover):
    """Retain all but two full Q-sets. Join like ends with singles."""
    fronts = ('1243', '2134')
    a = edges(blocks)
    new = {}

    def join(r, z, c):
        assert r not in new and z not in new and change(r, CALL[c]) == z
        new[r] = z, c
        new[z] = r, c

    for r, (z, c) in a.items():
        if r[:4] in fronts:
            assert c == 'P'
        else:
            join(r, z, c)
    assert len(new) == 2*(840-6)
    for q in fronts:
        for tail, c in zip(('675', '756'), calls, strict=True):
            r = q+tail
            assert r in a
            join(r, change(r, CALL[c]), c)
    for t in ('567', leftover):
        join(fronts[0]+t, fronts[1]+t, 'S')
    assert new.keys() == a.keys() | set(map(end, a))

    # Follow the calls in the direction met. The single may turn us round.
    starts = sorted(map(end, a))
    done = set()
    result = []
    for head in starts:
        r, w = head, ''
        while r not in done:
            assert end(r) not in done
            done.update((r, end(r)))
            r, c = new[end(r)]
            w += c
        if w:
            assert r == head
            result.append((head, w))
    assert len(done) == 1680
    return result


def main(output, show):
    if output:
        print('case\tblock\tchange\tsix\tposition\trow\tplaces\tafter', file=output)

    def check(*args):
        return verify(*args, output=output, show=show)

    old = check('four', FOUR, [450]*2 + [2070]*2, 420, [])
    cuts(FOUR)
    long = [cut(*FOUR[2:], 5, 37)] + FOUR[:2]
    short = [cut(*FOUR[:2], 14, 4)] + FOUR[2:]
    assert check('long', long, [4140, 450, 450], 418, ['263', '236']) == old
    assert check('short', short, [900, 2070, 2070], 418, ['127', '172']) == old
    old = check('two pairs', LONG, [2358]*2 + [162]*2, 420, [])
    assert check('4716', longest(), [4716, 162, 162], 418, ['263', '236']) == old
    blocks = generate()
    old = check('base', blocks, [30]*24+[42]*24+[84]*12+[126]*8+[162]*8, 312, [])
    for calls, t, n, b in [('PP', '657', 75, 312), ('BP', '765', 73, 314),
                           ('BB', '576', 71, 316)]:
        changed = altered(blocks, calls, t)
        assert len(changed) == n
        assert check(calls, changed, None, b, ['567', t]) == old


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--print', action='store_true', help='print all callings')
    ap.add_argument('--rows', type=Path, help='write every change to this file')
    args = ap.parse_args()
    if args.rows:
        with args.rows.open('w', encoding='utf-8') as out:
            main(out, args.print)
    else:
        main(None, args.print)
