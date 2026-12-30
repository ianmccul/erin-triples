"""Andrew Johnson's 23087, its four blocks and a two-single variant.

Source for the column entries https://complib.org/composition/23087
Number the calling positions from 1, beginning with the change at rounds.
Run with Python 3.10+. See fifths.md.
"""
from collections import Counter
from fifths import BELLS, CALL, FOUR, ROWS, change, edges, end, even, ring, single, verify

# Expanded from the seven-six courses of one part. The fifth column
# is always plain. The only calls here are far calls.
BOBS = {2, 3, 7, 8, 9, 11, 15, 18, 21, 24, 25, 30, 31, 32, 34, 35, 36,
        38, 41, 42, 45, 48, 51, 55, 57, 58, 59, 63, 64, 66, 69, 72, 73,
        74, 76, 77, 78, 80, 81}
SINGLES = {28, 70, 84}
PART = ''.join('S' if j in SINGLES else 'B' if j in BOBS else 'P'
               for j in range(1, 85))
W = 'PPBBPBB BPBBBPB PPBBPPB PPBPPBP PPBPBBB PPPBBPB'.replace(' ', '')
HEADS = ['3152467', '3152476', '2315467', '2315476']


def link(r, z):
    return tuple(sorted((r, z)))


def johnson():
    """Replay the printed peal in the published bell names."""
    word = PART * 10
    assert Counter(word) == {'P': 420, 'B': 390, 'S': 30}
    # Rounds is immediately before the first calling position. Move one
    # change forward to start a whole six and ring the first call last.
    start = change(BELLS, CALL[word[0]])
    out = list(ring(start, word[1:]+word[:1]))
    assert {r for _, _, r, _, _ in out} == ROWS
    checkpoints = {k+1: r for k, j, r, p, z in out if j == 6}
    assert checkpoints[8] == '5273146' and checkpoints[85] == '3451276'
    assert checkpoints[841] == BELLS
    starts = {r for k, j, r, p, z in out if j in (1, 6) and even(r)}
    assert len(starts) == len({x[3:] for x in starts}) == 840
    singles, others = {}, set()
    for k, j, r, p, z in out:
        if j != 6:
            continue
        if p == '567':
            singles[k+1] = link(r, z)
        else:
            others.add((link(r, z), p))
    assert len(singles) == 30 and len(others) == 810
    return starts, singles, others


def main():
    assert len(W) == 42 and W.count('B') == 21
    starts, singles, others = johnson()
    blocks = [(h, W*5) for h in HEADS]
    assert verify('four 1260s', blocks, [1260]*4, 420, []) == starts

    # Find the 15 rectangles. A single connects either the two even
    # ends or the two odd ends. The two remaining sides are bobs.
    ordinary = {(link(r, z), p) for h, w in blocks
                for k, j, r, p, z in ring(h, w) if j == 6}
    assert len(ordinary) == 840 and others <= ordinary
    ix = {v: k for k, v in singles.items()}
    assert len(ix) == 30
    pairs, replacement = {}, set()
    for i, (r, s) in sorted(singles.items()):
        assert s == single(r) and even(r) == even(s)
        if even(r):
            continue
        x, y = change(r, '5'), change(s, '5')
        j = ix[link(x, y)]
        pairs[i] = j
        replacement.update(((link(r, x), '5'), (link(s, y), '5')))
    assert len(pairs) == 15 and pairs[840] == 420
    assert set(pairs) | set(pairs.values()) == singles.keys()
    assert replacement == ordinary - others
    print('Pairs of single numbers', sorted(pairs.items()))
    for i in (420, 840):
        print(i, *singles[i])

    # Retain one pair of singles in the printed peal. The two paths
    # traversed between them now have identical calls.
    half = (W*5)[:-1] + 'S'
    three = [(HEADS[0], 2*half)] + blocks[2:]
    assert verify('two singles', three, [2520, 1260, 1260], 418, ['476', '467']) == starts
    calls = {(link(r, z), p) for h, w in three for k, j, r, p, z in ring(h, w) if j == 6}
    assert {(edge, p) for edge, p in calls if p == '567'} == {
        (singles[420], '567'), (singles[840], '567')}
    assert others <= calls
    assert {item for item in calls if item[1] != '567'} <= ordinary
    assert next(z for k, j, r, p, z in ring(*three[0]) if (k, j) == (210, 6)) == HEADS[1]

    # Rename the first start to rounds. The entire four-block example
    # and the shorter description of the two singles agree row by row.
    tr = str.maketrans(HEADS[0], BELLS)
    assert [h.translate(tr) for h in HEADS] == ['1234567', '1234576', '4123567', '4123576']
    assert verify('from rounds', [(h.translate(tr), w) for h, w in three],
                  [2520, 1260, 1260], 418, ['576', '567']) == {r.translate(tr) for r in starts}

    # Compare with the X and Y example. No exchanges are needed to
    # compare the counts. Ten exchanges align the actual six starts.
    tr = str.maketrans(BELLS, '1673254')
    new = {r.translate(tr) for r in starts}
    old = set(map(end, edges(FOUR)))
    assert Counter(x[:4] for x in new) == Counter(x[:4] for x in old)
    assert len(old & new) == 800
    print('First-four counts agree. Common starts', len(old & new))
    return new


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    main()
