"""A short check on the last 532 calling positions of Weeks's 5,002.

Keep just the first 302 calling positions. No SAT solver or catalogue of full
covers. Use --earlier to check that 165 calling positions already force the
omissions. See course-prefix.md.
"""
import argparse
from collections import defaultdict
from functools import cache
from itertools import product

from back_calls import ALL, BELLS, WEEKS, omitted
from course_prefix import HERE, LISTS, ROWS, examples, prefix, step, target
from different_5002 import ordered, ring, text_calling, tsv

POSITIONS = {'1342': (422, 490, 558), '3641': (398, 721, 805),
             '4136': (592, 705, 821), '4312': (314, 647, 679)}


@cache
def neighbours():
    # Actual changes from each pre-call row, with the last two changes
    # temporarily restored. Enter the short label at 3124567 only.
    data = {}
    for r in ROWS:
        for c, place in zip('PB', '75'):
            v = ring(place+'31313')[-1].translate(str.maketrans(BELLS, r))
            assert step(r, c) == v
            data[r, c] = target(v)
    return data


def reduce(w, m, universe=ROWS):
    """Discard any possibility contradicted by a local condition."""
    forward = defaultdict(set)
    back = defaultdict(set)
    group = defaultdict(set)
    live = {r for r in universe if r[3:] not in m and (r[3:] != '4567' or r == BELLS)}
    for r in live:
        group[r[3:]].add(r)
        for c in 'PB':
            t = neighbours()[r, c]
            if t in live:
                back[t].add(r)
                forward[r].add(t)
    assert len(group) == 834
    chosen = {BELLS}

    def join(s, t):
        # A forced edge leaves no other successor at its source and
        # no other predecessor at its target.
        for u in forward[s] - {t}:
            back[u].discard(s)
        for u in back[t] - {s}:
            forward[u].discard(t)
        forward[s] &= {t}
        back[t] &= {s}
        chosen.update([s, t])

    for r, c in prefix(w):
        t = neighbours()[r, c]
        if r not in live or t not in live:
            return None
        join(r, t)
    count = None
    while chosen <= live:
        new = len(live), len(chosen), sum(map(len, forward.values()))
        if count == new:
            return live, chosen, {v: forward[v] & live for v in live}
        count = new
        for rows in group.values():
            forced = rows & chosen
            if len(forced) > 1 or rows.isdisjoint(live):
                return None
            if forced:
                live.difference_update(rows-forced)
            elif len(rows & live) == 1:
                chosen.update(rows & live)
        for r in sorted(live):
            for graph in (forward, back):
                options = graph[r] & live
                if not options:
                    live.remove(r)
                    break
                if r in chosen and len(options) == 1:
                    t, = options
                    if graph is forward:
                        join(r, t)
                    else:
                        join(t, r)
    return None


def alternatives(w):
    taken = {r[3:] for r, c in prefix(w+'P')}
    assert len(taken) == len(w)+1
    possible = [m for m in LISTS if taken.isdisjoint(m)]
    print('Calling positions', len(w), 'lists before propagation', len(possible))
    survived = {}
    for m in possible:
        result = reduce(w, m)
        if result:
            survived[m] = result
    print('Lists left', len(survived))
    assert set(survived) == {WEEKS}
    return survived[WEEKS]


def test_table(w):
    front = list(prefix(w))
    live, chosen, arrows = alternatives(w[:302])
    assert live == chosen == {r for r, c in front} and len(live) == 834
    uncertain = {r for r in live if len(arrows[r]) == 2}
    assert len(uncertain) == 12
    pairs = {r: {a: t for a in 'PB' if (t := neighbours()[r, a]) in arrows[r]}
             for r in live}
    assert all(c in pairs[r] for r, c in front)
    assert uncertain == {r for r in live if r[:4] in POSITIONS}
    num = {r: i for i, (r, c) in enumerate(front, 1)}
    for q, ids in POSITIONS.items():
        src = [r for r, c in front if r[:4] == q]
        assert tuple(num[r] for r in src) == ids
        assert all(front[j-1][1] == 'B' for j in ids)
        feasible = {}
        for pattern in product('PB', repeat=3):
            dst = [num[pairs[r][c]] for r, c in zip(src, pattern)]
            if len(set(dst)) == 3:
                feasible[''.join(pattern)] = dst
        assert set(feasible) == {'PPP', 'BBB'}
        print('Before', q, 'at', ids, 'plains go to', feasible['PPP'])
    valid = {}
    for pattern in product('PB', repeat=4):
        settings = dict(zip(POSITIONS, pattern))
        arcs = {}
        for r, c in front:
            letter = settings.get(r[:4], c)
            arcs[r] = letter, pairs[r][letter]
        assert len(arcs) == len({t for d, t in arcs.values()}) == 834
        blocks = []
        while arcs:
            a = r = next(iter(arcs))
            s = ''
            while True:
                c, r = arcs.pop(r)
                s += c
                if r == a:
                    break
            blocks.append(s)
        if len(blocks) == 1:
            word, = blocks
            assert word.startswith(w[:302])
            a = ring(ordered(word))
            assert a[-1] == BELLS and len(a) == 5003 and ALL-set(a) == omitted(WEEKS)
            valid[''.join(pattern)] = word
    assert set(valid) == {'BBBB', 'BPBB'} and valid['BBBB'] == w
    other = valid['BPBB']
    # In Weeks's numbering the other circuit takes 722-805 before
    # 399-721. At the three sources making the join, use a plain.
    assert other == w[:397]+'P'+w[721:804]+'P'+w[398:720]+'P'+w[805:]
    assert other.count('B') == 465 and other[397] != w[397]
    return other


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    p.add_argument('--earlier', action='store_true')
    a = p.parse_args()
    if not __debug__:
        p.error('Use assertions')
    w = examples()['468']
    other = test_table(w)
    print('First 302 force the next 95 calling positions. Two completions, 468 and 465 bobs.')
    body = text_calling(other, ring(ordered(other))).replace('393 bobs', '465 bobs')
    body = body.replace('Begin with a plain',
                        "Keep the first 397 calling positions of Richard Weeks's 468-bob calling.\nBegin with a plain")
    for name, data in [('5002-weeks-465.txt', body), ('5002-weeks-465.tsv', tsv(other))]:
        if a.write:
            (HERE / ('callings' if name.endswith('.txt') else 'data') / name).write_text(data)
        assert (HERE / ('callings' if name.endswith('.txt') else 'data') / name).read_text() == data
    # The limit 302 cannot be reduced to 301.
    rows = (HERE / 'data' / 'weeks-variants.tsv').read_text().splitlines()[1:]
    v, = [s.split()[-1] for s in rows if s.split()[0] == '456']
    assert v[:301] == w[:301] and v[301] != w[301] and v.count('B') == 456
    q = ring(ordered(v))
    assert len(q) == 5003 and q[-1] == BELLS and ALL-set(q) == omitted(WEEKS)
    if a.earlier:
        live, chosen, f = alternatives(w[:165])
        assert (len(live), len(chosen)) == (846, 822)


if __name__ == '__main__':
    main()
