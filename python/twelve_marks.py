"""Twelve marks out of 840. Short independent check using Python 3.10+.

Count the first four bells at every plain and bob. For a comparison with
a relabelling of order two the differing marks come in pairs. Each pair
touches a small set of the checks below. Try at most five pairs.
"""
from collections import Counter, defaultdict
from itertools import permutations
from operator import xor
from functools import reduce
from pathlib import Path

from back_calls import ALL, BELLS, WEEKS, candidates, omitted, triple
from different_5002 import ring, ordered

JOINTS = [''.join(v) for v in permutations(BELLS, 4)]
REPAIR = '3152 3127 5341 1734 7415 4573'.split()
FILE = (Path(__file__).resolve().parents[1] / 'callings' / '5002-openings.txt')


def even(g):
    return not sum(a > b for i, a in enumerate(g) for b in g[i+1:]) % 2


def perm(g):
    return str.maketrans(BELLS, g)


def reverse(q):
    a, b, c, d = q
    return b+a+d+c


def check_calling():
    """The first 834 rows taken six apart include the initial rounds."""
    words = dict(line.split() for line in FILE.read_text().splitlines())
    seen = None
    for name, word in words.items():
        rows = ring(ordered(word))
        assert len(word) == 834 and len(rows) == 5003 and rows[-1] == BELLS
        assert len(set(rows)) == 5002 and ALL-set(rows) == omitted(WEEKS)
        if name.isdecimal():
            assert word.count('B') == int(name)
        n = Counter(r[:4] for r in rows[::6])
        assert sum(n.values()) == 834
        assert seen is None or seen == n
        seen = n
    assert len(words) == 7 and {'393', '468'} <= words.keys()
    assert Counter(seen[q] for q in JOINTS) == {0: 261, 1: 344, 2: 215, 3: 20}
    correct = seen.copy()
    correct.update(REPAIR)
    counts, parity = Counter(), Counter()
    near = []
    for g in sorted(ALL-{BELLS}):
        t = perm(g)
        source = JOINTS if even(g) else [reverse(q) for q in JOINTS]
        k = d = 0
        exact = True
        for q, r in zip(JOINTS, source):
            u = r.translate(t)
            d += seen[q] != seen[u]
            k += (seen[q] ^ seen[u]) & 1
            exact &= correct[q] == correct[u]
        counts[d] += 1
        parity[k] += 1
        assert (d <= 12) == (k <= 12) == exact
        if exact:
            near.append(g)
    print(len(words), 'callings with matching tallies')
    print('Nearest on counts', sorted(counts.items())[:2])
    print('Nearest on marks', sorted(parity.items())[:2])
    print('The 19', *near)
    assert sorted(counts.items())[:2] == [(12, 19), (218, 2)]
    assert sorted(parity.items())[:2] == [(12, 19), (210, 2)]
    assert '3614527' in near and '2641537' in near
    for q in REPAIR:
        u = q.translate(perm('3614527'))
        print(q, seen[q], u, seen[u])
        assert seen[u] == seen[q]+1
    return seen


# Each check has its own bit. Brackets mean cyclic order of a triple.
triples = [''.join(x) for x in permutations(BELLS, 3)]
corners = sorted({triple(q[:3])+q[3] for q in JOINTS})
A = {s: 1 << i for i, s in enumerate(corners)}
B = {s: 1 << (280+i) for i, s in enumerate(corners)}
C = {s: 1 << (560+i) for i, s in enumerate(triples)}
assert len(A) == len(B) == 280 and len(C) == 210
M = (1 << 280)-1
FULL = (1 << 560)-1


def column(q):
    a, b, c, d = q
    return A[triple(a+b+c)+d] | B[triple(b+d+a)+c] | C[a+b+c] | C[b+d+a]


COL = {q: column(q) for q in JOINTS}
OMIT = {}
for r in ALL:
    if even(r):
        t = triple(r[:3])
        v = A[t+r[3]] | B[t+r[4]]
        assert OMIT.setdefault(r[3:], v) == v


def checks(m, g):
    t = perm(g)
    if even(g):
        names = [s.translate(t) for s in m]
        a, b = '123', '312'
    else:
        names = [reverse(s).translate(t) for s in m]
        a, b = '132', '321'
    return reduce(xor, (OMIT[s] for s in names), FULL) ^ C[a.translate(t)] ^ C[b.translate(t)]


