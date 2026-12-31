"""A rule on two places, or a rule unchanged by a rearrangement of places.

Use Python 3.10+ with assertions enabled. Export the cases as a local
propagation problem and test the remaining lists for legal closed blocks.
"""
import argparse
import csv
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from subprocess import run

from combined_marks import (BITS, COMMON, DATA, GROUP, OPTIONS, ORDER, OWNER,
                            RULES, positive, rows, turn)


# Each x is a row of the original Five column. f is always the 7th.
PLACES = 'abcdefg'
V = {turn(v): (v, w) for q in ORDER for v, w, _ in OPTIONS[q]}
QUESTIONS = sorted(V)
assert len(QUESTIONS) == 60
for x, (v, w) in V.items():
    assert x[5] == '7' and v == turn(turn(x)) and w == turn(x)
    assert len({x.translate(t) for t, _ in GROUP}) == 60
    assert all(V[x.translate(t)] == (v.translate(t), w.translate(t)) for t, _ in GROUP)


def act(x, h):
    return ''.join(x[PLACES.index(p)] for p in h)


@cache
def subgroups():
    # An image of a single row determines a rearrangement of places.
    x = QUESTIONS[0]
    H = {''.join(PLACES[x.index(a)] for a in y) for y in QUESTIONS}
    groups = {}
    for h in H:
        assert h[5] == 'f' and {act(x, h) for x in QUESTIONS} == set(V)
        if h == PLACES:
            continue
        cycle = [h]
        while cycle[-1] != PLACES:
            cycle.append(act(cycle[-1], h))
        assert len(cycle) in (2, 3, 5)
        groups[min(cycle[:-1])] = sorted(cycle)
    assert len(H) == 60 and Counter(map(len, groups.values())) == {2: 15, 3: 10, 5: 6}
    return dict(sorted(groups.items(), key=lambda p: (len(p[1]), p[0])))


def problems():
    labels = set()
    for h, group in subgroups().items():
        k = len(group)
        blocks = sorted({tuple(sorted(act(x, u) for u in group)) for x in QUESTIONS})
        assert len(blocks)*k == 60 and all(len(set(b)) == k for b in blocks)
        if k == 2:
            # The two untouched places label the thirty orbits by ordered pairs.
            tag = ''.join(a for a, b in zip(PLACES, h) if a == b and a != 'f')
            assert len(tag) == 2
            labels.add(tag)
            i, j = map(PLACES.index, tag if tag != 'ae' else 'ea')
            by = {x[i]+x[j]: (x, y) for x, y in blocks if x[i]+x[j] == y[i]+y[j]}
            assert sorted(by) == ORDER
            blocks = [by[q] for q in ORDER]
        else:
            tag = h
        yield tag, h, blocks, False
        if k == 2:
            yield tag+'-', h, blocks, True
    assert labels == {a+b for a, b in combinations('abcdeg', 2)}


def relabel(blocks, opposite):
    # Entry i is sent to j. A sign 1 reverses its bit, needed only
    # if relabelling interchanges the two rows in an opposite pair.
    owner = {x: (i, int(opposite)*k) for i, b in enumerate(blocks) for k, x in enumerate(b)}
    assert len(owner) == 60
    for t, _ in GROUP:
        image = []
        for b in blocks:
            pair, = {(j, sign ^ owner[x][1]) for x in b
                     for j, sign in [owner[x.translate(t)]]}
            image.append(pair)
        assert sorted(i for i, sign in image) == list(range(len(blocks)))
        yield image


def rule(t, good):
    return ' '.join(map(str, [len(t), sum(1 << m for m in good), *[OWNER[x] for x in t]]))


def problem(blocks, opposite):
    for i, (t, good) in enumerate(RULES[:840]):
        assert [OWNER[x] for x in t] == list(range(3*i, 3*i+3)) and good == (1, 2, 4)
    lines = [rule(t, good) for t, good in RULES]
    lines.append(' '.join(map(str, sorted(OWNER[x] for x in COMMON))))
    lines.append(str(len(blocks)))
    for b in blocks:
        for i, x in enumerate(b):
            y, z = V[x]
            if opposite and i:
                z, y = y, z
            lines.append(f'{OWNER[y]} {OWNER[z]}')
    for g in relabel(blocks, opposite):
        lines.append(' '.join(f'{j} {sign}' for j, sign in g))
    return ('\n'.join(lines)+'\n').encode()


