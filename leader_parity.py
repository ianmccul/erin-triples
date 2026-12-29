"""Parity of agreements between leaders. See leader-parity.md.

The formal identities and ranks use only the linear six and joint equations.
Run with the pinned kinds60.txt to also evaluate the known examples.
"""
import argparse
from collections import defaultdict
from functools import reduce
from operator import xor

from boundary_space import N, P_ORDER, POS, basis, combine, kernel, mask, reduce_by
from check_fields import canonical, components, counts
from check_kinds import BACK, read_kinds
from check_parts import BELLS
from face_form import EQUATIONS, FULL, NAME
from heptagon import COURSES, FACTOR, P, diagram, requirements, singleton_names
from pair_minimum import inverse, product
from pair_sign import WORDS
from rear_pairs import (ALL, ROTATE, SAME, Domain, direct, indices, polar, quadratic,
                        rank, reference, total, triple, value)

FIRST = ('6231745',)
SECOND = ('7231645',)
ASYM = ('7241356', '4261357', '6271345')
BOTH = ('3162547', '1372456', '6123745')
FRONT = '2314567'
EXTRA = ('4132657',)


def label(r):
    """Leader, unordered seconds and thirds, then the pairing 45|67."""
    a, b, c, d, e, f, g = r
    back = sorted((''.join(sorted(d+e)), ''.join(sorted(f+g))))
    return a+''.join(sorted(b+c))+''.join(back)


def groups():
    table = defaultdict(int)
    for i, r in enumerate(P_ORDER):
        table[label(r)] |= 1 << i
    assert len(table) == 315 and all(x.bit_count() == 8 for x in table.values())
    return table


def charges(key):
    a, b, c, d, e, f, g = key

    def delta(j):
        return NAME[a+b+c+j] ^ NAME[c+a+j+b] ^ NAME[a+c+b+j] ^ NAME[b+a+j+c]

    u = reduce(xor, (NAME[a+b+c+j] ^ NAME[a+c+b+j] for j in d+e+f+g))
    return u, delta(d), delta(e)


def test_rule(w, table):
    """Sum of products of a start bit with an eight-start parity."""
    return [reduce(xor, (table[label(product(r, v))] for v in w)) for r in P_ORDER]


def verify():
    table = groups()
    eq = basis(EQUATIONS)
    xs = kernel(EQUATIONS, N)
    assert len(xs) == 931

    def red(x):
        return reduce_by(x, eq)

    u, delta, e = [], [], []
    for t, bit in table.items():
        s, b, c = charges(t)
        assert not red(s ^ b ^ c ^ bit)
        u.append(s)
        delta.extend((b, c))
        e.append(bit)
    assert all(not value(x, FULL) for x in u+delta+e)
    ranks = [len(basis(map(red, a))) for a in (u, delta, u+delta, e)]
    print('U, Delta, combined, eight-start ranks', *ranks)
    assert ranks == [49, 21, 70, 70]

    a = reference((*WORDS[1:3], SAME, ROTATE, FRONT))
    asym = reference(WORDS[3:])
    both = total(a, asym)
    for mat, words in [(a, FIRST), (a, SECOND), (asym, ASYM), (both, BOTH)]:
        err = total(mat, test_rule(words, table))
        der = polar(err)
        # Test the constant, linear and quadratic differences on the affine coset.
        assert not quadratic(FULL, err)
        assert not red(combine(FULL, der))
        assert all(not quadratic(x, err) and not red(combine(x, der)) for x in xs)
        print('Verified', *words)

    for mat, expected in [(a, 140), (asym, 42), (both, 140)]:
        der = polar(mat)
        rank = len(basis(red(combine(x, der)) for x in xs))
        print('Polar rank', rank)
        assert rank == expected


def shortest():
    """Lower bounds even on exact, one-per-six balanced selections."""
    dom = Domain(ALL)
    tests = list(dom.examples('pair-witnesses.txt'))
    assert len(tests) == 232

    def column(form):
        return sum(value(x, form) << i for i, x in enumerate(tests))

    probes = {}
    for k, bit in groups().items():
        # Identity contributes 840. Other involutions count each pair twice.
        form = reduce(xor, (dom.code(P_ORDER[j]) for j in indices(bit)
                            if inverse(P_ORDER[j]) != P_ORDER[j]), 0)
        probes[k] = column(form)
    alpha, a, b = map(column, triple(dom))
    assert {k for k, v in probes.items() if v == a} == set(FIRST+SECOND)
    words = set(probes.values())
    assert len(words) == 296 and 0 in words
    assert all(u ^ v not in {alpha, a ^ alpha} for v in words for u in words)
    assert rank(words) == 23 and rank(words | {b}) == 24
    print('On balanced witnesses, two single tests for A, minimum three for each of')
    print('alpha and A+alpha. No sum of tests gives B.')


def paired(path):
    """Count unselected ends of eligible heptagon edges, with multiplicity."""
    rule = test_rule(EXTRA, groups())
    seen, total_tests = set(), 0
    for (kind, *_), s, _ in read_kinds(path):
        key = canonical(s)[0]
        if key in seen:
            continue
        seen.add(key)
        n = counts(s)
        changes = list(components(s))
        fixed, variable, possible = requirements(s, changes)
        courses = {c for c in COURSES if all(n[P[r][:4]] == 1 for r in c) and possible(c)}
        assert all(c <= fixed for c in courses)
        ends = [t for c in courses for r in c if n[P[FACTOR[r][0]][:4]] >= 2
                for t in FACTOR[r]]
        assert len(ends) == {14: 42, 33: 24}.get(kind, 0)
        # E depends only on joint counts, so each probe is linear at fixed n.
        def test(u):
            absent = sum(r not in u for r in ends)
            assert absent % 2 == 0
            got = quadratic(mask(u), rule)
            assert got == (absent//2) % 2 == quadratic(mask(BACK[r] for r in u), rule)
            return absent//2

        assert test(s) == 0
        total_tests += 1
        for i, part in enumerate(changes):
            for v in part:
                if not v:
                    continue
                m = test(s ^ v)
                total_tests += 1
                if kind == 33 and len(part) == 163:
                    assert m == len(diagram(singleton_names(s ^ v, n)))
                else:
                    assert m == 0
        if kind == 33:
            main, = [i for i, g in enumerate(changes) if len(g) == 163]
            assert all(variable[p][0] == main for p in ends if p in variable)
    assert len(seen) == 34 and total_tests == 844
    print('Checked missing endpoints on 34 patterns with 810 independent changes.')


def examples(path):
    table = groups()
    rules = [test_rule(w, table) for w in (FIRST, SECOND, ASYM, BOTH)]
    for (kind, *_), starts, _ in read_kinds(path):
        x = mask(starts)
        alpha, a, b = direct(starts)
        got = [quadratic(x, mat) for mat in rules]
        assert got == [a, a, alpha, a ^ alpha]
        weight = sum(value(x, e) for e in table.values())
        print(kind, weight, alpha, a, b)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('data', nargs='?')
    cli.add_argument('--shortest', action='store_true')
    args = cli.parse_args()
    verify()
    if args.shortest:
        shortest()
    if args.data:
        examples(args.data)
        paired(args.data)
