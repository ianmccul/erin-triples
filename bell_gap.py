"""Test low positive numbers of even counts with one bell third or fourth.

The check makes no symmetry or reference-census assumption. Use the C++20
checkers bell_gap.cpp and start_symmetry.cpp (with ERIN_ALL_SUFFIXES).
See bell-gap.md for the argument and command lines.
"""

import argparse
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from check_balances import ROW
from check_fields import forbidden
from check_kinds import EVEN, NEXT, SRC
from check_parity import INDEX, JOINT
from local_sign import cyclic
from mix_parities import GROUP, SLOTS, action, write_header
from start_symmetry import PERMITTED

# One crossing corner is a triple of joints on the side without the treble
# in the front three. Each of the 240 crossing names occurs exactly once.
CROSS = {i for i, q in enumerate(JOINT) if '1' in q[2:]}
CORNERS = [sorted(INDEX[q] for q in row[j:j+3])
           for row in SLOTS[30:] for j in range(0, 24, 3) if '1' in row[j][2:]]
assert len(CROSS) == 240 and len(CORNERS) == 80
assert set().union(*map(set, CORNERS)) == CROSS
ATOMS = [tuple(a for a in triple if a != k) for triple in CORNERS for k in triple]


def columns():
    """Coefficient columns of the homogeneous equations on n minus one."""
    col = [dict() for q in JOINT]
    for c, row in enumerate(SLOTS):
        for i, q in enumerate(row):
            x = col[INDEX[q]]
            x[11*c+i//3] = 1
            x[11*c+8+i%3] = 1 if i < 12 else -1
    assert all(len(x) == 4 for x in col)
    assert [sum(v.get(j, 0) for v in col) for j in range(770)] == ([3]*8+[0]*3)*70
    return col


def add(x, y, scale, p):
    for j, a in y.items():
        b = (x.get(j, 0) + scale*a) % p
        if b:
            x[j] = b
        else:
            x.pop(j, None)


def remainder(v, pivots, p):
    x = {}
    add(x, v, 1, p)
    r = {}
    while x:
        j = max(x)
        if j in pivots:
            add(x, pivots[j], -x[j], p)
        else:
            r[j] = x.pop(j)
    return r


def span(vectors, p):
    pivots = {}
    for v in vectors:
        x = remainder(v, pivots, p)
        if x:
            j = max(x)
            inv = pow(x[j], -1, p)
            pivots[j] = {k: (inv*a) % p for k, a in x.items()}
    return pivots


def project(p):
    """Project away the 600 unprescribed columns. Compress on pivot rows."""
    col = columns()
    base = span((v for j, v in enumerate(col) if j not in CROSS), p)
    free = {j: remainder(col[j], base, p) for j in CROSS}
    vectors = []
    for h, (a, b) in enumerate(ATOMS):
        c = CORNERS[h//3][h%3]
        # Begin with -1 on the two even entries. Restore 2 at the
        # first even entry, second even entry or odd entry in that order.
        for i in ([a] if p == 2 else [a, b, c]):
            x = {}
            add(x, free[a], -1, p)
            add(x, free[b], -1, p)
            add(x, free[i], 2, p)
            vectors.append(x)
    pivots = sorted(span(vectors, p))
    assert len(pivots) == (31 if p == 3 else 29)
    # Taking these coordinates preserves the whole rank, so is injective
    # on the subspace containing all sums to be tested.
    small = [{j: u for j, u in v.items() if j in pivots} for v in vectors]
    assert len(span(small, p)) == len(pivots)
    return [[v.get(j, 0) for j in pivots] for v in small]


def parity_data(f):
    codes = [sum(a << j for j, a in enumerate(row)) for row in project(2)]
    assert len(codes) == 240 and all(codes)  # also settles t = 1
    print(*codes, file=f)
    index = {pair: i for i, pair in enumerate(ATOMS)}
    images = []
    for g in GROUP:
        if g[0] == '1':
            perm = action(g)
            row = [index[tuple(sorted((perm[a], perm[b])))] for a, b in ATOMS]
            assert sorted(row) == list(range(240))
            assert all(len({v//3 for v in row[i:i+3]}) == 1 for i in range(0, 240, 3))
            images.append(row)
            print(*row, file=f)
    assert len(images) == 720 and {v[0] for v in images} == set(range(240))


def integer_data(f):
    for p in (29, 3):
        values = project(p)
        assert len(values) == 720
        print(len(values[0]), file=f)
        for row in values:
            print(*row, file=f)


def cycle_order():
    by = defaultdict(list)
    for q in JOINT:
        if '1' not in q:
            continue
        t, = {cyclic(r[3]+r[5:]) for r in SRC[q]}
        by[t].append(q)
    assert len(by) == 40
    names = []
    for _, qs in sorted(by.items()):
        # Walk around the six non-crossing entries sharing this rear
        # triple. Consecutive entries have the same row or column.
        assert len(qs) == 12
        a = [min(q for q in qs if q[0] == '1')]
        cross = []
        for i in range(6):
            j = 2 + i%2
            other, = [q for q in qs if '1' in q[:2] and q != a[i] and q[j] == a[i][j]]
            edge, = [q for q in qs if q[5-j] == '1' and q[j] == a[i][j]]
            a.append(other)
            cross.append(edge)
        assert a[6] == a[0] and all(q[i%2] == '1' for i, q in enumerate(a))
        names.extend(a[:6]+cross)
    assert len(names) == len(set(names)) == 480
    return names


def flow_data(f):
    write_header(f)
    names = cycle_order()
    for row in SLOTS[:30]:
        cells = [names.index(q) for q in row]
        assert all(cells[i]%12 >= 6 for i in (*range(2, 12, 3), *range(13, 24, 3)))
        print(*cells, file=f)
    for triple in CORNERS:
        coord = [names.index(JOINT[j]) for j in triple]
        assert all(i%12 >= 6 for i in coord) and len({i//12 for i in coord}) == 1
        print(*coord, file=f)


def read_witness(line, t):
    tag, index, variant, digits, *codes = line.split()
    assert tag == 'ok' and len(codes) == 30 and len(digits) == 720
    code = list(map(int, codes))
    chosen = {r for r, (i, j) in ROW.items() if i < 30 and code[i]//3**(j//3)%3 == j%3}
    assert len({r[3:] for r in chosen}) == len(chosen) == 360
    source = Counter(NEXT[r][0][:4] for r in chosen)
    target = Counter(r[:4] for r in chosen)
    n = {}
    for c, row in enumerate(SLOTS[:30]):
        for i, q in enumerate(row):
            x = (source if i < 12 else target)[q]
            assert x == int(digits[c*24+i]) == n.setdefault(q, x)
            if x == 1 and '1' in q[:2]:
                r, = chosen & SRC[q]
                assert forbidden(r) not in chosen
    assert len(n) == 480 and sum(n[JOINT[j]]%2 == 0 for j in CROSS) == 2*t
    assert all(sum(n[JOINT[j]] for j in a) == 3 for a in CORNERS)
    return n


@cache
def suffix_rules():
    order = sorted(EVEN, key=lambda r: (r[3:], r))
    assert all(order[i][3:] == order[i+2][3:] for i in range(0, 2520, 3))
    pos = {r: j for j, r in enumerate(order)}
    rules = {}
    for q in JOINT:
        a = sorted(SRC[q])
        entries = ' '.join(str(pos[r]) for r in a+[forbidden(r) for r in a])
        for n in range(-1, 4):
            allowed = sum(1 << z for z in PERMITTED if n < 0 or (z & 7).bit_count() == n)
            rules[q, n] = f'6 {allowed} {entries}\n'
    return rules


def full_test(n, solver):
    # Impose counts only. The solver can replace every start in the witness.
    rules = suffix_rules()
    data = '840 840 0\n' + ''.join(rules[q, n.get(q, -1)] for q in JOINT) + '1 0\n'
    s = run([solver], input=data, capture_output=True, text=True, check=True)
    nodes, solutions, tasks = map(int, s.stderr.split())
    if solutions or s.stdout:
        raise ValueError(f'Found a cover\n{s.stdout[:2000]}')
    assert tasks == 0
    return nodes


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('gap_solver', type=Path)
    p.add_argument('start_solver', type=Path)
    p.add_argument('--cases', type=int, nargs='+', choices=range(1, 13), default=range(1, 12),
                   help='Number of crossing corners with even entries (half the weight)')
    args = p.parse_args()
    with TemporaryFile(mode='w+') as f:
        parity_data(f)
        integer_data(f)
        flow_data(f)
        for t in args.cases:
            f.seek(0)
            v = run([args.gap_solver.resolve(), str(t)], stdin=f, capture_output=True, text=True,
                    check=True)
            result = list(map(int, v.stderr.split()))
            assert result[0] == t and len(result) == 9
            lines = v.stdout.splitlines()
            assert len(lines) == result[-1]
            nodes = sum(full_test(read_witness(line, t), args.start_solver.resolve()) for line in lines)
            print('Weight', 2*t, 'counts', *result[1:], 'final nodes', nodes, flush=True)


if __name__ == '__main__':
    main()
