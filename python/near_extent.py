"""Classify possible omitted sixes from 5,002 through 5,038.

All checks here are necessary conditions, using only the place notation.
See near-extent.md. Python 3.10 or later, standard library.
"""
import argparse
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product

from check_parts import BELLS, EVEN, ring

SUFFIXES = sorted({r[3:] for r in EVEN})
WEIGHTS = (3, 2, 4, 1, 0, 0, 0)


def triple(t):
    return min(t, t[1:] + t[0], t[2] + t[:2])


def relative_weights(r):
    return tuple(WEIGHTS[r.index(c)] for c in BELLS)


def ends(r, h):
    return tuple(list(ring(r, '31313'[:5-h]+c))[-1] for c in '75')


def correction(h):
    p, b = ends(BELLS, h)
    assert relative_weights(p) == relative_weights(b)
    assert (p[4:], b[4:]) == ('746', '467')
    return tuple(x-y for x, y in zip(relative_weights(p), relative_weights(ends(BELLS, 0)[0])))


def active_sets(m, h):
    # Every active letter occurs exactly once in d and once in e.
    w = correction(h)
    assert max(w) < 10-m
    for active in combinations(BELLS, m):
        left = {c: m+t-5*(c in active) for c, t in zip(BELLS, w)}
        if min(left.values()) < 0 or max(left.values()) > m:
            continue
        # The edges carrying an inactive letter in f or g are a union
        # of cycles of a derangement. Their complement is one as well.
        if any(left[c] in (1, m-1) for c in BELLS if c not in active):
            continue
        yield active, left


def balanced(missing):
    return (Counter(triple(d+f+g) for d, e, f, g in missing)
            == Counter(triple(e+f+g) for d, e, f, g in missing))


def direct(m, h):
    """Enumerate d->e, then unordered last pairs, then their orders."""
    for active, left in active_sets(m, h):
        # At h=0 one choice of the active alphabet suffices.
        if not h and active != tuple(BELLS[:m]):
            continue
        for targets in permutations(active):
            if any(d == e for d, e in zip(active, targets)):
                continue
            rows = [d+e for d, e in zip(active, targets)]

            def fill(k):
                if k == m:
                    if (sorted(''.join(sorted(d+f+g)) for d, e, f, g in rows)
                            != sorted(''.join(sorted(e+f+g)) for d, e, f, g in rows)):
                        return
                    for choice in product((0, 1), repeat=m):
                        trial = tuple(r[:2]+r[2:][::1-2*t] for r, t in zip(rows, choice))
                        if balanced(trial):
                            yield trial
                    return
                forced = {c for c in BELLS if left[c] == m-k}
                pair = rows[k]
                for f, g in combinations([c for c in BELLS if left[c] and c not in pair], 2):
                    if not forced.issubset(f+g):
                        continue
                    left[f] -= 1
                    left[g] -= 1
                    rows[k] = pair+f+g
                    yield from fill(k+1)
                    rows[k] = pair
                    left[f] += 1
                    left[g] += 1

            yield from fill(0)


def rename(s, alphabet):
    tr = str.maketrans(BELLS, alphabet)
    return tuple(sorted(t.translate(tr) for t in s))


@cache
def omissions(m, h):
    """Generate the patterns by the parametrization proved in the note."""
    patterns = set()
    if (m, h) == (5, 0):
        for active in combinations(BELLS, 5):
            a, b = sorted(set(BELLS)-set(active))
            for end in permutations(active):
                if any(d == e for d, e in zip(active, end)):
                    continue
                for orders in product((a+b, b+a), repeat=5):
                    tail = dict(zip(active, orders))
                    if all(tail[d] == tail[e] for d, e in zip(active, end)):
                        patterns.add(tuple(d+e+tail[d] for d, e in zip(active, end)))
    if (m, h) == (6, 0):
        for t in BELLS:
            active = BELLS.replace(t, '')
            for order in permutations(active[1:]):
                cycle = list(active[0]+''.join(order))
                for side in (0, 1):
                    s = []
                    for i, d in enumerate(cycle):
                        e, x = cycle[(i+2) % 6], cycle[(i+1) % 6]
                        s.append(d+e+(x+t if i%2 == side else t+x))
                    patterns.add(tuple(sorted(s)))
    if (m, h) == (6, 2):
        for t, u, v, k in permutations('4567'):
            extra = {'2': u, u: v, v: k, k: '2', '1': '2', '3': '2'}
            for last in [('3', '1', u), ('3', u, '1'), (u, '1', '3')]:
                dest = {'2': v, u: k, v: '2', **dict(zip(('1', '3', k), last))}
                for sign in (1, -1):
                    for leaves in ((1, -1) if dest[k] == u else (-sign,)):
                        side = {'2': sign, u: -sign, v: sign, k: -sign,
                                '1': leaves, '3': leaves}
                        s = tuple(sorted(d+dest[d]+(extra[d]+t)[::side[d]] for d in dest))
                        patterns.add(s)
    return frozenset(patterns)


