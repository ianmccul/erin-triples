"""Check the one-disagreement test for 5,002. See half-short.md.

Python 3.10+, no solver. Use the 184 omission lists, test the
projection of each on pairs of bells and classify the part ends.
"""
from collections import Counter
from itertools import combinations

from back_calls import WEEKS, OTHER, candidates, predict
from different_5002 import ALL, ROUNDS
from move46 import step
from rotate_calls import CUTS, PURE, TAU, even, rename, special

LISTS = tuple(sorted(m for m in candidates() if PURE not in m))
ROWS = sorted(r for r in ALL if even(r))
LABELS = sorted({r[3:] for r in ROWS})


def inverse(g):
    return ''.join(ROUNDS[g.index(x)] for x in ROUNDS)


def order(g):
    v = ROUNDS
    for i in range(1, 8):
        v = rename(v, g)
        if v == ROUNDS:
            return i
    raise AssertionError(g)


def interchange(g, h):
    return {x+y for x, y in combinations(PURE, 2)
            if rename(x+y, g) == rename(x+y, h) == y+x}


def can_swap(m, pair):
    x, y = pair
    erased = Counter(''.join(i if i in pair else '-' for i in s) for s in m)
    change = str.maketrans(x+y, y+x)
    return all(erased[s.translate(change)] == v for s, v in erased.items())


def filters():
    assert len(LISTS) == 184
    good = set()
    for m in LISTS:
        p, t = special(m)
        pair = ''.join(sorted(p[:2]))
        first = {s[:2] for s in m}
        both = {'13', '31'} <= first
        if both:
            good.add(m)
        fourth = predict(m)[1]
        assert both == (fourth['13'] == fourth['31'] == 19)
        assert abs(fourth['13']-fourth['31']) == 1-int(both)
        possible = {x+y for x, y in combinations(ROUNDS, 2) if can_swap(m, x+y)}
        assert possible == ({'13', pair} if both else set())
        # Only one bell can have a whole number of pairs of visits in fourths.
        assert [x for x in ROUNDS if sum(s[0] == x for s in m) % 2 == 0] == [t]
    assert len(good) == 92 and not good.intersection((WEEKS, OTHER))
    for m in (WEEKS, OTHER):
        assert Counter(6*len(set(m) & set(q))+2 for q in good) == {2: 74, 8: 16, 20: 1, 26: 1}
    return good


def orbits(g, h):
    left = set(LABELS)
    while left:
        seq = [left.pop()]
        for s in seq:
            for f in (g, h):
                v = rename(s, f)
                if v in left:
                    left.remove(v)
                    seq.append(v)
        yield set(seq)


def representatives():
    """One direction for each class under relabelling and reversal."""
    seen = Counter()
    for g, h, m in solutions():
        forms = []
        for a, b, n, reverse in (
                (g, h, m, False),
                (inverse(h), inverse(g), [y+x+v+u for x, y, u, v in m], True)):
            for back in CUTS:
                f = '123'+back
                if reverse:
                    f = rename('3215476', f)

                def conjugate(u):
                    return rename(rename(inverse(f), u), f)

                x, y = conjugate(a), conjugate(b)
                holes = tuple(sorted(rename(s, f) for s in n))
                assert rename(x, y) == TAU
                forms.append((order(x) != 2, x, y, holes))
        seen[min(forms)[1:]] += 1
    assert len(seen) == 60 and Counter(seen.values()) == {22: 30, 24: 30}
    return sorted(seen)


def solutions():
    total = before = 0
    forms, over, survived = Counter(), Counter(), set()
    good = filters()
    for g in ROWS:
        h = rename(inverse(g), TAU)
        a = rename(h, inverse(g))
        if sum(x != y for x, y in zip(a, ROUNDS)) != 3:
            continue
        total += 1
        if g[3:] == PURE:
            continue
        before += 1
        assert rename(g, h) == TAU
        swapped = interchange(g, h)
        here = 0
        groups = list(orbits(g, h))
        for m in LISTS:
            skip = set(m)
            if g[3:] in m or any(len(z-skip) % 2 for z in groups):
                continue
            p, t = special(m)
            assert m in good and swapped == {''.join(sorted(p[:2]))}
            assert {x for x, y, z in zip(ROUNDS, g, h) if x == y == z} <= {t}
            here += 1
            survived.add(m)
            yield g, h, m
        if here:
            forms[order(g), order(h)] += 1
            over[order(g), order(h)] += here
    assert (total, before) == (274, 272)
    assert forms == {(2, 4): 36, (4, 2): 36, (4, 4): 36, (6, 6): 36}
    assert over == {(2, 4): 276, (4, 2): 276, (4, 4): 276, (6, 6): 552}
    assert survived == good
    print('Of', total, 'possible pairs of permutations,', sum(forms.values()), 'survive.')
    print(sum(over.values()), 'combinations using', len(good), 'different omission lists.')


def check_steps():
    for row in ROWS:
        p, b = (step(row, c) for c in 'PB')
        # A different letter leaves four bells in unchanged places and
        # cycles the rest. In particular the front three still agree.
        assert [i for i in range(7) if p[i] != b[i]] == [3, 5, 6]
        assert sorted(p) == sorted(b) == list(ROUNDS)
        assert even(p) and even(b)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    check_steps()
    print(len(representatives()), 'cases up to relabelling and reversal.')
