"""Four parity bits from the calling in Erin Triples with bobs only.

Prove the separation on the 34 known count patterns, using their covering
by the 60 families. The --minimum option also checks the optimality claims.
See call-words.md.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache, reduce
from itertools import combinations, product
from operator import xor

from boundary_space import basis, combine, indices, span
from check_kinds import read_kinds
from mixed_census import ARC, Family, pieces
from mixed_lattice import read_examples

# In a cyclic tally replace an initial or terminal plain by the shorter
# word minus the corresponding word with a bob. The empty word has count 840.
WORDS = ['B'] + ['B'+''.join(t)+'B' for n in range(4) for t in product('PB', repeat=n)]
FIVE = [''.join(t) for t in product('PB', repeat=5)]
TEST = (('PBPBP',), ('BBPBB', 'PBBBP'), ('BBPPB', 'BPPBP'), ('B', 'BBBB', 'BPBPB'))
OTHER = (('PPP', 'BBB'), ('BP', 'BPPPP'), ('BBB', 'BBPBB'), ('PBBB', 'PPBBP', 'PBBPP'))
SEVEN = 'B BBPBB BPBPB BPPBB PBBBP PBPBP PBPPB'.split()


@cache
def form(w):
    if not w:
        return 0
    if w.startswith('P'):
        return form(w[1:]) ^ form('B'+w[1:])
    if w.endswith('P'):
        return form(w[:-1]) ^ form(w[:-1]+'B')
    return 1 << WORDS.index(w)


def forms(tests):
    return [reduce(xor, map(form, group)) for group in tests]


FOUR = forms(TEST)
EXTRA = forms(OTHER)
REVERSE = [form(t[::-1]) for t in WORDS]
PACK = {w: sum(1 << j for j, t in enumerate(WORDS) if w.startswith(t)) for w in FIVE}


def project(x, fs):
    return sum(1 << j for j, f in enumerate(fs) if (x & f).bit_count() % 2)


def direct(table):
    """Tally all five-letter words from the actual cyclic successor map."""
    counts = Counter()
    for h in table:
        word = ''
        for _ in range(5):
            v = table[h]
            word += ARC[h, v][1]
            h = v
        counts[word] += 1

    def number(t):
        return sum(n for w, n in counts.items() if w.startswith(t))

    x = sum(1 << j for j, t in enumerate(WORDS) if number(t) % 2)
    assert all((x & form(w)).bit_count() % 2 == number(w) % 2 for w in FIVE)
    totals = tuple(sum(number(w) for w in group) for group in TEST)
    assert project(x, FOUR) == sum((v % 2) << j for j, v in enumerate(totals))
    return x, totals


def polynomial(case):
    """Vector-valued Boolean polynomial in the disjoint switch bits."""
    partial = defaultdict(int)

    def visit(h, word, pos, neg):
        if len(word) == 5:
            partial[pos, neg] ^= PACK[word]
            return
        for v, a, b in case.options[h]:
            if not (a & neg or b & pos):
                visit(v, word+ARC[h, v][1], pos | a, neg | b)

    for h in case.base:
        visit(h, '', 0, 0)
    # Expand the negative literals (1+x) over all subsets.
    coefficients = defaultdict(int)
    for (pos, neg), v in partial.items():
        if not v:
            continue
        t = neg
        while True:
            coefficients[pos | t] ^= v
            if not t:
                break
            t = (t-1) & neg
    return {x: v for x, v in coefficients.items() if v}


def restrict(poly, on, off):
    result = defaultdict(int)
    for x, v in poly.items():
        if not (x & off):
            result[x & ~on] ^= v
    return {x: v for x, v in result.items() if v}


def components(poly):
    remaining = set(poly) - {0}
    while remaining:
        variables = remaining.pop()
        while True:
            touching = {x for x in remaining if x & variables}
            if not touching:
                break
            for x in touching:
                variables |= x
            remaining -= touching
        yield variables, [(x, y) for x, y in poly.items() if x & variables]


def distribution(poly, free):
    """Count each answer by combining the disjoint components by XOR."""
    out = Counter({poly.get(0, 0): 1})
    unused = free
    for variables, terms in components(poly):
        unused -= variables.bit_count()
        assert variables.bit_count() <= 15
        local = Counter()
        t = variables
        while True:
            q = 0
            for x, v in terms:
                if t & x == x:
                    q ^= v
            local[q] += 1
            if not t:
                break
            t = (t-1) & variables
        target = Counter()
        for x, c in out.items():
            for y, n in local.items():
                target[x ^ y] += c*n
        out = target
    assert unused >= 0
    out = Counter({z: c << unused for z, c in out.items()})
    assert sum(out.values()) == 1 << free
    return out


def possibilities(case, poly, cubes):
    result = Counter()
    for on, off in cubes:
        p = restrict(poly, on, off)
        result.update(distribution(p, case.n-(on | off).bit_count()))
    return result


def characterise(data):
    # Three sets of answers, closed under reversal after the loop.
    mixed, no_fives, odd = set(), set(), set()
    seen = set()
    odd_kinds = set()
    for value in read_kinds(data):
        case = Family(*value)
        k = case.kind
        assert k not in seen
        seen.add(k)
        clear = list(pieces(case.bob_blocks))
        if not (clear or case.odd):
            continue
        poly = polynomial(case)
        for setting in (0, (1 << case.n)-1, 0x5a53aad % (1 << case.n)):
            x, _ = direct(case.setting(setting))
            assert x == reduce(xor, (v for u, v in poly.items() if u & setting == u), 0)
        if case.odd:
            assert not clear
            odd_kinds.add(k)
            tally = distribution(poly, case.n)
            odd.update(tally)
            kind = 'odd'
        else:
            tally = possibilities(case, poly, clear)
            no_fives.update(tally)
            small = possibilities(case, poly, pieces(case.bob_blocks+case.plain_blocks))
            mixed.update(small)
            kind = 'no five'
        print('Kind', k, kind, 'settings', sum(tally.values()), 'answers', len(tally),
              'four bits', sorted({display(project(x, FOUR)) for x in tally}), flush=True)
    assert seen == set(range(1, 61)) and odd_kinds == {14, 50, 51, 53, 54, 56}
    for group in (mixed, no_fives, odd):
        group.update({combine(x, REVERSE) for x in group})
    assert mixed == no_fives and len(mixed) == 74 and len(odd) == 2128
    assert {project(x, FOUR) for x in mixed} == {0, 1, 4, 8}
    assert {project(x, FOUR) for x in odd} == {5, 6, 9, 10, 11, 12, 13, 14, 15}
    assert not any(project(x, EXTRA) for x in mixed)
    assert len(basis(mixed)) == 11
    assert len(basis(EXTRA + [form('BBBBB')])) == 5
    for x in mixed | odd:
        w = project(x, FOUR)
        a, b, c, d = (w >> i & 1 for i in range(4))
        assert (w.bit_count() >= 2) == (x in odd) == ((a | b)*(c ^ d) ^ c*d)
    print('Distinct parity lists, including reversal', len(mixed), len(odd))
    return mixed, odd


def display(value):
    return format(value, '04b')[::-1]


def examples():
    for k, succ in read_examples().items():
        x, totals = direct({r[3:]: u[3:] for r, u in succ.items()})
        print('Example', k, totals, display(project(x, FOUR)))
    assert all(form(t) == form(t[::-1]) for t in ('B', 'PBPBP', 'BBPBB', 'PBBBP', 'BBBB', 'BPBPB'))
    assert FOUR == forms(tuple(tuple(t[::-1] for t in v) for v in TEST))


def raw_minimum(diffs):
    """Hit the support of every difference with a set of individual words."""
    columns = {}
    for j in range(1, 6):
        for letters in product('BP', repeat=j):
            w = ''.join(letters)
            columns.setdefault(form(w), w)
    assert len(columns) == 53 and all(columns)
    rows = sorted((project(x, columns) for x in diffs), key=int.bit_count)
    # The bit sets give all differences missed by each possible test.
    missed = [sum(1 << i for i, t in enumerate(rows) if not (t >> j & 1))
              for j in range(len(columns))]
    full = (1 << len(rows))-1
    # Pairwise disjoint rows require distinct tests. Use a small initial
    # segment for this optional pruning, leaving the other rows for search.
    early = (1 << 48)-1

    def search(todo, allowed, room, chosen):
        if not todo:
            yield chosen
            return
        if not room:
            return
        used = needed = 0
        for i in indices(todo & early):
            h = rows[i] & allowed
            if not h:
                return
            if not (h & used):
                needed += 1
                used |= h
                if needed > room:
                    return
        # Branch on the first chosen bit that hits this unsolved difference.
        j = (todo & -todo).bit_length()-1
        for i in indices(rows[j] & allowed):
            allowed ^= 1 << i
            yield from search(todo & missed[i], allowed, room-1, chosen | (1 << i))

    possible = list(search(full, (1 << len(columns))-1, 7, 0))
    assert len(possible) == len(set(possible)) == 20
    assert {x.bit_count() for x in possible} == {7}
    print('Minimum individual words 7, optimal sets up to identical columns', len(possible))
    for x in possible:
        # Could four parity sums of these seven tests suffice? The kernel
        # would have dimension at least three. Look for a three-space
        # missing every projected difference.
        residuals = [list(columns)[j] for j in indices(x)]
        forbidden = set(project(t, residuals) for t in diffs)
        allowed = set(range(1, 128)) - forbidden
        for group in combinations(allowed, 3):
            assert len(basis(group)) < 3 or forbidden.intersection(span(group))
    print('Four parity sums require at least eight distinct words.')


def optimality(mixed, odd):
    diffs = {x ^ y for x in mixed for y in odd}
    assert len(diffs) == 23220 and 0 not in diffs
    # The 8 short basis words determine all tallies up to length four.
    assert any(not (z & 255) for z in diffs)
    assert all(project(z, list(map(form, SEVEN))) for z in diffs)
    # Any map to at most three bits must kill a nonzero member of this space.
    g = [50188, 16481, 51767, 1834]
    assert len(basis(g)) == 4 and set(span(g)[1:]) <= diffs
    assert not any(project(t, FOUR) == 0 for t in diffs)
    print('Four calls insufficient. Minimum parity sums on five calls 4.')
    ans = sorted(mixed | odd)

    def quadratic(x):
        pairs = combinations(range(16), 2)
        terms = sum(1 << j for j, (a, b) in enumerate(pairs) if x >> a & 1 and x >> b & 1)
        return 1 | (x << 1) | (terms << 17)

    rows = list(map(quadratic, ans))
    assert len(basis(rows)) == 106
    assert len(basis((u << 1) | int(x in odd) for x, u in zip(ans, rows))) == 107
    print('Quadratic interpolation inconsistent, ranks 106 and 107.')
    raw_minimum(diffs)


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', nargs='?', help='pinned kinds60.txt')
    parser.add_argument('--minimum', action='store_true')
    args = parser.parse_args()
    examples()
    if args.data:
        mixed, odd = characterise(args.data)
        if args.minimum:
            optimality(mixed, odd)
    elif args.minimum:
        parser.error('--minimum needs the catalogue')


if __name__ == '__main__':
    main()
