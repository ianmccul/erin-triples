"""Checks for four-parts.md. No example data or external libraries."""
from collections import Counter
from functools import lru_cache

from almost_parts import BELLS, cycles, move, orbits, power
from check_parts import wins
from three_intervals import C, CENTRAL
from two_departures import A4, CALL, ROWS, SIXES, TRIPLES, canonical, conjugate, inverse

FIVE = '1245673'


def classify():
    classes = Counter()
    for g in ROWS:
        d = move(C, power(inverse(g), 4))
        if d in TRIPLES:
            classes[min(conjugate(t, g) for t in CENTRAL)] += 1
    assert sum(classes.values()) == 832
    kept = Counter()
    for g, n in classes.items():
        if any(len(b) % 4 for b in orbits(SIXES, g, C)):
            continue
        typ = cycles(g)
        kept[typ] += n
        d = move(C, power(inverse(g), 4))
        if typ == (2, 4):
            assert d == C
        elif typ == (5,):
            assert g == FIVE
        elif typ == (2, 2):
            assert power(g, 2) == BELLS
        else:
            u = move(d, power(g, 2))
            v = conjugate(d, power(g, 2))
            assert canonical(u, v) == A4
    print('By cycle type after both tests', sorted(kept.items()))
    assert kept == {(2, 2): 84, (2, 4): 630, (3,): 12, (2, 2, 3): 36, (5,): 36}


def comparison():
    """K counts how many of 6 and 7 are beaten by 3."""
    value = {r: wins(r, '3', '6') + wins(r, '3', '7') for r in ROWS}
    delta = {}
    for r in ROWS:
        for t in CALL[r]:
            bit = (value[t]-value[r]) % 2
            assert delta.setdefault(r[3:], bit) == bit
        if set(r[4:]) == set('567'):
            assert value[r] == 0
        if set(r[4:]) == set('367'):
            assert value[r] == 1
    return delta


def partitions(part, xx, yy, marks):
    """Count partitions by parity of the increments on X.

    Each option specifies an interval and a base suffix. Different
    options giving the same four-element set are retained separately.
    """
    idx = {s: 1 << i for i, s in enumerate(part)}
    ways = {bit: 0 for bit in idx.values()}
    columns = {}
    for x, maps in ((True, xx), (False, yy)):
        for s in part:
            loc = {idx[move(p, s)] for p in maps}
            if len(loc) == 4:
                key = 1 << len(columns)
                for i in loc:
                    ways[i] |= key
                columns[key] = loc, marks[s] if x else 0
    entries = {}
    for key, (loc, flip) in columns.items():
        conflicts = 0
        for bit in loc:
            conflicts |= ways[bit]
        entries[key] = sum(loc), flip, ~conflicts

    @lru_cache(100000)
    def tally(left, available):
        if not left:
            return 1, 0
        # The least flexible uncovered vertex must be supplied exactly once.
        remain = left
        choices = available
        while remain:
            pos = remain & -remain
            options = available & ways[pos]
            if not options:
                return 0, 0
            if options.bit_count() < choices.bit_count():
                choices = options
            remain ^= pos
        a = b = 0
        while choices:
            option = choices & -choices
            choices ^= option
            field, flip, compatible = entries[option]
            assert field & left == field
            i, j = tally(left ^ field, available & compatible)
            a += j if flip else i
            b += i if flip else j
        return a, b

    result = tally((1 << len(part))-1, (1 << len(columns))-1)
    tally.cache_clear()
    return result


def order_five():
    g = FIVE
    d = move(C, g)
    assert d == '1247563' and conjugate(inverse(g), d) == '1264573'
    x = BELLS, g, move(d, power(g, 2)), move(d, power(g, 3))
    y = BELLS, move(d, g), *x[2:]
    delta = comparison()
    parts = sorted(sorted(p) for p in orbits(SIXES, g, C))
    assert partitions(parts[0], y, (d, *y[1:]), delta) == (0, 0)
    print('Short first gap excluded on', parts[0][0])
    answers = Counter((len(p), *partitions(p, x, y, delta)) for p in parts)
    assert answers == {(20, 60, 0): 12, (60, 11160, 0): 10}
    print('Orbit size, even partitions, odd partitions', dict(answers))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    classify()
    order_five()
