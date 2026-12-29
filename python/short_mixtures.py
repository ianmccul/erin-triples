"""Mix the parity agreements of known 5,002s with one another or full covers.

See short-mixtures.md for the two searches. Inputs are normalized to
put the short group first at rounds. A field is a vector of 840 parities.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path

from check_balances import ROW
from check_parity import INDEX, JOINT, binary, bits
from check_parts import BELLS
from mix_parities import SLOTS, labelled, write_header
from near_count_check import verify
from near_distance import repair
from near_extent import reverse_short, short_cases
from near_parity import COL, FULL, SLOT, combine, eliminate, solve, syndrome, witness
from rotate_calls import CUTS, OTHER, PURE, WEEKS, image

HERE = Path(__file__).resolve().parents[1]
LISTS = short_cases()
assert len(LISTS) == 184
TARGETS = [syndrome(m) for m in LISTS]


def mirror(item):
    m, n = item
    t = str.maketrans(BELLS, '3215476')
    return reverse_short(m), bytes(n[INDEX[(b+a+d+c).translate(t)]] for a, b, c, d in JOINT)


@cache
def examples():
    data = set()
    for line in (HERE / 'data' / 'near-counts.txt').read_text().splitlines():
        if line.startswith('5002 '):
            k, *fields = line.split()
            m = tuple(fields[:6])
            assert m in LISTS and k == '5002'
            n = verify(5002, m, list(map(int, fields[6:])))
            assert combine(binary(n), COL) == syndrome(m)
            data.add((m, n))
    assert len(data) == len({binary(n) for _, n in data}) == 156
    # The lists here are exactly the two orbits on the last four names,
    # omitting the two cases that would leave the short class empty.
    orbit = {image(m, '123'+s) for m in (WEEKS, OTHER) for s in CUTS}
    assert len(orbit) == 24
    legal = {m for m in orbit if PURE not in m}
    assert len(legal) == 22 and legal == {m for m, n in data}
    assert legal == {m for m in LISTS if repair(m) is not None}
    first = sorted((p for p in data if p[0] < reverse_short(p[0])),
                   key=lambda t: (t[0], binary(t[1])))
    result = [x for p in first for x in (p, mirror(p))]
    assert len(first) == 78 and set(result) == data
    return result


@cache
def bank(path):
    data = labelled(path)
    assert len(data) == 8301
    lookup = {binary(p): n for p, (n, _) in data.items()}
    assert len(lookup) == 8301
    for m, n in examples():
        counts = lookup[binary(n) ^ repair(m)]
        assert all(x <= y <= x+1 for x, y in zip(n, counts, strict=True))
    return {x: lookup[x] for x in sorted(lookup)}


def emit(f, cases, full, restore):
    write_header(f)
    for row in SLOTS:
        print(*(INDEX[q] for q in row), file=f)
    for x in COL:
        print(*bits(x), file=f)
    c, j = ROW[BELLS]
    d, k = ROW['3124567']
    assert c == d and j//3 == k//3
    for m, rhs in zip(LISTS, TARGETS, strict=True):
        print(f'{rhs:0770b}'[::-1], file=f)
        for s in m:
            print(*SLOT[s], file=f)
        print(c, j//3, j%3, k%3, file=f)
    for m, n in cases:
        print(LISTS.index(m), ''.join(map(str, n)), file=f)
    print(len(full), file=f)
    for v in full:
        print(f'{v:0840b}'[::-1], file=f)
    for n in restore.values():
        print(''.join(map(str, n)), file=f)


def pair_indices(i, full, length=156):
    if full:
        return range(len(full))
    # Of the two orientations in pair i, always put the first on the left.
    # Use either orientation of every later pair, and the other of i.
    return range(2*i+1, length)


def python_fields(i, j, cases, full, restore):
    m, n = cases[2*i]
    base = binary(n)
    b = full[j] if full else binary(cases[j][1])
    piv, null = eliminate(base ^ b)
    rhs = syndrome(m)
    targets = [(184, FULL)] if restore else enumerate(TARGETS)
    valid = {k: z ^ base for k, y in targets
             if (z := solve(piv, y ^ rhs)) is not None}
    return null, valid


def audit(cases, full, logs, cross, restore):
    width = 2 if len(cases) == 160 else 78
    rows = {}
    known = {((), y) for y in restore.values()} if restore else set(cases)
    found = []
    for file in logs:
        with file.open() as f:
            for line in f:
                tag, *fields = line.split()
                if tag == 'hit':
                    i, j, h, mask, *code = map(int, fields)
                    # Build the actual counts first. Then check both the
                    # parity agreements and the balances independently.
                    assert (h == 184) == bool(restore)
                    holes = () if restore else LISTS[h]
                    actual = verify(5040 if restore else 5002, holes, code)
                    n = binary(actual)
                    if not restore:
                        assert actual == witness(holes, code, n)
                    left = binary(cases[2*i][1])
                    right = full[j] if full else binary(cases[j][1])
                    assert not ((n ^ left) & (n ^ right))
                    found.append((i, j, h, mask, holes, actual))
                else:
                    assert tag == 'check'
                    hits, extra, nodes, i, j, d, *valid = map(int, fields)
                    assert (i, j) not in rows
                    assert 0 <= i < width and j in pair_indices(i, full, len(cases))
                    assert 0 <= d < 63 and 0 <= extra <= hits <= len(valid)*(1 << d)
                    assert nodes >= hits
                    if restore:
                        assert valid in ([], [184])
                        if full:
                            assert valid == [184] and hits >= 1
                    else:
                        assert valid == sorted(set(valid)) and all(0 <= k < 184 for k in valid)
                        assert LISTS.index(cases[2*i][0]) in valid and hits >= 1
                        if not full:
                            assert LISTS.index(cases[j][0]) in valid and hits >= 2
                    rows[i, j] = (hits, extra, nodes, d, tuple(valid))
    count = sum(len(pair_indices(i, full, len(cases))) for i in range(width))
    assert len(rows) == count
    extras = Counter((i, j) for i, j, *_ in found)
    assert all((m, n) not in known for *_, m, n in found)
    dimensions, targets = Counter(), Counter()
    total = accepted = attempts = new = 0
    digest = sha256()
    for (i, j), (hits, extra, nodes, d, valid) in sorted(rows.items()):
        assert extras[i, j] == extra
        if cross:
            null, feasible = python_fields(i, j, cases, full, restore)
            assert d == len(null) and valid == tuple(feasible)
        digest.update((' '.join(map(str, [i, j, d, *valid, hits, extra]))+'\n').encode())
        dimensions[d] += 1
        targets.update(valid)
        total += len(valid) << d
        attempts += len(valid)
        accepted += hits
        new += extra
    assert new == len(found)
    print('Pairs', count, 'list tests', count if restore else 184*count, 'soluble', attempts,
          'lists', len(targets), 'dimensions', sorted(dimensions.items()))
    print('Fields with multiplicity', total, 'accepted', accepted, 'outside the', len(known), new)
    print('Ordered summary SHA-256', digest.hexdigest())
    for m, n in sorted({(m, n) for *_, m, n in found}):
        print('New table', *m, ''.join(map(str, n)))
    if not full and not restore:
        assert set(targets) == {LISTS.index(m) for m, _ in cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extra', action='store_true',
                        help='add the four further tables and test pairs involving them')
    parser.add_argument('--full', type=Path, help='pinned kinds60.txt for the second search')
    parser.add_argument('--restore', type=Path, help='target 5,040 with this kinds60.txt')
    parser.add_argument('--cross', action='store_true', help='repeat every linear test in Python')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--input', type=Path, help='write geometry and examples to this file')
    mode.add_argument('--audit', type=Path, nargs='+', help='check outputs of short_mixtures.cpp')
    args = parser.parse_args()
    cases = examples()
    if args.extra:
        from short_distance import extra_examples
        cases = extra_examples() + cases
        assert len(set(cases)) == len({binary(n) for _, n in cases}) == 160
    full = list(bank(args.full)) if args.full else []
    restore = bank(args.restore) if args.restore else {}
    if args.input:
        with args.input.open('w') as f:
            emit(f, cases, full, restore)
        print('Wrote', len(cases), 'short examples and', len(full), 'full examples')
    else:
        audit(cases, full, args.audit, args.cross, restore)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    main()
