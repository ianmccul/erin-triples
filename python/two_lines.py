"""Does any pair of lines determine the calling? See two-lines.md.

No argument checks the given input words and recorded totals.
Pass the compiled two_lines.cpp program to repeat the search.
"""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import run, PIPE

from different_5002 import ROUNDS, ALL, ordered, ring, missing
from erin5002 import generate
from round_5002 import read as read423
from weeks_5002 import weeks

HERE = Path(__file__).resolve().parents[1]
PAIRS = ["".join(p) for p in combinations(ROUNDS, 2)]
RESULTS = HERE / 'data' / "two-lines-results.tsv"


def references():
    old, _ = weeks()
    best = generate(old)
    first = "".join((HERE / 'callings' / "5002-393.txt").read_text().split("\n\n")[-1].split())
    assert first == best[0] and len(best) == 40
    u = next(f for f in (HERE / 'callings' / "reverse-calls.txt").read_text().split("\n\n") if f.startswith("U "))
    u = "".join("".join(u.splitlines()[1:]).split())
    assert len(u) == 196 and u.count("B") == 99
    a = u+"PPBPPBPBPPBBPB"+u
    word = "PPPBPBPPBBPB"+a+"BPBPBPPBPP"+a[::-1]
    words = {"393": first, "468": old, "417": word[::-1], "423": read423()[::-1]}
    words.update((f"m{i:02d}", w) for i, w in enumerate(best[1:], 1))
    assert len(words) == len(set(words.values())) == 43
    return words


def phase_check():
    """A different first calling position changes every bell's work."""
    # In each reference the first and last letters are plains. Compare
    # all four starts against the other three. Use both first letters
    # in the competing composition and only the common length of the
    # prefixes up to (but excluding) the reference or competitor's
    # SECOND call, whichever comes first.
    phases = ("", "3", "13", "313")
    for phase in phases:
        orig = ring(phase+"731313")
        for other in phases:
            if other == phase:
                continue
            for letter in "75":
                cand = ring(other+letter+"31313")
                for x in ROUNDS:
                    assert any(r.index(x) != s.index(x) for r,s in zip(orig,cand))


def pieces(word):
    rows = ring(ordered(word))
    assert len(word) == 834 and set(word) == {"P", "B"} and word[0] == word[-1] == "P"
    assert len(rows) == 5003 and rows[0] == rows[-1] == ROUNDS
    assert set(rows) == ALL - missing()
    t = rows[1::6]
    assert len(t) == len({r[3:] for r in t}) == 834 and t[-1] == "3215476"
    return {p: sum(p[0] in r[:4] and p[1] in r[:4] for r in t) for p in PAIRS}


def records():
    table = {}
    top, *lines = RESULTS.read_text().splitlines()
    assert top.split() == ["Reference", "Pair", "Pieces", "Nodes", "Callings"]
    for l in lines:
        ref, pair, n, nodes, count = l.split()
        assert (ref,pair) not in table
        table[ref,pair] = (int(n), int(nodes), int(count))
    return table


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("solver", type=Path, nargs="?")
    p.add_argument("--reference", default="all", help="393, 468, 417, 423 or m01 through m39")
    p.add_argument("--pair", choices=PAIRS+["all"], default="all")
    p.add_argument("--emit", action="store_true", help="print C++ inputs only")
    a = p.parse_args()
    if not __debug__:
        p.error("keep assertions enabled")
    phase_check()
    words = references()
    if a.reference != "all" and a.reference not in words:
        p.error("unknown reference")
    chosen = [key for key in words if a.reference in (key,"all")]
    keys = [pair for pair in PAIRS if a.pair in (pair,"all")]
    given = records()
    assert set(given) == {(k,p) for k in words for p in PAIRS}
    outcomes = Counter()
    for k in chosen:
        w = words[k]
        assert w.count("B") == (393 if k.startswith("m") else int(k))
        n = pieces(w)
        for pair in PAIRS:
            v, nodes, solutions = given[k,pair]
            assert n[pair] == v and nodes > 0 and solutions == 1
        line = f"{k} {a.pair} {w}\n"
        if a.emit:
            print(line, end="")
            continue
        if not a.solver:
            outcomes.update(given[k,pair][2] for pair in keys)
            continue
        cmd = [a.solver.resolve()]
        out = run(cmd, input=line, text=True, check=True, stdout=PIPE).stdout
        seen = set()
        for record in out.splitlines():
            assert record.startswith("result "), record
            _, name, pair, count, nodes, answers, seconds = record.split()
            assert name == k and pair in keys and pair not in seen
            seen.add(pair)
            outcomes[int(answers)] += 1
            # Only the number of nodes can depend on heuristic tie-breaking.
            assert (int(count),int(answers)) == (n[pair],1)
        assert seen == set(keys)
        print("Verified", k, len(seen), "pairs", flush=True)
    if not a.emit:
        print("Recomputed" if a.solver else "Recorded", sum(outcomes.values()),
              "comparisons with", outcomes[1], "unique answers")


if __name__ == "__main__":
    main()
