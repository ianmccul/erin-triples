"""Block parity with missing sixes and a possible short group. See near-sign.md.

The proof of the three-line local table uses only bits. The second
test traces actual closed blocks to check both the data and the rule.
"""
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from pathlib import Path

from check_393 import read_table
from check_kinds import NEXT, count, summarize
from check_parts import BELLS, EVEN, ROWS, SLOW, ring
from local_sign import cyclic, inversions
from near_count_check import selected
from near_extent import omissions, representatives, short_cases
from near_parity import SLOT, weeks_data
from pair_sign import PERMS
from weeks_5002 import weeks

HERE = Path(__file__).resolve().parents[1]
I = tuple(range(4))
CELLS = list(permutations(I, 2))


def matrix_test():
    """Order outside bells so i=0, j=0 or 1 and outside followed by T is even."""
    for hole in (-1, 0, 1):
        total = 0
        for v in product(range(2), repeat=12):
            n = dict(zip(CELLS, v))
            if any(sum(n[i, j] for j in I if j != i) % 2 == (hole >= 0 and i == 0) or
                   sum(n[j, i] for j in I if j != i) % 2 == (i == hole) for i in I):
                continue
            total += 1
            k = sum(n[i, j]*n[p, q] for (i, j), (p, q) in permutations(CELLS, 2)
                    if i < p and j > q)
            h = sum(n[i, j]*n[p, q] for i, j, p, q in permutations(I)
                    if i < p and inversions((i, j, p, q)) % 2)
            g = sum(n[i, a]*n[i, b]+n[a, i]*n[b, i]
                    for i in (1, 3) for a, b in combinations(sorted(set(I)-{i}), 2))
            b = (12-int(hole >= 0)-sum(v))//2
            d = 0 if hole < 0 else n[0, 2]+n[2, hole]+hole
            x, y, z, t, w = [n[a] for a in [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1)]]
            assert n[3, 2] == (x+y+z+t+w+int(hole == 0)) % 2
            row = { -1: (1+x+t+w, 1+x+t+w, 0),
                     0: (1+y+w, 0, 1+y+w),
                     1: (x+z+t, 1+y+w, y+t+w)}[hole]
            assert ((k+g) % 2, (h+b) % 2, d % 2) == tuple(u % 2 for u in row)
            assert (k+g+h+b+d) % 2 == (1+n[0, 3]+n[3, 0]) % 2 * (hole == 1)
        assert total == 32

    # One pair of slots in a row. The middle colour is numbered 1.
    for i, j in combinations(range(3), 2):
        for a, b, eta in product(range(3), range(3), range(2)):
            cross = int(j-i == 2)
            step = int((b-a) % 3 == (1 if eta == cross else 2))
            assert ((a > b)+step+cross*int(a == b)) % 2 == (
                (a == 1)+(b == 1)+eta*int(a != b)+cross) % 2


@cache
def name(t, i, j):
    q, = {NEXT[r][0][:4] for r in EVEN if r[4] == i and r[1] == j
          and cyclic(r[3]+r[5:]) == t}
    return q


@cache
def correction(holes):
    """Constant and joint names to add to the five-pair sum."""
    outgoing = {cyclic(d+f+g): d+e+f+g for d, e, f, g in holes}
    incoming = {cyclic(s[1:]): s for s in holes}
    assert len(outgoing) == len(holes) and outgoing.keys() == incoming.keys()
    missing = {s: incoming[t] for t, s in outgoing.items()}
    constant = count(missing)
    terms = []
    for t, s in outgoing.items():
        i, j = s[1], incoming[t][0]
        if i == j:
            continue
        a, c = sorted(set(BELLS)-set(t+i+j))
        if i+j+a+c+t in EVEN:
            a, c = c, a
        terms.extend((name(t, i, a), name(t, a, i)))
        constant += 1
    return constant % 2, terms