def verify_short_lists():
    # Move only the last four names, always by an even permutation.
    # The particular position of the short group with front 123 makes
    # no difference to any of the 770 parity checks.
    all_lists = set(candidates())
    assert len(all_lists) == 192 and sum('4567' not in m for m in all_lists) == 184
    maps = [perm(g) for g in ALL if even(g) and g.startswith('123')]
    seen = set()
    for m in sorted(all_lists):
        if m in seen:
            continue
        group = {tuple(sorted(s.translate(t) for s in m)) for t in maps}
        assert group.isdisjoint(seen) and len(group) == 12
        assert any('4567' not in v for v in group)
        seen.update(group)
        yield m
    assert seen == all_lists


def bits(n):
    while n:
        yield n & -n
        n &= n-1


def needed(v):
    # One changed pair can touch at most two checks on each of the
    # first two sheets and at most four of the ordered triples.
    a = (v & M).bit_count()
    b = ((v >> 280) & M).bit_count()
    c = (v >> 560).bit_count()
    return max((a+1)//2, (b+1)//2, (c+3)//4)


def exact(cases):
    # The third sheet alone restricts the names of 1, 2, 3.
    possible = []
    for g in sorted(ALL):
        names = ('123', '312') if even(g) else ('132', '321')
        if {x.translate(perm(g)) for x in names} == {'123', '312'}:
            assert g[:3] == ('123' if even(g) else '321')
            possible.append(g)
    assert len(possible) == 24
    for m in cases:
        # The missing labels all use different cyclic triples.
        assert len({(OMIT[s]&M) for s in m})==6
        assert len({((OMIT[s]&M).bit_length()-1)//4 for s in m})==6
        assert [g for g in possible if checks(m,g)==checks(m,BELLS)]==[BELLS]
        # Hand argument with the common carried bell.
        tails = {s[0]:s[2:] for s in m}
        t, = set(BELLS)-tails.keys()
        assert all(t in pair for pair in tails.values())
        u = tails['2'].replace(t,'')
        v = tails[u].replace(t,'')
        k = tails[v].replace(t,'')
        assert set('123'+t+u+v+k)==set(BELLS)
        assert any(s[:2] in ('13','31') and set(s[2:])=={'2',t} for s in m)
    print('Exact comparisons remaining after sheet three',len(possible),
          'including the identity. Only the identity survives.')


def short_proof(n):
    assert reduce(xor, (COL[q] for q in JOINTS if n[q] % 2)) == checks(WEEKS, BELLS)
    cases = list(verify_short_lists())
    assert len(cases) == 16
    exact(cases)
    totals = Counter()
    for g in sorted(ALL-{BELLS}):
        t = perm(g)
        if g.translate(t) != BELLS:
            continue
        swaps = sum(x != y for x, y in zip(g, BELLS))//2
        if swaps == 3:
            continue
        effects = defaultdict(set)
        for q in JOINTS:
            r = (q if swaps == 2 else reverse(q)).translate(t)
            if q < r:
                delta = COL[q] ^ COL[r]
                for bit in bits(delta):
                    effects[bit].add(delta)

        def possible(v, left):
            totals[swaps, 'nodes'] += 1
            if not v:
                return True
            if needed(v) > left:
                return False
            first = min(bits(v), key=lambda bit: len(effects[bit]))
            return any(possible(v ^ delta, left-1) for delta in effects[first])

        for m in cases:
            totals[swaps, 'tests'] += 1
            v = checks(m, BELLS) ^ checks(m, g)
            totals[swaps, 'quick'] += needed(v) >= 6
            assert not possible(v, 5)
    for swaps in (1, 2):
        print(swaps, 'swaps, tests, immediate rejections, nodes',
              *(totals[swaps, k] for k in ('tests', 'quick', 'nodes')))
    assert totals[1, 'tests'] == 21*16 and totals[2, 'tests'] == 105*16
    assert totals[1, 'quick'] == 296 and totals[2, 'quick'] == 1624


if __name__ == '__main__':
    short_proof(check_calling())
