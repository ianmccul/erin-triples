"""Why a 417-call candidate for an open extent is disconnected.

Only the standard library is needed. See reverse-runs.md.
"""
from collections import Counter
from itertools import chain

from boundary import POS
from call_reflections import mul
from check_parts import BELLS, ROWS, SLOW, ring
from long_repeat import play
from repeat_distance import notation
from reverse_path import exclude, extract, formula
from reverse_runs import endpoints, flip

G = '6451372'
T = (G, 'FPB', 'PPB', '1236574')
WORD = 'BBPBBBBPBPPPBPBBPPPBBBPBPPPBPPBPPBPPBBPBPB'


def circuits():
    # Two orbits of ten blocks under reversal combined with G.
    heads = []
    for first in ('4573126', '2375614'):
        u = first
        for _ in range(5):
            heads.append(u)
            u = mul(G, mul(G, u))
        assert u == first
    assert len(set(heads)) == 10
    assert len(WORD) == 42 and WORD.count('B') == 21
    assert WORD[-3:] == 'BPB'
    assert len({WORD[i:]+WORD[:i] for i in range(42)}) == 42
    assert WORD[::-1] not in WORD*2
    visited = set()
    for start in heads:
        a = list(ring(start, notation(WORD)))
        other = flip(G, start)
        b = list(ring(other, notation(WORD[::-1])))
        assert len(a) == len(b) == 253 and a[0] == a[-1] and b[0] == b[-1]
        assert all(mul(G, a[i]) == b[(5-i) % 252] for i in range(252))
        visited.update(a[:-1]+b[:-1])
    assert visited == ROWS
    print('20 separate 252s, 21 bobs each,', len(visited), 'distinct rows')
    return heads


def cut(heads):
    w = WORD[:-3]
    s, q, _ = endpoints(T)
    g, x, y, r = T
    assert s == heads[0] and r == flip(g, s)
    a, end = play(s, w)
    assert end == BELLS
    b, end = play(q, w[::-1])
    assert end == r
    assert play(BELLS, 'BPB')[1] == s and play(r, 'BPB')[1] == q
    assert play(BELLS, x)[0][1] == play(r, 'BPB')[0][1]
    assert play(r, y)[0][1] == play(BELLS, 'BPB')[0][1]

    # Remove F from the resulting 84-step circuit. Check the 503 legal
    # changes on the two blocks, including the changed call at the join.
    entire = w+x+w[::-1]+y
    before, after = entire.split('F')
    start = play(BELLS, 'F')[1]
    rows = list(ring(start, notation(after+before)+SLOW))
    old = list(ring(s, notation(WORD)))+list(ring(r, notation(WORD[::-1])))
    assert len(rows) == len(set(rows)) == 504 and set(rows) == set(old)
    assert rows[-1] == list(ring(BELLS, SLOW))[-1]

    clauses, arcs, x = formula(T)
    parts = [(a, w)]+[(play(h, WORD)[0], WORD) for h in heads[1:]]
    selected = set(chain.from_iterable(p for p, _ in parts)) | {BELLS}
    assert len(selected) == 418
    model = {POS[u]+1 for u in selected}
    model.add(7561)
    model.update(x[u[3:]] for u in selected if x[u[3:]] > 0)
    model.update(2521+2*POS[u]+int(c == 'B') for p, v in parts for u, c in zip(p, v, strict=True))
    assert all(any((a > 0) == (abs(a) in model) for a in clause) for clause in clauses)
    path, extra = extract(T, arcs, model)
    assert path == w and Counter(map(len, extra)) == {42: 9}
    exclude(clauses, arcs, extra)
    assert all(not any((a > 0) == (abs(a) in model) for a in clause) for clause in clauses[-9:])
    print('The candidate has a path of', len(path), 'calls and nine 42-call circuits on each side.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    cut(circuits())
