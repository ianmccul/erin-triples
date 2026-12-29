"""Check the additive tests surviving omissions. See short-counters.md."""
from collections import Counter, defaultdict
from functools import cache
from itertools import product
from math import comb, prod

from additive_counters import NEXT, basis_values, difference, rotate
from near_extent import BELLS, EVEN, SUFFIXES, ends, omissions, representatives, short_cases, triple

# A signed term applies to r minus the next front rotation of r.
# p and b are the increments across a plain and a bob respectively.
TERMS = ('-1347526p -3126457b -3142765p -3145672p '
         '1347526b 3126457p 3142657b 3145726b').split()
GROUP = '1234567 1245367 1253467 2135467 2143567 2154367'.split()
START = {r[3:]: r for r in EVEN if r[0] == min(r[:3])}


def identities():
    for_large = []
    for g, word in product(GROUP, TERMS):
        sign = 1 if word[0] != '-' else -1
        r = word[-8:-1].translate(str.maketrans(BELLS, g))
        for_large.append((r, word[-1] == 'b', sign))
    assert len(for_large) == len(set(for_large)) == 48
    yield for_large
    # The outputs with either call are the same three rows in cyclic order.
    yield [(r, c, 1-2*c) for r in ('1234567', '1236574', '1237546') for c in range(2)]


def front(r):
    return rotate(r[:3])+r[3:]


def tests():
    """Translate the identities, making each position in turn the test suffix."""
    rules = set()
    for terms in identities():
        boundary = Counter()
        parts = defaultdict(list)
        for r, c, sign in terms:
            assert r in EVEN
            for u, w in ((r, sign), (front(r), -sign)):
                boundary[NEXT[u][c]] += w
                boundary[u] -= w
            parts[r[3:]].append((r, c, sign))
        assert not any(boundary.values())
        for s, local in parts.items():
            r = local[0][0]
            assert all(t == r for t, _, _ in local)
            assert len(local) in (1, 2)
            if len(local) == 2:
                assert local[0][1] != local[1][1] and local[0][2] == -local[1][2]
                field = 2
            else:
                field = int(local[0][1])
            # Map any rotation of this front to 123, suffix to 4567.
            for j in range(3):
                ren = str.maketrans(r, BELLS)
                rest = frozenset(a.translate(ren) for a in parts if a != s)
                # The original signed pair starts j steps before 123.
                rules.add((rest, field, (-j) % 3))
                r = front(r)
    return rules


def known(rules, s, missing):
    """Record the pairs of rotations known equal for p, b and p-b."""
    tr = str.maketrans(START[s], BELLS)
    other = {x.translate(tr) for x in missing-{s}}
    pairs = [set(), set(), set()]
    for rest, field, j in rules:
        if not rest & other:
            pairs[field].add(j)
    return pairs


def recover(rules, missing):
    todo = set(missing)
    while todo:
        for s in sorted(todo):
            if sum(len(a) >= 2 for a in known(rules, s, todo)) >= 2:
                todo.remove(s)
                break
        else:
            break
    return tuple(sorted(todo))


@cache
def polynomial(a, b):
    n = [4-x for x in a]
    weights = Counter()
    for p in product(*(range(k+1) for k in n)):
        if all(p[(i+1)%3]-p[i] == a[i]-b[i] for i in range(3)):
            weights[sum(p)] += prod(comb(k, w) for k, w in zip(n, p))
    return tuple(sorted(weights.items()))


FACTORS = [
    ((0, 1), (3, 64), (6, 216), (9, 64), (12, 1)),
    ((0, 1), (3, 48), (6, 108), (9, 16)),
    ((1, 4), (4, 72), (7, 72), (10, 4)),
    ((2, 16), (5, 108), (8, 48), (11, 1)),
]


def check_calls(missing, expected):
    out = Counter(d+f+g for d, e, f, g in missing)
    inc = Counter(e+f+g for d, e, f, g in missing)
    affected = {triple(t) for t in inc.keys() | out.keys()}
    factors = Counter({0: 70-len(affected)})
    for t in affected:
        rot = (t, rotate(t), rotate(rotate(t)))
        a, b = [tuple(c[r] for r in rot) for c in (out, inc)]
        assert max(a) < 3  # Even removing the short group leaves every dfg represented.
        factors[FACTORS.index(polynomial(a, b))] += 1
    assert tuple(factors[i] for i in range(4)) == expected


def check():
    tests_used = tests()
    assert len(START) == 840 and polynomial((0,)*3, (0,)*3) == FACTORS[0]
    cmp = {r: basis_values(r) for r in EVEN}
    delta = {}
    for r in EVEN:
        for t in NEXT[r]:
            gain = difference(cmp[t], cmp[r])
            assert delta.setdefault(r[3:], gain) == gain
    assert not any(map(sum, zip(*delta.values())))
    adj = difference(cmp[ends(BELLS, 2)[0]], cmp[NEXT[BELLS][0]])
    assert adj == difference(cmp[ends(BELLS, 2)[1]], cmp[NEXT[BELLS][1]])
    totals = Counter()
    for (m, h), factors in [((5, 0), (65, 5, 0, 0)),
                            ((6, 0), (64, 0, 3, 3)),
                            ((6, 2), (64, 2, 2, 2))]:
        cases = short_cases() if h else omissions(m, 0)
        assert len(cases) == {(5, 0): 2688, (6, 0): 1680, (6, 2): 184}[m, h]
        for missing in cases:
            check_calls(missing, factors)
            net = tuple(map(sum, zip(*(delta[s] for s in missing))))
            assert net == (adj if h else (0,)*len(adj))
        chosen = cases if h else [s for s, n in representatives(cases)]
        for missing in chosen:
            absent = set(missing) | ({'4567'} if h else set())
            totals[recover(tests_used, absent)] += 1
        print(5040-6*m-h, len(cases), 'lists, powers of the four factors', factors)
    remain = ('2467', '4567', '6574')
    assert totals == {(): 186, remain: 4}
    x = '3152467'
    assert x[3:] == '2467' and x not in ends(BELLS, 2)
    assert {(r, c) for r in EVEN for c in (0, 1) if NEXT[r][c] == x} == {
        ('1234567', 1), ('1236574', 0)}
    p, _, diff = known(tests_used, '4567', set(remain))
    assert len(p) >= 2 and 1 in diff
    assert recover(tests_used, {'2467', '6574'}) == ()
    print('Extensions on representatives', totals)
    print('All named tests passed.')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled.')
    check()
