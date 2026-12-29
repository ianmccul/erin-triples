"""Reach the printed 393-bob 5,002 from Richard Weeks's 468 by savings alone.

Test all 2^16 subsets of the required changes. Find the order with the most
savings at the first step where two orders differ. Use --words for every
intermediate calling, beginning with the call at the first change.
"""
import argparse
from collections import Counter
from functools import cache

from check_393 import corners, options, read_table, replay, route, structure, weeks
from weeks_5002 import calling


def moves(initial, target):
    """Take disjoint pieces of the difference of two permutations of starts."""
    remaining = initial.items() - target.items()
    groups = structure(initial, target)
    for pairs in groups:
        joints = set().union(*(corners(r) | corners(s) for r, s in pairs))
        edges = {(r, t) for r, t in remaining if t[:4] in joints}
        assert edges <= remaining and len(joints) == 8
        remaining -= edges
        name = ' '.join(sorted(s for r, s in pairs))
        yield 6, name, edges
    for joint in sorted({t[:4] for r, t in remaining}):
        edges = {(r, t) for r, t in remaining if t[:4] == joint}
        assert len(edges) == 3 and all(options(r)[1] == t for r, t in edges)
        yield 3, joint, edges


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--words', action='store_true')
    args = parser.parse_args()
    first, rows = weeks()
    last, reduced = read_table()
    g, h = route(rows), route(reduced)
    changes = list(moves(g, h))
    assert len(changes) == 16
    # The relation between the two start sets is the nine disjoint exchanges.
    # The only other differences are seven complete Q-sets.
    assert [w for w, name, a in changes] == [6]*9 + [3]*7
    remove = []
    insert = []
    for saving, name, old in changes:
        joints = {t[:4] for r, t in old}
        new = {(r, t) for r, t in h.items() - g.items() if t[:4] in joints}
        for i in (0, 1):
            assert {e[i][3:] for e in old} == {e[i][3:] for e in new}
        def count(edges):
            return sum(options(r).index(t) for r, t in edges)
        assert count(old) - count(new) == saving
        remove.append(old)
        insert.append(new)
    assert set().union(*remove) == g.items() - h.items()
    assert set().union(*insert) == h.items() - g.items()
    assert sum(map(len, remove)) == len(g.items() - h.items())

    # Suppress paths on which the successor of the suffix never changes.
    nxt = {r[3:]: t[3:] for r, t in g.items()}
    changed = sorted(r[3:] for old in remove for r, t in old)
    index = {s: i for i, s in enumerate(changed)}
    assert len(index) == len(changed)
    def compress(s):
        while s not in index:
            s = nxt[s]
        return index[s]

    p = [compress(nxt[s]) for s in changed]
    assert sorted(p) == list(range(len(p)))
    edits = []
    for new in insert:
        adj = {index[r[3:]]: compress(t[3:]) for r, t in new}
        assert set(adj.values()) == {p[i] for i in adj}
        edits.append(adj)

    # Work backwards so that each nonzero count certifies a route to the end.
    final = (1 << 16)-1
    ways = [0]*(final+1)
    hist = Counter()
    for mask in range(final, -1, -1):
        a = p.copy()
        for i, edit in enumerate(edits):
            if mask >> i & 1:
                for j, v in edit.items():
                    a[j] = v
        k = 0
        for j in range(len(a)):
            if a[j] < 0:
                continue
            k += 1
            while a[j] >= 0:
                a[j], j = -1, a[j]
        hist[k] += 1
        if k == 1:
            ways[mask] = (1 if mask == final else
                          sum(ways[mask | 1 << i] for i in range(16) if not mask >> i & 1))
    print('Subsets by block count', sorted(hist.items()))
    print('Orders reducing every time', ways[0])
    assert ways[0] == 83_742_277
    @cache
    def best(mask):
        if mask == final:
            return (), ()
        choice = []
        for i, (saving, name, _) in enumerate(changes):
            nxt = mask | (1 << i)
            if mask != nxt and ways[nxt]:
                savings, order = best(nxt)
                choice.append(((saving,) + savings, (-i,) + order))
        return max(choice)

    order = [-x for x in best(0)[1]]
    cost = first.count('B')
    print('Bobs   Switch')
    print(cost, '  Richard Weeks', first if args.words else '')
    for i in order:
        saving, name, old = changes[i]
        assert old <= g.items()
        g = dict((g.items()-old) | insert[i])
        word = calling(g)
        cost -= saving
        actual = replay(word)
        assert word.count('B') == cost and set(actual) == set(rows)
        assert route(actual) == g
        print(cost, ' ', name, word if args.words else '')
    assert cost == 393 and g == h and word == last


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
