"""Local checks for the exact-parts arguments. Run with Python 3.10+."""

from collections import Counter, defaultdict
from itertools import combinations, permutations

BELLS = "1234567"
SLOW, QUICK = "31313", "13131"
ROWS = {"".join(p) for p in permutations(BELLS)}
EVEN = {r for r in ROWS if sum(a > b for a, b in combinations(r, 2)) % 2 == 0}


def ring(row, notation):
    """Yield the start, then the row after each change in the notation."""
    yield row
    for fixed in map(int, notation):
        a = list(row)
        for i in (*range(0, fixed - 1, 2), *range(fixed, 7, 2)):
            a[i], a[i + 1] = a[i + 1], a[i]
        row = "".join(a)
        yield row


def transitions():
    blocks, ends = {}, defaultdict(dict)
    for row in EVEN:
        for method in (SLOW, QUICK):
            for call in "75":
                *six, end = ring(row, method + call)
                assert len(set(six)) == 6 and end in EVEN
                assert blocks.setdefault(row[3:], set(six)) == set(six)
                assert set(end[:4]) == set(row[:3] + row[4])
                ends[row][method + call] = end
    assert len(blocks) == 840 and set().union(*blocks.values()) == ROWS
    assert Counter(r[3:] for r in EVEN) == Counter({s: 3 for s in blocks})
    print("840 sixes partition 5,040 rows. Checked 10,080 transitions.")
    return set(blocks), ends


def wins(row, x, y):
    p, q = row.index(x) + 1, row.index(y) + 1
    if p >= 5 and q >= 5:
        return (p, q) in {(5, 7), (7, 6), (6, 5)}
    order = [3, 1, 2, 4, 5, 6, 7]
    return order.index(p) > order.index(q)


def check_two(sixes, ends):
    flips = defaultdict(set)
    for r in EVEN:
        for x, y in combinations(BELLS, 2):
            p, q = sorted((1 + r.index(x), 1 + r.index(y)))
            expected = (p, q) in {(1, 5), (2, 5), (3, 5), (4, 5), (4, 7), (5, 7)}
            for call in "75":
                actual = wins(r, x, y) != wins(ends[r][SLOW + call], x, y)
                assert actual == expected
            if expected:
                flips[x, y].add(r[3:])
    assert len(flips) == 21 and all(len(v) == 240 for v in flips.values())
    count = 0
    for g in EVEN - {BELLS}:
        t = str.maketrans(BELLS, g)
        if g.translate(t) != BELLS:
            continue
        count += 1
        reps = {min(s, s.translate(t)) for s in sixes}
        assert len(reps) == 420
        for x, y in combinations(BELLS, 2):
            if x.translate(t) == y:
                f = flips[x, y]
                assert {s.translate(t) for s in f} == f and len(reps & f) == 120
    assert count == 105
    print("All 105 even involutions, both exchanged pairs. 120 flip pairs each.")


def check_odd(p, sixes, ends):
    labels = dict(zip(BELLS, range(p)))
    shift = str.maketrans(BELLS[:p], BELLS[1:p] + BELLS[0])
    reflect = str.maketrans(BELLS[:p], BELLS[0] + BELLS[p-1:0:-1])

    def mean(row):
        vals = [labels[b] for b in row[:4] if b in labels]
        return (sum(vals) * pow(len(vals), -1, p)) % p

    delta = {}
    for r in EVEN:
        assert (mean(r.translate(shift)) - mean(r)) % p == 1
        for end in ends[r].values():
            diff = (mean(end) - mean(r)) % p
            assert delta.setdefault(r[3:], diff) == diff
    todo = sixes.copy()
    hist = Counter()
    while todo:
        s = todo.pop()
        d = delta[s]
        hist[d] += 1
        assert (delta[s.translate(reflect)] + d) % p == 0
        assert (delta[s[1] + s[0] + s[2:]] + d) % p == 0
        t = s
        for _ in range(p - 1):
            t = t.translate(shift)
            todo.remove(t)
            assert delta[t] == d
        assert t.translate(shift) == s
    assert sum(v * count for v, count in hist.items()) % p == 0
    print(f"Order {p}, {840//p} orbits. Counts by increment {[hist[i] for i in range(p)]}.")


def check_three(sixes, ends):
    single = str.maketrans(BELLS, "2314567")
    double = str.maketrans(BELLS, "2315647")
    assert sum(s.translate(single) == s for s in sixes) == 24
    assert all(s.translate(double) != s for s in sixes)
    # Equal values after plain and bob identify rotations of the last three.
    assert {n[SLOW + "5"] for n in ends.values()} == EVEN
    for n in ends.values():
        b = n[SLOW + "5"]
        assert n[SLOW + "7"] == b[:4] + b[-1] + b[4:6]
    ids = {s: i for i, s in enumerate(sorted({r[:4] for r in EVEN}))}
    assert len(ids) == 840
    pivots = {}

    def add(terms, rhs):
        """Incremental elimination over F3. False means a contradiction."""
        a = {}
        for key, d in terms:
            j = ids[key[:4]]
            a[j] = (a.get(j, 0) + d) % 3
            if not a[j]:
                del a[j]
        while a:
            j = min(a)
            if j not in pivots:
                scale = a[j]  # Both 1 and 2 are self-inverse mod 3.
                pivots[j] = ({k: v*scale % 3 for k, v in a.items()}, rhs*scale % 3)
                return True
            row, b = pivots[j]
            factor = a[j]
            rhs = (rhs - factor*b) % 3
            for k, v in row.items():
                a[k] = (a.get(k, 0) - factor*v) % 3
                if not a[k]:
                    del a[k]
        return rhs == 0

    for r in sorted(EVEN):
        s = r[1:3] + r[0] + r[3:]
        assert add([(ends[r][SLOW + "5"], 1), (r, -1),
                    (ends[s][SLOW + "5"], -1), (s, 1)], 0)
    assert len(ids) - len(pivots) == 91
    assert not all(add([(r.translate(double), 1), (r, -1)], 1) for r in sorted(EVEN))
    print("Order 3. 24 fixed sixes for (123), none for (123)(456).")
    print("The 91-dimensional space of mod-3 counters contains no required shift.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so that the checks are enabled.")
    keys, successors = transitions()
    check_two(keys, successors)
    for prime in (5, 7):
        check_odd(prime, keys, successors)
    check_three(keys, successors)
