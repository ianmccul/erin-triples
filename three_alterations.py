"""Enumerate all residual cases for a repeated plan with three alterations.

See three-alterations.md. Use Python 3.10 or later without -O. The
separate C++ program checks which prefixes can occur in each case.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from itertools import permutations
from math import lcm
from pathlib import Path
import subprocess

from almost_parts import BELLS, EVEN, cycles, move, power

C = '1234675'
TRIPLES = {g for g in EVEN if cycles(g) == (3,)}
CENTRAL = [''.join(z) for z in permutations(BELLS)
           if move(C, ''.join(z)) == move(''.join(z), C)]
assert len(CENTRAL) == 72 and len(TRIPLES) == 70


def inverse(x):
    return BELLS.translate(str.maketrans(x, BELLS))


def conjugate(s, x):
    return move(s, move(x, inverse(s)))


def order(x):
    return lcm(*cycles(x))


def group_order(g, a):
    found = {BELLS}
    queue = [BELLS]
    for x in queue:
        for q in (g, a, C):
            y = move(q, x)
            if y not in found:
                queue.append(y)
                found.add(y)
    return len(found)


def effects(p):
    # Fix C by simultaneous relabelling. All 144 orders for the starting
    # row with rear set 567 will be considered, including both parities.
    for g in sorted(EVEN):
        if any(conjugate(s, g) < g for s in CENTRAL):
            continue
        fixed = [s for s in CENTRAL if conjugate(s, g) == g]
        b = move(C, power(inverse(g), p))
        for a in sorted(TRIPLES):
            if move(inverse(a), b) not in TRIPLES:
                continue
            if all(conjugate(s, a) >= a for s in fixed):
                yield g, a, b


def discrepancy_excludes(p, g, a, b):
    if order(g) != p:
        return False
    assert b == C
    if a == inverse(b):
        return True   # the two-alteration discrepancy argument
    if p == 5:
        return False
    outside = {x for x in BELLS if move(a, x) == move(b, x) == x}
    assert len(outside) == 3
    return all(any(move(power(g, i), x) in outside for x in outside)
               for i in range(1, 7))


@lru_cache(None)
def offsets(p, h):
    # Rotate and reverse so the gaps are nondecreasing.
    d = 840 // p
    result = set()
    for t in range(1, 281):
        for u in range(2*t, (840+t)//2+1):
            end = 840 - u
            assert t <= u-t <= end
            if end > h*d or (h == p and 2*(end//d) > p):
                continue
            i, r = divmod(t, d)
            j, s = divmod(u, d)
            result.add((i, j, 1 if r <= s else 2))
    return sorted(result)


def tasks(p, verbose=False):
    count = Counter()
    work = []
    for g, a, b in effects(p):
        count['products'] += 1
        if 3*order(g)*(840//p) < 840 or group_order(g, a) % p:
            continue
        count['orbit test and gap'] += 1
        if discrepancy_excludes(p, g, a, b):
            continue
        count['residual effects'] += 1
        for i, j, first in offsets(p, order(g)):
            work.append((len(work), g, a, b, i, j, first))
    assert tuple(count.values()) == {5: (191, 155, 146), 7: (244, 130, 72)}[p]
    if verbose:
        print(p, dict(count), 'cases', len(work))
    return work


def line(item):
    return ' '.join(map(str, item)) + '\n'


def verify(p, work, results, verbose=True):
    records = []
    for raw in results:
        fields = raw.split()
        assert len(fields) == 12
        n, g, a, b = fields[:4]
        i, j, first, lo, hi, size, nodes, depth = map(int, fields[4:])
        n = int(n)
        assert 0 <= n < len(work)
        assert (n, g, a, b, i, j, first) == work[n]
        assert 0 <= lo < hi <= 144
        assert 0 <= size <= 2520 and nodes >= 0 and 0 <= depth < 840 // p
        if not size:
            assert not nodes and not depth
        records.append((n, lo, hi, size, nodes, depth))

    next_head = [0]*len(work)
    sizes = {}
    for n, lo, hi, size, nodes, depth in sorted(records):
        assert next_head[n] == lo
        next_head[n] = hi
        assert sizes.setdefault(n, size) == size
    assert set(next_head) == {144}
    total = sum(row[4] for row in records)
    maximum = max(row[5] for row in records)
    killed = sum(not size for size in sizes.values())
    assert (killed, total, maximum) == {5: (148, 283_089_569_913, 100),
                                        7: (6, 148_508_185, 49)}[p]
    if verbose:
        print('Excluded by column conflicts', killed, 'prefixes', total, 'depth', maximum)
    return killed, total, maximum


def main():
    if not __debug__:
        raise SystemExit('Keep assertions enabled')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('parts', choices=(5, 7), type=int)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--solver')
    mode.add_argument('--verify', type=Path)
    mode.add_argument('--input', action='store_true')
    cli.add_argument('--jobs', type=int, default=1)
    cli.add_argument('--save', type=Path)
    args = cli.parse_args()
    work = tasks(args.parts, not args.input)
    if args.input:
        for item in work:
            print(line((*item, 0, 144)), end='')
    elif args.verify:
        verify(args.parts, work, args.verify.read_text().splitlines())
    elif args.solver:
        def run(item):
            data = line((*item, 0, 144))
            return subprocess.run([args.solver, str(args.parts)], input=data,
                                  text=True, check=True, stdout=subprocess.PIPE).stdout
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            results = list(pool.map(run, work))
        verify(args.parts, work, results)
        if args.save:
            args.save.write_text(''.join(results))


if __name__ == '__main__':
    main()