def sign(holes, starts, short):
    incoming = starts
    outgoing = (starts-{BELLS}) | {'3124567'} if short else starts
    assert len(outgoing) == len(starts) == 840-len(holes)
    assert len(starts) == len({r[3:] for r in starts})
    assert set(SLOT) == set(holes) | {r[3:] for r in starts}
    n = Counter(r[:4] for r in incoming)
    assert n == Counter(NEXT[r][0][:4] for r in outgoing)
    z, u, v, twice, m = [sum(op[r] in b for r in a) for op, a, b in zip(
        PERMS, [outgoing, outgoing, incoming, outgoing, outgoing],
        [incoming, outgoing, incoming, outgoing, outgoing], strict=True)]
    assert twice % 2 == 0
    pairs = z, u, v, twice//2, m
    const, terms = correction(holes)
    extra = const+sum(n[q] for q in terms)

    # Independent check. Bob complete Q-sets, allowing a different
    # rotation on entry and exit only at the short group.
    possible_bobs = {NEXT[r][1] for r in outgoing}
    arcs = {}
    for r in outgoing:
        p, b = NEXT[r]
        t = p if p in incoming and not (b in incoming and p in possible_bobs) else b
        source = BELLS if short and r == '3124567' else r
        arcs[source] = t
    assert set(arcs) == set(arcs.values()) == starts
    k = count(arcs)
    assert (sum(pairs)+extra-k) % 2 == 0
    return k, pairs, extra


def example():
    """Independently replay every row of the 39 blocks."""
    arcs, used, lengths = {}, set(), Counter()
    bobs = 0
    for line in (HERE / 'callings' / 'odd-5004.txt').read_text().splitlines():
        root, word = line.split()
        assert root in EVEN and set(word) <= {'P', 'B'} and 'B' in word
        lengths[len(word)] += 1
        bobs += word.count('B')
        r = root
        for letter in word:
            *six, end = ring(r, SLOW+('7' if letter == 'P' else '5'))
            assert len(six) == len(set(six)) == 6 and used.isdisjoint(six)
            used.update(six)
            arcs[r] = end
            r = end
        assert r == root
    assert count(arcs) == sum(lengths.values()) == 39
    assert len(used) == 5004 and bobs == 486
    assert lengths == {5: 21, 10: 3, 21: 1, 27: 4, 36: 4, 48: 3, 72: 1, 84: 1, 126: 1}
    tr = str.maketrans(BELLS, '2315647')
    assert all(arcs[r.translate(tr)] == v.translate(tr) for r, v in arcs.items())
    holes = tuple(sorted(set(SLOT)-{r[3:] for r in arcs}))
    assert holes == tuple('1247 2357 3167 4572 5673 6471'.split())
    missing = set()
    for s in holes:
        r = next(r for r in EVEN if r[3:] == s)
        missing.update(ring(r, SLOW))
    assert missing == ROWS-used
    n = Counter(r[:4] for r in arcs)
    fixed = {r: t for r, t in arcs.items() if n[t[:4]] < 3}
    assert summarize(fixed)[0] == 28 and list(n.values()).count(3) == 12
    k, pairs, extra = sign(holes, set(arcs), False)
    assert (k, pairs, extra) == (43, (345, 288, 282, 156, 360), 4)
    print('5,004 distinct rows, 39 blocks, 486 bobs, no plain course.')
    print('Five pairs', pairs, 'correction', extra % 2, 'all Q-sets bobbed', k)


def check():
    matrix_test()
    sizes = Counter()
    for k in (5, 6):
        for m, _ in representatives(omissions(k, 0)):
            a, terms = correction(m)
            sizes[5040-6*k, a, len(terms)] += 1
    for m in short_cases():
        a, terms = correction(m)
        sizes[5002, a, len(terms)] += 1
    print('Lengths, constants, number of counts', dict(sizes))
    assert sizes == {(5010, 0, 10): 2, (5010, 1, 6): 2, (5004, 1, 12): 2,
                     (5002, 0, 8): 92, (5002, 1, 12): 92}
    example()
    for fn, expected in [(weeks, (3, (295, 249, 306, 205, 377), 13)),
                         (read_table, (17, (313, 249, 306, 206, 376), 13))]:
        rows = fn()[1]
        starts = {BELLS, *rows[::-1][4:-1:6]}
        actual = sign(weeks_data()[0], starts, True)
        assert actual == expected
        print('5,002', actual)
    checked = Counter()
    for line in (HERE / 'data' / 'near-counts.txt').read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        length, *raw = line.split()
        holes = tuple(raw[:-70])
        starts = selected(holes, list(map(int, raw[-70:])))
        sign(holes, starts, length == '5002')
        checked[int(length)] += 1
    assert checked == {5002: 156, 5004: 48, 5010: 157}
    print('Checked all', sum(checked.values()), 'sample tables.')


if __name__ == '__main__':
    check()
