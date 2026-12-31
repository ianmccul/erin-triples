"""The seven 234s and the four 4,410s on table 11. Python 3.10+, standard library.

Use the local join calculation from four_4410s. For each possible arc, tabulate
exactly which of the 28 independent choices must be made for that arc to occur.
There is no enumeration of 2^28 settings.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import argparse

import four_4410s as f

ROOT = Path(__file__).resolve().parents[1]
STEP = 'BBPBBBBPBPPPP'
NUMBER = '1234567'
SHIFT = str.maketrans(NUMBER, '4765321')
CYCLE = str.maketrans(NUMBER, '1375642')


def arc_conditions(tests, base):
    out = {}
    for keys, possibilities in tests:
        occur = defaultdict(list)
        for bits, arcs in possibilities.items():
            selected = {(k, b ^ base[k]) for k, b in zip(keys, bits)}
            for arc in arcs.items():
                occur[arc].append(selected)
        for arc, choices in occur.items():
            common = set.intersection(*choices)
            # Every setting containing the common requirements must occur.
            assert len(choices) == 2**(len(keys)-len(common))
            assert arc not in out
            out[arc] = common
    return out


def trace(arcs, x, word):
    start = x
    steps = []
    for letter in word:
        y = f.NEXT[x]['PB'.index(letter)]
        steps.append((x, y, arcs[x, y]))
        x = y
    assert start == x and len(set(f.run(start, word))) == 6*len(word)
    return steps


def move(marks, distance):
    return ''.join(str(1+(int(x)+distance-1) % 7) for x in marks)


def fano(arcs):
    lines, output, rows = [], [], set()
    x = '2735164'
    for i in range(7):
        m = move('134', i)
        lines.append(set(m))
        steps = trace(arcs, x, STEP*3)
        for j, (a, b, need) in enumerate(steps):
            if j % 13 == 0:
                k = m[j//13]
            elif j % 13 == 12:
                k = m[(j//13+1) % 3]
            else:
                k = None
            assert need == (set() if k is None else {(f.LARGE[int(k)-1], 1)})
        heads = [steps[j][0] for j in (0, 13, 26)]
        if not i:
            assert heads == ['2735164', '4213567', '7451362']
        rows.update(f.run(x, STEP*3))
        output.append([m, *heads, STEP])
        x = x.translate(SHIFT)
    assert len(rows) == 7*234 and x == '2735164'
    assert Counter(v for line in lines for v in line) == {k: 3 for k in NUMBER}
    assert all(sum(set(pair) <= line for line in lines) == 1 for pair in combinations(NUMBER, 2))
    assert all(len(a & b) == 1 for a, b in combinations(lines, 2))
    assert {frozenset(m) for m in combinations(NUMBER, 4) if not any(t <= set(m) for t in lines)} == {
        frozenset(set(NUMBER)-t) for t in lines}
    print('Seven disjoint 234s. Every one of the 273 joins checked for all settings.')
    return output


def local_traps(arcs):
    # Once each ring has a single direction, giving the directions and
    # these marks suffices. The other marks may be present or absent.
    for directions, marks, start, word in [
            ('FFF', '', '7461253', 'BPBPBBBBP'*3),
            ('BBB', '', '7651243', 'BPBBBBPBP'*3),
            ('BFF', '14', '6241357', 'PPBPBBBBPBBBPBBBBPBPPP'),
            ('BFF', '123', '5721346', 'PPPBBPBBBBPBPPBBBPBBBBPBPBPBBBBPBPPPPBBBBPBP')]:
        conditions = set().union(*(t for a, b, t in trace(arcs, start, word)))
        given = {k: int(d == 'B') for d, group in zip(directions, f.RINGS.values()) for k in group}
        given.update({f.LARGE[int(m)-1]: 1 for m in marks})
        assert conditions <= set(given.items())
        assert {k for k, b in conditions if k in f.LARGE} == {f.LARGE[int(m)-1] for m in marks}
        print(directions, marks or '-', 'forces', len(word)*6, 'from', start, word)


def arrangement(tests, base, directions, marks):
    settings = base.copy()
    for d, group in zip(directions, f.RINGS.values()):
        for k in group:
            settings[k] ^= int(d == 'B')
    for m in marks:
        settings[f.LARGE[int(m)-1]] ^= 1
    arcs = {}
    for keys, options in tests:
        arcs.update(options[tuple(settings[k] for k in keys)])
    assert len(arcs) == 840
    return arcs


def blocks(arcs):
    # Give the circuit finder one already determined set of joins.
    return f.circuits({}, [((), {(): arcs})])


def check_paths(tests, base):
    for initial, following in [('FFF', 'BFF'), ('BBB', 'FBB')]:
        a = arrangement(tests, base, initial, '')
        b = arrangement(tests, base, following, '')
        c = arrangement(tests, base, following, '1')
        for left, right, sizes, changed in [
                (a, b, {162: 7, 180: 7}, 28), (b, c, {288: 6, 1176: 1, 1218: 1}, 9)]:
            assert len(left.keys() - right.keys()) == changed
            touched = Counter()
            for loop in blocks(left):
                if any(left[x] != right.get(x) for x in loop):
                    touched[6*len(loop)] += 1
            assert touched == sizes
        for t, expect in [(a, {30: 21, 162: 7, 180: 7, 288: 7}),
                          (b, {30: 21, 288: 7, 1176: 1, 1218: 1}),
                          (c, {30: 21, 288: 1, 1752: 1, 2370: 1})]:
            assert Counter(6*len(z) for z in blocks(t)) == expect
        print(initial, 'to', following, 'to the first mark. Checked which blocks change.')
    extra = arrangement(tests, base, 'BFF', '135')
    assert Counter(6*len(z) for z in blocks(extra)) == {30: 21, 132: 1, 1674: 1, 2604: 1}


def necklace(marks):
    return min(''.join(sorted(move(marks, i))) for i in range(7))


def complete(tests, base, forced):
    records = []
    classes = {}
    for d in ('FFF', 'BBB', 'BFF', 'FBB'):
        choices = {necklace(''.join(m)) for k in range(8) for m in combinations(NUMBER, k)}
        assert len(choices) == 20
        if len(set(d)) == 1:
            choices = {''}  # Show the two starting arrangements.
        else:
            blocked = ['134'] if d == 'FBB' else ['134', '14', '123']
            choices = {m for m in choices if not any(set(move(t, j)) <= set(m)
                       for t in blocked for j in range(7))}
            assert len(choices) == (4 if d == 'BFF' else 10)
        for m in sorted(choices, key=lambda v: (len(v), v)):
            arcs = arrangement(tests, base, d, m)
            loops = list(blocks(arcs))
            assert sorted(min(z) for z in loops if len(z) == 5) == forced
            calls = [f.word(z) for z in loops]
            assert tuple(sorted(row for z, w in zip(loops, calls) for row in f.run(z[0], w))) == f.NAMES
            rest = sorted((6*len(z), min(z)) for z in loops if len(z) != 5)
            assert sum(n for n, x in rest) == 4410
            bobs = sum(w.count('B') for w in calls)-105
            assert bobs == 378+6*len(m)
            # Take a shortest circuit as a witness, allowing for rotation.
            n, first = rest[0]
            loop, = [z for z in loops if first in z]
            start = loop.index(first)
            word = f.word(loop[start:]+loop[:start])
            assert len(f.run(first, word)) == n
            records.append([d, m or '-', ' '.join(str(n) for n, x in rest), str(bobs), first, word])
            if len(rest) == 1:
                classes[d, m] = frozenset(arcs)
    assert set(classes) == {('BFF', '12'), ('BFF', '13'), ('FBB', '13'), ('FBB', '135')}
    assert len(classes['FBB', '13']-classes['FBB', '135']) == 9
    return classes, records


def vote(tests, base, classes):
    copies = set()
    for (d, marks), original in classes.items():
        group = set()
        z = original
        for _ in range(3):
            for _ in range(7):
                group.add(z)
                z = frozenset(x.translate(SHIFT) for x in z)
            z = frozenset(x.translate(CYCLE) for x in z)
        assert len(group) == 21 and z == original and not copies & group
        copies |= group
        at = Counter(x for s in group for x in s)
        majority = {x for x, n in at.items() if n > 10}
        directions = d[1]*3
        start = arrangement(tests, base, directions, '')
        assert majority == start.keys() and len(majority) == 840
        assert len(original-majority) == 28+9*len(marks)
        assert {x.translate(CYCLE) for x in majority} == {x.translate(SHIFT) for x in majority} == majority
        print(d, marks, 'majority', directions, 'unmarked,', len(original-majority), 'different starts')
    assert len(copies) == 84


def save(filename, heading, rows, write):
    table = '\n'.join('\t'.join(row) for row in [heading]+rows)+'\n'
    p = ROOT/'data'/filename
    if write:
        with p.open('x', encoding='utf-8', newline='\n') as sink:
            sink.write(table)
    assert p.read_bytes() == table.encode('utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write', action='store_true', help='write new files only')
    args = ap.parse_args()
    if not __debug__:
        raise SystemExit('Use Python without -O, the checks need assertions.')
    f.geometry()
    domains = f.domains()
    tests, req, low = f.joints(domains)
    forced, _, forward = f.bob_blocks(req)
    f.check_generators(domains, forward, low)
    base = forward | low
    assert len(base) == 28
    arcs = arc_conditions(tests, base)
    lines = fano(arcs)
    local_traps(arcs)
    check_paths(tests, base)
    classes, records = complete(tests, base, forced)
    vote(tests, base, classes)
    save('4410-lines.tsv', ['Marks', 'First', 'Second', 'Third', 'Call three times'], lines, args.write)
    save('4410-steps.tsv', ['Rings', 'Marks', 'Lengths apart from the 30s', 'Bobs apart from the 30s',
                            'Shortest start', 'Shortest calling'], records, args.write)
    print('Two starting arrangements, 14 cases after the forced blocks and four 4,410s.')


if __name__ == '__main__':
    main()
