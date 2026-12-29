"""DIMACS search for an odd Erin cover with no plain course. See local-sign.md."""

import argparse
from collections import Counter
from itertools import combinations, permutations, product

from check_kinds import DST, NEXT, SRC, count, matchings, read_kinds
from check_parts import BELLS, EVEN
from local_sign import (COURSES, INV_B, OUTSIDE, TRIPLES, bob_complete, cyclic,
                        exponent, forced_plain)

X = {r: i for i, r in enumerate(sorted(EVEN), 1)}


def joint_clauses(q):
    """Hall's conditions on both sides of the six-cycle."""
    targets = sorted(DST[q])
    # Align the two lists so that equal positions are the forbidden pairs.
    sources = [next(r for r in SRC[q] if t not in NEXT[r]) for t in targets]
    for left, right in ((sources, targets), (targets, sources)):
        a, b = [X[r] for r in left], [X[r] for r in right]
        for i in range(3):
            other = [b[j] for j in range(3) if j != i]
            yield [-a[i], *other]                      # one needs a neighbour
            yield [-a[j] for j in range(3) if j != i] + other
            yield [-v for v in a] + [b[i]]             # three need all three


class Formula:
    def __init__(self):
        self.clauses = []
        self.gates = []
        self.variables = len(X)

    def gate(self, args, xor=False):
        self.variables += 1
        y = self.variables
        v = tuple(args)
        self.gates.append((v, xor))
        if xor:
            a, b = v
            self.clauses.extend([[a, b, -y], [-a, -b, -y], [a, -b, y], [-a, b, y]])
        else:
            self.clauses.extend([[-y, x] for x in v])
            self.clauses.append([y] + [-x for x in v])
        return y

    def parity(self, inputs):
        """Use a balanced tree of two-input XOR gates."""
        level = list(inputs)
        while len(level) > 1:
            level = [self.gate(level[i:i+2], True) if i+1 < len(level) else level[i]
                     for i in range(0, len(level), 2)]
        return level[0]

    def build(self):
        suffixes = {}
        out, inc = {}, {}
        for r, v in X.items():
            a, b, c, d, e, f, g = r
            suffixes.setdefault(r[3:], []).append(v)
            out[cyclic(d+f+g), e, d, b] = v
            inc[cyclic(e+f+g), d, e, c] = v
        for triple in suffixes.values():
            assert len(triple) == 3
            self.clauses.append(triple)
            self.clauses.extend([-x, -y] for x, y in combinations(triple, 2))
        for q in sorted(SRC):
            self.clauses.extend(joint_clauses(q))

        z = {r: self.gate([X[b], X[INV_B[p]]]) for r in X for p, b in (NEXT[r],)}
        terms = list(z.values())
        for t in TRIPLES:
            ext = OUTSIDE[t]
            # The asymmetric pairs form a four-cycle, if any exist.
            # Two of the three tests at one vertex therefore suffice.
            a = ext[0]
            skew = [self.parity(out[t, i, x, j] for i, j in ((a, b), (b, a)) for x in t)
                    for b in ext[1:3]]
            terms.append(-self.gate([-s for s in skew]))  # OR
            # The binomial terms in M reverse the outgoing orientation
            # test, so both tables now use the very same three orders.
            for i in ext:
                suffix = t[0] + i + t[1:]
                for seq in permutations(b for b in ext if b != i):
                    if "".join(seq) + suffix in EVEN:
                        for table in (out, inc):
                            terms.append(self.gate(table[t, i, x, b] for x, b in zip(t, seq)))
        assert len(terms) == 4270
        self.odd = self.parity(terms)
        self.breaks = [[-X[r] for r in sorted(c)] + [z[r] for r in sorted(c)] for c in COURSES]
        # A mixed block contains a bob immediately followed by a plain.
        # Relabel its first start to rounds. All complete joints use bobs.
        p, b = NEXT[BELLS]
        self.anchor = [[X[BELLS]], [-X[p], z[BELLS]], [X[b]], [X[NEXT[b][0]]], [-z[b]]]
        return self

    def evaluate(self, starts):
        """Selected positive variable numbers, including deterministic auxiliaries."""
        selected = {X[r] for r in starts}
        for i, (args, xor) in enumerate(self.gates, len(X)+1):
            bits = [(abs(x) in selected) == (x > 0) for x in args]
            value = (bits[0] != bits[1]) if xor else all(bits)
            if value:
                selected.add(i)
        return selected

    def write(self, anchor=True):
        clauses = self.clauses + self.breaks + [[self.odd]] + (self.anchor if anchor else [])
        print("c Odd bobs-only Erin cover with no plain course")
        print("c Variables 1 to 2520 are even rows in lexicographic order")
        print("p cnf", self.variables, len(clauses))
        for row in clauses:
            print(*row, 0)


def holds(clauses, selected):
    return all(any((abs(x) in selected) == (x > 0) for x in row) for row in clauses)


def check(formula, path):
    for q in SRC:
        clauses = list(joint_clauses(q))
        assert len(clauses) == 18
        rows = sorted(SRC[q] | DST[q])
        for bits in product((0, 1), repeat=6):
            chosen = {r for r, bit in zip(rows, bits) if bit}
            assert holds(clauses, {X[r] for r in chosen}) == bool(matchings(chosen, q))
    print("All 840 joints agree with all 64 local states.")
    stats = Counter()
    for (i, k, *_), starts, _ in read_kinds(path):
        selected = formula.evaluate(starts)
        assert holds(formula.clauses, selected)
        assert (formula.odd in selected) == bool(k % 2) == bool(exponent(starts))
        free = holds(formula.breaks, selected)
        assert free == (not forced_plain(starts))
        stats[k % 2, free] += 1
        if free:
            succ = bob_complete(starts)
            for r, u in succ.items():
                if u == NEXT[r][1] and succ[u] == NEXT[u][0]:
                    translate = str.maketrans(r, BELLS)
                    s = formula.evaluate({v.translate(translate) for v in starts})
                    assert holds(formula.clauses + formula.breaks + formula.anchor, s)
                    assert (formula.odd in s) == bool(k % 2)
                    break
            else:
                assert all(succ[r] == NEXT[r][1] for r in starts)
    print("Supplied representatives by parity and ability to avoid plain courses", dict(stats))
    assert stats == {(0, True): 39, (0, False): 15, (1, False): 6}


def decode(path):
    """Validate a solver witness from its positive start literals alone."""
    with open(path, encoding="utf8") as f:
        selected = {int(x) for line in f if line.startswith("v ") for x in line.split()[1:]}
    starts = {r for r, v in X.items() if v in selected}
    if exponent(starts) != 1 or forced_plain(starts):
        raise ValueError("Not a counterexample")
    succ = bob_complete(starts)
    if set(succ.values()) != starts or count(succ) % 2 != 1:
        raise ValueError("Invalid successor permutation")
    print("# verified blocks", count(succ))
    print(" ".join(r + ("p" if succ[r] == NEXT[r][0] else "b") for r in sorted(starts)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--check", metavar="KINDS", help="check the encoding on kinds60.txt")
    actions.add_argument("--decode", metavar="MODEL", help="test a DIMACS solver witness")
    parser.add_argument("--unanchored", action="store_true", help="omit bob-plain normalization")
    args = parser.parse_args()
    if args.decode:
        decode(args.decode)
    elif args.check:
        if not __debug__:
            raise RuntimeError("Run without -O to enable checks")
        check(Formula().build(), args.check)
    else:
        Formula().build().write(not args.unanchored)
