"""Rank of all parity tallies on up to five consecutive calls and the initial row.

Standard library. See word-windows.md. The default run uses all five
calls and takes longer than the optional smaller cases.
"""
import argparse
from collections import deque
from functools import cache, reduce
from operator import xor

from boundary import B, P
from boundary_space import N, POS, P_ORDER, basis, indices, insert
from call_words import EXTRA, WORDS, form
from check_kinds import read_kinds
from check_parts import BELLS
from comparison_order import SIGMA, flow_equations
from mixed_census import ARC, Family

# A row specifies a kind and one, two or four settings of its switches.
# For one setting take its difference from setting zero of kind 1.
# Otherwise use the XOR of the listed settings. All are mixed covers.
SAMPLES = [
    (21, 0, 32, 1024, 1056),
    (6, 0, 64, 4096, 4160),
    (6, 0, 32, 1048576, 1048608),
    (6, 0, 8, 67108864, 67108872),
    (6, 0, 16, 33554432, 33554448),
    (21, 0, 2048, 131072, 133120),
    (1, 0, 4, 268435456, 268435460),
    (23, 0, 1048576, 33554432, 34603008),
    (23, 0, 4194304, 134217728, 138412032),
    (6, 0, 1024),
    (6, 0, 67108864),
    (23, 134217728, 134217729),
    (23, 0, 2),
    (23, 0, 67108864),
    (23, 0, 64),
    (24, 0, 1),
    (23, 268435456, 268435968),
    (29, 0, 64),
    (1, 0, 1),
    (6, 0, 1),
    (6, 0, 32),
    (22, 544848, 544852),
    (2, 0),
    (29, 262464),
    (24, 2281832448),
]


def vector(table, size):
    """One start bit, then one bit per word beginning and ending in a bob."""
    labels = {h: ARC[h, v] for h, v in table.items()}
    assert len(labels) == 840 and set(table) == set(table.values())
    active = {r for r, _ in labels.values()}
    assert len(active) == 840
    value = 0
    for h, (r, c) in labels.items():
        assert (B if c == 'B' else P)[r] == labels[table[h]][0]
        word = ''
        t = h
        for _ in range(7):
            word += labels[t][1]
            t = table[t]
        assert not word.startswith(('BBBBB', 'PPPPPPP'))
        i = POS[r]
        value |= 1 << i
        if c == 'B':
            for j in range(1, size+1):
                if word[j-1] == 'B':
                    value |= 1 << (N * (1+WORDS.index(word[:j])) + i)
    return value


def seeds(data, size):
    needed = {v[0] for v in SAMPLES}
    cases = {t[0][0]: Family(*t) for t in read_kinds(data) if t[0][0] in needed}

    @cache
    def read(k, setting):
        return vector(cases[k].setting(setting), size)

    for k, *rows in SAMPLES:
        start = read(1, 0) if len(rows) == 1 else 0
        yield reduce(xor, (read(k, v) for v in rows), start)


def relabel(g, blocks):
    tr = str.maketrans(BELLS, g)
    order = [POS[r.translate(tr)] for r in P_ORDER]
    return [N*j+i for j in range(blocks) for i in order]


def dimension(data, size):
    blocks = 1 + (1 << (size-1))
    maps = [relabel(g, blocks) for g in ('2314567', '2345671')]
    pivots = {}
    for num, seed in enumerate(seeds(data, size), 1):
        queue = deque([seed])
        while queue:
            u = queue.popleft()
            before = len(pivots)
            insert(pivots, u)
            if len(pivots) > before:
                # Propagate only independent vectors. When the queue is
                # empty the span includes both translates of each generator.
                for tr in maps:
                    v = 0
                    for i in indices(u):
                        v |= 1 << tr[i]
                    queue.append(v)
        print('Through sample', num, 'rank', len(pivots), flush=True)
    return len(pivots)


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', help='pinned kinds60.txt')
    parser.add_argument('--calls', type=int, choices=range(1, 6), default=5)
    args = parser.parse_args()
    d = args.calls
    flow = flow_equations()
    assert 2*N-len(basis(flow)) == 1771
    assert len(basis(flow+[SIGMA])) == len(basis(flow))+1
    # The four word rules have independent parts even after deleting the
    # single bob and five-bob coordinates. The first applies from length 3.
    assert len(basis([u & ~1 & ~form('BBBBB') for u in EXTRA])) == 4
    limit = 1771 + N*((1 << (d-1))-1) - 1
    if d >= 3:
        limit -= 1
    if d == 5:
        limit -= N+3
    rank = dimension(args.data, d)
    assert rank == limit
    print('Length', d, 'dimension', rank)


if __name__ == '__main__':
    main()
