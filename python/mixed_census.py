"""Count Erin covers without blocks of five bobs or seven plains.

For the scope of the supplied families see two-blocks.md. Python 3.10+,
standard library only. See call-words.md.
"""
import argparse
from collections import Counter
from dataclasses import dataclass

from boundary import B, BOBS, P, PLAINS
from boundary_space import indices
from check_kinds import count, distance, read_kinds, switches
from check_parts import BELLS, EVEN
from two_blocks import stabilizer

# A transition between suffixes determines both the row and the call.
ARC = {(r[3:], u[3:]): (r, c) for r in EVEN for u, c in ((P[r], 'P'), (B[r], 'B'))}
assert len(ARC) == 5040


def pieces(clauses, on=0, off=0):
    """Disjoint subcubes avoiding the specified partial assignments."""
    assert not (on & off)
    while True:
        units_on = units_off = 0
        residual = []
        for a, b in clauses:
            if a & off or b & on:
                continue
            a &= ~on
            b &= ~off
            if not (a | b):
                return
            if (a | b).bit_count() == 1:
                units_on |= b
                units_off |= a
            else:
                residual.append((a, b))
        if units_on & units_off:
            return
        on |= units_on
        off |= units_off
        if not residual:
            yield on, off
            return
        if not (units_on | units_off):
            break
        clauses = residual
    counts = Counter(j for a, b in residual for j in indices(a | b))
    i = 1 << max(counts, key=counts.get)
    yield from pieces(residual, on, off | i)
    yield from pieces(residual, on | i, off)


@dataclass
class Family:
    header: tuple
    starts: set
    base: dict

    def __post_init__(self):
        self.kind, _, nq, nf, _ = self.header
        self.free, self.union, self.changes = switches(self.starts, self.base)
        self.n = len(self.changes)
        assert self.n == nq+nf and len(self.free) == nf
        self.odd = count(self.base) % 2
        assert self.odd == self.header[1] % 2
        for alt in self.changes:
            assert not distance({u: self.base[u] for u in alt}, alt) % 2
        # For each arc record the switch bits required on and off.
        self.options = {h: [(v, 0, 0)] for h, v in self.base.items()}
        for i, alt in enumerate(self.changes):
            for h, v in alt.items():
                assert self.options[h] == [(self.base[h], 0, 0)]
                self.options[h] = [(self.base[h], 0, 1 << i), (v, 1 << i, 0)]
        self.conditions = {(h, v): (a, b) for h, items in self.options.items()
                           for v, a, b in items}
        assert self.conditions.keys() <= ARC.keys()
        self.bob_blocks = self.blocks(BOBS, B)
        self.plain_blocks = self.blocks(PLAINS, P)

    def blocks(self, cycles, step):
        out = []
        for c in cycles:
            on = off = 0
            for r in c:
                need = self.conditions.get((r[3:], step[r][3:]))
                if need is None:
                    break
                on |= need[0]
                off |= need[1]
            else:
                if not (on & off):
                    out.append((on, off))
        return out

    def setting(self, word):
        assert 0 <= word < (1 << self.n)
        table = self.base.copy()
        for i in indices(word):
            table.update(self.changes[i])
        assert set(table) == set(table.values())
        return table

    def actions(self):
        """On switch indices use signed permutations, including reversals."""
        group = stabilizer(self.starts, self.free, self.union)
        assert 5040 % len(group) == 0
        for g in group:
            rev = g not in EVEN
            tr = str.maketrans(BELLS, g)

            def move(h):
                if rev:
                    h = h[1]+h[0]+h[3]+h[2]
                return h.translate(tr)

            act = {}
            for (h, v), (a, b) in self.conditions.items():
                new = (move(v), move(h)) if rev else (move(h), move(v))
                x, y = self.conditions[new]
                assert ARC[h, v][1] == ARC[new][1]
                if not (a | b):
                    assert not (x | y)
                    continue
                assert x | y
                target = x | y, bool(a) != bool(x)
                assert act.setdefault(a | b, target) == target
            assert len(act) == len({j for j, _ in act.values()}) == self.n
            yield act


def fixed_components(act):
    """A fixed mask must be constant, up to indicated complements, on each cycle."""
    todo = set(act)
    result = []
    while todo:
        start = v = min(todo)
        pos = neg = 0
        flip = False
        while v in todo:
            todo.remove(v)
            if flip:
                neg |= v
            else:
                pos |= v
            v, f = act[v]
            flip ^= f
        assert start == v
        if flip:
            return None
        result.append((pos, neg))
    return result


def fixed(components, subcubes):
    if components is None:
        return 0
    total = 0
    for on, off in subcubes:
        ways = 1
        for pos, neg in components:
            value1 = (pos & on) | (neg & off)
            value0 = (pos & off) | (neg & on)
            if value1 and value0:
                break
            if not (value1 or value0):
                ways *= 2
        else:
            total += ways
    return total


def counts(case):
    no_fives = list(pieces(case.bob_blocks))
    mixed = list(pieces(case.bob_blocks + case.plain_blocks))
    if not no_fives:
        assert not mixed
        return None
    group = list(map(fixed_components, case.actions()))

    def totals(subcubes):
        n = sum(1 << (case.n-(a | b).bit_count()) for a, b in subcubes)
        v = [fixed(c, subcubes) for c in group]
        assert max(v) == n and sum(v) % len(group) == 0
        return n, (5040 // len(group))*n, sum(v)//len(group)

    assert not case.odd
    return case.kind, len(group), *totals(no_fives), *totals(mixed)


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', help='pinned kinds60.txt')
    args = parser.parse_args()
    seen, rows = set(), []
    for data in read_kinds(args.data):
        case = Family(*data)
        seen.add(case.kind)
        row = counts(case)
        if row:
            print(*row, flush=True)
            rows.append(row)
    assert seen == set(range(1, 61))
    assert [r[0] for r in rows] == [1, 2, 4, 6, 8, 9, 13, 18, 21, 22, 23, 24, 29]
    totals = list(map(sum, zip(*rows)))
    assert totals[3:5] == [365_322_213_972, 72_521_410]
    assert totals[6:8] == [316_715_647_542, 62_866_815]
    print('Labelled, orbits without five bobs', *totals[3:5])
    print('Labelled, orbits mixed', *totals[6:8])


if __name__ == '__main__':
    main()