def starts(z, blocks, opposite):
    return COMMON | {V[x][(z >> i & 1) ^ (int(opposite)*j)]
                     for i, b in enumerate(blocks) for j, x in enumerate(b)}


def masks(blocks, opposite):
    ans = {}
    for i, pattern in enumerate(BITS):
        part = rows(pattern)
        z = sum(1 << k for k, b in enumerate(blocks) if V[b[0]][1] in part)
        if starts(z, blocks, opposite) == part:
            ans[z] = i
    return ans


def relabel_bits(g):
    flip = sum(s << j for j, s in g)
    pieces = []
    for k in range(3):
        p = [j for j, s in g[10*k:10*k+10]]
        pieces.append([sum(1 << j for u, j in enumerate(p) if m >> u & 1)
                       for m in range(1 << len(p))])
    return flip, *pieces


def representatives(raw, blocks, opposite):
    images = [relabel_bits(g) for g in relabel(blocks, opposite)]
    found = {}
    for line in raw.splitlines():
        z, weight = map(int, line.split())
        assert z not in found and 0 <= z < 1 << len(blocks)
        i, j, k = z & 1023, z >> 10 & 1023, z >> 20
        orbit = {f ^ a[i] ^ b[j] ^ c[k] for f, a, b, c in images}
        assert min(orbit) == z and len(orbit) == weight
        found[z] = weight
    return found


def check_positive(known, found, blocks, opposite):
    kept = set()
    for g in relabel(blocks, opposite):
        for z in known:
            y = sum(((z >> i & 1) ^ s) << j for i, (j, s) in enumerate(g))
            assert y in known
            if y in found:
                kept.add(y)
    assert sum(found[z] for z in kept) == len(known)
    return kept


def completion(blocks, opposite, cases):
    # Only the original 840 joint rules and 120 required starts.
    # No extra symmetry is required of the rest of the start set.
    text = ['840 840 0', '']
    text.extend(rule(t, good) for t, good in RULES[840:])
    for z in cases:
        req = starts(z, blocks, opposite)
        assert len({x[3:] for x in req}) == len(req) == 120
        text.append('1 120 '+' '.join(map(str, sorted(OWNER[x] for x in req))))
    return ('\n'.join(text)+'\n').encode()


def solve(exe, data, count):
    p = run([str(exe.resolve())], input=data, capture_output=True, check=True)
    nodes, solutions, subtasks = map(int, p.stderr.split())
    if p.stdout:
        raise RuntimeError('Further solutions to check at '+repr(p.stdout[:100]))
    assert nodes >= count and solutions == subtasks == 0
    return nodes


