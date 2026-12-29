"""Integer certificate for the number of bobs. See course-bound.md.

Uses only Python's standard library. No census, LP or SAT solver is needed.
"""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations
from pathlib import Path

BELLS = "1234567"


def change(row, fixed):
    result = list(row)
    for i in (*range(0, fixed-1, 2), *range(fixed, 7, 2)):
        result[i], result[i+1] = result[i+1], result[i]
    return "".join(result)


def last(row):
    for fixed in (3, 1, 3, 1, 3):
        row = change(row, fixed)
    return row


EVEN = {"".join(row) for row in permutations(BELLS)
        if sum(a > b for a, b in combinations(row, 2)) % 2 == 0}
PLAIN = {r: change(last(r), 7) for r in EVEN}
BOB = {r: change(last(r), 5) for r in EVEN}
REVERSE = {r: last(r).translate(str.maketrans("12", "21")) for r in EVEN}


def cycles(step, size):
    """Map each start to its entire orbit of starts."""
    by_row = {}
    for head in sorted(EVEN):
        if head in by_row:
            continue
        r, rows = head, []
        for _ in range(size):
            rows.append(r)
            r = step[r]
        assert r == head and len({s[3:] for s in rows}) == size
        for r in rows:
            assert r not in by_row
            by_row[r] = tuple(rows)
    return by_row


COURSE = cycles(PLAIN, 7)
NAME = {r: c[0] for r, c in COURSE.items()}
AT = defaultdict(list)
for row in sorted(EVEN):
    AT[row[3:]].append(row)


@cache
def canonical(names, reversal=True):
    """Represent a square-free monomial up to relabelling and optional reversal."""
    if len(names) <= 1:
        return (BELLS,) * len(names)
    images = []
    versions = [names]
    if reversal:
        versions.append(tuple(REVERSE[r] for r in names))
    for rows in versions:
        # An even relabelling can take any row in any one course to rounds.
        for r in rows:
            for start in COURSE[r]:
                g = str.maketrans(start, BELLS)
                images.append(tuple(sorted(NAME[u.translate(g)] for u in rows)))
    return min(images)


def monomial(rows):
    return canonical(tuple(sorted({NAME[r] for r in rows})))


def check_example():
    """Check the four pair comparisons in the short hand proof."""
    def which(u, v):
        return canonical(tuple(sorted({NAME[u], NAME[v]})), reversal=False)[1]

    a, b, c = "1234675", "1256473", "1256347"
    assert {which(u, v) for group in AT.values() for u, v in combinations(group, 2)} == {a}
    assert sorted(which(BELLS, v) for v in AT["1726"]) == [a, a, b]
    assert sorted(which(BELLS, v) for v in AT["1546"]) == [c, b, b]
    u, v = "1267345", "1632475"
    assert which(BELLS, u) == which(BELLS, v) == b and which(u, v) == c


def verify_certificate(path):
    """Expand w times two literals times the slack of one six."""
    terms = Counter()
    lines = path.read_text(encoding="ascii").splitlines()
    assert len(lines) == 243
    for line in lines:
        weight, a, b, suffix = line.split()
        weight = int(weight)
        assert weight > 0 and suffix in AT
        poly = [(-weight, ())] + [(weight, (r,)) for r in AT[suffix]]
        for literal in (a, b):
            neg = literal.startswith("-")
            r = literal.removeprefix("-")
            assert r in EVEN
            times_x = [(-n if neg else n, rows + (r,)) for n, rows in poly]
            poly = poly + times_x if neg else times_x
        for n, rows in poly:
            terms[monomial(rows)] += n
    coeff = {t: n for t, n in terms.items() if n}
    assert coeff == {(BELLS,): 134588070664391379, (): -54351342229342691}
    m, c = coeff[(BELLS,)], -coeff[()]
    assert 145*m < 360*c < 146*m
    print(f"The weighted sum equals {m} times the active fraction minus {c}.")
    print("At least 146 plain courses must supply starts.")


def check_bob_cycles():
    by_row = cycles(BOB, 5)
    assert all(r[5:] == BOB[r][5:] for r in EVEN)
    # Every ordered back pair is an even relabelling of 67.
    orbits = {c for r, c in by_row.items() if r[5:] == "67"}
    sets = [{r[3:5] for r in c} for c in orbits]
    assert len(sets) == 12 and len(set.union(*sets)) == 20
    hist = Counter(len(set.union(*part)) for part in combinations(sets, 5))
    assert hist == {14: 60, 15: 72, 16: 180, 17: 240, 18: 120, 19: 120}
    assert sum(len(set.union(*part)) == 20 for part in combinations(sets, 6)) == 112
    print("Five bob cycles reach at most 19 of the 20 sixes per ordered back pair.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks")
    assert len(EVEN) == 2520 and len(set(NAME.values())) == 360
    assert len(AT) == 840 and all(len(set(map(NAME.get, g))) == 3 for g in AT.values())
    assert all(REVERSE[REVERSE[r]] == r and PLAIN[REVERSE[PLAIN[r]]] == REVERSE[r]
               for r in EVEN)
    assert all(len({REVERSE[r][3:] for r in g}) == 1 for g in AT.values())
    check_example()
    verify_certificate((Path(__file__).resolve().parents[1] / 'data' / "course-bound.txt"))
    check_bob_cycles()
    print("A peal would need between 147 and 588 bobs, inclusive, in multiples of three.")
