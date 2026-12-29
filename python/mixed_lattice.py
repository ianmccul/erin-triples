"""All additive tests on starts and calls of bobs-only Erin Triples.

The integer lattice calculation needs only the seven small witnesses in
additive-blocks.txt. Supply kinds60.txt as well to check the scope of the
tests over all fillings of the 34 known count patterns. See mixed-lattice.md.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations
from math import gcd
from pathlib import Path
from random import Random

from boundary import B, BOBS, D, P
from check_fields import canonical, components, counts
from check_kinds import DST, SRC, count, read_kinds
from check_parity import INDEX, JOINT, geometry
from check_parts import BELLS, EVEN, ROWS, SLOW, ring
from heptagon import requirements
from local_sign import bob_complete

MIXED = (6, 23, 29)
NO_PLAIN = MIXED + (11, 20)
INDEX_MIXED = 2 * 3**35 * 5**8
# Generators of the even relabellings and an odd relabelling with reversal.
GENERATORS = ('2314567', '2345671', '2134567')


def read_examples():
    text = (Path(__file__).resolve().parents[1] / 'data' / 'additive-blocks.txt').read_text()
    cases = {}
    for section in text.strip().split('\n\n'):
        head, *lines = section.splitlines()
        kind = int(head.removeprefix('# '))
        succ, seen = {}, set()
        for line in lines:
            r, seq = line.split()
            u = r
            for call in seq:
                assert call in 'PB' and u in EVEN and u not in succ
                *six, v = ring(u, SLOW + ('5' if call == 'B' else '7'))
                assert v == (B if call == 'B' else P)[u]
                seen.update(six)
                succ[u] = v
                u = v
            assert r == u
            if kind in NO_PLAIN:
                assert 'B' in seq
            if kind in MIXED:
                assert 'P' in seq
        assert seen == ROWS and len(succ) == len({r[3:] for r in succ}) == 840
        assert count(succ) == len(lines) and set(succ) == set(succ.values())
        assert kind not in cases
        cases[kind] = succ
    assert set(cases) == {*NO_PLAIN, 14, 50} and count(cases[50]) == 43
    return cases


def check_mixed(succ):
    assert len(succ) == len({r[3:] for r in succ}) == 840
    assert set(succ) == set(succ.values())
    sizes = []
    rest = set(succ)
    while rest:
        u = head = min(rest)
        calls = set()
        n = 0
        while u in rest:
            rest.remove(u)
            assert succ[u] in (B[u], P[u])
            calls.add(succ[u] == B[u])
            u = succ[u]
            n += 1
        assert head == u and len(calls) == 2
        sizes.append(n)
    return sorted(sizes)


def moves(succ):
    """Generate the kernel on calls and the kernel at fixed counts."""
    change = succ.copy()
    for u in SRC['1267']:
        change[u] = P[u] if succ[u] == B[u] else B[u]
    assert check_mixed(change) == [30, 32, 307, 471]
    old = set('1453627 1457263 4513276 4517632'.split())
    new = set('1453276 1457632 4513627 4517263'.split())
    assert old <= succ.keys() and new <= EVEN and not new & succ.keys()
    other = (set(succ)-old) | new
    assert counts(other) == counts(set(succ))
    assert check_mixed(bob_complete(other)) == [30]*3 + [54]*3 + [84]*2 + [138, 282]
    # The sign of a difference does not matter for the integer span.
    copies = set()
    joints = set()
    for g in EVEN:
        t = str.maketrans(BELLS, g)
        copies.add(frozenset(frozenset(r.translate(t) for r in a) for a in (old, new)))
        joints.add('1267'.translate(t))
    assert joints == set(SRC) and len(copies) == 70*6*3
    for both in copies:
        a, b = both
        assert len(a) == len(b) == 4
        assert {r[3:] for r in a} == {r[3:] for r in b}
        assert {r[:3] for r in a} == {r[:3] for r in b}
        edges = {(r[3], r[4]) for r in a}
        assert len(edges) == 4 and all(x != y for x, y in edges)
        for j in (3, 4):
            assert len({r[j] for r in a}) == 2
            assert Counter((r[:3], r[j]) for r in a) == Counter((r[:3], r[j]) for r in b)
    print('One Q-set switch gives all 840 joints. One face switch gives all 1,260 choices.')


def equations():
    """Homogeneous conditions for differences of integer joint counts."""
    for slots in geometry()[1]:
        assert len(slots) == 24
        for i in range(8):
            yield {q: 1 for q in slots[3*i:3*i+3]}
        for i in range(3):
            yield {q: 1 if j < 4 else -1 for j, q in enumerate(slots[i::3])}


def add(dest, src, scale):
    for name, value in src.items():
        dest[name] = dest.get(name, 0) + scale*value
        if not dest[name]:
            del dest[name]


@cache
def coordinates():
    """Use only pivots +1 and -1, so these are exact integer coordinates."""
    eq = list(equations())
    free = set(JOINT)
    order = []
    while eq:
        weights = Counter(q for row in eq for q in row)
        _, _, q, i = min(((len(row)-1)*(weights[q]-1), len(row), q, i)
                         for i, row in enumerate(eq) for q, c in row.items() if abs(c) == 1)
        row = eq.pop(i)
        order.append((q, row))
        free.remove(q)
        for other in eq:
            if q in other:
                add(other, row, -other[q]*row[q])
                assert q not in other
        eq = [u for u in eq if u]
    assert len(free) == 231 and len(order) == 609
    return sorted(free), order


def project(form):
    z = form.copy()
    for q, row in coordinates()[1]:
        if q in z:
            add(z, row, -z[q]*row[q])
    return [z.get(q, 0) for q in coordinates()[0]]


def move(q, g):
    if g not in EVEN:
        q = q[1]+q[0]+q[3]+q[2]
    return q.translate(str.maketrans(BELLS, g))


def signed_orbit(q, generators):
    """Sum each name once. A reversal changes the coefficient sign."""
    stack = [q]
    out = {q: 1}
    while stack:
        u = stack.pop()
        for g in generators:
            v = move(u, g)
            sign = out[u] if g in EVEN else -out[u]
            if v not in out:
                out[v] = sign
                stack.append(v)
            assert out[v] == sign
    return out


def seeds():
    lead = {q: 1 for q in JOINT if min(q) == q[0]}
    a = {}
    for q, c in zip(('1523', '1526', '2536', '2653'), (1, 1, 1, -1)):
        orbit = signed_orbit(q, ('1234576', '1342657'))
        assert len(orbit) == 18 and not a.keys() & orbit.keys()
        add(a, orbit, c)
    b = {}
    for q, c in zip(('1426', '2416', '1654', '4657'), (1, 1, 2, 1)):
        orbit = signed_orbit(q, ('1234576', '2316745'))
        assert len(orbit) == (8 if q == '4657' else 24) and not b.keys() & orbit.keys()
        add(b, orbit, c)
    assert len(lead) == 210 and sum(a.values()) == sum(b.values()) == 0
    return {2: lead, 3: a, 5: b}


def independent(initial, p, close=True):
    """Basis of the translates, taken on the integer solution space modulo p."""
    stack = list(initial)
    pivots, kept = {}, []
    while stack:
        form = stack.pop()
        v = [x % p for x in project(form)]
        for i, x in enumerate(v):
            if not x:
                continue
            if i not in pivots:
                inv = pow(x, -1, p)
                pivots[i] = [r*inv % p for r in v]
                kept.append(form)
                if close:
                    for g in GENERATORS:
                        stack.append({move(q, g): c for q, c in form.items()})
                break
            z = pivots[i]
            for j in range(i, len(v)):
                v[j] = (v[j]-x*z[j]) % p
    return kept


def tests():
    # The orbit method uses invariance of the equations under relabelling
    # and simultaneous relabelling and reversal.
    eq = {tuple(sorted(e.items())) for e in equations()}
    for g in GENERATORS:
        for terms in eq:
            renamed = [(move(q, g), value) for q, value in terms]
            assert any(tuple(sorted((q, c*t) for q, c in renamed)) in eq for t in (1, -1))
    forms = {p: independent([z], p) for p, z in seeds().items()}
    assert {p: len(v) for p, v in forms.items()} == {2: 1, 3: 35, 5: 8}
    triples = [{q: value for d in BELLS if d not in a+b+c for q, value in
                ((a+b+c+d, 1), (a+c+b+d, 1), (b+a+c+d, -1), (b+c+a+d, -1))}
               for a, b, c in permutations(BELLS, 3) if b < c]
    assert len(independent(triples, 3, False)) == 20
    assert len(independent(forms[3]+triples, 3, False)) == 35
    print('Independent congruences', {p: len(v) for p, v in forms.items()})
    return forms


def failed(starts, forms):
    n = counts(starts)
    return tuple(p for p, tests in forms.items()
                 if any(sum(c*n[q] for q, c in v.items()) % p for v in tests))


def determinant(matrix):
    """Fraction-free elimination with exact divisions."""
    a = [row.copy() for row in matrix]
    size = len(a)
    sign = previous = 1
    for j in range(size-1):
        if not a[j][j]:
            i = next((i for i in range(j+1, size) if a[i][j]), None)
            if i is None:
                return 0
            a[i], a[j] = a[j], a[i]
            sign = -sign
        pivot = a[j][j]
        top = a[j][j+1:]
        for i in range(j+1, size):
            x = a[i][j]
            if x or pivot != previous:
                a[i][j+1:] = [(pivot*u-x*v)//previous for u, v in zip(a[i][j+1:], top)]
        previous = pivot
    return sign*a[-1][-1]


def minors(cases):
    """Two relatively prime determinants after taking out the predicted index."""
    free, _ = coordinates()
    rows, base = [], None
    for kind, size in zip(NO_PLAIN, (252, 315, 210, 120, 420), strict=True):
        n = counts(set(cases[kind]))
        for e in equations():
            assert sum(value*(n[q]-1) for q, value in e.items()) == 0
        orbit = sorted({bytes(n[q.translate(t)] for q in JOINT)
                        for t in (str.maketrans(BELLS, g) for g in EVEN)})
        assert len(orbit) == size
        for r in orbit:
            a = [r[INDEX[q]] for q in free]
            if base is None:
                base = a
            if a != base:
                rows.append([v-u for u, v in zip(base, a, strict=True)])
        if kind not in (29, 20):
            continue
        target, end = (INDEX_MIXED, 5) if kind == 29 else (1, 3)
        # The seed merely specifies a row subset for a determinant.
        # Nothing about a random sample is used as a statistical argument.
        common = 0
        for seed in (0, end):
            sample = Random(seed).sample(rows, 231)
            d = determinant(sample)
            common = gcd(common, d)
            print('Through', kind, 'seed', seed, 'determinant', d, flush=True)
        print('GCD', common, flush=True)
        assert common == target


def fixed_fives(starts):
    """Find five-bob blocks forced for every filling of these counts."""
    fixed, _, possible = requirements(starts, list(components(starts)))
    return [cycle for cycle in BOBS
            if all(r in fixed and B[r] in fixed and not possible((P[r], D[r]))
                   for r in cycle)]


def check_patterns(data, forms):
    seen = set()
    bad = {}
    for (k, *_), s, _ in read_kinds(data):
        key = canonical(s)[0]
        if key in seen:
            continue
        seen.add(key)
        missed = failed(s, forms)
        if missed:
            fives = fixed_fives(s)
            bad[k] = missed, len(fives)
            print('Kind', k, 'fails modulo', missed, 'common forced fives', len(fives))
    assert len(seen) == 34 and bad == {
        11: ((2,), 21), 14: ((2,), 21), 20: ((3, 5), 12), 25: ((3,), 24),
        26: ((3,), 36), 30: ((3,), 12), 31: ((3,), 24), 32: ((3,), 72),
        34: ((3,), 84), 38: ((3,), 24), 60: ((3, 5), 16)}
    print('Checked all 34 count patterns.')


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', nargs='?', help='pinned kinds60.txt')
    args = parser.parse_args()
    cases = read_examples()
    moves(cases[6])
    forms = tests()
    assert all(not failed(set(cases[k]), forms) for k in (*MIXED, 50))
    assert failed(set(cases[11]), forms) == failed(set(cases[14]), forms) == (2,)
    assert failed(set(cases[20]), forms) == (3, 5)
    minors(cases)
    if args.data:
        check_patterns(args.data, forms)


if __name__ == '__main__':
    main()