def distinct_lists():
    # Count assignments in the union, allowing a permutation of places
    # to preserve the answers or to reverse all of them.
    H = sorted(set().union(*subgroups().values()))
    prod = {(a, b): act(a, b) for a in H for b in H}
    identity = frozenset([PLACES])

    def generate(seed, h):
        todo = [h]
        part = set(seed)
        while todo:
            x = todo.pop()
            if x in part:
                continue
            part.add(x)
            todo.extend(prod[x, y] for y in part if prod[x, y] not in part)
            todo.extend(prod[y, x] for y in part if prod[y, x] not in part)
        return frozenset(part)

    lattice = {identity}
    todo = [identity]
    while todo:
        p = todo.pop()
        for h in H:
            if h in p:
                continue
            bigger = generate(p, h)
            if bigger not in lattice:
                lattice.add(bigger)
                todo.append(bigger)
    assert len(lattice) == 59 and Counter(map(len, lattice)) == {
        1: 1, 2: 15, 3: 10, 4: 5, 5: 6, 6: 10, 10: 6, 12: 5, 60: 1}
    coeff, signs = {}, {}
    for group in sorted(lattice, key=len):
        if group != identity:
            coeff[group] = 1 - sum(v for q, v in coeff.items() if q < group)
            signs[group] = 1 + sum(q < group and len(q)*2 == len(group) for q in lattice)
    assert {(len(q), coeff[q], signs[q]) for q in coeff} == {
        (2, 1, 2), (3, 1, 1), (4, -2, 4), (5, 1, 1),
        (6, -3, 2), (10, -5, 2), (12, -4, 1), (60, 60, 1)}
    out = []
    for flip in (False, True):
        exact = {}
        for p in sorted(lattice, key=len, reverse=True):
            # Each nontrivial homomorphism to two signs has a distinct
            # index-two kernel. Every index-two subgroup is such a kernel.
            ways = 1 + int(flip)*sum(q < p and len(q)*2 == len(p) for q in lattice)
            count = ways * (1 << (60//len(p)))
            exact[p] = count - sum(v for q, v in exact.items() if p < q)
            assert exact[p] >= 0
        assert sum(exact.values()) == 1 << 60
        out.append((1 << 60) - exact[identity])
        assert out[-1] == sum(coeff[q] * (1 << (60//len(q))) * (signs[q] if flip else 1)
                              for q in coeff)
    return tuple(out)


def test(exe, blocks, opposite, full):
    cmd = [str(exe.resolve())] + (['--full'] if full else [])
    result = run(cmd, input=problem(blocks, opposite), capture_output=True, check=True)
    reps = representatives(result.stdout, blocks, opposite)
    assert list(map(int, result.stderr.split())) == [sum(reps.values()), len(reps)]
    return reps, sha256(result.stdout).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--filter', type=Path, help='path to compiled position_rules')
    p.add_argument('--solver', type=Path, help='path to compiled start_symmetry')
    p.add_argument('--only', help='one test from the first column, for example ae')
    p.add_argument('--full', action='store_true', help='omit symmetry pruning of partial lists')
    a = p.parse_args()
    if not __debug__:
        p.error('Enable Python assertions')
    if (a.solver or a.full) and not a.filter:
        p.error('--solver and --full need --filter')
    valid = positive()
    assert len(valid) == 11
    union = distinct_lists()
    assert union == (16116276856, 32221388536)
    print(f'{union[0]:,} lists with an ordinary symmetry, {union[1]:,} including reversals of the answers.')
    with (DATA/'position-rules.tsv').open() as f:
        col, *table = csv.reader(f, delimiter='\t')
    assert col == ['Rule', 'Places', 'Bits', 'After propagation', 'Classes', 'Examples',
                   'Example classes', 'Nodes', 'SHA256']
    allcases = list(problems())
    assert len(table) == len(allcases) == 46
    tested = nodes = lists = count = 0
    for record, (tag, h, blocks, opposite) in zip(table, allcases):
        key, names, bits, remaining, size, examples, npos, visits, digest = record
        assert (key, names, int(bits)) == (tag, h, len(blocks))
        known = masks(blocks, opposite)
        assert len(known) == int(examples)
        assert all(frozenset(starts(z, blocks, opposite)) in valid for z in known)
        assert int(npos) == (0 if not known else 2 if tag == 'ae' else 1)
        assert 0 <= len(known) <= int(remaining) <= 1 << len(blocks)
        assert int(npos) <= int(size) <= int(remaining) <= 60*int(size)
        assert int(visits) >= int(size)-int(npos) and len(bytes.fromhex(digest)) == 32
        if a.only and tag != a.only:
            continue
        count += 1
        lists += int(remaining)
        tested += int(size)-int(npos)
        nodes += int(visits)
        if a.filter:
            reps, checksum = test(a.filter, blocks, opposite, a.full)
            assert checksum == digest
            assert int(size) == len(reps) and int(remaining) == sum(reps.values())
            kept = check_positive(known, reps, blocks, opposite)
            assert len(kept) == int(npos)
            if a.solver:
                rejected = sorted(set(reps)-kept)
                total = 0
                for first in range(0, len(rejected), 4096):
                    part = rejected[first:first+4096]
                    total += solve(a.solver, completion(blocks, opposite, part), len(part))
                print(tag, 'completions excluded for', len(rejected), 'classes in', total, 'nodes.', flush=True)
            else:
                print(tag, 'after propagation', remaining, 'lists in', size, 'classes.', flush=True)
    if not count:
        p.error('No such test in the first column')
    print(f'{count} test(s). Stored totals with overlap: {lists:,} after propagation, '
          f'{tested:,} negative classes, {nodes:,} search nodes.')
    if not a.solver:
        print('The complete searches have not been repeated.')
    else:
        print('All selected searches repeated. No further completions.')


if __name__ == '__main__':
    main()
