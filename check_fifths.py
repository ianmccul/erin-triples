"""Best length with the same bell in fifths on any of 34 tables.

Python 3.10+. Build the small C++ enumerator first, see fifths.md.
The broader census is optional and needs the original kinds60.txt.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import subprocess

from fifths import (BELLS, FOUR, LONG, cut, edges, end, even, longest,
                    single, verify)
from check_kinds import DST, SRC, NEXT, read_kinds, switches
from two_blocks import census, image, stabilizer


def six():
    """Check the union of possible starts with the counts in the 394."""
    from check_394 import all_sets, printed
    counts, _, _ = printed()
    settings = all_sets(counts)
    assert len(settings) == 1024
    rename = str.maketrans('12', '21') if not even(min(next(iter(settings)))) else {}
    fixed = {x.translate(rename) for x in frozenset.intersection(*settings)}
    whole = {x.translate(rename) for x in frozenset.union(*settings)}
    assert len(fixed) == 800 and len(whole) == 880
    assert whole <= NEXT.keys()
    possible, doubles = 0, set()
    for a in sorted(whole):
        b = end(single(end(a)))
        if a >= b or b not in whole:
            continue
        x, y = NEXT[a][1], NEXT[b][1]
        if x not in whole or y not in whole:
            continue
        assert single(x) == y
        possible += 1
        ks = []
        for r, z in [(a, x), (b, y)]:
            q = z[:4]
            left, right = SRC[q] & whole, DST[q] & whole
            assert (left | right) <= fixed and len(left) == len(right)
            ks.append(len(left))
            if len(left) == 2:
                # Either possible bob would strand the other source.
                assert {NEXT[t][0] for t in left} == right
                u, = left - {r}
                assert not (set(NEXT[u]) & (right - {z}))
                doubles.add(q)
        assert sorted(ks) == [2, 3]
    assert possible == len(doubles) == 20
    print('Kind 6. Each of the 20 candidate pairs needs a bob at a forced plain.')


def setup():
    after = edges(FOUR)
    active = {end(r) for r in after}
    base = {end(x)[3:]: z[3:] for x, (z, c) in after.items()}
    moves, union, changes = switches(active, base)
    group = stabilizer(active, moves, union)
    assert len(group) == 10
    order = {}
    for name in group:
        t = str.maketrans(BELLS, name)
        v = BELLS
        for i in range(1, 11):
            v = v.translate(t)
            if v == BELLS:
                order[name] = i
                break
    assert Counter(order.values()) == {1: 1, 2: 1, 5: 4, 10: 4}
    assert order['1235467'] == 2
    assert all(even(g) == (order[g] % 2 == 1) for g in group)
    assert len(moves) == len(changes) == 20
    assert all(len(d) == 10 for d in changes)
    slots = sorted(base)
    ids = {q: i for i, q in enumerate(slots)}
    assert len(ids) == 840
    options = defaultdict(list)

    def record(rows, routing, keys, bit):
        starts = {r[3:]: r for r in rows}
        assert len(starts) == len(set(routing.values())) == 840
        cnt = 0
        for k in routing:
            x, y = starts[k], starts[routing[k]]
            assert y in NEXT[x]
            if NEXT[x][1] == y:
                cnt += 1
                if k in keys:
                    options[x].append(bit)
        assert cnt == 420

    variable = set().union(*(d.keys() for d in changes))
    record(active, base, base.keys() - variable, 0)
    inputs = [' '.join(str(ids[base[k]]) for k in slots)]
    for j, ((a, b), d) in enumerate(zip(moves, changes, strict=True)):
        assert {x[3:] for x in a} == {x[3:] for x in b}
        assert {x[3:] for x in a} <= d.keys()
        assert {x[3:] for x in a} <= set(d.values())
        assert set(d.values()) == {base[k] for k in d}
        record(active, base, d, -1-j)
        record(active - a | b, base | d, d, j+1)
        inputs.append(' '.join(f'{ids[k]} {ids[z]}' for k, z in sorted(d.items())))

    pairs = []
    for x in sorted(options):
        y = end(single(end(x)))
        if x >= y or y not in options:
            continue
        assert single(NEXT[x][1]) == NEXT[y][1]
        for s in options[x]:
            for t in options[y]:
                if s and s == -t:
                    continue
                ones = sum(1 << (k-1) for k in {s,t} if k > 0)
                zeros = sum(1 << (-k-1) for k in {s,t} if k < 0)
                inputs.append(f'{ids[x[3:]]} {ids[y[3:]]} {ones} {zeros}')
                pairs.append((x, y))
    assert len(pairs) == 110
    return '\n'.join(inputs) + '\n', pairs, moves, base, changes, active


def example(mask, pair, moves, base, changes, active):
    """Recover and ring a witness from the solver's compressed choices."""
    for j, ((a, b), d) in enumerate(zip(moves, changes, strict=True)):
        if mask >> j & 1:
            active = (active - a) | b
            base = base | d
    start = {r[3:]: r for r in active}
    g = {x: start[base[x[3:]]] for x in active}
    assert set(g.values()) == active
    a, b = pair
    assert g[a] == NEXT[a][1] and g[b] == NEXT[b][1]
    seen = set()
    blocks = []
    for head in [g[a], g[b]] + sorted(active):
        if head in seen:
            continue
        r, w = head, ''
        while r not in seen:
            seen.add(r)
            w += 'PB'[NEXT[r].index(g[r])]
            r = g[r]
        assert r == head
        blocks.append((head, w))
    assert len(blocks) == 4
    left, right = blocks[:2]
    together = cut(left, right, len(left[1]), len(right[1]))
    return [together] + blocks[2:], [end(a)[4:], g[a][4:]]


