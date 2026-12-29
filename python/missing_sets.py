"""Recognise the missing rows of a bobs-only 5,002 with a call at change 1.

Use python3 -B missing_sets.py. The inputs are the elementary
necessary conditions of near-extent.md, not examples of compositions.
"""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from different_5002 import ALL, TWO, LOST, ROUNDS, SHORT, missing
from near_extent import EVEN, direct, omissions, reverse_short

TO_REVERSE = str.maketrans(ROUNDS, SHORT)
WITNESS = {"3451726", "1745326"}
BACKWARDS = {r.translate(TO_REVERSE) for r in WITNESS}


def classes():
    rows = defaultdict(set)
    for r in ALL:
        k = r[3:] if r in EVEN else r[4]+r[3]+r[6]+r[5]
        rows[k].add(r)
    assert len(rows) == 840 and all(len(s) == 6 for s in rows.values())
    return rows


def image(rows):
    return frozenset(r.translate(TO_REVERSE) for r in rows)


def check():
    # Use the direction obtained by reading backwards from the final rounds.
    # The four-row group is then first and its first row is rounds.
    groups = classes()
    assert TWO <= groups["4567"] and image(TWO) == TWO
    assert BACKWARDS == {"1543627", "3654127"}
    lists = sorted(s for s in omissions(6, 2) if "4567" not in s)
    assert len(lists) == 184
    assert set(lists) == {s for s in direct(6, 2) if "4567" not in s}
    sizes = Counter()
    overlap = Counter()
    data = {}
    pair_counts = Counter(p for s in lists for p in combinations(s, 2))
    for s in lists:
        value = frozenset(TWO.union(*(groups[k] for k in s)))
        assert len(value) == 38 and value not in data
        data[value] = s
        pairs = sum(pair_counts[p] == 1 for p in combinations(s, 2))
        sizes[pairs] += 1
        assert pairs > 0
        overlap[len(value & missing())] += 1
    for m, s in data.items():
        assert image(m) in data and image(m) != m and data[image(m)] == reverse_short(s)
        assert (WITNESS <= m) == (m == missing())
        assert (BACKWARDS <= m) == (m == image(missing()))
    assert all(sum(r in m for m in data) == 2 for r in WITNESS)
    assert not any(sum(r in m for m in data) == 1 for r in missing())
    assert data[frozenset(missing())] == tuple(sorted(LOST))
    assert sizes == {2: 46, 7: 84, 8: 54}
    assert overlap == {2: 153, 8: 25, 14: 2, 20: 2, 26: 1, 38: 1}
    # Independent check of the orbits under all 7! possible renamings.
    # Map any one missing row to rounds. Equal sorted lists detect copies.
    orbit = defaultdict(list)
    for m in data:
        def normalize(r):
            g = str.maketrans(r, ROUNDS)
            return tuple(sorted(a.translate(g) for a in m))
        orbit[min(map(normalize, m))].append(m)
    assert len(orbit) == 92
    assert all(len(v) == 2 and v[1] == image(v[0]) for v in orbit.values())
    print(len(data), "candidate lists,", len(orbit), "up to renaming")
    print("Shared omissions with Weeks", sorted(overlap.items()))
    print("Number of identifying pairs of sixes", sorted(sizes.items()))
    print("Weeks", *sorted(WITNESS), "Reverse", *sorted(BACKWARDS))
    # The available catalogue contains covers in several blocks too.
    p = (Path(__file__).resolve().parents[1] / 'data' / "near-counts.txt")
    if p.exists():
        examples = [tuple(a[1:7]) for line in p.read_text().splitlines()
                    if (a := line.split()) and a[0] == "5002"]
        assert len(examples) == 156 and set(examples) <= set(lists)
        assert len(set(examples)) == 22
        assert {reverse_short(s) for s in examples} == set(examples)
        print("Lists represented in near-counts.txt", len(set(examples)), "in 11 pairs")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    check()
