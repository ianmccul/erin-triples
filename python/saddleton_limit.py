"""How many moves of Saddleton's 10,080 can a round 5,002 keep?

The first check uses only the 30 old units and two gaps. It has no input
from the enumeration of omissions, possible designs or 5,002 callings.
See from-xy.md for the proof of completeness. Python 3.10+, no packages.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from saddleton_pair import (ALL, LINE, R, arrows, check_pentagon,
                            original, ring, ring_rule)
from saddleton_5002 import BRIDGES, WEEKS, enumerate_all
from different_5002 import ordered
from weeks_5002 import SHORT, weeks


HERE = Path(__file__).resolve().parents[1]
# In A the 4-row group starts at old position 2. In B it starts at 0.
# Anchor the special gap at its end in A and at its beginning in B.
ANCHOR = {'A': SHORT, 'B': R}
AT_POS = {'A': 2, 'B': 3}
RENAME = {'A': '1642357', 'B': '3517246'}
BRIDGE = {'A': BRIDGES, 'B': {R: '2143657', '6351724': '3615742'}}
# Sort the 10 joints along the line from H, then give the corresponding
# first four after the calling position, reading BOTH families in Weeks's direction.
ORDER = {'A': list(range(10)), 'B': [(7-i)%10 for i in range(10)]}
NEW = {'A': '1463 3421 2134 4162 6241 1236 3612 2643 4326 6314'.split(),
       'B': '4623 4261 6142 6413 1364 1632 3216 3124 2431 2346'.split()}
REV = str.maketrans(SHORT, R)


def exits(x):
    # These changes are involutions. The function works in either direction.
    return tuple(ring(x, pn)[1] for pn in '75')


def paths(graph, start, steps, sofar=()):
    if not steps:
        yield sofar+(start,)
    else:
        for t in graph[start]:
            yield from paths(graph, t, steps-1, sofar+(start,))


def tables(bodies, source):
    """Extend every joint to all 3 x 3 links, for the gap argument only."""
    phase = {}
    forward = {}
    heads = defaultdict(list)
    for b in bodies.values():
        assert len(b) >= 96 and len(b)%6 == 0
        phase.update({r: i%6 for i, r in enumerate(b)})
        forward.update({x: [y] for x, y in zip(b, b[1:])})
        heads[b[0][:4]].append(b[0])
    assert len(heads) == 10 and all(len(h) == 3 for h in heads.values())
    for b in bodies.values():
        choices = exits(b[-1])
        group = heads[choices[0][:4]]
        assert set(choices) < set(group)
        forward[b[-1]] = group
    back = defaultdict(list)
    for x, v in forward.items():
        for y in v:
            assert phase[y] == (phase[x]+1)%6
            back[y].append(x)
    assert set(phase) == set(forward) == set(back) == ALL
    assert all(phase[r] == (i-1)%6 for i, r in enumerate(source))
    for i in range(6):
        p = set()
        for r, j in phase.items():
            if i == j:
                s = r[3:] if i%2 == 1 else r[4]+r[3]+r[6]+r[5]
                p.add(s)
        assert len(p) == 840
    for tree in forward, back:
        assert Counter(map(len, tree.values())) == {1: 5010, 3: 30}
    # Every actual call at a unit end occurs in the original.
    old = arrows(source)
    assert all(old[b[-1], t] == 1 for b in bodies.values() for t in exits(b[-1]))
    return phase, forward, back


def classify(case, phase, forward, back):
    """Scan all 840 possible anchors, including ten equivalent names."""
    first, other = (back, forward) if case == 'A' else (forward, back)
    target_phase = 5 if case == 'A' else 0
    hits = {}
    count = Counter()
    for x in sorted(phase):
        if phase[x] != AT_POS[case]:
            continue
        count['anchors'] += 1
        for m in range(2, 39, 6):
            for a in paths(first, x, m+1):
                count['first'] += 1
                # If there is only one new move, or the gaps are bypassed
                # separately, this move must take a[0] to a[-1] or vice versa.
                if a[-1] in exits(x):
                    count['direct'] += 1
                for y in exits(x):
                    if phase[y] != target_phase:
                        continue
                    for b in paths(other, y, 39-m):
                        count['second'] += 1
                        if b[-1] not in exits(a[-1]):
                            continue
                        # The two missing stretches have their ends exchanged.
                        if case == 'A':
                            a1, b1 = a[::-1], b
                        else:
                            a1, b1 = a, b[::-1]
                        assert len(a1+b1) == len(set(a1+b1)) == 42
                        assert m == 26
                        p = str.maketrans(x, ANCHOR[case])
                        key = R.translate(p)
                        assert key not in hits
                        gaps = tuple(tuple(r.translate(p) for r in s)
                                     for s in (a1, b1))
                        u, v = gaps
                        assert {u[0]: v[-1], v[0]: u[-1]} == BRIDGE[case]
                        hits[key] = gaps
    print(case, 'anchors, first gaps, direct, second gaps, crossed',
          count['anchors'], count['first'], count['direct'], count['second'], len(hits))
    assert count == {'anchors': 840, 'first': 7560,
                     'second': 2730 if case == 'A' else 2290}
    assert len(hits) == 10 and len(set(hits.values())) == 1
    assert RENAME[case] in hits
    return hits


def links(case, bodies, source, hits):
    """Return the forced moves and the two legal alternatives at each joint."""
    p = str.maketrans(R, RENAME[case])
    old = arrows([r.translate(p) for r in source])
    for key in hits:
        q = str.maketrans(R, key)
        assert arrows([r.translate(q) for r in source]) == old
    fixed = {x: y for (x, y), n in old.items() if n == 2}
    lost = set()
    cuts = {'A': [('V', 6, 11), ('C', 0, 77)], 'B': [('C', 1, 9), ('V', 0, 209)]}
    for a, (t, index, offset) in zip(hits[RENAME[case]], cuts[case]):
        unit = bodies[LINE[ORDER[case][index]], t]
        assert tuple(x.translate(p) for x in unit[offset:offset+len(a)]) == a
        assert all(fixed[x] == y for x, y in zip(a, a[1:]))
        lost.update(a[1:-1])
        print(case, 'gap', len(a)-2, a[0], 'to', a[-1])
    assert len(lost) == 38
    fixed = {x: y for x, y in fixed.items() if x not in lost} | BRIDGE[case]
    assert len(fixed) == 4972 and len(set(fixed.values())) == 4972
    assert sum(exits(x)[1] == y for x, y in fixed.items()) == 447
    ends = ALL - lost - set(fixed)
    heads = ALL - lost - set(fixed.values())
    assert len(ends) == len(heads) == 30
    branches = []
    for i in ORDER[case]:
        targets = {bodies[LINE[i], t][0].translate(p) for t in 'CUV'}
        group = {x for x in ends if exits(x)[0] in targets}
        assert len(group) == 3 and group == {x for x in ends if exits(x)[1] in targets}
        assert targets <= heads
        options = []
        for choices in product((0, 1), repeat=3):
            d = {x: exits(x)[t] for x, t in zip(sorted(group), choices)}
            if set(d.values()) == targets:
                assert len(set(choices)) == 1
                assert all(old[e] == 1 for e in d.items())
                options.append(d)
        assert len(options) == 2
        j = len(branches)
        for d in options:
            actual = set(d.values()) if case == 'A' else {r.translate(REV) for r in d}
            assert {x[:4] for x in actual} == {NEW[case][j]}
        branches.append(options)
    return fixed, branches, old


def circuit(case, bits, fixed, branches, old):
    g = fixed.copy()
    for t, d in zip(bits, branches):
        g.update(d[t])
    assert len(g) == 5002
    # A single orbit containing all 5,002 rows is necessary and sufficient.
    x = R
    for i in range(1, 5003):
        x = g[x]
        if x == R:
            if i != 5002:
                return None
            break
    assert x == R and set(g.values()) == set(g)
    rows = [R]
    for _ in range(5002):
        rows.append(g[rows[-1]])
    assert len(set(rows)) == 5002
    w = ''.join('PB'[exits(rows[i]).index(rows[i+1])] for i in range(0, 5002, 6))
    assert len(w) == 834 and ring(R, ordered(w)) == rows
    assert {e for e in g.items() if not old[e]} == set(BRIDGE[case].items())
    assert w.count('B') == 447+3*sum(bits)
    return w


def audit(case, fixed, branches, old):
    answer = {}
    good = ring_rule()
    for bits in product((0, 1), repeat=10):
        s = ''.join('PB'[t] for t in bits)
        w = circuit(case, bits, fixed, branches, old)
        assert (w is not None) == (s[0] == 'B' and s[1:] in good)
        if w is not None:
            answer[s] = w
    assert len(answer) == len(set(answer.values())) == 80
    totals = Counter(w.count('B') for w in answer.values())
    assert totals == {462: 5, 465: 20, 468: 30, 471: 20, 474: 5}
    print(case, 'by number of bobs', sorted(totals.items()))
    return answer


def compare(data):
    """Read B backwards and compare the two groups with Weeks."""
    a = set(data['A'].values())
    b = set(data['B'].values())
    assert a.isdisjoint(b) and a.isdisjoint(w[::-1] for w in b)
    assert len({min(w, w[::-1]) for w in a | b}) == 160
    ref, rows = weeks()
    assert data['A'][WEEKS] == ref
    starts = set(rows[1::6])
    assert len(starts) == 834
    assert set(NEW['A']).isdisjoint(NEW['B'])
    assert {j for j, n in Counter(x[:4] for x in starts).items() if n == 3} == set(
        NEW['A']+NEW['B'])
    for case in 'AB':
        for s, w in data[case].items():
            seq = ring(R, ordered(w if case == 'A' else w[::-1]))
            assert set(seq[1::6]) == starts
            decision = {}
            for i in range(0, 5002, 6):
                j = seq[i+1][:4]
                if j in NEW['A'] or j in NEW['B']:
                    decision.setdefault(j, []).append(exits(seq[i]).index(seq[i+1]))
            for t in 'AB':
                for j, mark in zip(NEW[t], s if t == case else 'B'*10):
                    assert decision[j] == ['PB'.index(mark)]*3
    print('Same 834 starts as Weeks after putting B in the other direction.')
    print('Distinct even on pairing a calling with its reverse', len(a | b))


def table(data):
    lines = ['Class\tRename 1234567 to\tSettings\tBobs\tCalling from rounds']
    for case in 'AB':
        for s, w in sorted(data[case].items(), key=lambda z: (z[0].count('B'), z[0])):
            lines.append('\t'.join((case, RENAME[case], s, str(w.count('B')), w)))
    return '\n'.join(lines)+'\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rows', type=Path, help='Optional Complib 44142rows.json')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    bodies = check_pentagon()
    src = original(bodies, args.rows)
    graphs = tables(bodies, src)
    data = {}
    for case in 'AB':
        hits = classify(case, *graphs)
        graph = links(case, bodies, src, hits)
        data[case] = audit(case, *graph)
    compare(data)
    out = HERE / 'data' / '5002-closest.tsv'
    if args.write:
        out.write_text(table(data), encoding='utf8')
    if out.is_file():
        assert out.read_text(encoding='utf8') == table(data)
    earlier = enumerate_all()
    assert {s: v[-1] for s, v in earlier.items()} == data['A']


if __name__ == '__main__':
    main()
