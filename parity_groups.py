"""Subgroups needed for the joint-parity tests. Standard library only.

The numbering is obtained by enumeration. A test can be run using just
its listed generators, with no dependence on this enumeration.
"""

from array import array
from collections import Counter
from functools import cache

from check_parts import BELLS, ROWS


# Each row gives the order, dimension of fixed fields and generators.
TESTS = {
    47: (16, 20, '1234576 1235467 1452367'),
    49: (12, 25, '1235476 1462735'),
    50: (12, 23, '1235476 2143576'),
    51: (12, 23, '1234576 1243657'),
    52: (12, 19, '2315674'),
    53: (12, 26, '1325476 2136745'),
    54: (12, 20, '1235476 2143567'),
    55: (12, 20, '1235476 1456723'),
    56: (12, 19, '1234675 2341576'),
    57: (12, 20, '1234576 2145367'),
    58: (12, 24, '1234576 2143657'),
    59: (12, 19, '1235476 2314675'),
    60: (12, 21, '1235476 2316745'),
    61: (12, 17, '1234675 1235476'),
    62: (10, 24, '2145673'),
    63: (10, 31, '1245673 2137654'),
    64: (10, 25, '1235476 1243657'),
    65: (9, 23, '1234675 1342567'),
    66: (8, 34, '1235476 1452376'),
    67: (8, 31, '1235476 1324657'),
    68: (8, 32, '1234576 1345267'),
    69: (8, 36, '1234576 1326745'),
    70: (8, 36, '1234576 1325467 1452367'),
    71: (8, 33, '1234576 1236745'),
    72: (8, 36, '1234576 1235467 1324567'),
    73: (7, 33, '2345671'),
}

GROUP = sorted(ROWS)
INDEX = {g: i for i, g in enumerate(GROUP)}
assert GROUP[0] == BELLS
INVERSE = [INDEX[''.join(str(g.index(i)+1) for i in BELLS)] for g in GROUP]
TRANSLATE = [str.maketrans(BELLS, g) for g in GROUP]
ADJACENT = [INDEX[BELLS[:i]+BELLS[i+1]+BELLS[i]+BELLS[i+2:]] for i in range(6)]


@cache
def multiplication(i):
    """Entry j is j followed by i."""
    return array('H', (INDEX[g.translate(TRANSLATE[i])] for g in GROUP))


@cache
def conjugacy(i):
    g = GROUP[INVERSE[i]]
    m = multiplication(i)
    return array('H', (m[INDEX[g.translate(t)]] for t in TRANSLATE))


def generated(generators, initial=(0,)):
    maps = list(map(multiplication, generators))
    seen, todo = set(initial), list(initial)
    for u in todo:
        for t in maps:
            v = t[u]
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return frozenset(seen)


def conjugates(h):
    """All conjugates by closing under the adjacent transpositions."""
    seen, todo = {h}, [h]
    for group in todo:
        for a in ADJACENT:
            t = conjugacy(a)
            k = frozenset(t[i] for i in group)
            if k not in seen:
                seen.add(k)
                todo.append(k)
    return seen


def extensions(h, generators):
    """Representatives for adjoining one generator to H.

    Replacing g by hg, gh or its inverse does not change <H,g>.
    """
    todo = set(range(len(GROUP))) - h
    maps = list(map(multiplication, generators))
    while todo:
        x = min(todo)
        yield x
        search = [x]
        todo.remove(x)
        for v in search:
            for w in [INVERSE[v], *(t[v] for t in maps)]:
                if w in todo:
                    todo.remove(w)
                    search.append(w)


def classes():
    trivial = frozenset([0])
    found = [((), trivial, 1)]
    seen = {trivial}
    for generators, h, _ in found:
        for a in extensions(h, generators):
            new = generators + (a,)
            k = generated(new, h)
            if k not in seen:
                members = conjugates(k)
                assert not seen & members
                seen.update(members)
                found.append((new, k, len(members)))
    assert len(found) == 96 and len(seen) == 11_300
    return sorted(((len(h), n, [GROUP[i] for i in gen])
                   for gen, h, n in found), reverse=True)


def check():
    if not __debug__:
        raise ValueError("Keep assertions enabled.")
    subgroups = classes()
    print("Subgroups 11300, conjugacy classes", len(subgroups), flush=True)
    targets = {}
    sizes = Counter()
    for i, (order, _, gen) in enumerate(subgroups):
        if order in {7, 8, 9, 10, 12, 16}:
            target, _, words = TESTS[i]
            assert order == target and gen == words.split()
            targets[i] = conjugates(generated([INDEX[g] for g in gen]))
            sizes[order] += 1
    assert set(targets) == set(TESTS)
    print("Classes tested by order", dict(sorted(sizes.items())))
    for order, _, gen in subgroups:
        h = generated([INDEX[g] for g in gen])
        assert order == len(h)
        possible = {k: group for k, group in targets.items() if order % TESTS[k][0] == 0}
        if order >= 7:
            assert any(g <= h for orbit in possible.values() for g in orbit)
    print("Every group of order at least 7 contains a conjugate of a test group.")


if __name__ == "__main__":
    check()
