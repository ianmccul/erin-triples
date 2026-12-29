"""Two disjoint passages with one calling read backwards. See reverse-runs.md.

No input file or external package is required for the upper bound.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import product

from call_reflections import STR, kind, mul
from check_parts import BELLS, EVEN, ring
from long_repeat import play

SUFFIXES = {s[3:] for s in EVEN}


def inverse(g):
    return BELLS.translate(str.maketrans(g, BELLS))


def flip(g, r):
    return mul(g, mul(r, STR))


def suffix(g, s):
    return mul(g, s[1]+s[0]+s[3]+s[2])


@cache
def connectors(length, gap):
    # The word X connects rounds to R_g(rounds), which determines g.
    groups = defaultdict(list)
    for letters in product('PB', repeat=length-gap):
        body = ''.join(letters)
        for i in (range(length) if gap else [0]):
            word = body[:i]+'F'+body[i:] if gap else body
            if word[0] == word[-1]:
                continue
            path, end = play(BELLS, word)
            if len({r[3:] for r in [*path, end]}) != length+1:
                continue
            g = mul(end, STR)
            assert g not in EVEN and flip(g, BELLS) == end
            groups[g].append((word, tuple([*path, end])))
    return groups


@cache
def conjugates(g):
    gi = inverse(g)
    result = defaultdict(list)
    for r in sorted(EVEN):
        result[mul(inverse(r), mul(gi, r))].append(r)
    return result


@cache
def positions(g):
    left = set(SUFFIXES)
    index, sizes = {}, []
    while left:
        s = initial = min(left)
        k = 0
        while s in left:
            index[s] = len(sizes), k
            left.remove(s)
            k += 1
            s = suffix(g, s)
        assert s == initial
        sizes.append(k)
    odd = {i for i, m in enumerate(sizes) if m % 2}
    return index, sizes, odd


def paired(g, occupied):
    # Removing both connectors including their end starts leaves just
    # the internal starts of W and their reflected partners.
    index, sizes, odd = positions(g)
    cuts = defaultdict(list)
    for s in occupied:
        j, i = index[s]
        cuts[j].append(i)
    if not odd <= cuts.keys():
        return False
    for j, lst in cuts.items():
        lst.sort()
        if any((v-u) % 2 == 0 for u, v in zip(lst, lst[1:]+[lst[0]+sizes[j]])):
            return False
    return True


def cases(length, gap=0):
    assert 412 <= length <= 418 and gap in (0, 1)
    slack = 840-2*length
    counts = Counter()
    answers = []
    for m in range(2, slack//2+1):
        n = slack-m
        for f in range(gap+1):
            if m == n and f < gap:
                continue
            for g, first in connectors(m, f).items():
                placements = conjugates(g)
                for h, second in connectors(n, gap-f).items():
                    for r in placements.get(h, ()):
                        for v, path in second:
                            y = tuple(mul(r, a) for a in path)
                            assert flip(g, y[-1]) == r
                            for w, x in first:
                                if m == n and not gap and w > v:
                                    continue
                                counts['joined'] += 1
                                occupied = {s[3:] for s in x+y}
                                if len(occupied) != slack+2:
                                    continue
                                counts['distinct'] += 1
                                if paired(g, occupied):
                                    counts['paired'] += 1
                                    answers.append((g, w, v, r))
    return counts, answers


def endpoints(t):
    g, x, y, r = t
    first, q = play(BELLS, x)
    second, s = play(r, y)
    assert q == flip(g, BELLS) and r == flip(g, s)
    taken = {a[3:] for a in [*first, q, *second, s]}
    assert len(taken) == len(x)+len(y)+2 and paired(g, taken)
    return s, q, taken


def independent(t):
    # Directly ring each short connector and recheck the remaining
    # pairing by taking the intervals between occupied suffixes.
    g, x, y, r = t
    assert 'F' not in x+y
    s, q, taken = endpoints(t)
    for start, word, end in ((BELLS, x, q), (r, y, s)):
        places = ''.join('31313'+('7' if c == 'P' else '5') for c in word)
        rows = list(ring(start, places))
        assert rows[-1] == end
        assert {z[3:] for z in rows[::6]} <= taken
    remaining = SUFFIXES-taken
    while remaining:
        u = v = min(remaining)
        while suffix(inverse(g), u) in remaining:
            u = suffix(inverse(g), u)
            if u == v:
                break
        while u in remaining:
            remaining.remove(u)
            a = suffix(g, u)
            assert a in remaining
            remaining.remove(a)
            u = suffix(g, a)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gap', action='store_true')
    p.add_argument('--show', action='store_true')
    args = p.parse_args()
    assert __debug__
    for length in range(418, 411, -1):
        counts, found = cases(length, int(args.gap))
        print(length, counts['joined'], counts['distinct'], len(found),
              sorted(Counter(kind(t[0]) for t in found).items()), flush=True)
        if not args.gap:
            assert found == ([('1524376', 'BPPBPPPP', 'PPPPBPPB', '1524367')]
                             if length == 412 else [])
            for t in found:
                independent(t)
        if args.show or not args.gap:
            for t in found:
                print(*t, *endpoints(t)[:2])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
