"""How close can a 5,002 be to one of its images under changes of name?

The small search needs only the standard library. For the test of several
simultaneous agreements, use near_actions.cpp on the generated files.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product, combinations
from pathlib import Path

from boundary_space import combine
from check_kinds import BELLS, EVEN
from check_parity import JOINT, INDEX, ROW, ONES, binary, bits, geometry, pack
from joint_gap import patterns, translate
from mix_parities import BASIC, SLOTS
from near_count_check import selected, verify, word, weeks_both_ways
from near_distance import repair
from near_parity import SLOT, COL, syndrome
from parity_groups import (GROUP, INDEX as PERM, classes, conjugates, generated,
                           ADJACENT, conjugacy)
from parity_symmetry import action, coordinates
from rotate_calls import WEEKS, CUTS, image, backwards
from short_distance import change, inverse, extra_examples
from short_mixtures import examples
from start_symmetry import operation, group

OUT = sum(15 << (11*c) for c in range(70))
IN = OUT << 4
COLOURS = ~(OUT | IN)
COLUMNS = [[] for _ in range(770)]
for j, v in enumerate(COL):
    for i in bits(v):
        COLUMNS[i].append(j)
assert {len(a) for a in COLUMNS} == {3, 8}
EXTRA = tuple('1324 2546 3624 5247 6754 7124'.split())
FIVE = tuple('1324 2547 3724 5246 6124 7654'.split())
EIGHT = tuple('1324 2547 3124 5246 6724 7654'.split())
LIST_BY_NAME = {'W': WEEKS, 'X': EXTRA, 'M': FIVE, 'E': EIGHT}


def toggle(h, n, used=0, ban=0):
    """Branch at an unsatisfied equation. Forbid previously tried first choices."""
    if not h:
        yield used
        return
    rows, cols = h & OUT, h & IN
    a, b = rows.bit_count(), cols.bit_count()
    if max(a, b, (h & COLOURS).bit_count()//2) > n:
        return
    test = cols if b >= a and b else rows if a else h
    j = (test & -test).bit_length()-1
    for i in COLUMNS[j]:
        if (ban >> i) & 1:
            continue
        q = COL[i]
        ban |= 1 << i
        if (a == n and not q & rows) or (b == n and not q & cols):
            continue
        yield from toggle(h ^ q, n-1, used | 1 << i, ban)


def image_syndrome(m, g):
    t = translate(g)
    if g in EVEN:
        return syndrome([s.translate(t) for s in m], g)
    x = operation(g)('3124567')
    assert x[2]+x[:2]+x[3:] == operation(g)(BELLS)
    return syndrome([(b+a+d+c).translate(t) for a, b, c, d in m], x)


def joint(g, q):
    a, b, c, d = q
    return (q if g in EVEN else b+a+d+c).translate(translate(g))


def move(g, field):
    return sum(1 << INDEX[joint(g, JOINT[i])] for i in bits(field))


def on_cycles(g, support):
    """A list of changes must meet every cycle of joint names evenly."""
    while support:
        i = (support & -support).bit_length()-1
        q = JOINT[i]
        n = 0
        while True:
            bit = 1 << INDEX[q]
            if bit & support:
                support ^= bit
                n += 1
            q = joint(g, q)
            if q == JOINT[i]:
                break
        if n % 2:
            return False
    return True


def kind(g):
    left = set(BELLS)
    t = translate(g)
    sizes = []
    while left:
        x = min(left)
        n = 0
        while x in left:
            left.remove(x)
            n += 1
            x = x.translate(t)
        if n > 1:
            sizes.append(n)
    return ''.join(map(str, sorted(sizes)))


def close(m):
    start = syndrome(m)
    out = {BELLS: 0}
    for g in GROUP[1:]:
        h = start ^ image_syndrome(m, g)
        assert h
        for z in toggle(h, 12):
            assert z.bit_count() <= 12 and not z.bit_count() % 2
            if not on_cycles(g, z):
                continue
            assert g not in out and combine(z, COL) == h
            out[g] = z
    return out


def small():
    # A nonempty homogeneous change of weight at most 12 could be
    # renamed by an even permutation to contain the first joint.
    assert len({JOINT[0].translate(translate(g)) for g in EVEN}) == 840
    assert not any(toggle(COL[0], 11, ban=1))
    bysize, bytype = Counter(), Counter()
    large = []
    for m in patterns():
        options = close(m)
        r = repair(m)
        if r is not None:
            assert len(options) == 5040
            assert all(d == r ^ move(g, r) for g, d in options.items())
        # A seven-cycle can only come from one of the W lists.
        assert r is not None or all(kind(g) != '7' for g in options)
        if len(options) >= 7:
            large.append(m)
        for g, d in options.items():
            if g == BELLS:
                continue
            bysize[d.bit_count()] += 1
            bytype[kind(g), d.bit_count()] += 1
        print(*m, len(options))
    assert len(large) == 8
    assert all(any(image(m, '123'+s) in (base, backwards(base))
                   for base in LIST_BY_NAME.values() for s in CUTS) for m in large)
    for m in LIST_BY_NAME.values():
        options = close(m)
        r = repair(m)
        if r:
            assert len(options) == 5040 and all(d == r ^ move(g, r) for g, d in options.items())
        elif m == EIGHT:
            assert len(options) == 8
        else:
            assert len(options) == (48 if m==EXTRA else 10)
            for g, a in options.items():
                for h, b in options.items():
                    assert options[h.translate(translate(g))] == a ^ move(g, b)
    print('By distance', sorted(bysize.items()))
    for t in sorted({t for t, n in bytype}):
        print(t, *(bytype[t, n] for n in range(4, 13, 2)))
    assert bysize == {4: 8, 6: 60, 8: 60, 10: 256, 12: 9838}
    print('Checks passed')


def small_classes(cut, info):
    """Minimal subgroup classes of order at least cut, under inclusion."""
    tests = {}
    for k in reversed(range(len(info))):
        n, size, gens = info[k]
        if n < cut:
            continue
        h = group(gens)
        if not any(a <= h for orbit in tests.values() for a in orbit):
            orbit = conjugates(h)
            assert len(orbit) == size
            tests[k] = orbit
    for n, size, gens in info:
        if n >= cut:
            h = group(gens)
            assert any(a <= h for orbit in tests.values() for a in orbit)
    return tests


def conjugated(gens):
    """Conjugate the generators and the whole basis by the same map."""
    base = tuple(PERM[g] for g in gens)
    words, _, _ = coordinates(gens)
    seen = {generated(base)}
    todo = [(base, words)]
    transforms = {i: action(GROUP[i]) for i in ADJACENT}
    for a, w in todo:
        yield [GROUP[i] for i in a], w
        for i in ADJACENT:
            b = tuple(conjugacy(i)[j] for j in a)
            h = generated(b)
            if h in seen:
                continue
            seen.add(h)
            p = transforms[i]
            ww = [sum(1 << p[j] for j in bits(x)) for x in w]
            todo.append((b, ww))


def subgroups48(options, cut):
    """Enumerate even non-normal subgroups, in the actual labels."""
    elements = {PERM[g] for g in options}
    seen = {frozenset([0]): ()}
    todo = list(seen)
    for h in todo:
        for a in sorted(elements-h):
            gens = seen[h]+(a,)
            t = generated(gens)
            assert t <= elements
            if t not in seen:
                todo.append(t)
                seen[t] = gens
    yield from ([GROUP[i] for i in seen[h]] for h in todo
                if len(h) >= cut and not any(s < h and len(s) >= cut for s in seen))


def affine(m, options, gens):
    rows = {}
    rhs = syndrome(m)
    equations = [(v, (rhs >> i) & 1) for i, v in enumerate(BASIC)]
    for g in gens:
        equations.extend(((1 << i) ^ (1 << j), (options[g] >> j) & 1)
                         for i, j in enumerate(action(g)))
    for x, y in equations:
        while x:
            j = x.bit_length()-1
            if j not in rows:
                rows[j] = x, y
                break
            u, v = rows[j]
            x ^= u
            y ^= v
        else:
            if y:
                return None, []
    pivot = sorted(rows)

    def fill(x, shift):
        for j in pivot:
            a, b = rows[j]
            if ((a & x).bit_count() ^ (shift*b)) & 1:
                x |= 1 << j
        assert combine(x, COL) == rhs*shift
        assert all(x ^ move(g, x) == options[g]*shift for g in gens)
        return x
    return fill(0, 1), [fill(1 << i, 0) for i in range(840) if i not in rows]


def data(cut, info, only=None):
    if only:
        tests = {k: conjugates(group(info[k][2])) for k in only}
        assert all(len(tests[k]) == info[k][1] for k in only)
    else:
        tests = small_classes(cut, info)
    for k in sorted(tests):
        n, size, gens = info[k]
        seen = set()
        r = ONES ^ repair(WEEKS)
        for g, words in conjugated(gens):
            h = group(g)
            assert h in tests[k] and h not in seen
            seen.add(h)
            yield 'W', k, g, r, words
        assert seen == tests[k]
    if only:
        return
    for name,m in (('X',EXTRA),('M',FIVE)):
        options = close(m)
        if len(options)<cut:
            continue
        for g in subgroups48(options,cut):
            v, words = affine(m, options, g)
            if v is not None:
                yield name, 100+len(group(g)), g, v, words
            else:
                print('Inconsistent on',name,*g)
    if cut <= 8:
        # These eight permutations need not form a subgroup.
        # Test every choice of cut-1 nonidentity permutations.
        options = close(EIGHT)
        for g in combinations(sorted(set(options)-{BELLS}),cut-1):
            v, words = affine(EIGHT,options,g)
            assert v is not None and len(words)==3
            yield 'E', 108, list(g), v, words


def site(m):
    return ['123'+s for s in CUTS if s not in m]


def setup(folder, name, m):
    links, names = geometry()
    assert names == SLOTS or [list(u) for u in SLOTS] == names
    with (folder/(name+'.geom')).open('w') as f:
        for c in range(70):
            for i in range(24):
                print(*links[c, i], file=f)
        for s in m:
            print(*SLOT[s], file=f)
        print(len(site(m)), file=f)
        for t in site(m):
            c, j = ROW[t]
            d, u = ROW['312'+t[3:]]
            assert c == d and j//3 == u//3
            print(c, j//3, j % 3, u % 3, file=f)


def project(v):
    return [
        sum(((v >> INDEX[row[i]]) & 1) << (2*(i//3)+i%3) for i in range(21) if i % 3 < 2)
        for row in SLOTS]


def write(cut, folder, info, only=None):
    folder.mkdir(exist_ok=True)
    setup(folder, 'W', WEEKS)
    setup(folder, 'X', EXTRA)
    setup(folder, 'M', FIVE)
    setup(folder, 'E', EIGHT)
    nums = Counter()
    with (folder/'jobs').open('w') as jobs:
        for i, (name, k, gens, root, words) in enumerate(data(cut, info, only)):
            m = LIST_BY_NAME[name]
            assert combine(root, COL) == syndrome(m)
            assert all(combine(v, COL) == 0 for v in words)
            d = len(words)
            with (folder/f'{i}.in').open('w') as f:
                print(i, d, file=f)
                print(*project(root), file=f)
                for w in words:
                    print(*project(w), file=f)
            print(i, name, k, d, *gens, file=jobs)
            nums[name, k] += 1 << d
    print('Fields', dict(sorted(nums.items())), 'total', sum(nums.values()), flush=True)
    print('SHA256', sha256((folder/'jobs').read_bytes()).hexdigest())


@cache
def known():
    """Take the direction that can be renamed to Weeks's six omitted labels."""
    keep = []
    for m, n in examples() + extra_examples():
        where = [t for t in site(WEEKS) if image(m, t) == WEEKS]
        if not where:
            continue
        t, = where
        v = bytearray(change(n, t))
        for i in bits(repair(WEEKS)):
            v[i] += 1
        keep.append(((m, n), bytes(v)))
    assert len(keep) == 80
    sym = {pair: {BELLS} for pair, _ in keep}
    for g in GROUP[1:]:
        p = action(g)
        for pair, v in keep:
            if all(not ((v[j] ^ v[i]) & 1) for i, j in enumerate(p)):
                sym[pair].add(g)
    assert sum(pair in weeks_both_ways() for pair in sym) == 1
    print_count = Counter(map(len, sym.values()))
    print('Number of close comparisons including identity', sorted(print_count.items()))
    for pair, v in keep:
        if pair in weeks_both_ways():
            print('Weeks', len(sym[pair]), *sorted(sym[pair]))
            assert all(all(v[i] == v[j] for i, j in enumerate(action(g))) for g in sym[pair])
    return sym


