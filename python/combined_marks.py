"""Combining the eleven marks on Wren's pentagon. Python 3.10+, standard library.

This program deals with the 1,024 lists of 120 starts. The two remaining
searches use the existing C++ program. No external SAT solver is required.
"""
import argparse
import csv
from collections import Counter, defaultdict, deque
from itertools import permutations, combinations
from math import lcm
from pathlib import Path
from subprocess import run

DATA = Path(__file__).resolve().parent.parent/'data'
SIX = '123456'
BELLS = SIX+'7'
FIVE = ('15 24 36', '16 25 34', '14 23 56', '12 35 46', '13 26 45')
ALL = [''.join(p) for p in permutations(BELLS)]


def even(x):
    return sum(a > b for i, a in enumerate(x) for b in x[i+1:]) % 2 == 0


def pair(a, b):
    return ''.join(sorted(a+b))


def turn(x):
    return x[1:3]+x[0]+x[3:]


def next_row(x, change):
    return ''.join(x[int(i)-1] for i in change)


def six(x):
    rows = [x]
    for t in ('2135476', '1325476', '2135476', '1325476', '2135476'):
        rows.append(next_row(rows[-1], t))
    return rows, (next_row(rows[-1], '2143657'), next_row(rows[-1], '2143576'))


NEXT = {x: six(x)[1] for x in ALL if even(x)}
BACK, SRC, DST = defaultdict(list), defaultdict(list), defaultdict(list)
for x, (p, b) in NEXT.items():
    assert p[:4] == b[:4]
    BACK[x[3:]].append(x)
    SRC[p[:4]].append(x)
    DST[x[:4]].append(x)
assert len(BACK) == len(SRC) == len(DST) == 840


def patterns():
    with (DATA/'pairing-rotations.tsv').open() as f:
        head, *table = csv.reader(f, delimiter='\t')
    assert head[3:] == ['Bell '+x for x in SIX]+['Pairing '+m for m in FIVE]
    common, options = set(), defaultdict(list)
    for tail, x, kind, *v in table:
        a, b, c, d, e, f, g = x
        assert x in NEXT and f == '7' and x[3:] == tail
        assert ' '.join(sorted([pair(a, c), pair(b, d), pair(e, g)])) in FIVE
        m, = [u.split() for u in FIVE if pair(a, b) in u]
        p, q = turn(x), turn(turn(x))
        if pair(c, g) in m:
            assert kind == 'fixed' and v == [q]*11
            common.add(q)
        else:
            assert pair(c, e) in m and kind == 'varies'
            tests = [h in (a, e) for h in SIX]
            tests += [any(pair(b, y) in t for y in (d, e, g)) for t in FIVE]
            assert v == [p if u else q for u in tests]
            options[e+a].append((q, p, tests))
    assert len(common) == 60 and len(options) == 30
    bits = [0]*11
    for i, v in enumerate(options[q] for q in ORDER):
        assert len(v) == 2 and v[0][2] == v[1][2]
        for j, k in enumerate(v[0][2]):
            bits[j] |= int(k) << i
    return common, options, bits


ORDER = [x+y for x in SIX for y in SIX if x != y]
COMMON, OPTIONS, BITS = patterns()


def rows(z):
    part = COMMON | {u[z >> i & 1] for i, q in enumerate(ORDER) for u in OPTIONS[q]}
    assert len(part) == len({x[3:] for x in part}) == 120
    return part


def images():
    for p in permutations(SIX):
        name = ''.join(p)
        if not even(name):
            continue
        t = str.maketrans(SIX, name)
        f = {' '.join(sorted(''.join(sorted(y.translate(t))) for y in m.split())) for m in FIVE}
        if f != set(FIVE):
            continue
        assert {x.translate(t) for x in COMMON} == COMMON
        for q, choices in OPTIONS.items():
            assert {(x.translate(t), y.translate(t)) for x, y, bits in choices} == {
                (x, y) for x, y, bits in OPTIONS[q.translate(t)]}
        yield t, [1 << ORDER.index(q.translate(t)) for q in ORDER]


GROUP = list(images())
assert len(GROUP) == 60


