"""The residual shift for order-three parts of Erin. See three-shift.md.

All the local assertions and ranks are independent of example data.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from operator import xor
from functools import reduce
from sys import argv

from boundary import P, B
from boundary_space import basis
from check_fields import canonical, counts
from check_kinds import read_kinds
from check_parity import INDEX
from check_parts import BELLS, EVEN
from face_parity import equations, space

TRIPLES = [''.join(t) for t in combinations(BELLS, 3)]
CYCLES = ('123', '456')
G = str.maketrans(BELLS, '2315647')
PHASE = {x: j for t in CYCLES for j, x in enumerate(t)}


def orbit(r):
    u = r.translate(G)
    return r, u, u.translate(G)


def rep(r):
    return min(orbit(r))


def locations(q, t):
    """The two lookup positions for a triple T contained in q."""
    outsider, = (i for i, x in enumerate(q) if x not in t)
    return [(1, 1), (3, 2), (0, 0), (0, 0)][outsider]


def clock(q, changed=False):
    for t in CYCLES:
        if set(t) <= set(q):
            return PHASE[q[locations(q, t)[changed]]]
    a = [PHASE[x] for x in q if x in CYCLES[0]]
    assert len(a) in (1, 2)
    return (sum(a) * len(a)) % 3  # 1 and 2 are their own inverses


def charge(q):
    a, _, c, d = q
    if any(set(a+c+d) == set(t) for t in CYCLES):
        return (PHASE[c]-PHASE[d]) % 3
    return 0


def difference(n, t):
    a, b, c = t
    return sum(n[a+x+c+b]-n[a+x+b+c] for x in BELLS if x not in t)


def shift(n):
    return sum(difference(n, t) for t in CYCLES) % 3


def quartet(s):
    d, e, f, g = s
    return s, e+d+f+g, d+e+g+f, e+d+g+f


def local():
    """Check the clocks, including cancellation on the quotient by g."""
    delta = {}
    for r in sorted(EVEN):
        q, u = r[:4], P[r][:4]
        assert B[r][:4] == u
        assert (clock(q.translate(G))-clock(q)) % 3 == 1
        assert (clock(q, True)-clock(q)) % 3 == charge(q)
        assert charge(q.translate(G)) == charge(q)
        d = (clock(u)-clock(q, True)) % 3
        assert delta.setdefault(r[3:], d) == d
    assert len(delta) == 840
    assert all(delta[s] == delta[s.translate(G)] for s in delta)
    quot = {rep(s) for s in delta}
    assert len(quot) == 280
    for s in quot:
        assert len(set(map(rep, quartet(s)))) == 4
        assert sum(delta[w] for w in quartet(s)) % 3 == 0
    assert sum(delta[s] for s in quot) % 3 == 0
    print("Clock checked on 2,520 starts. Residuals cancel on 70 quartets of orbits.")


def coeff(t):
    """The four terms of the integer formula, for every outside x."""
    a, b, c = t
    for x in BELLS:
        if x not in t:
            yield a+x+c+b, 1
            yield a+x+b+c, -1
            yield b+a+c+x, 1
            yield c+a+b+x, -1


def tensor(n):
    return {t: sum(n[q]*sign for q, sign in coeff(t)) for t in TRIPLES}


def triple_checks():
    """Equalities over the integers, before imposing balance on examples."""
    letter = '1'
    triple = '123'
    weight = {}
    # Test with f the indicator of 1. Relabelling supplies all other f and T.
    for q in INDEX:
        if set(triple) <= set(q):
            weight[q] = [int(q[i] == letter) for i in locations(q, triple)]
        else:
            weight[q] = [0, 0]
    other = {}
    for r in EVEN:
        a, b, c = r[:3]
        delta = weight[P[r][:4]][0] - weight[r[:4]][1]
        if set(a+b+c) == set(triple):
            assert delta == (c == letter) - (a == letter)
        else:
            assert other.setdefault(r[3:], delta) == delta
    assert len(other) == 816
    for s in other:
        assert sum(other[w] for w in quartet(s)) == 0
    print("Integer transfer checked on 2,520 starts.")


def parity_checks():
    base, faces = equations(space()[1])
    forms = [sum(1 << INDEX[q] for q, _ in coeff(t)) for t in TRIPLES]
    checks = [sum(1 << j for j, t in enumerate(TRIPLES) if set(a) <= set(t))
              for k in (1, 2) for a in combinations(BELLS, k)]
    assert len(basis(checks)) == 21
    assert len(basis(base + forms)) - len(basis(base)) == 14
    assert len(basis(base + faces + forms)) == len(basis(base + faces))
    for w in checks:
        v = reduce(xor, (f for j, f in enumerate(forms) if w >> j & 1))
        assert len(basis(base + [v])) == len(basis(base))
    from split_sign import D_FORMS, E_FORMS
    combined = base + D_FORMS + E_FORMS
    assert len(basis(combined + forms)) == len(basis(combined)) + 14
    print("14 binary dimensions. All singleton and pair sums vanish.")


def wedge(starts, places):
    ans = Counter()
    for r in starts:
        key = [r[j-1] for j in places]
        ans[''.join(sorted(key))] += (-1)**sum(a > b for a, b in combinations(key, 2))
    return ans


def inspect(path):
    seen = set()
    for (k, *_), s, _ in read_kinds(path):
        code, _ = canonical(s)
        if code in seen:
            continue
        seen.add(code)
        n = counts(s)
        h = tensor(n)
        d = {''.join(t): sum(n[q]*sign for q, sign in coeff(t))
             for t in permutations(BELLS, 3)}
        for t, value in d.items():
            assert value == d[t[1:]+t[0]] == -d[t[::-1]]
        p = wedge(s, (1, 3, 4))
        assert p == wedge(s, (2, 3, 4))
        assert all(p[t] == -3*h[t] for t in TRIPLES)
        a = wedge(s, (1, 2))
        assert all(sum(d[x+i+j] for x in BELLS if x not in i+j) == 2*a[i+j]
                   for i, j in combinations(BELLS, 2))
        rev = tensor({q: n[q[1]+q[0]+q[3]+q[2]] for q in INDEX})
        assert all(rev[t] == -h[t] for t in TRIPLES)
        print(k, "nonzero", sum(x != 0 for x in h.values()),
              "odd", sum(x % 2 for x in h.values()))
    assert len(seen) == 34


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    local()
    triple_checks()
    parity_checks()
    if len(argv) > 1:
        inspect(argv[1])