def audit(folder, logs, info, cut, partial, only=None):
    jobs = (folder/'jobs').read_text().splitlines()
    marks, seen, tally = set(), set(), Counter()
    records = {}
    for path in logs:
        for line in path.read_text().splitlines():
            op, key, *v = line.split()
            k = int(key)
            if op == 'hit':
                records.setdefault(k, []).append((int(v[0]), int(v[1]), list(map(int, v[2:]))))
                continue
            assert op == 'complete' and k not in seen and 0 <= k < len(jobs)
            seen.add(k)
            assert len(v) == 6 and int(v[3]) == len(records.get(k, ()))
            assert int(v[0]) == 1 << int(jobs[k].split()[3])
            tally.update(checked=int(v[0]), hits=int(v[3]), nodes=int(v[4]), tasks=1)
    if not partial:
        assert len(seen) == len(jobs)
    assert not records.keys()-seen
    sym = known()
    for i, (name, k, gens, root, words) in enumerate(data(cut, info, only)):
        assert jobs[i].split() == list(map(str, [i, name, k, len(words), *gens]))
        if i not in seen:
            continue
        # Regenerate the actual affine fields used for this batch, including
        # the Gray-code index reported for every answer.
        raw = (folder/f'{i}.in').read_text().splitlines()
        assert list(map(int, raw[0].split())) == [i, len(words)]
        assert len(raw) == len(words)+2
        for line, v in zip(raw[1:], [root]+words):
            assert list(map(int, line.split())) == project(v)
        reference = {z for z in sym if all(g in sym[z] for g in gens)} if name == 'W' else set()
        m0 = LIST_BY_NAME[name]
        found = set()
        for index, ix, code in records.get(i, ()):
            assert 0 <= index < 1 << len(words)
            t = site(m0)[ix]
            starts = selected(m0, code)
            assert t in starts and len(starts) == 834
            rename = str.maketrans(t, BELLS)
            m = image(m0, inverse(t))
            w = word({r.translate(rename) for r in starts})
            n = verify(5002, m, w)
            assert binary(change(n, t)) == root ^ combine(index, words)
            if (m, n) not in examples() + extra_examples():
                print('NEW', 5002, *m, *w)
            assert (m, n) not in found
            found.add((m, n))
            marks.add((m, n))
        assert reference <= found, (i, len(reference), len(found))
    assert i+1 == len(jobs)
    if not partial and not only:
        assert {x for x, h in sym.items() if len(h) >= cut} == marks & sym.keys()
    print('Results', dict(tally), 'different', len(marks), 'outside known', len(marks-sym.keys()),
          'Weeks', len(marks & weeks_both_ways()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['small', 'known', 'make', 'audit', 'partial'])
    p.add_argument('--cut', type=int, default=13)
    p.add_argument('--w-classes', type=int, nargs='+',
                   help='only these classes on the W list, irrespective of threshold')
    p.add_argument('folder', type=Path, nargs='?')
    p.add_argument('logs', nargs='*', type=Path)
    args = p.parse_args()
    if args.command == 'small':
        small()
        return
    if args.command == 'known':
        known()
        return
    assert args.folder and args.cut >= 7
    info = classes()
    if args.command == 'make':
        write(args.cut, args.folder, info, args.w_classes)
    else:
        audit(args.folder, args.logs, info, args.cut, args.command == 'partial', args.w_classes)


if __name__ == '__main__':
    main()