def bobs_mod_three(s):
    value = 840-len(s)
    for d, e, f, g in s:
        value += triple(d+f+g).index(d)-triple(e+f+g).index(e)
    return value % 3


def reverse_short(s):
    # Read the four rows of the short group in the opposite order.
    r = list(ring(BELLS, '313'))[-1]
    assert r == '3215476'
    return rename((e+d+g+f for d, e, f, g in s), r)


def representatives(patterns):
    remaining = set(patterns)
    while remaining:
        s = min(remaining)
        orbit = {rename(s, g) for g in EVEN}
        assert orbit <= remaining
        yield s, len(orbit)
        remaining -= orbit


def short_cases():
    return sorted(s for s in omissions(6, 2) if BELLS[3:] not in s)


def inserts(m, h):
    """Replace just the group at rounds by full sixes, using F at most once."""
    def visit(r, seen, word):
        if len(word) == m+1:
            for call, end in zip('PB', ends(BELLS, h)):
                if r == end and r[3:] not in seen:
                    yield call, word, tuple(sorted(seen-{BELLS[3:]}))
            return
        if r[3:] in seen:
            return
        a, b, c, d, e, f, g = r
        for move, y in zip('PBF', (*ends(r, 0), c+a+e+b+f+g+d)):
            if move != 'F' or 'F' not in word:
                yield from visit(y, seen | {r[3:]}, word+move)
    yield from visit(BELLS, set(), '')


def check():
    assert len(SUFFIXES) == 840
    assert [correction(h) for h in (0, 2, 4)] == [
        (0,)*7, (-1, 2, -1, 0, 0, 0, 0), (1, 1, -2, 0, 0, 0, 0)]
    for r in EVEN:
        w = tuple(-1 if x in r[:4] else 4*int(x == r[4]) for x in BELLS)
        for y in ends(r, 0):
            assert tuple(a-b for a, b in zip(relative_weights(y), relative_weights(r))) == w
    for gap in range(2, 39, 2):
        m, h = divmod(gap, 6)
        patterns = omissions(m, h)
        expected = {(5, 0): 2688, (6, 0): 1680, (6, 2): 192}.get((m, h), 0)
        assert len(patterns) == expected
        sample = patterns if h else {s for s in patterns if ''.join(t[0] for t in s) == BELLS[:m]}
        assert set(direct(m, h)) == sample
        if not patterns:
            continue
        for s in patterns:
            assert all(t in SUFFIXES for t in s) and len(set(s)) == m and balanced(s)
            assert bobs_mod_three(s) == (m == 5)
        print(5040-gap, 'possible omission lists before excluding short class',
              len(patterns), 'bobs mod 3', int(m == 5))
        if not h:
            print('Even relabelling orbits', [n for s, n in representatives(patterns)])
        else:
            usable = set(short_cases())
            assert len(usable) == 184
            assert all(reverse_short(s) != s and reverse_short(s) in usable
                       and reverse_short(reverse_short(s)) == s for s in usable)
            print('After excluding 4567', len(usable), 'giving 92 reversal pairs')
        inserted = sorted(inserts(m, h))
        for call, word, missing in inserted:
            assert missing in patterns
            print('Insert at', call, word, *missing)
    assert sorted(inserts(6, 2)) == [
        ('B', 'PPBBFPP', ('1624', '2746', '3124', '5324', '6574', '7245')),
        ('P', 'BPBBFPB', ('1726', '2467', '3126', '4265', '5326', '7546'))]
    assert not list(inserts(6, 0))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lists', action='store_true', help='also list all 184 patterns at 5,002')
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    check()
    if parser.parse_args().lists:
        for s in short_cases():
            print(*s)
