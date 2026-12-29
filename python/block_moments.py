"""Check the 329 formal fillings in block-moments.md. Python 3.10+.

All the individual blocks are rung. Each of the 329 columns is a
formal binary sum. It need not be a disjoint collection of blocks.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path

from four_starts import BIT, EXAMPLES, blocks
from pair_sign import pair_counts

N = 329
ALL = (1 << N)-1
DATA = (Path(__file__).resolve().parents[1] / 'data' / 'block-moments.txt')


def index_bits(z):
    while z:
        b = z & -z
        yield b.bit_length()-1
        z -= b


def check():
    pair, single = EXAMPLES.read_text().strip().split('\n\n')[2:4]
    inside, a = blocks(pair)
    other, b = blocks(single)
    assert inside == other and len(inside) == 360
    assert set(a) == set(b) and len(a) == 60
    assert [len(z.splitlines()) for z in (pair, single)] == [2, 1]
    for line in pair.splitlines()+[single]:
        assert set(line.split()[1]) == {'P', 'B'}

    _, header, *lines = DATA.read_text().strip().splitlines()
    names = header.split()[2:]
    assert len(names) == 5 and len(lines) == 1020
    assert all(set(w) == {'P', 'B'} for w in names)
    outside = set(BIT)-a.keys()
    incidence = {s: 0 for s in outside}
    suffixes, selectors, starts = [], [], []
    sizes = Counter()
    totals = [0]*N
    for line in lines:
        i, start, code = line.split()
        assert 0 <= int(i) < len(names)
        take = int(code, 16)
        assert 0 < take <= ALL
        rows, route = blocks(start+' '+names[int(i)])
        assert inside.isdisjoint(rows) and route.keys() <= outside
        for s in route:
            incidence[s] ^= take
        sizes[len(rows)] += 1
        for j in index_bits(take):
            totals[j] += len(route)
        suffixes.append(sum(BIT[s] for s in route))
        selectors.append(take)
        starts.append({u for u, _, _ in route.values()})
    assert len(set(suffixes)) == len(lines)
    assert set(incidence.values()) == {ALL}
    assert min(totals) > len(outside)
    print('Checked the two ways of ringing the 360 and', dict(sorted(sizes.items())))
    print(N, 'formal fillings. Each of the', len(outside), 'suffixes has odd multiplicity.')
    print('Total sixes per filling, from', min(totals), 'to', max(totals))

    conflicts = seen = 0
    for i, j in combinations(range(len(lines)), 2):
        if suffixes[i] & suffixes[j]:
            common = selectors[i] & selectors[j]
            assert common.bit_count() % 2 == 0
            conflicts += 1
            seen += bool(common)
    print(conflicts, 'overlapping pairs, of which', seen, 'occur in at least one filling')

    # Each fill gives a polynomial difference Q(x+A)+Q(x+B).
    # This is affine in x since Q is quadratic. For an odd number of
    # evaluations its sum is the value at their bitwise sum.
    base = set()
    odd = 0
    for take, group in zip(selectors, starts, strict=True):
        if take.bit_count() % 2:
            base ^= group
            odd += 1
    assert odd == 338
    print('Odd numbers of uses for', odd, 'blocks')
    for inner, expected in ((a, (515, 500, 500, 241, 509)),
                            (b, (516, 500, 500, 244, 506))):
        counts = pair_counts(base ^ {u for u, _, _ in inner.values()})
        assert counts == expected
        print('Five counts at the summed filling', *counts, 'parity', sum(counts) % 2)
    print('Both targets differ. All conflicts times affine weights cancel.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    check()
