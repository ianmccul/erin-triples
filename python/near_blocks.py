"""Ring two-covers.txt and check the joins, independently of the census.

Use --show to print two complete 5040s with two exceptional calls apiece.
Only the four covers in the input file use exclusively plains and bobs.
"""

import argparse
from collections import Counter
from itertools import permutations
from pathlib import Path
from textwrap import wrap
from typing import NamedTuple

ROUNDS = "1234567"
ROWS = {"".join(p) for p in permutations(ROUNDS)}
CALLS = {"P": "7", "B": "5", "X": "12567", "Y": "34567", "S": "567"}


def examples(path=(Path(__file__).resolve().parents[1] / 'callings' / "two-covers.txt")):
    words = []
    for line in Path(path).read_text(encoding="utf8").splitlines():
        word = "".join(line.split())
        if not word or word.startswith("#"):
            continue
        if word in ROWS:
            words.append([word, ""])
        else:
            assert set(word) <= {"P", "B"}
            words[-1][1] += word
    assert len(words) == 8
    return [words[i:i+2] for i in range(0, len(words), 2)]


def change(row, places):
    """Swap each unfixed place with its adjacent unfixed partner."""
    r = list(row)
    i = 0
    while i < 7:
        if str(i+1) in places:
            i += 1
        else:
            assert i < 6 and str(i+2) not in places
            r[i], r[i+1] = r[i+1], r[i]
            i += 2
    return "".join(r)


def notation(a, b):
    """Return the fixed places of an adjacent change, or None."""
    if a == b or any(abs(i - b.index(x)) > 1 for i, x in enumerate(a)):
        return None
    return "".join(str(i+1) for i in range(7) if a[i] == b[i])


class End(NamedTuple):
    i: int
    call: str
    start: str
    before: str
    after: str


def ring(head, word):
    """Collect the row before each change, omitting the repeated closing row."""
    seen, ends = set(), []
    row = head
    for i, call in enumerate(word, 1):
        start = row
        for fixed in ("3", "1", "3", "1", "3", CALLS[call]):
            assert row not in seen, (i, row)
            seen.add(row)
            before = row
            row = change(row, fixed)
        ends.append(End(i, call, start, before, row))
    assert row == head and len(seen) == 6 * len(word)
    return seen, ends


def check_cover(pair):
    (a, u), (b, v) = pair
    assert a == ROUNDS
    x, left = ring(a, u)
    y, right = ring(b, v)
    assert x.isdisjoint(y) and x | y == ROWS
    assert len({e.start[3:] for e in left+right}) == 840
    print(" + ".join(f"{len(s):,} from {h} ({w.count('B')} bobs)"
                     for s, (h, w) in zip((x, y), pair)), "cover all 5,040 rows")
    return left, right


def symmetric_cuts(left, right):
    """A corresponding pair of ends that can be crossed in the same direction."""
    for a, b in zip(left, right, strict=True):
        places = notation(a.before, b.after)
        assert places == notation(b.before, a.after)
        if places:
            yield a.i, a.call, places


def single_cuts(left, right):
    """Cut one edge per circuit and traverse the second circuit backwards."""
    other = {b.before: b for b in right}
    for a in left:
        b = other.get(change(a.before, "567"))
        if b and change(b.after, "567") == a.after:
            assert a.call == b.call
            yield a.i, b.i


def singles(u, v, i, j):
    """The two cuts are numbered starting at 1. The internal 31313 is palindromic."""
    return u[:i-1] + "S" + v[:j-1][::-1] + v[j:][::-1] + "S" + u[i:]


def junctions(left, right):
    """Check the permitted destinations at a joint in the example."""
    all_ends = left + right
    counts = Counter(e.after[:4] for e in all_ends)
    assert Counter(e.start[:4] for e in all_ends) == counts
    assert Counter(counts.values()) == {1: 340, 2: 220, 3: 20}
    for q in counts:
        entries = [e for e in all_ends if e.after[:4] == q]
        goals = {e.after for e in entries}
        options = [word for word in permutations(goals)
                   if all(notation(e.before, y) in {"5", "7"}
                          for e, y in zip(entries, word))]
        assert len(options) == 1 + (counts[q] == 3)
        if len(options) == 2:
            assert all(x != y for x, y in zip(*options))
    a, b = left[-1], right[306]
    assert a == End(420, "B", "2415367", "2143576", ROUNDS)
    assert b == End(307, "B", "2416375", "2143657", "1234675")
    assert notation(a.before, b.after) is None
    assert notation(b.before, a.after) == "7"
    # A direct swap of the two destinations would be a transposition.
    # At a joint of size three the only alternative moves all three.
    bad = Counter()
    for a in left:
        for b in right:
            if a.after[:4] == b.after[:4]:
                missing = sum(t not in {"5", "7"} for t in
                              (notation(a.before, b.after), notation(b.before, a.after)))
                bad[counts[a.after[:4]], missing] += 1
    assert bad == {(2, 1): 82, (3, 1): 36, (2, 2): 12}


def print_word(title, word):
    print("\n#", title)
    print(ROUNDS)
    for line in wrap(word, 60):
        print(" ".join(wrap(line, 10)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()
    pairs = examples()
    counts = []
    for pair in pairs:
        left, right = check_cover(pair)
        (_, u), (_, v) = pair
        cuts = list(single_cuts(left, right))
        counts.append(len(cuts))
        for i, j in cuts:
            assert ring(ROUNDS, singles(u, v, i, j))[0] == ROWS
    assert counts == [0, 8, 12, 10]

    (h, u), (g, v) = pairs[1]
    assert h == ROUNDS and g == "1564237" and u == v
    assert len(u) == 420 and u.count("B") == 213
    left, right = ring(h, u)[1], ring(g, v)[1]
    swap = str.maketrans(ROUNDS, g)
    assert g.translate(swap) == ROUNDS
    assert [e.start.translate(swap) for e in left] == [e.start for e in right]
    junctions(left, right)
    cuts = list(symmetric_cuts(left, right))
    assert cuts == [(39, "B", "12567"), (92, "B", "34567"), (98, "P", "12567"),
                    (113, "P", "12567"), (336, "B", "12567")]
    for i, _, pn in cuts:
        label, = [c for c, places in CALLS.items() if places == pn]
        word = (u[:i-1] + label + u[i:]) * 2
        seen, ends = ring(ROUNDS, word)
        assert seen == ROWS and ends[419].after == g
        if i == 39:
            crossed = word
            assert [(e.before, e.after) for e in ends if e.call == "X"] == [
                ("2571436", "2517436"), ("5271463", "5217463")]
    turns = list(single_cuts(left, right))
    assert (6, 359) in turns and len(turns) == 8
    turned = singles(u, v, 6, 359)
    seen, ends = ring(ROUNDS, turned)
    assert seen == ROWS
    assert [(e.i, e.before, e.after) for e in ends if e.call == "S"] == [
        (6, "1325764", "3152764"), (426, "1325674", "3152674")]
    print("Repeated calling, corresponding cuts", cuts)
    print("Reversed second circuit, 567 cuts", turns)
    if args.show:
        print_word("X = 12567, twice at the 39th six of 420", crossed)
        print_word("S = 567, at sixes 6 and 426 of 840", turned)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use ordinary Python with assertions enabled")
    main()
