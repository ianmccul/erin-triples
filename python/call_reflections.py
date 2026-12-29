"""Check the two-centre reflection test. See call-reflections.md.

Standard Python 3.10 or later. No cover census or SAT solver is needed.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product

from check_parts import BELLS, ring
from near_extent import omissions, short_cases

# Permutations act on letters. For a place permutation, the word is
# the row obtained by applying it to rounds.
STR = '1325476'
SHORT = '3215476'
CALLS = ('2143657', '2143576', '2143765')


def mul(g, h):
    return h.translate(str.maketrans(BELLS, g))


def cycles(g):
    unused = set(BELLS)
    while unused:
        x = min(unused)
        c = ''
        while x in unused:
            unused.remove(x)
            c += x
            x = g[int(x)-1]
        yield c


def kind(g):
    return tuple(sorted(len(c) for c in cycles(g) if len(c) > 1))


def transpositions(g):
    return {c for c in cycles(g) if len(c) == 2}


def check_maps():
    for notation, w in zip(('31313', '313', '7', '5'), (STR, SHORT, *CALLS)):
        assert list(ring(BELLS, notation))[-1] == w
    assert all(kind(w) == (2, 2, 2) for w in (STR, SHORT, *CALLS))
    assert all(kind(mul(g, h)) == (3,) for g, h in permutations(CALLS, 2))
    assert tuple(mul(STR, w) for w in CALLS) == ('3152746', '3152467', '3152674')

    all_maps = [''.join(p) for p in permutations(BELLS)]
    centres = [g for g in all_maps if kind(g) == (2, 2, 2)]
    changes = [g for g in all_maps if kind(g) == (3,)]
    assert (len(centres), len(changes)) == (105, 70)
    a = STR
    assert sum(mul(a, c) in centres for c in changes) == 6
    outcomes = Counter()
    for c in changes:
        h = mul(a, c)
        if h in centres:
            assert len(transpositions(a) & transpositions(h)) == 2
        for b in centres:
            if kind(mul(b, h)) != (3,):
                continue
            shared = transpositions(a) & transpositions(h) & transpositions(b)
            outcomes[kind(h), len(shared)] += 1
            if shared:
                continue
            assert kind(h) == (6,)
            check_nines(a, h, b)
    assert sum(outcomes.values()) == 332
    assert set(t for t, _ in outcomes) == {(2, 2, 2), (2, 3), (2, 5), (6,)}
    print('Two disagreements, first map fixed', sorted(outcomes.items()))


def check_nines(a, h, b):
    cycle, = (c for c in cycles(h) if len(c) == 6)
    u, v = cycle[0::2], cycle[1::2]
    used = set()
    for i, j, d in product((1, -1), repeat=3):
        group = {(u[k]+v[l])[::i] + (u[(k+d) % 3]+v[(l+d) % 3])[::j]
                 for k in range(3) for l in range(3)}
        assert len(group) == 9 and group.isdisjoint(used)
        used.update(group)
        for g in a, h, b:
            assert {mul(g, y+x+t+z) for x, y, z, t in group} == group


# Keep only the positions of two specified bells, in the order x,y.
def apply(p, w):
    return tuple(w.index(str(i))+1 for i in p)


def mirror(p):
    return apply(p[::-1], STR)


def following(p, internal=STR):
    return tuple(apply(p, mul(internal, c)) for c in CALLS[:2])


def suffix(p):
    s = list('----')
    for i, pos in enumerate(p):
        if pos >= 4:
            s[pos-4] = 'xy'[i]
    return ''.join(s)


def project(s, x, y):
    return ''.join('x' if z == x else 'y' if z == y else '-' for z in s)


def reverse(s):
    return (s[1]+s[0]+s[3]+s[2]).translate(str.maketrans('xy', 'yx'))


def test():
    # Equations for suffix totals and for the number of starts at p
    # plus that at mirror(p), counting a fixed p just once.
    places = list(permutations(range(1, 8), 2))
    codes = sorted(set(map(suffix, places)))
    keys = sorted({min(p, mirror(p)) for p in places})
    assert (len(places), len(codes), len(keys)) == (42, 21, 24)
    all_s = Counter(suffix(p) for p in places)
    assert sum(all_s.values())*20 == 840
    for p in places:
        assert mirror(mirror(p)) == p and suffix(mirror(p)) == reverse(suffix(p))
        for c, q in enumerate(following(p)):
            assert following(mirror(q))[c] == mirror(p)

    def sbit(code):
        return 1 << codes.index(code)

    def link(p):
        return 1 << (len(codes)+keys.index(min(p, mirror(p))))

    def out(p):
        return link(p) ^ sbit(suffix(p))

    # A pair of reflected steps with sources p and mirror(q) contributes
    # the following column. Compute its span by binary elimination.
    pivots = {}

    def reduce(z):
        for i in sorted(pivots, reverse=True):
            if z >> i & 1:
                z ^= pivots[i]
        return z

    for p in places:
        for q in following(p):
            z = reduce(out(p) ^ out(mirror(q)))
            if z:
                pivots[z.bit_length()-1] = z
    assert len(pivots) == 26

    mid = [p for p in places if mirror(p) == p]
    edge = [(p, c) for p in places for c, q in enumerate(following(p)) if mirror(q) == p]
    assert len(mid) == 6 and len(edge) == 12
    assert len({reduce(link(p)) for p in mid}) == 6
    classes = defaultdict(set)
    for p, c in edge:
        classes[reduce(out(p))].add(('PB'[c], following(p)[c]))
    assert sorted(classes.values(), key=sorted) == sorted([
        {(c, q) for c in 'PB' for q in ((1, 2), (3, 4))},
        {(c, q) for c in 'PB' for q in ((2, 1), (4, 3))},
        {('P', (5, 6)), ('B', (6, 7))},
        {('P', (6, 5)), ('B', (7, 6))},
    ], key=sorted)

    def check(missing, pair):
        """The ordered suffix multiset must itself admit a reflection."""
        d = Counter(project(s, *pair) for s in missing)
        if any(d[reverse(k)] != v for k, v in d.items()):
            return None
        return reduce(sum(sbit(k) for k, v in d.items() if v % 2))

    for m in 5, 6:
        if m == 5:
            centres = {reduce(link(p) ^ out(q)) for p in mid for q, c in edge}
        else:
            centres = {reduce(link(p) ^ link(q)) for p in mid for q in mid}
            centres |= {reduce(out(p) ^ out(q)) for p, c in edge for q, d in edge}
        good = sum(check(miss, '12') in centres for miss in omissions(m, 0))
        assert good == (1328 if m == 5 else 720)
        print('Length', 5040-6*m, 'lists for a specified pair', good)

    for pair in ('13', '45', '67'):
        p = tuple(map(int, pair))
        assert apply(p[::-1], SHORT) == p
        passed = []
        for missing in short_cases():
            goal = check(missing, pair)
            if goal is None:
                continue
            for q in set(following(p, SHORT)):
                for r in mid:
                    if reduce(sbit(suffix(p)) ^ out(mirror(q)) ^ link(r)) == goal:
                        passed.append((missing, q, r))
        print('Length 5002 pair', pair, 'possibilities', len(passed))
        if pair != '13':
            assert not passed
            continue
        assert len(passed) == 46 and all(q == (4, 2) and r == (5, 4) for _, q, r in passed)
        assert {d for d, _, _ in passed} == {
            d for d in short_cases()
            if any(s.startswith('31') for s in d) and not any(s.startswith('13') for s in d)
        }


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    check_maps()
    test()