def recognise(z):
    """Recover a selection of marks from the thirty decisions, when possible."""
    edge = {q: z >> i & 1 for i, q in enumerate(ORDER)}
    opposite = [set(edge[q] ^ edge[q[::-1]] for q in m.split()) for m in FIVE]
    if any(len(t) != 1 for t in opposite):
        return None
    chosen = [i+6 for i, t in enumerate(opposite) if t == {1}]
    if len(chosen) % 2:
        return None
    for i in chosen:
        z ^= BITS[i]
    edge = {q: z >> i & 1 for i, q in enumerate(ORDER)}
    assert all(edge[t] == edge[t[::-1]] for t in ORDER)
    parity = {edge[a+b] ^ edge[b+c] ^ edge[c+a] for a, b, c in combinations(SIX, 3)}
    if len(parity) != 1:
        return None
    if parity == {1}:
        chosen = [i for i in range(6, 11) if i not in chosen]
    return chosen + [i for i, b in enumerate(SIX[:-1]) if edge[b+'6'] ^ (parity == {1})]


def counting(masks):
    for z in masks:
        result = 0
        for i in recognise(z):
            result ^= BITS[i]
        assert result == z
    for q in ORDER:
        here, there = [OPTIONS[r][0][2] for r in (q, q[::-1])]
        assert here[:6] == there[:6]
        for u, v, m in zip(here[6:], there[6:], FIVE):
            assert (u != v) == (pair(*q) not in m.split())

    def cycles(mapping):
        todo = set(mapping)
        lengths = []
        while todo:
            v, k = min(todo), 0
            while v in todo:
                todo.remove(v)
                v, k = mapping[v], k+1
            lengths.append(k)
        return lengths

    counts = Counter()
    for t, perm in GROUP:
        a = cycles({x: x.translate(t) for x in SIX})
        b = cycles({m: ' '.join(sorted(pair(*y.translate(t)) for y in m.split())) for m in FIVE})
        order = lcm(*a)
        assert order % 2 or 1 in a
        fixed = sum(sum(k for i, k in enumerate(perm) if z >> i & 1) == z for z in masks)
        assert fixed == 2**(len(a)-1+len(b))
        counts[order, len(a), len(b), fixed] += 1
    assert counts == {(1, 6, 5, 1024): 1, (2, 4, 3, 64): 15,
                      (3, 2, 3, 16): 20, (5, 2, 1, 4): 24}


def families():
    # The xor of the six bell columns vanishes. We may omit the sixth.
    # The xor of the pairing columns reverses all the variable decisions.
    masks = {0}
    for i, col in enumerate(BITS):
        toggled = {x ^ col for x in masks}
        if i == 5:
            assert toggled == masks
            continue
        assert not (toggled & masks)
        masks.update(toggled)
    assert len(masks) == 1024
    counting(masks)
    a = b = 0
    for x in BITS[:6]:
        a ^= x
    for x in BITS[6:]:
        b ^= x
    assert a == 0 and b == (1 << 30)-1
    while masks:
        z = min(masks)
        orbit = {sum(k for i, k in enumerate(perm) if z >> i & 1) for t, perm in GROUP}
        assert z in orbit and orbit <= masks
        masks -= orbit
        yield z, orbit


def positive():
    # Two complete sets of closed blocks. Check every change first.
    examples = defaultdict(list)
    with (DATA/'mark-blocks.tsv').open() as f:
        head, *table = csv.reader(f, delimiter='\t')
    assert head == ['Mark', 'Start', 'Calls']
    assert Counter(mark for mark, x, word in table) == {'5': 54, FIVE[0]: 28}
    for mark, start, word in table:
        x = start
        assert word and set(word) <= set('PB')
        for letter in word:
            assert x in NEXT
            examples[mark].append(x)
            x = NEXT[x][letter == 'B']
        assert x == start
    valid = {}
    for mark, starts in examples.items():
        assert sorted(y for x in starts for y in six(x)[0]) == ALL
        part = {x for x in starts if x[5] == '7'}
        assert part == rows(BITS[4 if mark == '5' else 6])
        for t, perm in GROUP:
            valid[frozenset(y.translate(t) for y in part)] = mark
    assert set(valid) == {frozenset(rows(z)) for z in BITS} and len(valid) == 11
    return valid


