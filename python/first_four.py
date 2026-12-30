"""Recover the 38 omissions from the first four places before the calls.

Supply 834 four-digit groups separated by spaces or line breaks, including
the opening 1234 and the plains. Seven-digit rows are also accepted.
One incorrect group, or up to two missing groups, can be corrected as
far as the set of omissions is concerned. See first-four.md.
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path

from back_calls import ALL, BELLS, OTHER, WEEKS, candidates, omitted, triple
from different_5002 import expanded
from rotate_calls import CUTS, PURE, even, image, special

LISTS = sorted(m for m in candidates() if PURE not in m)
ORDERS = sorted(''.join(v) for v in permutations(BELLS, 4))
assert len(LISTS) == 184 and len(ORDERS) == 840


def marks(q):
    """Incoming and outgoing tallies to toggle when the first four are q."""
    a, b, c, d = q
    return triple(a+b+c)+d, triple(a+b+d)+c


def bit(z):
    return 1 << INDEX[z]


def sum_bits(items):
    v = 0
    for s in items:
        v ^= bit(s)
    return v


INDEX = {s: i for i, s in enumerate(sorted({z for q in ORDERS for z in marks(q)}))}
assert len(INDEX) == 280
FULL = (1 << 280)-1
# The high 280 bits count the second grouping. Each order toggles one
# mark in each half. All orders have different pairs of marks.
COLUMNS = {q: bit(a) | (bit(b) << 280) for q in ORDERS for a, b in [marks(q)]}
REVERSE = {v: q for q, v in COLUMNS.items()}
assert len(REVERSE) == 840


def make_labels():
    incoming, outgoing = {}, {}
    for r in ALL:
        if even(r):
            a, b, c, d, e, f, g = r
            s, t, u = d+e+f+g, triple(a+b+c)+d, triple(a+b+c)+e
            assert incoming.setdefault(s, t) == t and outgoing.setdefault(s, u) == u
    for values in incoming, outgoing:
        assert len(values) == 840 and Counter(values.values()) == {s: 3 for s in INDEX}
    return incoming, outgoing


IN, OUT = make_labels()


def expected(m):
    x = FULL ^ sum_bits(IN[s] for s in m)
    y = FULL ^ sum_bits(OUT[s] for s in m)
    return x | (y << 280)


TARGET = {m: expected(m) for m in LISTS}
assert len(set(TARGET.values())) == 184


def check_bound():
    """A direct lower bound independent of the full 770 equations."""
    stats = Counter()
    minimum = {}
    for m, z in combinations(LISTS, 2):
        shared = len(set(m) & set(z))
        assert 0 <= shared <= 4
        delta = TARGET[m] ^ TARGET[z]
        a, b = delta & FULL, delta >> 280
        bound = max(a.bit_count(), b.bit_count())
        if shared == 4:
            # Each changed order could toggle one incoming and one
            # outgoing mark. Here no order can hit both required sets.
            assert a.bit_count() == b.bit_count() == 4
            assert all(v & delta != v for v in COLUMNS.values())
            bound = 8
        minimum[shared] = min(bound, minimum.get(shared, 840))
        stats[shared] += 1
    assert minimum == {0: 10, 1: 8, 2: 6, 3: 6, 4: 8}
    assert stats == {0: 13816, 1: 2172, 2: 572, 3: 138, 4: 138}
    for k in range(5):
        print('Common omissions', 2+6*k, 'pairs', stats[k], 'simple lower bound', minimum[k])


def corrections(z):
    if not z:
        yield ()
    elif z in REVERSE:
        yield (REVERSE[z],)
    else:
        for x, v in COLUMNS.items():
            y = REVERSE.get(v ^ z)
            if y and x < y:
                yield x, y


def decode(seq):
    v = 0
    for q in seq:
        v ^= COLUMNS[q]
    allowed = {}
    for m, y in TARGET.items():
        z = v ^ y
        if (z & FULL).bit_count() <= 2 and (z >> 280).bit_count() <= 2:
            fixes = list(corrections(z))
            if fixes:
                allowed[m] = fixes
    assert len(allowed) <= 1
    return allowed


def example():
    _, (r, s, _), _ = expanded()
    a = [u[:4] for u in r[:-1:6]]
    b = [u[:4] for u in s[:-1:6]]
    assert len(a) == len(b) == 834 and a[0] == b[0] == '1234'
    return a, b


def small_tests():
    """Find up to three deficient groups that certify each list."""
    groups = {m: tuple(sorted(IN[s] for s in m)) for m in LISTS}
    for v in groups.values():
        assert len({g[:3] for g in v}) == 6
    forced = {}
    ways = {}
    for n in range(1, 4):
        freq = Counter(c for v in groups.values() for c in combinations(v, n))
        for m, v in groups.items():
            options = [c for c in combinations(v, n) if freq[c] == 1]
            if options:
                ways[m, n] = options
                forced.setdefault(m, options[0])
    for m, t in ((WEEKS, ('1237', '3451')), (OTHER, ('1234', '3561'))):
        assert t in ways[m, 2] and len(forced[m]) == 2
        forced[m] = t
    assert Counter(map(len, forced.values())) == {1: 4, 2: 98, 3: 82}
    for m, v in forced.items():
        assert [z for z in LISTS if set(v) <= set(groups[z])] == [m]
    return forced


def watch(groups):
    return sorted(q for q in ORDERS if marks(q)[0] in groups)


def table(tests):
    lines = ['Groups\tTotal\tFirst four before a calling position\tMissing sixes']
    for m, t in sorted(tests.items()):
        fields = [str(len(t)), str(2*len(t)), ' '.join(watch(t)), ' '.join(m)]
        lines.append('\t'.join(fields))
    return '\n'.join(lines)+'\n'


def demo():
    a, b = example()
    print('First plain and next six calling positions', *a[:7])
    for seq, m in ((a, WEEKS), (b, OTHER)):
        assert decode(seq) == {m: [()]}
        print('Omitted labels', *m)
        for i, j in [(0, 1), (8, 25), (234, 556), (416, 833)]:
            missing = [q for u, q in enumerate(seq) if u not in (i, j)]
            assert set(decode(missing)) == {m}
            altered = seq.copy()
            altered[i] = seq[j]
            assert set(decode(altered)) == {m}
    odd_a, odd_b = [{q for q, c in Counter(t).items() if c % 2} for t in (a, b)]
    assert (len(odd_a), len(odd_b), len(odd_a ^ odd_b)) == (364, 364, 392)
    print('Odd counts', len(odd_a), len(odd_b), 'different marks', len(odd_a ^ odd_b))
    tests = small_tests()
    x = a.copy()
    x[1] = '2461'
    assert decode(x) == {WEEKS: [('2416', '2461')]}
    assert decode(a[2:]) == {WEEKS: [('1234', '2416')]}
    for m, seq, expected_indices in ((WEEKS, a, [261, 354, 454, 583]), (OTHER, b, [1, 29, 91, 353])):
        t = watch(tests[m])
        index = [i for i, q in enumerate(seq, 1) if q in t]
        assert index == expected_indices
        print('Watch', *t, 'seen at', *index)
        groups = Counter(marks(q)[0] for q in seq)
        assert groups == Counter({s: 3 for s in INDEX}) - Counter(IN[x] for x in m)
    print('One, two or three groups', sorted(Counter(map(len, tests.values())).items()))


def cluster(m):
    """Exactly the classes at separation less than 24 in the linear test."""
    special_orders = tuple(s for s in m if s[:2] in ('13', '31'))
    if len(special_orders) == 2:
        return special_orders
    s, = special_orders
    p, _ = special(m)
    if (s[:2] == '31') == (p in CUTS):
        return (s[:2],)
    return m


def bits(v):
    while v:
        yield (v & -v).bit_length()-1
        v &= v-1


def endpoints(q):
    a, b, c, d = q
    return a+b+c, b+d+a


def prepare(f, jobs):
    """Write the local parity systems for near_distance.cpp in --dump mode."""
    faces = [''.join(t) for t in combinations(BELLS, 3)]
    ordered = [''.join(t) for t in permutations(BELLS, 3)]
    cols, orders, pivots = [], [], {}
    kernel = generators = None
    for i, s in enumerate(combinations(BELLS, 4)):
        triples = [''.join(t) for t in combinations(s, 3)]
        print(*(faces.index(t) for t in triples), file=f)
        v = [[c for c in ordered if sorted(c) == list(t)] for t in triples]
        opts, row = [0], []
        for j, chars in enumerate(permutations(s)):
            q = ''.join(chars)
            a, b = endpoints(q)
            z = COLUMNS[q]
            cols.append(z | (1 << (560+ordered.index(a))) | (1 << (560+ordered.index(b))))
            orders.append(q)
            row.append(tuple(sum(1 << u.index(t) for t in (a, b) if t in u) for u in v))
            # Reduce only the two grouped tallies, within this set of four.
            x = 1 << (24*i+j)
            while z:
                k = z.bit_length()-1
                if k not in pivots:
                    pivots[k] = z, x
                    break
                t, w = pivots[k]
                z ^= t
                x ^= w
            if not z:
                assert x >> (24*i) << (24*i) == x
                opts += [r ^ (x >> (24*i)) for r in opts]
        assert len(set(opts)) == 1024
        if not i:
            kernel, generators = sorted(opts), row
        assert kernel == sorted(opts) and generators == row
    assert len(pivots) == 35*14 and sorted(orders) == ORDERS
    for row in generators:
        print(*row, file=f)
    for x in kernel:
        print(x, file=f)
    print(len(jobs), file=f)
    for j, z in enumerate(jobs):
        v = 0
        while z:
            t, w = pivots[z.bit_length()-1]
            z ^= t
            v ^= w
        # The short group has the same effect in both callings.
        # Thus every ordered front triple needs an even number of ends.
        print(j, 5002, *((v >> (24*k)) & 0xffffff for k in range(35)), *([0]*35), file=f)
    return cols, orders


def combine(word, columns):
    v = 0
    for k in bits(word):
        v ^= columns[k]
    return v


def check_all(program):
    """Optional larger calculation. Verify every difference through 24."""
    from subprocess import PIPE, Popen
    from tempfile import TemporaryFile

    classes = defaultdict(set)
    for m in LISTS:
        classes[cluster(m)].add(m)
    assert Counter(map(len, classes.values())) == {1: 46, 11: 4, 12: 4, 22: 1, 24: 1}
    near = classes[cluster(WEEKS)]
    assert near == {m for h in CUTS for t in (WEEKS, OTHER)
                    if PURE not in (m := image(t, '123'+h))}
    pairs = list(combinations(LISTS, 2))
    jobs = [TARGET[m] ^ TARGET[z] for m, z in pairs]
    count, weights, minimum = Counter(), Counter(), {}
    specific = []
    i = 0
    seen = set()
    with TemporaryFile(mode='w+') as f:
        cols, orders = prepare(f, jobs)
        f.seek(0)
        args = [program.resolve(), '24', '0', str(len(jobs)-1), '--dump']
        with Popen(args, stdin=f, stdout=PIPE, text=True) as proc:
            for line in proc.stdout:
                m, z = pairs[i]
                fields = line.split()
                if fields[0] != 'complete':
                    j, w, *pairs24 = map(int, fields)
                    assert j == i and len(pairs24) % 2 == 0
                    v = 0
                    for h, t in zip(pairs24[::2], pairs24[1::2], strict=True):
                        assert 0 <= h < 35 and 0 < t < 1 << 24
                        assert not v & (t << (24*h))
                        v |= t << (24*h)
                    assert v.bit_count() == w and 0 < w <= 24 and not w % 2
                    assert v not in seen and combine(v, cols) == jobs[i]
                    seen.add(v)
                    if WEEKS in (m, z) and cluster(m) != cluster(z):
                        specific.append((z if m == WEEKS else m, sorted(orders[x] for x in bits(v))))
                else:
                    assert int(fields[1]) == i and fields[2] == '5002'
                    tally = Counter(v.bit_count() for v in seen)
                    assert tally == {int(w): int(n) for w, n in
                                     (entry.split(':') for entry in fields[11:])}
                    d = min(tally, default=26)
                    assert (d < 24) == (cluster(m) == cluster(z))
                    common = len(set(m) & set(z))
                    minimum[common] = min(d, minimum.get(common, 840))
                    count[d] += 1
                    weights.update(tally)
                    i += 1
                    seen.clear()
            assert proc.wait() == 0
    assert i == len(pairs) == 16836 and not seen
    assert minimum == {0: 10, 1: 8, 2: 6, 3: 24, 4: 24}
    assert count == {6: 176, 8: 111, 10: 132, 12: 308, 16: 44, 18: 176,
                     20: 44, 24: 224, 26: 15621}
    assert len(specific) == 1 and len(specific[0][1]) == 24
    print('Pairs by minimum, 26 includes all larger values', sorted(count.items()))
    print('All differences by weight', sorted(weights.items()))
    print('Closest list outside the 22 at the linear level', *specific[0][0])
    print('Unique set of toggled orders', *specific[0][1])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    g.add_argument('--read', type=Path, help='first four bells at the calling positions, in any order')
    g.add_argument('--example', choices=['393', 'reverse'], help='write an example input')
    g.add_argument('--table', action='store_true', help='one short test for each of the 184 lists')
    g.add_argument('--all', type=Path, help='run the stronger test with compiled near_distance.cpp')
    p.add_argument('--rows', action='store_true', help='print all 38 omissions with --read')
    args = p.parse_args()
    if args.table:
        print(table(small_tests()), end='')
    elif args.example:
        print(*example()[int(args.example == 'reverse')], sep='\n')
    elif args.read:
        tokens = args.read.read_text().split()
        bad = [q for q in tokens if len(q) not in (4, 7) or
               len(set(q)) != len(q) or not set(q) <= set(BELLS)]
        if bad:
            p.error('Use one four- or seven-digit order per observation')
        if not 832 <= len(tokens) <= 836:
            p.error('Expected 834 observations, allowing up to two missing or extra entries')
        found = decode([q[:4] for q in tokens])
        if not found:
            raise SystemExit('No list within two changes of parity. Check the input.')
        (m, fixes), = found.items()
        print('Omitted labels', *m)
        print('Odd counts to toggle, one possibility per line')
        for opt in fixes:
            print(*opt or ['None'])
        if args.rows:
            print(*sorted(omitted(m)), sep='\n')
    else:
        check_bound()
        demo()
        if args.all:
            check_all(args.all)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    main()
