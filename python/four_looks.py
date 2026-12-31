"""Read the eleven versions of the ten from four particular back fours.

Python 3.10+, standard library. Generate all 120 rows of all eleven
versions from the five pairings alone, then compare with the earlier
calculation from tables of counts. Use assertions.
"""
from itertools import combinations, permutations
from pathlib import Path
import csv

DATA = Path(__file__).resolve().parent.parent / 'data'
BELLS = '123456'
FIVE = ('15 24 36', '16 25 34', '14 23 56', '12 35 46', '13 26 45')


def even(s):
    return sum(a > b for i, a in enumerate(s) for b in s[i+1:]) % 2 == 0


def pair(a, b):
    return ''.join(sorted(a+b))


def matching(x, y, z):
    return ' '.join(sorted((x, y, z)))


def walks(rim):
    for s in (rim, rim[::-1]):
        for i in range(5):
            yield s[i:]+s[:i]


def arms(e, walk):
    p, q, r, s, t = walk
    return matching(pair(e, p), pair(q, t), pair(r, s))


def five_row(e, walk):
    p, q, r, s, t = walk
    return p+q+s+r+e+'7'+t


def pentagon(e):
    # Reflection in the radius through each corner must give one
    # of the five. Parity of a start distinguishes rim from star.
    candidates = set()
    for x in permutations(BELLS.replace(e, '')):
        w = ''.join(x)
        if even(five_row(e, w)) and all(arms(e, v) in FIVE for v in walks(w)):
            candidates.add(w)
    assert len(candidates) == 10
    rim = min(candidates)
    assert set(walks(rim)) == candidates
    return rim


def turn(x):
    return x[1:3]+x[0]+x[3:]


def rows(e, w):
    p, q, r, s, t = w
    variable, common = five_row(e, w), p+t+q+r+e+'7'+s
    assert even(variable) and even(common)
    for x in (variable, common):
        assert matching(pair(x[0], x[2]), pair(x[1], x[3]), pair(x[4], x[6])) in FIVE
    assert variable[3:5] == common[3:5]
    # The columns for bells precede the columns for pairings.
    yes = tuple(x in (e, p) for x in BELLS) + tuple(
        any(pair(e, a) in m.split() for a in (t, p, q)) for m in FIVE)
    return ((variable, 'varies', yes),
            (common, 'fixed', (False,)*11))


def distinguish(v):
    return len(set(zip(*v))) == 11


def calculation():
    rows_by_tail = {}
    on = {}
    for e in BELLS:
        rim = pentagon(e)
        seen = set()
        for w in walks(rim):
            for x, kind, yes in rows(e, w):
                assert x[3:] not in rows_by_tail
                rows_by_tail[x[3:]] = [x, kind]+[turn(x) if k else turn(turn(x)) for k in yes]
                if kind == 'varies':
                    assert on.setdefault((e, x[0]), yes) == yes
                    seen.add(x[0])
        assert seen == set(rim)
        tests = [on[e, p] for p in rim]
        assert all(distinguish(g) for g in combinations(tests, 4))
        print('Centre', e, 'rim', rim, 'eleven patterns in rim order',
              ' '.join(''.join('1' if x else '0' for x in column) for column in zip(*tests)))
    assert len(rows_by_tail) == 120
    assert len(on) == len(set(on.values())) == 30
    assert all(sum(bits) == 5 for bits in on.values())
    assert [sum(map(distinguish, combinations(on.values(), k))) for k in (3, 4)] == [0, 1410]
    # A second reading of the marks. The pairs of each matching
    # have a cyclic order, independent of which of the pair is central.
    for i, m in enumerate(FIVE, 6):
        nxt = {}
        for u in m.split():
            for e in u:
                ends = {p for p in BELLS if p != e and on[e, p][i]}
                assert len(ends) == 3 and set(u)-{e} <= ends
                v = ''.join(sorted(ends-set(u)))
                assert v in m.split() and nxt.setdefault(u, v) == v
        a = m[:2]
        assert len({a, nxt[a], nxt[nxt[a]]}) == 3 and nxt[nxt[nxt[a]]] == a
        print('Pairing', a, '->', nxt[a], '->', nxt[nxt[a]], '->', a)
    return rows_by_tail, on


def compare(folder, data):
    path = folder/'pairing-rotations.tsv'
    with path.open(newline='') as f:
        table = csv.reader(f, delimiter='\t')
        assert next(table) == ['Back four', 'Five', 'Choice'] + [
            'Bell '+e for e in BELLS] + ['Pairing '+m for m in FIVE]
        records = list(table)
    assert len(records) == 120 and {r[0]: r[1:] for r in records} == data
    print('All 120 back fours and 1,320 entries agree with the count-table calculation.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python with assertions enabled')
    data, on = calculation()
    compare(DATA, data)