def geometry():
    # At a joint try all subsets and all bijections by actual plain and bob.
    # At a back four require exactly one of the three rotations.
    owner = {}
    rules = []
    extent = []
    for tail, t in sorted(BACK.items()):
        block, = {tuple(sorted(six(x)[0])) for x in t}
        assert len(t) == 3
        extent.extend(block)
        for x in t:
            owner[x] = len(owner)
        rules.append((tuple(t), (1, 2, 4)))
    assert sorted(extent) == ALL
    for q in sorted(SRC):
        t = sorted(SRC[q]+DST[q], key=owner.get)
        assert len(set(t)) == 6
        good = []
        for m in range(64):
            selected = {x for i, x in enumerate(t) if m >> i & 1}
            a = [x for x in SRC[q] if x in selected]
            b = [x for x in DST[q] if x in selected]
            if len(a) == len(b) and any(all(y in NEXT[x] for x, y in zip(a, order))
                                        for order in permutations(b)):
                good.append(m)
        assert len(good) == 17
        rules.append((tuple(t), tuple(good)))
    touched = defaultdict(list)
    for i, (items, allowed) in enumerate(rules):
        for x in items:
            touched[x].append(i)
    assert len(touched) == 2520 and all(len(t) == 3 for t in touched.values())
    return owner, rules, touched


OWNER, RULES, TOUCHED = geometry()


def forced(part):
    # A contradiction here is a check with no branching.
    yes, no, queue = set(part), set(), deque(i for x in sorted(part) for i in TOUCHED[x])
    while queue:
        t, choices = RULES[queue.popleft()]
        required = sum(1 << i for i, x in enumerate(t) if x in yes)
        banned = sum(1 << i for i, x in enumerate(t) if x in no)
        available = [m for m in choices if m & required == required and not m & banned]
        if not available:
            return False
        for i, x in enumerate(t):
            if x in yes or x in no:
                continue
            if all(m >> i & 1 for m in available):
                yes.add(x)
            elif not any(m >> i & 1 for m in available):
                no.add(x)
            else:
                continue
            queue.extend(TOUCHED[x])
    return True


def instance(part):
    forced_ids = sorted(OWNER[x] for x in part)
    lines = ['840 840 120', ' '.join(map(str, forced_ids))]
    for t, good in RULES[840:]:
        lines.append(' '.join(map(str, [6, sum(1 << m for m in good), *[OWNER[x] for x in t]])))
    return ('\n'.join(lines)+'\n1 0\n').encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solver', type=Path, help='run the final two searches with start_symmetry')
    p.add_argument('--write', type=Path, help='write the four C++ inputs to a new directory')
    a = p.parse_args()
    if not __debug__:
        p.error('Use assertions')
    if a.write:
        a.write.mkdir(exist_ok=False)
    valid = positive()
    opposite = {z ^ ((1 << 30)-1) for z in BITS}
    classes, totals = Counter(), Counter()
    for z, orb in families():
        part = rows(z)
        if frozenset(part) in valid:
            assert all(frozenset(rows(t)) in valid for t in orb)
            label = 'examples'
        elif not forced(part):
            label = 'forced'
        else:
            if a.write:
                (a.write/f'{z:08x}.in').write_bytes(instance(part))
            if z not in opposite:
                tail = '1236' if z == 0 else '2154'
                assert z == 0 or z == BITS[7] ^ BITS[8] ^ BITS[10]
                assert not any(forced(part | {u}) for u in BACK[tail])
                label = 'one six'
            else:
                assert orb <= opposite
                label = 'opposites'
                if a.solver:
                    r = run([str(a.solver.resolve())], input=instance(part), capture_output=True, check=True)
                    nodes, solutions, tasks = map(int, r.stderr.split())
                    assert nodes > 0 and solutions == tasks == 0 and not r.stdout
                    print(f'{z:08x}', len(orb), 'lists excluded in', nodes, 'nodes')
        classes[label] += 1
        totals[label] += len(orb)
    print('Classes', dict(classes))
    print('Lists', dict(totals))
    assert classes == Counter(examples=2, forced=34, opposites=2, **{'one six': 2})
    assert totals == Counter(examples=11, forced=991, opposites=11, **{'one six': 11})
    if not a.solver:
        print('The eleven opposites require the two further searches. Supply --solver to run them.')


if __name__ == '__main__':
    main()
