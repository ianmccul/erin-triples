"""Count nonzero Z products and actual signs over all 34 count patterns.

Usage: python3 -B product_counts.py kinds60.txt
See boundary.md. Only the standard library and the local checkers are used.
"""

from collections import Counter
from itertools import product
from math import prod
from sys import argv

from boundary import B, D, marks, quadratic
from boundary_space import mask, polar
from check_fields import canonical, components, counts, forbidden
from check_kinds import count, read_kinds
from check_parts import EVEN
from local_sign import alternatives, bob_complete


def number(s):
    return sum(forbidden(r) in s for r in s)


def clusters(groups):
    """Join components if a Z product reads variables from both."""
    support = [set().union(*choices) for choices in groups]
    owner = {r: i for i, part in enumerate(support) for r in part}
    assert len(owner) == sum(map(len, support))
    edges = [set() for _ in groups]
    for r, i in owner.items():
        j = owner.get(forbidden(r))
        if j is not None:
            edges[i].add(j)
            edges[j].add(i)
    pending = set(range(len(groups)))
    while pending:
        part = {min(pending)}
        while True:
            more = part | set().union(*(edges[i] for i in part))
            if more == part:
                break
            part = more
        pending -= part
        yield [groups[i] for i in sorted(part)]


def parity(s):
    calls = bob_complete(s)
    assert set(calls.values()) == s
    result = count(calls) % 2
    assert quadratic(marks(s)) == result
    return result


def distribution(s):
    groups = list(components(s))
    n = counts(s)
    start = number(s)
    assert start == sum(alternatives(r, s) for r in EVEN)
    sign = parity(s)
    total = Counter({(start, sign): 1})
    previous = []
    largest = 1
    for part in clusters(groups):
        delta = Counter()
        here = []
        for changes in product(*part):
            diff = set().union(*changes)
            active = s ^ diff
            assert counts(active) == n
            # The sign exponent is quadratic. Its cross term between
            # distinct clusters is tested on every pair of changes.
            v = mask(marks(diff))
            assert all((v & w).bit_count() % 2 == 0 for w in previous)
            here.append(polar(v))
            delta[number(active)-start, parity(active) ^ sign] += 1
        previous.extend(here)
        largest = max(largest, sum(delta.values()))
        updated = Counter()
        for (z, p), a in total.items():
            for (dz, dp), b in delta.items():
                updated[z+dz, p ^ dp] += a*b
        total = updated
    assert sum(total.values()) == prod(map(len, groups))
    return total, largest


def main(path):
    assert {forbidden(r) for r in EVEN} == EVEN
    assert all(forbidden(D[D[r]]) == B[r] for r in EVEN)
    patterns = set()
    hist = Counter()
    labelled_calls = 0
    largest = 0
    for (kind, *_), s, _ in read_kinds(path):
        key, order = canonical(s)
        if key in patterns:
            continue
        patterns.add(key)
        amounts, size = distribution(s)
        largest = max(largest, size)
        assert 5040 % order == 0
        for (z, p), n in amounts.items():
            hist[z, p] += n*(5040 // order)
            if p:
                labelled_calls += n*(5040 // order)*2**key.count(3)
        values = sorted(set(z for z, p in amounts))
        print("Kind", kind, "products", values,
              "odd values", sorted(z for z, p in amounts if p))
    assert len(patterns) == 34 and sum(hist.values()) == 28_658_395_895_718
    assert all(p == (z in (157, 159, 210)) for z, p in hist)
    odds = {z: n for (z, p), n in hist.items() if p}
    assert odds == {157: 61_931_520, 159: 3_440_640, 210: 240}
    assert sum(odds.values()) == 65_372_400 and labelled_calls == 268_267_683_840
    print("Patterns", len(patterns), "largest cluster", largest, "labelled starts", sum(hist.values()))
    print("Odd starts by number of products", odds)
    print("Odd covers with calls", labelled_calls)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    main(argv[1])
