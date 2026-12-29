"""Check an exhaustive neighbourhood of full Erin covers. See parity-radius.md.

Use --inputs DIR for shell_orbits.cpp and shell_test.cpp. With --orbits
check the output of the first program. Add --audit to check the answers
from the second, cut up into batches of centres if necessary.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from operator import itemgetter
from pathlib import Path

from boundary_space import combine
from check_parity import (INDEX, JOINT, ORBIT_COUNTS, ROWS, binary, counts,
                          decode, relabellings)
from near_distance import COL, SLOTS, parameters, references, write_header
from parity_symmetry import labelled


def restored():
    """The other two designs give the same restored table and 210 images."""
    from other_designs import read, ring, normalized
    c,r = (normalized(k,ring(k,records)) for k,records in sorted(read().items()))
    assert c == r
    u = bytes(c[q]%2 for q in JOINT)
    v = sorted({bytes(itemgetter(*p)(u)) for _,p in group()})
    assert len(v)==210
    return v, [None]*len(v)


def inputs(where, data, extra=False):
    where.mkdir(parents=True, exist_ok=True)
    with (where/'shell.in').open('w') as f:
        parameters(f, [])
        print(*JOINT, file=f)
    centres, known = restored() if extra else references(data)
    with (where/'centres.in').open('w') as f:
        write_header(f)
        for row in SLOTS:
            print(*(INDEX[q] for q in row), file=f)
        print(len(centres), file=f)
        for b, t in zip(centres, known, strict=True):
            print(''.join(map(str, b)), ''.join(map(str, t)) if t else '-', file=f)
    print('Centres', len(centres), 'with known counts', sum(x is not None for x in known))


@cache
def group():
    return list(relabellings())


@cache
def stabilizer(sites):
    """The earliest site has highest significance in the support mask."""
    ans = []
    for i, (h, p) in enumerate(group()):
        image = tuple(sorted(h[x] for x in sites))
        assert image >= sites
        if image == sites:
            ans.append(i)
    assert ans and len(group()) % len(ans) == 0
    return ans


def check_size(sites, values, size):
    """Compare each assignment with all images at the same support."""
    bits = [24*i+j for i, x in zip(sites, values) for j in range(24) if x >> j & 1]
    stabilizes = 0
    for g in stabilizer(sites):
        mapped = [0]*35
        perm = group()[g][1]
        for j in bits:
            k, r = divmod(perm[j], 24)
            mapped[k] |= 1 << r
        answer = tuple(mapped[k] for k in sites)
        assert answer <= values
        stabilizes += answer == values
    assert stabilizes*size == 5040


def differences(source, verify=True):
    totals, freq, printed, seen = Counter(), Counter(), {}, set()
    out = []
    complete = False
    with source.open() as f:
        for line in f:
            assert not complete
            tag, *tail = line.split()
            a, *rest = map(int, tail)
            if tag == 'orbit':
                size, *pairs = rest
                sites, values = tuple(pairs[::2]), tuple(pairs[1::2])
                assert sites and len(sites) == len(values)
                assert tuple(sorted(set(sites))) == sites and 0 <= sites[0] <= sites[-1] < 35
                assert all(0 < z < 2**24 for z in values)
                word = sum(z << (24*k) for k, z in zip(sites, values))
                assert word not in seen and word.bit_count() == a and 5040 % size == 0
                assert combine(word, COL) == 0
                if verify:
                    check_size(sites, values, size)
                seen.add(word)
                out.append((word, size, a))
                totals[a] += size
                freq[a] += 1
            elif tag == 'weight':
                assert a not in printed
                printed[a] = tuple(rest)
            elif tag == 'supports':
                tested, accepted, filled = rest
                assert 0 <= filled <= accepted <= tested
            else:
                assert tag == 'complete'
                radius = a
                assert rest[:2] == [1, radius//4] and rest[2] > 0
                complete = True
    assert complete and radius >= max(totals)
    assert printed == {w: (totals[w], freq[w]) for w in totals}
    assert {k: v for k, v in freq.items() if k <= 46} == {
        k: v for k, v in ORBIT_COUNTS.items() if k <= radius}
    print('Nonzero masks', totals.total(), 'orbits', len(out), 'through', radius)
    print('Weights', sorted(printed.items()))
    print('File SHA-256', sha256(source.read_bytes()).hexdigest(), flush=True)
    return out, radius


def check_centres(refs, known):
    """Verify equivariance for two generators of the whole group."""
    index = dict(zip(refs, known, strict=True))
    assert len(index) in (15304,210)
    for g in ('2134567', '2345671'):
        _, p = group()[sorted(ROWS).index(g)]
        op = itemgetter(*p)
        for b, n in index.items():
            assert index[bytes(op(b))] == (bytes(op(n)) if n else None)


def audit(data, changes, paths, low, high, check_pairs,extra=False):
    transforms = [(word, size, w) for word, size, w in changes if low <= w <= high]
    refs, known = restored() if extra else references(data)
    check_centres(refs, known)
    kinds = {} if extra else labelled(data)
    bits = [binary(b) for b in refs]
    checked, pairs, reps = {}, Counter(), Counter()
    digest = []
    for path in paths:
        active = False
        complete = False
        for line in path.read_text().splitlines():
            tag, *tail = line.split()
            if tag == 'start':
                assert not active
                a, b, lower, upper, amount = map(int, tail)
                assert (lower, upper, amount) == (low, high, len(transforms))
                assert 0 <= a < b <= len(bits)
                current, hits, active, complete = a, set(), True, False
            elif tag == 'witness':
                i, j, w = map(int, tail[:3])
                assert active and current == i and 0 <= j < len(transforms)
                shift, size, weight = transforms[j]
                assert w == weight and j not in hits
                hits.add(j)
                rows = decode('words '+' '.join(tail[3:]))
                n = counts(rows)
                y = bytes(n[q] for q in JOINT)
                z = binary(y)
                assert bits[i] ^ shift == z
                if extra:
                    print('New full witness',i,j,w,' '.join(tail[3:]))
                    raise ValueError('Inspect the new cover')
                t = bits.index(z)
                assert 1 <= t <= 8301 and y == known[t]
                source = kinds[refs[i]][1] if known[i] else 'mirror' if i else 'ones'
                dest = kinds[refs[t]][1]
                print('Match', i, t, 'weight', w, 'orbit', j, 'size', size, 'kinds', source, dest)
                pairs[w] += size
                reps[w] += 1
                digest.append((i, j, w, t))
            elif tag == 'checked':
                i, tests, solutions, nodes, leaves = map(int, tail)
                assert active and current == i and i not in checked
                assert tests == len(transforms)+(low == 0)
                assert solutions == len(hits) and nodes >= tests and leaves >= 0
                checked[i] = tests, nodes, leaves
                current, hits = current+1, set()
            else:
                assert tag == 'finished' and active and list(map(int, tail)) == [a, b]
                assert not hits and current == b
                active, complete = False, True
        assert complete
    assert set(checked) == set(range(len(refs)))
    if extra:
        assert not pairs and not digest
    if check_pairs and not extra:
        # Independent comparison with every ordered pair from the census.
        expect = Counter()
        for i, x in enumerate(bits):
            for y in bits[1:8302]:
                d = (x ^ y).bit_count()
                if 0 < d <= high and low <= d:
                    expect[d] += 1
        assert pairs == expect
    print('Tests, search nodes and excluded leaves',
          *[sum(z) for z in zip(*checked.values())])
    print('Witnesses by weight', dict(sorted(reps.items())))
    print('Labelled ordered pairs', dict(sorted(pairs.items())))
    summary = (sorted(checked.items()), sorted(digest))
    print('Ordered summary SHA-256', sha256(str(summary).encode()).hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path, help='path to kinds60.txt')
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--inputs', type=Path)
    g.add_argument('--orbits', type=Path)
    p.add_argument('--audit', type=Path, nargs='+')
    p.add_argument('--low', type=int, default=0)
    p.add_argument('--high', type=int)
    p.add_argument('--all-pairs', action='store_true', help='also count pairs directly')
    p.add_argument('--fast', action='store_true', help='skip orbit stabilizer cross-checks')
    p.add_argument('--extra',action='store_true',help='the restored table from other-designs.txt only')
    a = p.parse_args()
    if not __debug__:
        p.error('Use assertions')
    if a.inputs:
        inputs(a.inputs,a.data,a.extra)
        return
    out, radius = differences(a.orbits, not a.fast)
    if a.audit:
        high = radius if a.high is None else a.high
        assert 0 <= a.low <= high <= radius
        audit(a.data, out, a.audit, a.low, high, a.all_pairs,a.extra)


if __name__ == '__main__':
    main()
