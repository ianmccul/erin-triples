"""Check the joins, the local sign rule and the formal fill in four-starts.md."""
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

from check_kinds import DST, MOVES, NEXT, SRC
from check_parts import BELLS, EVEN, ROWS, SLOW, ring

SUFFIXES = sorted({r[3:] for r in EVEN})
BIT = {s: 1 << i for i, s in enumerate(SUFFIXES)}
assert len(BIT) == 840
EXAMPLES = (Path(__file__).resolve().parents[1] / 'callings' / 'four-starts.txt')


def blocks(lines):
    """Replay from place notation, including the start, excluding terminal rounds."""
    seen, arcs = set(), {}
    for line in lines.splitlines():
        start, word = line.split()
        assert start in EVEN and set(word) == set('PB')
        row = start
        for letter in word:
            *six, end = ring(row, SLOW + ('5' if letter == 'B' else '7'))
            assert end == NEXT[row][letter == 'B']
            assert not seen.intersection(six) and len(set(six)) == 6
            seen.update(six)
            assert row[3:] not in arcs
            arcs[row[3:]] = row, letter, end
            row = end
        assert row == start
    assert seen <= ROWS and len(seen) == 6 * len(arcs)
    return seen, arcs


def check_examples():
    pairs = EXAMPLES.read_text().strip().split('\n\n')
    assert len(pairs) == 6
    cases = ((720, 4, 7, 9, 60, 57), (360, 4, 5, 9, 28, 25),
             (504, 8, 10, 16, 33, 39))
    for i, expected in enumerate(cases):
        left, right = pairs[2*i:2*i+2]
        a, b = [s.split() for s in left.splitlines()]
        c, = [s.split() for s in right.splitlines()]
        if i == 0:
            assert a[0] == c[0] == BELLS and b[0] == '1536247'
            assert a[1] == b[1] and len(a[1]) == 60
            assert next(j for j, v in enumerate(a[1]) if v != c[1][j]) == 30
        before, x = blocks(left)
        after, y = blocks(right)
        assert before == after and x.keys() == y.keys()
        old, new = ({r for r, _, _ in d.values()} for d in (x, y))
        assert Counter(r[:4] for r in old) == Counter(r[:4] for r in new)
        metrics = (len(before), len(old - new),
                   sum(x[s][1] != y[s][1] for s in x), sum(x[s] != y[s] for s in x),
                   (a[1] + b[1]).count('B'), c[1].count('B'))
        assert metrics == expected
        print(f'{6*len(a[1])} + {6*len(b[1])} -> {len(before)} changes, '
              f'{metrics[1]} starts and {metrics[2]} calls altered, '
              f'{metrics[4]} -> {metrics[5]} bobs')
        if len(old - new) == 4:
            assert (old - new, new - old) in MOVES
            assert (metrics[-1] - metrics[-2]) % 6 == 3
        if i == 1:
            witness = a[1], x, y
    return witness


def joint_cases(i, j, source_side):
    """One endpoint moves from i to j. Track the stationary third position."""
    q = NEXT[i][0][:4] if source_side else i[:4]
    moving, fixed = (SRC[q], DST[q]) if source_side else (DST[q], SRC[q])
    k, = moving - {i, j}

    def match(a, b):
        return [(p, sum((v == NEXT[u][1] if source_side else u == NEXT[v][1])
                        for u, v in zip(a, p)))
                for p in permutations(b)
                if all((v in NEXT[u] if source_side else u in NEXT[v]) for u, v in zip(a, p))]

    results = []
    for m in (1, 2):
        for t in combinations(sorted(fixed), m):
            x, y = match((i, k)[:m], t), match((j, k)[:m], t)
            if not x or not y:
                continue
            (p, old), = x
            (r, new), = y
            results.append((m, p != r, new - old))
    (delta,) = [d for m, _, d in results if m == 1]
    assert abs(delta) == 1
    assert sorted(results) == [(1, False, delta), (2, False, delta),
                               (2, False, delta), (2, True, -2*delta)]
    return delta


def check_moves():
    """All labelled and directed squares, including the two sides of all eight joints."""
    for old, new in MOVES:
        assert {x[3:] for x in old} == {x[3:] for x in new}
        touched = set()
        for src in (False, True):
            def key(r):
                return NEXT[r][0][:4] if src else r[:4]
            x, y = ({key(r): r for r in ends} for ends in (old, new))
            assert len(x) == 4 and x.keys() == y.keys() and touched.isdisjoint(x)
            touched.update(x)
            corners = {}
            for q, i in x.items():
                j = y[q]
                place = 4 if src else 3
                assert i[place] == j[place]
                corners.setdefault(i[place], []).append((i, j, joint_cases(i, j, src)))
            assert len(corners) == 2
            for (i, j, d), (u, v, e) in corners.values():
                assert (i[3:], j[3:]) == (v[3:], u[3:]) and d == -e
    print(f'{len(MOVES)} directed squares, 8 joints and 4 local cases at each')


def fill(word, inside):
    """Binary elimination with a witness, using translations of just one block."""
    pivots = {}
    rows = []
    eligible = 0

    def reduce(v, cert):
        while v and v.bit_length() in pivots:
            b, w = pivots[v.bit_length()]
            v ^= b
            cert ^= w
        return v, cert

    for r in sorted(EVEN):
        t, v = r, 0
        for c in word:
            if t[3:] in inside:
                break
            v |= BIT[t[3:]]
            t = NEXT[t][c == 'B']
        else:
            assert t == r and v.bit_count() == len(word)
            eligible += 1
            v, u = reduce(v, 1 << len(rows))
            if v:
                pivots[v.bit_length()] = v, u
                rows.append(r)
    target = sum(v for s, v in BIT.items() if s not in inside)
    res, cert = reduce(target, 0)
    assert not res and (eligible, len(pivots), cert.bit_count()) == (836, 689, 338)
    print(f'{eligible} eligible relabellings, rank {len(pivots)}, used {cert.bit_count()}')
    return [r for i, r in enumerate(rows) if (cert >> i) & 1]


def formal_test(word, x, y):
    from pair_sign import pair_counts
    rows = fill(word, x)
    multiplicity = Counter()
    selected = set()
    for r in rows:
        _, t = blocks(r + ' ' + word)
        assert x.keys().isdisjoint(t)
        multiplicity.update(t.keys())
        selected ^= {u for u, _, _ in t.values()}
    assert set(multiplicity) == BIT.keys() - x.keys()
    assert all(m % 2 for m in multiplicity.values()) and max(multiplicity.values()) == 29
    for n, d, expected in ((2, x, (532, 550, 557, 287, 522)), (1, y, (531, 549, 554, 288, 521))):
        starts = selected ^ {r for r, _, _ in d.values()}
        counts = pair_counts(starts)
        assert len(starts) == 1166 and counts == expected
        assert sum(counts) % 2 == (len(rows) + n) % 2
        print(f'Formal selection of {len(rows) + n} blocks, five counts {counts}')


if __name__ == '__main__':
    case = check_examples()
    check_moves()
    formal_test(*case)