def fixed_by_swap(text, pairs, moves, routing, changes, active):
    """Orbits of size five need the involution reversing with 4 and 5 swapped."""
    union = active.union(*(b for _, b in moves))
    action = stabilizer(active, moves, union)['1235467']
    tr = str.maketrans('45', '54')
    tests = [tuple(map(int, q.split())) for q in text.splitlines()[21:]]
    assert all(action[k] == (j, 1) and flip == 1 and j != k
               for j, (k, flip) in enumerate(action))
    picked = [i for i, (j, _) in enumerate(action) if i < j]
    assert len(picked) == 10
    result = Counter()
    for m in range(1024):
        mask = sum(1 << (j if m >> i & 1 else action[j][0])
                   for i, j in enumerate(picked))
        assert mask == image(mask, action)
        base = routing
        for j, d in enumerate(changes):
            if mask >> j & 1:
                base = base | d
        part, sizes = {}, []
        for x in base:
            if x in part:
                continue
            y, n = x, 0
            while y not in part:
                part[y] = len(sizes)
                n += 1
                y = base[y]
            assert y == x
            sizes.append(n)
        if len(sizes) != 4:
            continue
        result['four'] += 1
        assert sizes == [210]*4
        for (x, y), (_, _, on, off) in zip(pairs, tests, strict=True):
            if mask & (on | off) != on or part[x[3:]] == part[y[3:]]:
                continue
            # The change at a bob swaps three pairs. The transposition
            # cannot reverse an individual bob. It has to exchange the two.
            assert end(x).translate(tr) != NEXT[x][1]
            if end(x).translate(tr) == NEXT[y][1]:
                assert end(y).translate(tr) == NEXT[x][1]
                result['fixed'] += 1
    assert result == {'four': 1, 'fixed': 10}
    return result['fixed']


def solve(solver, data):
    text, pairs, moves, base, changes, active = setup()
    if data:
        assert sha256(data.read_bytes()).hexdigest() == (
            'a02cb86b797d7d812ef5e8d071de24ef354ea8c2035bfa66b022da9b6a13f7bf')
        book = {h[0]: (h, x, b) for h, x, b in read_kinds(data)}
        assert book[21][1:] == (active, base)
        census(book)
    from johnson_23087 import main as johnson
    aj = johnson()
    x = active
    steps = 0
    for left, right in moves:
        if right <= aj:
            x = x - left | right
            steps += 1
    assert x == aj and steps == 10
    # The four blocks behind the longer example use exactly two exchanges.
    other = edges(LONG)
    selected = {end(x) for x in other}
    setting = [j for j, (a, b) in enumerate(moves) if b <= selected]
    assert len(setting) == 2
    a, g = active, base
    for j in setting:
        a = a - moves[j][0] | moves[j][1]
        g = g | changes[j]
    assert a == selected and g == {end(x)[3:]: z[3:] for x, (z, _) in other.items()}
    r = subprocess.run([solver.resolve(strict=True)], input=text, text=True,
                       stdout=subprocess.PIPE, check=True)
    header, *lines = r.stdout.splitlines()
    print(header)
    assert header == 'total 1849 1849 42140 4716 4716 11'
    result = {}
    for line in lines:
        tag, *nums = line.split()
        z, x, y, n, mask, j = map(int, nums)
        assert tag == 'three' and z+x+y == 5040 and x <= y
        assert (z, x, y) not in result and n % 10 == 0
        result[z, x, y] = n
        blocks, tails = example(mask, pairs[j], moves, base, changes, active)
        assert [z, x, y] == [6*len(blocks[0][1])] + sorted(6*len(w) for _, w in blocks[1:])
        verify(str(n) + ' settings and cuts, sample', blocks, [z, x, y], 418, tails)
    assert len(result) == 11 and sum(result.values()) == 42140
    assert result[4716, 162, 162] == 16000
    assert result[4140, 450, 450] == result[900, 2070, 2070] == 10
    assert max(max(p) for p in result) == 4716
    assert set(edges(LONG)) == {end(r) for r in selected}
    verify('printed example', longest(), [4716, 162, 162], 418, ['263', '236'])
    fixed = fixed_by_swap(text, pairs, moves, base, changes, active)
    orbits = (sum(result.values()) + fixed)//10
    assert orbits == 4215
    print('Three blocks up to renaming, rotation and reversal', orbits)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--solver', type=Path, required=True)
    ap.add_argument('--census', type=Path, help='also check all 34 tables against kinds60.txt')
    args = ap.parse_args()
    six()
    solve(args.solver, args.census)
