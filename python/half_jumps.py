"""What if all three possible links at every joint were allowed in a 2,520?

F is a forbidden jump, included here to test the strength of the
obstruction. See row-partitions.md. Only standard Python is required.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

from boundary import B, JOINTS, P
from check_fields import counts
from check_parts import EVEN
from half_choices import routes
from long_repeat import F, play
from product_tests import SIXES
from row_partitions import SUFFIXES, partitions, setup

BIT = {r: 1 << i for i, r in enumerate(sorted(EVEN))}
NAME = {v: r for r, v in BIT.items()}
UNIVERSE = (1 << 2520)-1


def bits(x):
    while x:
        b = x & -x
        yield b
        x ^= b


JOINT = [(sum(BIT[r] for r in c), sum(BIT[P[r]] for r in c)) for c in JOINTS]
SUFFIX = [sum(BIT[r] for r in a) for a in SIXES]
EQ = JOINT + [(s, 0) for s in SUFFIX]
OCCUR = defaultdict(list)
for j, (a, b) in enumerate(EQ):
    for r in bits(a | b):
        OCCUR[r].append(j)
assert all(len(v) == 3 for v in OCCUR.values())


def reduce(todo, yes, no):
    """At a joint require a-b=0 and at a used suffix require a=1."""
    while todo:
        j = todo.pop()
        a, b = EQ[j]
        p, q = a & ~(yes | no), b & ~(yes | no)
        need = (b & yes).bit_count() - (a & yes).bit_count() + (j >= 840)
        if need < -q.bit_count() or need > p.bit_count():
            return None
        if not (p | q):
            continue
        if need == -q.bit_count():
            yes |= q
            no |= p
        elif need == p.bit_count():
            yes |= p
            no |= q
        else:
            continue
        for r in bits(p | q):
            todo.update(OCCUR[r])
    return yes, no


def search(state, weights):
    if state is None:
        return
    yes, no = state
    free = UNIVERSE ^ yes ^ no
    # Stop if all joint counts are already the reference counts.
    for (a, b), w in zip(JOINT, weights):
        if a & free and b & free:
            choose = a & free
            break
        fixed = b if a & free else a
        if (fixed & yes).bit_count() != w:
            if not free:
                yield {NAME[r] for r in bits(yes)}
                return
            choose = free
            break
    else:
        return
    bit = choose & -choose
    yield from search(reduce(set(OCCUR[bit]), yes | bit, no), weights)
    yield from search(reduce(set(OCCUR[bit]), yes, no | bit), weights)


def changed(side, n):
    """List the start sets at every other count vector, including disconnected ones."""
    unused = sum(BIT[r] for r in EVEN if r[3:] not in side)
    todo = set(range(840)) | {j+840 for j, a in enumerate(SUFFIX) if not a & unused}
    # Every unused suffix is assigned 000 before search. No bit there changes.
    weights = [n[P[c[0]][:4]] for c in JOINTS]
    for s in search(reduce(todo, 0, unused), weights):
        assert len(s) == len(side) and {r[3:] for r in s} == side and counts(s) != n
        yield s


def clusters(starts):
    """Connected components with every matching allowed."""
    parent = {r: r for r in starts}

    def find(r):
        while parent[r] != r:
            parent[r] = parent[parent[r]]
            r = parent[r]
        return r

    forced = 0
    for c in JOINTS:
        a = [r for r in c if r in starts]
        b = [P[r] for r in c if P[r] in starts]
        assert len(a) == len(b)
        if len(a) == 1:
            forced += b[0] == F[a[0]]
        for u in a:
            for v in b:
                parent[find(u)] = find(v)
    return len({find(r) for r in starts}), forced


def growing(step, doubles):
    """Use a minimum spanning tree on the starting circuits."""
    parent = {}
    for r in step:
        t = r
        while t not in parent:
            parent[t] = r
            t = step[t]

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for _, a, b in sorted(doubles):
        if find(a) != find(b):
            parent[find(a)] = find(b)
            step[a], step[b] = step[b], step[a]
    if len({find(r) for r in step}) != 1:
        return None
    r = head = min(step)
    letters = []
    while True:
        t = step[r]
        letters.append('PBF'[(P[r], B[r], F[r]).index(t)])
        r = t
        if r == head:
            break
    assert len(letters) == len(step)
    word = ''.join(letters)
    rows, end = play(head, word)
    assert end == head and set(rows) == step.keys()
    return word.count('F'), head, word


def cheapest(starts):
    """The connected cases have just one joint of size three."""
    step, doubles, full = {}, [], []
    for c in JOINTS:
        a = [r for r in c if r in starts]
        b = [P[r] for r in c if P[r] in starts]
        if len(a) == 1:
            step[a[0]] = b[0]
        elif len(a) == 2:
            u, v = a
            if b[0] == F[u] or b[1] == F[v]:
                b.reverse()
            assert b[0] != F[u] and b[1] != F[v]
            step[u], step[v] = b
            cost = int(b[0] == F[v]) + int(b[1] == F[u])
            assert cost in (1, 2)
            doubles.append((cost, u, v))
        elif len(a) == 3:
            full.append((a, b))
    (a, b), = full
    candidates = []
    for v in permutations(b):
        test = step | dict(zip(a, v))
        assert test.keys() == set(test.values()) == starts
        trial = growing(test, doubles)
        if trial:
            candidates.append(trial)
    return min(candidates)


def verify(case, data):
    total = Counter()
    costs, rare, mins = [], [], []
    for i, (entry, side) in enumerate(partitions(case, data, True)):
        for j, s in enumerate((side, set(SUFFIXES)-side)):
            n, _, _ = routes(s)
            variants = list(changed(s, n))
            if not variants:
                continue
            info, forced = set(), []
            for starts in variants:
                parts, jumps = clusters(starts)
                info.add(tuple(sorted(counts(starts).items())))
                forced.append(jumps)
                total[parts] += 1
                if parts == 1:
                    costs.append(cheapest(starts))
                    rare.append(entry)
            assert len(info) == 1
            mins.append(min(forced))
            print('Partition', i, j, 'start sets', len(variants), 'vectors', len(info),
                  'forced jumps', min(forced), 'to', max(forced), flush=True)
    assert i+1 == 787 and sum(total.values()) == 348
    assert total == {1: 4, 3: 40, 4: 160, 5: 136, 6: 8}
    assert len(mins) == 9 and min(mins) == 15
    assert sorted(x[0] for x in costs) == [45, 47, 47, 49]
    assert len(set(rare)) == 1
    print('Components', sorted(total.items()))
    print('Minimum jumps for one circuit', sorted(x[0] for x in costs))
    print('Exceptional division', rare[0])
    print('Witness', *min(costs))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    p.add_argument('records', type=Path)
    args = p.parse_args()
    records = [tuple(map(int, line.split())) for line in args.records.read_text().splitlines()]
    verify(setup(args.data), records)
