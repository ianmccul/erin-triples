"""Keep only the joint parities on which two labelled examples agree.

Generate the cases for parity_search.cpp --affine, except for the
41-dimensional case. See mixing-parities.md.
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations_with_replacement
from operator import itemgetter
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from boundary_space import basis, combine, solve
from check_parity import INDEX, ONES, binary, bits, pack, relabellings
from face_parity import move
from parity_symmetry import BASIC, GROUP, LINKS, SLOTS, action, labelled


def representatives(path):
    by = defaultdict(set)
    for n, k in labelled(path).values():
        by[k].add(n)
    reps = {k: min(y) for k, y in by.items()}
    stabilizer = defaultdict(list)
    for _, perm in zip(GROUP, relabellings(), strict=True):
        read = itemgetter(*perm[1])
        for k, n in reps.items():
            if bytes(read(n)) == n:
                stabilizer[k].append(read)
    for k in sorted(by):
        assert len(by[k])*len(stabilizer[k]) == 5040
    for i, j in combinations_with_replacement(sorted(by), 2):
        a = reps[i]
        seen = set()
        for b in sorted(by[j]):
            if b in seen:
                continue
            orbit = {bytes(g(b)) for g in stabilizer[i]}
            assert not seen & orbit and b in orbit
            seen |= orbit
            yield i, j, len(orbit)*len(by[i]), a, b
        assert seen == by[j]


def coordinates(d):
    """Homogeneous solutions with support inside d."""
    pivots = basis(x & d for x in BASIC)
    free = [i for i in bits(d) if i not in pivots]
    words = [solve(pivots, 1 << i) for i in free]
    assert all(not w & ~d and binary(w >> i for i in free) == 1 << k
               for k, w in enumerate(words))
    return words, free


def references(a, b, all_known, words, free):
    p = binary(a)
    fixed = ONES ^ p ^ binary(b)
    known = {}
    for y, n in all_known.items():
        delta = p ^ y
        if not delta & fixed:
            code = binary(delta >> i for i in free)
            assert code not in known and combine(code, words) == delta
            known[code] = n
    assert known[0] == a and known[(1 << len(words))-1] == b
    return known


def write_header(f):
    for c in range(70):
        for i in range(24):
            print(*LINKS[c, i], file=f)


def write_case(f, key, base, words, known):
    print(key, len(words), len(known), file=f)
    print(*pack(base, SLOTS), file=f)
    for x in words:
        print(*pack(x, SLOTS, delta=True), file=f)
    for code, n in sorted(known.items()):
        print(code, file=f)
        for row in SLOTS:
            print(*(n[INDEX[q]] for q in row[:12]), file=f)


def split_files(prefix, a, b, words, known):
    assert len(known) == 4 and len(words) == 41
    cross = set()
    masks = [0, 0]
    for c, row in enumerate(SLOTS):
        assert ('1' in (row[0][:2]+row[0][3])) == (c < 30)
        for j, q in enumerate(row):
            d, i, *_ = LINKS[c, j]
            if (c < 30) == (d < 30):
                masks[int(c >= 30)] |= 1 << INDEX[q]
                continue
            assert '1' in q[2:] and a[INDEX[q]] == b[INDEX[q]] == 1
            cross.add(q)
            # The second side groups these slots in triples of
            # odd counts summing to three. Each count must be one.
            if c >= 30:
                assert j//3 in (0, 4)
                assert all(LINKS[c, t][0] < 30 for t in range(j//3*3, j//3*3+3))
    assert len(cross) == 240
    assert masks[0].bit_count() == 240 and masks[1].bit_count() == 360
    assert len(coordinates(masks[0])[0]) == 15
    for side, (lo, hi, first, last) in enumerate([(0, 30, 0, 15), (30, 70, 15, 41)]):
        assert all(not x & ~masks[side] for x in words[first:last])
        with Path(f'{prefix}-side{side}.dat').open('w') as f:
            write_header(f)
            print(lo, hi, last-first, file=f)
            print(*pack(binary(a), SLOTS), file=f)
            for x in words[first:last]:
                print(*pack(x, SLOTS, delta=True), file=f)
            print(0, 1 << (last-first), file=f)
    with Path(f'{prefix}-join.dat').open('w') as f:
        print(binary(a), *words, file=f)
        for t, counts in sorted(known.items()):
            print(t, counts.hex(), file=f)


def survivors(path, dim):
    result = []
    *lines, last = Path(path).read_text().splitlines()
    for line in lines:
        tag, *data = line.split()
        assert tag in ('survive', 'progress')
        if tag == 'survive':
            t, = map(int, data)
            assert 0 <= t < (1 << dim) and (not result or result[-1] < t)
            result.append(t)
    tag, *data = last.split()
    assert tag == 'complete'
    lo, hi, n, nodes = map(int, data)
    assert (lo, hi, n) == (0, 1 << dim, len(result))
    print('Dimension', dim, 'nodes', nodes, 'surviving fields', len(result))
    return result


def front_patterns(base, words, codes):
    # On the first 30 cubes all possible changes are supported in
    # the 240 names with 1 in the first two positions.
    mask = sum(1 << i for q, i in INDEX.items() if '1' in q[:2])
    assert mask.bit_count() == 240 and len(coordinates(mask)[0]) == 15
    assert not any(w & ~mask for w in words[:15])
    options = {(ONES ^ base ^ combine(t, words[:15])) & mask for t in codes}
    group = [action(g) for g in GROUP if g[0] == '1']
    types = []
    while options:
        y = min(options)
        orbit = {move(y, g) for g in group}
        assert orbit <= options
        options.difference_update(orbit)
        types.append((y.bit_count(), len(orbit)))
    assert sorted(types) == [(0, 1), (48, 30), (96, 15), (96, 120),
                             (144, 120), (192, 30), (240, 1)]
    print('One bell, even counts and orbit sizes', sorted(types))


def two_bells(solver):
    """No two bells can both give singleton joints whenever they
    occur in third or fourth place. This needs no census data.
    """
    pair = set('12')
    mask = sum(1 << i for q, i in INDEX.items()
               if pair.intersection(q[:2]) and not pair.intersection(q[2:]))
    for c, names in enumerate(SLOTS):
        for j, q in enumerate(names):
            front = q[:2] + q[3 if j < 12 else 2]
            assert bool(pair.intersection(front)) == (c < 50)
            d = LINKS[c, j][0]
            if mask >> INDEX[q] & 1:
                assert c < 50 and d < 50
            if c < 50 and d >= 50:
                assert pair.intersection(q[2:])
    words, _ = coordinates(mask)
    assert len(words) == 8
    with TemporaryFile(mode='w+') as f:
        write_header(f)
        print(0, 50, len(words), file=f)
        print(*pack(ONES, SLOTS), file=f)
        for w in words:
            print(*pack(w, SLOTS, delta=True), file=f)
        print(0, 1 << len(words), file=f)
        f.seek(0)
        output = run([solver, '--split'], stdin=f, text=True, capture_output=True, check=True)
    tag, lo, hi, n, nodes = output.stdout.split()
    assert (tag, lo, hi, n) == ('complete', '0', '256', '0')
    print('Two bells, 256 parity vectors,', nodes, 'nodes, none survived')


def join(prefix, solver, side0, side1):
    header, *lines = Path(f'{prefix}-join.dat').read_text().splitlines()
    base, *words = map(int, header.split())
    known = {int(t): bytes.fromhex(n) for t, n in (line.split() for line in lines)}
    assert len(words) == 41 and len(known) == 4
    a, b = survivors(side0, 15), survivors(side1, 26)
    assert len(a) == 317 and len(b) == 13
    front_patterns(base, words, a)
    fields = [(j << 15) | i for j in b for i in a]
    assert known.keys() <= set(fields)
    with TemporaryFile(mode='w+') as f:
        write_header(f)
        for k, t in enumerate(fields):
            y = base ^ combine(t, words)
            if t in known:
                assert y == binary(known[t])
            write_case(f, k, y, [], {0: known[t]} if t in known else {})
        print(-1, file=f)
        f.seek(0)
        output = run([solver, '--affine'], stdin=f, text=True, capture_output=True, check=True)
    lines = output.stdout.splitlines()
    nodes = 0
    for k, line in enumerate(lines):
        tag, *data = line.split()
        assert tag == 'complete', line
        key, size, trials, refs = map(int, data)
        assert key == k and size == 1 and refs == (fields[k] in known)
        nodes += trials
    assert len(lines) == len(fields) == 4121
    print('Joined', len(fields), 'fields,', nodes, 'nodes,', len(known), 'references')


def prepare(data, target, parts, cases=None):
    all_known = {binary(y): n for y, (n, _) in labelled(data).items()}
    if cases is None:
        cases = list(representatives(data))
    assert len(cases) == 9959
    assert sum((2 - (i == j))*wt for i, j, wt, _, _ in cases) == 8301**2
    work = []
    for key, (i, j, wt, a, b) in enumerate(cases):
        d = binary(a) ^ binary(b)
        dim = d.bit_count() - len(basis(x & d for x in BASIC))
        work.append((dim, key))
    print('Dimensions', sorted(Counter(i for i, _ in work).items()), flush=True)
    assert max(work) == (41, 7520)
    loads = [0]*parts
    streams = [Path(f'{target}-{p}.dat').open('w') for p in range(parts)]
    for f in streams:
        write_header(f)
    with Path(f'{target}.cases').open('w') as summary:
        for dim, key in sorted(work, reverse=True):
            i, j, wt, a, b = cases[key]
            words, free = coordinates(binary(a) ^ binary(b))
            assert len(words) == dim
            known = references(a, b, all_known, words, free)
            print(key, i, j, wt, dim, len(known), file=summary)
            if dim == 41:
                assert (key, i, j, wt) == (7520, 28, 32, 210)
                split_files(target, a, b, words, known)
                continue
            p = loads.index(min(loads))
            loads[p] += 1 << dim
            write_case(streams[p], key, binary(a), words, known)
    for f in streams:
        print(-1, file=f)
        f.close()
    assert sum(loads) == 117740436
    print('Parity vectors by file', *loads)


def verify(prefix, logs):
    expected = {}
    for line in Path(f'{prefix}.cases').read_text().splitlines():
        key, i, j, wt, dim, refs = map(int, line.split())
        if dim < 41:
            assert key not in expected
            expected[key] = (1 << dim, refs)
    assert len(expected) == 9958 and sum(x for x, _ in expected.values()) == 117740436
    nodes = leaves = 0
    for filename in logs:
        for line in Path(filename).read_text().splitlines():
            tag, *data = line.split()
            assert tag == 'complete', line
            key, size, count, n = map(int, data)
            assert expected.pop(key) == (size, n)
            nodes += count
            leaves += n
    assert not expected
    print('9958 cases complete, 117740436 parity vectors,', nodes, 'nodes,', leaves,
          'reference occurrences')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', nargs='?')
    parser.add_argument('prefix', nargs='?')
    parser.add_argument('--two-bells', metavar='SOLVER')
    parser.add_argument('--parts', type=int, default=1)
    parser.add_argument('--verify', nargs='+')
    parser.add_argument('--join', nargs=3, metavar=('SOLVER', 'SIDE0', 'SIDE1'))
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    args = parser.parse_args()
    if args.two_bells:
        two_bells(args.two_bells)
    elif not args.data or not args.prefix:
        parser.error('Supply DATA and PREFIX')
    elif args.join:
        join(args.prefix, *args.join)
    elif args.verify:
        verify(args.prefix, args.verify)
    else:
        prepare(args.data, args.prefix, args.parts)
