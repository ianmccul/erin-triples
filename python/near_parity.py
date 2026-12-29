"""Parity tests allowing changes to the sixes omitted from a 5,002.

See near-parity.md. A column is one joint, with its two corner equations
and two colour equations. All the equations in this file are modulo two.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from boundary_space import combine, span
from check_balances import EDGES, ROW
from check_kinds import NEXT, summarize
from check_parity import INDEX, JOINT, binary, bits
from check_parts import BELLS, EVEN
from mix_parities import BASIC, SLOTS, labelled, write_header
from near_extent import ends, short_cases
from weeks_5002 import weeks


def columns():
    result = [0]*840
    for i, mask in enumerate(BASIC):
        for j in bits(mask):
            result[j] |= 1 << i
    assert len(BASIC) == 770 and all(x.bit_count() == 4 for x in result)
    return result


COL = columns()
FULL = sum(255 << (11*c) for c in range(70))
SLOT = {}
for r in EVEN:
    c, j = ROW[r]
    assert SLOT.setdefault(r[3:], (c, j//3)) == (c, j//3)
assert len(SLOT) == 840


def delete_bit(s):
    c, k = SLOT[s]
    e, d = EDGES[k]
    return (1 << (11*c+e)) ^ (1 << (11*c+4+d))


def short_bit(r):
    c, j = ROW[r]
    d, k = ROW[r[2]+r[:2]+r[3:]]
    assert c == d and j//3 == k//3 and j != k
    return (1 << (11*c+8+j%3)) ^ (1 << (11*c+8+k%3))


def syndrome(holes, short=BELLS):
    rhs = FULL
    for s in holes:
        rhs ^= delete_bit(s)
    if short is not None:
        rhs ^= short_bit(short)
    return rhs


def weeks_data():
    rows = weeks()[1]
    starts = {BELLS, *rows[::-1][4:-1:6]}
    missing = tuple(sorted(set(SLOT)-{r[3:] for r in starts}))
    assert len(starts) == 834 and len(missing) == 6
    n = Counter(r[:4] for r in starts)
    count = bytes(n[q] for q in JOINT)
    assert combine(binary(count), COL) == syndrome(missing)
    return missing, count


def eliminate(mask):
    """Keep the choice of columns producing each eliminated vector."""
    pivots = {}
    null = []
    for j in bits(mask):
        y, x = COL[j], 1 << j
        while y:
            k = y.bit_length()-1
            if k not in pivots:
                pivots[k] = (y, x)
                break
            row, choice = pivots[k]
            x ^= choice
            y ^= row
        else:
            null.append(x)
    assert len(pivots)+len(null) == mask.bit_count()
    return pivots, null


def solve(pivots, rhs):
    x = 0
    while rhs:
        i = rhs.bit_length()-1
        if i not in pivots:
            return None
        row, choice = pivots[i]
        rhs ^= row
        x ^= choice
    return x


def fields(inputs):
    """Allow any omissions and any field agreeing wherever the inputs agree."""
    holes, n = weeks_data()
    base = binary(n)
    rhs = {m: syndrome(holes) ^ syndrome(m) for m in short_cases()}
    out = {m: set() for m in rhs}
    dim = Counter()
    total = feasible = weighted = 0
    for v in inputs:
        mask = base ^ binary(v)
        pivots, null = eliminate(mask)
        dim[len(null)] += 1
        changes = span(null)
        total += len(changes)
        for m, y in rhs.items():
            x = solve(pivots, y)
            if x is not None:
                feasible += 1
                weighted += len(changes)
                out[m].update(base ^ x ^ a for a in changes)
    print('Dimensions', dict(sorted(dim.items())), flush=True)
    print('At original omissions', total, 'fields with multiplicity,',
          len(out[holes]), 'distinct', flush=True)
    print('Feasible', feasible, 'of', len(inputs)*len(out),
          'affine tests,', weighted, 'fields with multiplicity,',
          sum(map(len, out.values())), 'distinct', flush=True)
    assert len(inputs) == 8301 and len(out) == 184
    assert (total, len(out[holes])) == (182258, 76828)
    assert (feasible, weighted, sum(map(len, out.values()))) == (11729, 247408, 140483)
    assert sum(bool(v) for v in out.values()) == 22
    return out


def emit(f, results, wk, counts):
    write_header(f)
    print(''.join(map(str, counts)), file=f)
    for row in SLOTS:
        print(*(INDEX[q] for q in row), file=f)
    short, ec = ROW[BELLS]
    c, ed = ROW['3124567']
    assert c == short and ec//3 == ed//3 and ec != ed
    for key, (m, values) in enumerate(results.items()):
        if not values:
            continue
        print(key, len(values), file=f)
        for s in m:
            print(*SLOT[s], file=f)
        print(short, ec//3, ec%3, ed%3, file=f)
        p = binary(counts)
        for y in sorted(values):
            print(int(m == wk and y == p), f'{y:0840b}', file=f)
    print(-1, file=f)


def calls(r):
    return NEXT[r] if r != BELLS else ends(r, 2)


def constraints(holes, counts, short=True):
    """All the possible local matches at the specified integer counts."""
    successors = calls if short else NEXT.__getitem__
    active = {r for r in EVEN if r[3:] not in holes and
              (not short or r == BELLS or r[3:] != BELLS[3:])}
    suffix, source, target = defaultdict(set), defaultdict(set), defaultdict(set)
    for r in active:
        suffix[r[3:]].add(r)
        source[successors(r)[0][:4]].add(r)
        target[r[:4]].add(r)
    assert len(suffix) == 840-len(holes) and len(active) == 3*len(suffix) - 2*short
    tests = [(s, [({u}, {}) for u in s]) for s in suffix.values()]
    for q, k in zip(JOINT, counts, strict=True):
        local = []
        for left in combinations(source[q], k):
            for right in permutations(target[q], k):
                if all(t in successors(r) for r, t in zip(left, right)):
                    local.append((set(left+right), dict(zip(left, right))))
        tests.append((source[q] | target[q], local))
    return active, tests


def witness(holes, word, parity):
    assert len(word) == 70 and all(0 <= v < 3**12 for v in word)
    selected = {r for r in EVEN if r[3:] not in holes and
                word[ROW[r][0]]//3**(ROW[r][1]//3) % 3 == ROW[r][1] % 3}
    assert len(selected) == 834 and BELLS in selected
    n = Counter(r[:4] for r in selected)
    counts = bytes(n[q] for q in JOINT)
    assert binary(counts) == parity
    assert n == Counter(calls(r)[0][:4] for r in selected)
    _, tests = constraints(holes, counts)
    for group, entries in tests:
        assert any(s == selected & group for s, _ in entries)
    return counts


def forced(holes, counts, short=True):
    """Keep every candidate at these counts, including other starting rows."""
    active, tests = constraints(holes, counts, short)
    fixed = set()
    while True:
        size = len(fixed), len(active)
        arcs = {}
        for slots, entries in tests:
            live = [(s, g) for s, g in entries if slots & fixed <= s <= active]
            assert live
            fixed |= set.intersection(*(s for s, _ in live))
            active -= slots - set.union(*(s for s, _ in live))
            for r, t in live[0][1].items():
                if all(g.get(r) == t for _, g in live):
                    arcs[r] = t
        if size == (len(fixed), len(active)):
            return active, fixed, arcs


def search(solver, results, known):
    """Only the already checked integer vector on its own list may be skipped."""
    with TemporaryFile(mode='w+') as stream:
        emit(stream, results, *known)
        stream.seek(0)
        r = run([solver], stdin=stream, capture_output=True, check=True, text=True)
    pending = {i: m for i, (m, vals) in enumerate(results.items()) if vals}
    found, seen, nodes, leaves = [], Counter(), 0, 0
    for line in r.stdout.splitlines():
        flag, key, *data = line.split()
        key = int(key)
        m = pending[key]
        if flag == 'witness':
            index, *code = map(int, data)
            y = sorted(results[m])[index]
            n = witness(m, code, y)
            assert (m, n) != known
            found.append((m, n))
            seen[key] += 1
        else:
            assert flag == 'complete'
            size, efforts, saved, skipped, hits = map(int, data)
            assert size == len(results[m]) and hits == seen[key]
            assert saved == skipped == int(m == known[0])
            nodes += efforts
            leaves += saved
            del pending[key]
    assert not pending and leaves == 1
    print('Nodes', nodes, 'additional surviving fields', len(found))
    return found


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data', type=Path)
    ap.add_argument('solver', type=Path)
    args = ap.parse_args()
    solver = args.solver.resolve()
    inputs = labelled(args.data)
    results = fields(inputs)
    known = weeks_data()
    (m, n), = search(solver, results, known)
    assert m == tuple('1542 2754 3142 5647 6342 7264'.split())
    # Rerun the exceptional field, excluding the counts just found.
    assert not search(solver, {m: {binary(n)}}, (m, n))
    assert Counter(n) == {0: 234, 1: 378, 2: 228}
    changed = binary(known[1]) ^ binary(n)
    partners = [k for q, (_, k) in inputs.items() if not (binary(q) ^ binary(n)) & changed]
    assert partners == [11] and changed.bit_count() == 444
    active, fixed, arcs = forced(m, n)
    assert (len(active), len(fixed), len(arcs)) == (959, 709, 544)
    assert summarize(arcs)[0] == 19
    five = '1234756 3172456 7341256 4723156 2417356'.split()
    assert all(arcs[r] == calls(r)[1] == t for r, t in zip(five, five[1:]+five[:1]))
    print('Other list', *m, 'with 19 forced circuits, including five consecutive bobs')
    print('Only the Weeks counts and omissions can make one block under this test.')


if __name__ == '__main__':
    main()
