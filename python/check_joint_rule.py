"""Disprove any additive rule with an arbitrary score at each labelled joint.

Run with the path to kinds60.txt as documented in local-sign.md.
"""

from functools import reduce
from operator import xor
from sys import argv

from check_kinds import DST, NEXT, SRC, TR, count, matchings, read_kinds
from check_parts import BELLS, EVEN


def examples(path):
    for (i, *_), starts, _ in read_kinds(path):
        if i in {27, 44, 47, 51, 58}:
            yield str(i), starts
        if i == 27:
            old = set("1352647 1354726 3512764 3514672".split())
            new = set("1352764 1354672 3512647 3514726".split())
            assert old <= starts and not starts & new
            yield "27 changed", (starts - old) | new


def features(starts):
    """Compute both the local states and actual cycles, all complete joints plain."""
    assert starts <= EVEN and len(starts) == len({s[3:] for s in starts}) == 840
    trans, states = {}, []
    for j in sorted(SRC):
        a, b = starts & SRC[j], starts & DST[j]
        options = matchings(starts, j)
        if len(a) == 3:
            chosen = {r[3:]: NEXT[r][0][3:] for r in a}
            assert chosen in options
        else:
            chosen, = options
        trans.update(chosen)
        if a:
            states.append((j, tuple(sorted(a)), tuple(sorted(b))))
    assert len(trans) == 840 and trans.keys() == set(trans.values())
    return states, count(trans)


def relabel(state, g):
    j, a, b = state
    return (j.translate(g), tuple(sorted(x.translate(g) for x in a)),
            tuple(sorted(x.translate(g) for x in b)))


def symmetries():
    """21 even relabellings forming a group H, and representatives with images Hg."""
    h = [str.maketrans(BELLS, "".join(BELLS[(a*i + b) % 7] for i in range(7)))
         for a in (1, 2, 4) for b in range(7)]
    names = {BELLS.translate(g) for g in h}
    assert len(names) == 21 and names <= EVEN
    assert {s.translate(g) for s in names for g in h} == names
    seen, reps = set(), []
    for g in TR:
        s = BELLS.translate(g)
        if s not in seen:
            reps.append(g)
            seen.update(s.translate(u) for u in h)
    assert seen == EVEN and len(reps) == 120
    return h, reps


def equations(path):
    """Pack each equation as an integer with bit 0 its RHS and bit 1 the constant."""
    h, reps = symmetries()
    idx, rows = {}, []
    for name, starts in examples(path):
        states, blocks = features(starts)
        print(f"Kind {name:10}  {blocks} blocks")
        for g in reps:
            row = 2 | (blocks % 2)
            for state in states:
                v = relabel(state, g)
                if v not in idx:
                    bit = 1 << (2 + len(idx) // 21)
                    for u in h:
                        idx[relabel(v, u)] = bit
                row ^= idx[v]
            rows.append(row)
    assert len(rows) == 720 and len(idx) <= 840 * 16
    assert len(idx) == 21 * len(set(idx.values()))
    return rows


def contradiction(rows):
    """Keep the XOR of original row indices making up each pivot."""
    pivots = {}
    witness = None
    for i, row in enumerate(rows):
        mask = 1 << i
        while row > 1:
            col = row.bit_length() - 1
            if col not in pivots:
                pivots[col] = row, mask
                break
            other, used = pivots[col]
            row ^= other
            mask ^= used
        if row == 1 and witness is None:
            witness = mask
    assert witness is not None
    selected = [v for i, v in enumerate(rows) if (witness >> i) & 1]
    assert reduce(xor, selected) == 1
    print("Coefficient and augmented ranks", len(pivots), len(pivots) + 1)
    print(len(selected), "equations XOR to 0 = 1")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    contradiction(equations(argv[1]))
