"""Two sign evaluations that rule out a family of pair-conflict certificates."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product

from check_kinds import count
from local_sign import bob_complete, forced_plain
from pair_sign import pair_counts
from plain_weights import B, EVEN, P, PREVIOUS, run


def examples():
    # Base-three ranks ordered by suffix. The first suffix is most significant.
    value = int(
        '20660cd7b4aa79d448b87fa7f4e4baf5d7a02f61b4e67bdff2df88ce74095e3c'
        '3b6cbb6b81d21ba9771d4db69ab3d97e6adc5000bd8d88cfc298030a8a4c4414'
        '0d9bf842fd189d8f2fcae48d946c397f3f351bfdb852303e1549710dd9e2cf50a'
        '9b43b5667448d53b6c63431b894a5cbe64503b046a1164039e48ab5211ebdff364'
        '0998ecb13971b4d3db154f361d6ebd394a0a480792d602f559622ad685cf906d75'
        '9f9e8910', 16)
    by_suffix = defaultdict(list)
    for r in sorted(EVEN):
        by_suffix[r[3:]].append(r)
    s = set()
    for suffix in reversed(sorted(by_suffix)):
        value, digit = divmod(value, 3)
        s.add(by_suffix[suffix][digit])
    assert value == 0
    t = s.copy()
    for front, back in [('156 615', '3274 3427 7243 7432'),
                        ('315 531', '4276 4627 7264 7642')]:
        t ^= {a+b for a in front.split() for b in back.split()}
    for starts, expected in zip((s, t), (54, 51)):
        d = bob_complete(starts)
        assert len({r[3:] for r in starts}) == len(starts) == 840
        assert set(d.values()) == starts and count(d) == expected
        assert all(d[r] in {P[r], B[r]} for r in d)
        assert sum(pair_counts(starts)) % 2 == expected % 2
    assert forced_plain(s) == forced_plain(t) and len(forced_plain(s)) == 13
    return s, t


@cache
def details(record):
    start, lengths = record
    r = start
    calls = []
    for i in lengths:
        assert 1 <= i <= 7
        for _ in range(i-1):
            calls.append((r, P[r]))
            r = P[r]
        calls.append((r, B[r]))
        r = B[r]
    support = [PREVIOUS[start][3:]] + [x[3:] for x, _ in calls] + [r[3:]]
    assert len(support) == len(set(support))
    return tuple(calls), frozenset(support)


def windows(starts, size):
    d = bob_complete(starts)
    for r, x in d.items():
        if B[r] != x:
            continue
        lengths = []
        u = x
        for _ in range(size):
            i = 1
            while d[u] == P[u]:
                u = P[u]
                i += 1
            lengths.append(i)
            u = d[u]
        yield x, tuple(lengths)


def replacement(course, x, y, size):
    order = run(min(course), 7)
    for i, j in product((x, y), repeat=2):
        for k in range(size):
            start = order[i]
            for _ in range(k):
                start = PREVIOUS[start]
            word = (1,)*k + (1+(j-i) % 7,) + (1,)*(size-k-1)
            yield (start, word), 1 if i != j else -1


def verify(starts, signed, size):
    # Exact integer flow of windows with one run deleted at either end.
    boundary = Counter()
    arcs = [Counter() for _ in range(size)]
    for record, coeff in signed.items():
        r, lengths = record
        steps, _ = details(record)
        boundary[r, lengths[:-1]] += coeff
        boundary[steps[lengths[0]-1][1], lengths[1:]] -= coeff
        k = 0
        for h, i in enumerate(lengths):
            for edge in steps[k:k+i]:
                arcs[h][edge] += coeff
            k += i
    assert not any(boundary.values())
    assert all(a == Counter(bob_complete(starts).items()) for a in arcs)


def check(s, t, size):
    x, y = set(windows(s, size)), set(windows(t, size))
    assert len(x) == 381 and len(y) == 387
    avoid = frozenset().union(*(details(w)[1] for w in x ^ y))
    common = Counter()
    for course in forced_plain(s):
        for i, j in combinations(range(7), 2):
            add = list(replacement(course, i, j, size))
            if all(details(u)[1].isdisjoint(avoid) for u, _ in add):
                for u, c in add:
                    common[u] += c
                break
        else:
            raise AssertionError(course)
    for starts, records in ((s, x), (t, y)):
        signed = Counter(records)
        signed.update(common)
        verify(starts, signed, size)
    print(size, 'runs, changed windows', len(x-y), len(y-x),
          'affected suffixes with neighbours', len(avoid))


if __name__ == '__main__':
    a, b = examples()
    print('54 and 51 blocks. Thirteen common forced courses.')
    for n in (1, 2, 3):
        check(a, b, n)
