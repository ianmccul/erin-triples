"""What happens if we rotate just the 834 P/B letters?

The list and sample checks use only Python 3.10+, back_calls.py,
different_5002.py and 5002-393.txt. Use --family to verify the short
proof covering the whole family, including the original Weeks calling.
See rotate-calls.md for details.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from re import split

from back_calls import BELLS, ROUNDS, WEEKS, OTHER, candidates, omitted
from different_5002 import ALL, SHORT, ordered, ring

HERE = Path(__file__).resolve().parents[1]
TAU = '3124567'
FRONT = ('123', '312', '231')
PURE = '4567'


def even(r):
    return sum(a > b for i, a in enumerate(r) for b in r[i+1:]) % 2 == 0


CUTS = tuple(''.join(t) for t in permutations(PURE) if even(t))


def rename(s, h):
    return s.translate(str.maketrans(BELLS, h))


def image(m, h):
    return tuple(sorted(rename(s, h) for s in m))


def backwards(m):
    return image([b+a+d+c for a, b, c, d in m], SHORT)


def orbit(s):
    return frozenset(rename(s, f+PURE) for f in FRONT)


def key(m):
    return tuple(sorted(min(orbit(s)) for s in m))


def special(m):
    p, = [s for s in m if set(s) == set(PURE)]
    t, = set.intersection(*(set(s[2:]) for s in m))
    assert t in PURE and p.index(t) in (2, 3)
    return p, t


def list_checks():
    assert len(CUTS) == 12 and CUTS[0] == PURE
    assert ring('13')[-1] == TAU
    commute = {r for r in ALL if even(r) and rename(r, TAU) == rename(TAU, r)}
    assert commute == {f+p for f in FRONT for p in CUTS}
    lists = sorted(candidates())
    lookup = {key(m): m for m in lists}
    assert len(set(lists)) == len(lookup) == 192
    assert all(len(set(k)) == 6 for k in lookup)
    legal = {m for m in lists if PURE not in m}
    assert len(legal) == 184 and WEEKS in legal and backwards(WEEKS) == OTHER
    closures, shared, which = Counter(), Counter(), Counter()
    for m in sorted(legal):
        p, t = special(m)
        arrows = sum(a in '13' and b in '13' for a, b, _, _ in m)
        assert arrows in (1, 2)
        reverse = backwards(m)
        pp, tt = special(reverse)
        assert reverse in legal and pp.index(tt) == 5-p.index(t)
        hset = set(CUTS)-set(m)-{PURE}
        closures[len(hset)] += 1
        for s in sorted(hset):
            h = '123'+s
            inv = ''.join(BELLS[h.index(x)] for x in BELLS)
            # Uniqueness before restoring rounds. A front rotation does
            # not affect the six orbits, even when it changes the labels.
            n = image(m, inv)
            assert n in legal and n not in (m, reverse)
            assert lookup[key(n)] == n
            for f in FRONT:
                assert key(image(n, f+s)) == key(m)
            q, u = special(n)
            assert q != p and p.index(t) == q.index(u)
            count = len(set(m) & set(n))
            assert count == (arrows if u == t else 0)
            shared[count] += 1
            which[(m, n)] += 1
    assert set(which.values()) == {1}
    assert closures == {10: 88, 11: 96}
    assert shared == {0: 1584, 1: 176, 2: 176}
    print('Other cuts giving rounds', sorted(closures.items()))
    print('Shared whole sixes for the necessary lists', sorted(shared.items()))


def rotate(w, j):
    return w[j:]+w[:j]


def repeats(w, name, expected):
    rows = ring(ordered(w))
    assert rows[-1] == ROUNDS and len(rows) == 5003 and ALL-set(rows) == omitted(WEEKS)
    assert len(set(rows)) == 5002
    before = rows[:-1:6]
    assert len(before) == len({r[3:] for r in before}) == 834 and all(map(even, before))
    answers = []
    for j, h in enumerate(before):
        if not j:
            continue
        # Compute the final product of the rotated word including 1.3.
        inv = ''.join(BELLS[h.index(x)] for x in BELLS)
        end = rename(rename(h, TAU), inv)
        assert (end == TAU) == (h[:3] in FRONT)
        if end != TAU:
            continue
        word = rotate(w, j)
        played = ring(ordered(word))
        assert played[-1] == ROUNDS
        check = before[j:]+[rename(r, TAU) for r in before[:j]]
        assert played[:-1:6] == [rename(r, inv) for r in check]
        table = defaultdict(list)
        for i, r in enumerate(played[:-1:6], 1):
            table[r[3:]].append((i, r))
        twice = [z for z in table.values() if len(z) == 2]
        assert len(twice) == 834-len(table) > 0
        assert 5002-len(set(played)) == 6*len(twice)
        if len(twice) == 3:
            assert name == 'Weeks' and word[:5] == 'PBBBP'
            assert twice == [[(2, '2416375'), (349, '4126375')],
                             [(4, '6341275'), (731, '3461275')],
                             [(5, '3162475'), (744, '1632475')]]
        answers.append((6*len(twice), j, h))
    assert len(answers) == 10 and min(answers) == expected
    print(name, 'repeated rows, cut after letter, original row at cut')
    for entry in sorted(answers, key=lambda z: z[1]):
        print(*entry)


# A > B is a forced step from A to B. A ~ B indicates two members
# of a full orbit. In every line start from an already reached label.
PATHS = """4567>6375
6375~6275<1567<3167
3167~2367>6173
6173~6271>7512~7523>2435
2435>3654
3654>5146~5246<7654
3654~1654>6254~6154<7465
2435~1425>4325
4325>3725~1735>3457~2457>5374~5174<6457
4325~4135<6435~6415<7561
7561~7563<4376
4376~4176<3647~2647>6347~6147<5764
4376~4276<5647
4376<2476~3476>7264~7164<5476
7561~7562>5462~5461<7156~7256<4675
6173~6372<5672<4257~4357<6745
3167~2367<5267<4756
6375~6175>7451~7453>4653~4652<7245~7345<6574"""


def forced():
    from opening_calls import options, plan
    base, pairs, changes, (_, original) = plan()
    free = set(sum(pairs, []))
    edges = set(base.items()).union(*(positive for _, positive in changes))

    def label(r):
        # In the usual labelling the group starts at the odd row r.
        # After five internal changes (three for SHORT), the back four
        # have swapped in pairs. Read the even row just before the call.
        return r[4]+r[3]+r[6]+r[5]

    graph = defaultdict(set)
    assert label(SHORT) == PURE
    for r, t in edges:
        for v in (options(r) if t[:4] in free else (t,)):
            graph[label(r)].add(label(v))
    assert len(graph) == 834 and set(graph).isdisjoint(WEEKS)
    assert sum(len(v) == 1 for v in graph.values()) == 684
    reached = {PURE}
    steps = 0
    for line in PATHS.splitlines():
        path = split(r'([~<>])', line)
        a = path[0]
        assert a in reached
        for sign, b in zip(path[1::2], path[2::2], strict=True):
            assert a in graph and b in graph and a != b
            if sign == '~':
                assert b in orbit(a) and orbit(a) <= graph.keys()
            else:
                u, v = (a, b) if sign == '>' else (b, a)
                assert graph[u] == {v} and v not in CUTS
                steps += 1
            reached.add(b)
            a = b
    assert steps == 38 and set(CUTS)-set(WEEKS) <= reached
    print('Verified', steps, 'forced steps and all ten possible cut labels')
    repeats(original, 'Weeks', (18, 829, '3127654'))


def counts():
    lines = (HERE / 'data' / 'rotated-counts.txt').read_text().splitlines()
    assert lines.pop(0) == 'words 2670882 other closures 26708820'
    assert lines.pop(28) == 'close 829 PBBBP 1733174'
    bobs, hist = {}, {}
    for row in lines:
        name, *values = row.split()
        a, b, *rest = map(int, values)
        if name == 'hist':
            assert a not in hist and not rest
            hist[a] = b
        else:
            assert name == 'bobs' and len(rest) == 1 and a not in bobs
            bobs[a] = b, rest[0]
    assert set(bobs) == set(range(393, 475, 3)) and sorted(hist)[:2] == [3, 21]
    assert sum(hist.values()) == 26708820
    assert sum(k for d, k in bobs.values() if d == 3) == hist[3] == 1733174


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--family', action='store_true')
    args = p.parse_args()
    list_checks()
    w = ''.join((HERE / 'callings' / '5002-393.txt').read_text().strip().split('\n\n')[-1].split())
    repeats(w, 'Printed 393', (216, 793, '2316457'))
    if args.family:
        forced()
        counts()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    main()
