"""Independent finite checks of the two-alteration theorem in almost-parts.md.

The proof in the note does not require this calculation. Run without -O.
"""
from collections import Counter
from itertools import combinations, permutations

from check_parts import BELLS, EVEN

SUFFIXES = {r[3:] for r in EVEN}


def cycle(letters):
    following = dict(zip(letters, letters[1:] + letters[:1]))
    return ''.join(following.get(c, c) for c in BELLS)


def move(g, text):
    return text.translate(str.maketrans(BELLS, g))


def power(g, n):
    result = BELLS
    for _ in range(n):
        result = move(g, result)
    return result


def cycles(g):
    left = set(BELLS)
    sizes = []
    while left:
        a = next(iter(left))
        length = 0
        while a in left:
            length += 1
            left.remove(a)
            a = move(g, a)
        if length > 1:
            sizes.append(length)
    return tuple(sorted(sizes))


def orbits(items, *perms):
    left = set(items)
    while left:
        block = [left.pop()]
        for x in block:
            for g in perms:
                y = move(g, x)
                if y in left:
                    block.append(y)
                    left.remove(y)
        yield block


def return_test(p):
    # Fix C by relabelling. The other exceptional rotation is D = C g^-p.
    c = cycle('567')
    counts = Counter()
    for g in EVEN:
        inv = BELLS.translate(str.maketrans(g, BELLS))
        d = move(c, power(inv, p))
        if cycles(d) not in ((), (3,)):
            continue
        counts['closed'] += 1
        if any(len(b) % p for b in orbits(SUFFIXES, g, c)):
            continue
        counts['possible'] += 1
        assert d == c and cycles(g) == (p,)
    assert counts['possible'] == sum(cycles(g) == (p,) for g in EVEN)
    print('Parts', p, 'products passing closure', counts['closed'],
          'orbit sizes also pass', counts['possible'])


def reduce_mod(basis, row, p):
    a = {i: v % p for i, v in row.items() if v % p}
    while a:
        i = min(a)
        if i not in basis:
            u = pow(a[i], -1, p)
            basis[i] = {j: (v*u) % p for j, v in a.items()}
            return False
        k = a[i]
        for j, v in basis[i].items():
            t = (a.get(j, 0)-k*v) % p
            if t:
                a[j] = t
            else:
                a.pop(j, None)
    return True


def increment_test(p):
    letters = BELLS[:p]
    g = cycle(letters)

    def average(tail):
        values = [i for i, c in enumerate(letters) if c not in tail]
        return sum(values) * pow(len(values), -1, p) % p

    def change(s):
        return (average(s[0]+s[2:]) - average(s[1:])) % p

    blocks = list(orbits(SUFFIXES, g))
    index = {s: i for i, b in enumerate(blocks) for s in b}
    delta = {i: change(b[0]) for i, b in enumerate(blocks)}
    assert all(len(b) == p for b in blocks) and sum(delta.values()) % p == 0
    assert all(change(s) == delta[index[s]] for s in SUFFIXES)

    # A second proof. Test the increment itself in the row span modulo p,
    # using both directions of C at once since they have the same orbits.
    ranks = Counter()
    for support in combinations(BELLS, 3):
        basis = {}
        for b in orbits(SUFFIXES, cycle(''.join(support))):
            reduce_mod(basis, Counter(index[s] for s in b), p)
        ranks[len(basis)] += 1
        assert reduce_mod(basis, delta, p)
    assert ranks == ({158: 5, 168: 30} if p == 5 else {120: 35})
    print('Parts', p, 'increment in the span for all 35 supports, ranks', dict(sorted(ranks.items())))


def mixed_column(p):
    # Each even effect g is allowed for a part ending in a plain.
    # The corresponding bob gives g followed by the rotation of places 5-7.
    b = cycle('567')
    words = 0
    for g in EVEN:
        turns = (g, move(g, b))
        for code in range(1, (1 << p)-1):
            words += 1
            x = BELLS
            heads = set()
            for k in range(p):
                heads.add(x)
                x = move(x, turns[(code >> k) & 1])
            assert x != BELLS or len(heads) < p
    print('Parts', p, 'mixed last columns excluded', words)


def hand_checks():
    g = cycle('12345')
    for s, k, a, b in [('123', 1, '145', '13245'), ('126', 2, '164 235', '1345 26')]:
        for text, actual in [(a, move(power(g, k), power(cycle(s), 2))),
                             (b, move(g, cycle(s)))]:
            target = BELLS
            for part in text.split():
                target = move(cycle(part), target)
            assert target == actual
    for four in combinations(range(7), 4):
        assert {(x-y) % 7 for x, y in permutations(four, 2)} == set(range(1, 7))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    hand_checks()
    for prime in (5, 7):
        return_test(prime)
        increment_test(prime)
        mixed_column(prime)
