"""Identify one bell from the occasions on which it makes fifths at a bob.

The search covers the specified counts and omissions of Richard Weeks
in either direction. See two-lines.md. Run without arguments for examples.
"""
import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryFile

from check_393 import cheapest, options, read_table, reduction, route, structure, weeks
from different_5002 import ROUNDS, SHORT, ordered, ring


def profiles(word, bell):
    rows = ring(ordered(word))
    assert rows[0] == rows[-1] == ROUNDS and len(set(rows)) == len(rows)-1 == 5002
    positions, bobs = [], []
    k = 0
    for i, letter in enumerate(word):
        if letter == "B":
            k += 1
            if rows[6*i][4] == bell:
                assert rows[6*i+1][4] == bell
                positions.append(i+1)
                bobs.append(k)
    return positions, bobs


def emit(stream):
    """All 512 sets of starts, with every fixed edge and every Q-set."""
    first = route(weeks()[1])
    last = route(read_table()[1])
    base, pairs = reduction(first, last)
    changes = structure(first, last)
    free = [r for pair in pairs for j in pair for r in sorted(base) if base[r][:4] == j]
    assert len(free) == len(set(free)) == 60 and len(changes) == 9
    remove, insert = [], []
    for group in changes:
        starts = set(base) - {a for a,b in group} | {b for a,b in group}
        other, cost = cheapest(starts)
        assert cost == 369
        remove.append(base.items() - other.items())
        insert.append(other.items() - base.items())
    assert len(set().union(*remove)) == len(set().union(*insert)) == 90
    calls = {r: options(r) for r in first.keys() | last.keys()}
    for mask in range(512):
        edges = set(base.items())
        for i in range(9):
            if (mask >> i) & 1:
                edges -= remove[i]
                edges |= insert[i]
        g = dict(edges)
        assert len(g) == len(edges) == 834 and set(g) == set(g.values())
        assert len({r[3:] for r in g}) == 834 and set(free) <= set(g)
        starts = free + sorted(set(g) - set(free))
        index = {r:i for i,r in enumerate(starts)}
        print(mask, index[SHORT], file=stream)
        for i, r in enumerate(starts):
            plain, bob = calls[r]
            if i < 60:
                assert g[r] == plain and bob in g
                print(index[plain], index[bob], 2, file=stream)
            else:
                print(index[g[r]], index[g[r]], calls[r].index(g[r]), file=stream)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("solver", nargs="?", type=Path, help="compiled one_bell.cpp")
    ap.add_argument("--bell", default="1", choices=list(ROUNDS), help="example in the printed 393")
    ap.add_argument("--bobs", action="store_true", help="count only bobs when numbering")
    ap.add_argument("--find", nargs="+", type=int, help="identify from an increasing list of numbers")
    a = ap.parse_args()
    if not __debug__:
        ap.error("keep assertions enabled")
    word, _ = read_table()
    example = profiles(word, a.bell)[a.bobs]
    if a.find and not a.solver:
        ap.error("--find requires the compiled solver")
    query = a.find or example
    if query != sorted(set(query)) or min(query) < 1 or max(query) > (474 if a.bobs else 834):
        ap.error("bad list of numbers")
    if not a.find:
        print("Printed 393, bell", a.bell, "by", "bob number" if a.bobs else "position", flush=True)
        print(*example, flush=True)
    if a.solver is None:
        return
    with TemporaryFile(mode="w+") as stream:
        print(int(a.bobs), len(query), *query, file=stream)
        emit(stream)
        stream.seek(0)
        res = subprocess.run([a.solver.resolve()], stdin=stream, text=True,
                             stdout=subprocess.PIPE, check=True)
    print(res.stdout, end="")
    matches = [line.split() for line in res.stdout.splitlines() if line.startswith("match ")]
    assert len(matches) <= 1
    if not matches:
        assert a.find
        print("No match in either direction with these counts.")
        return
    (_, bell, direction, bobs, w), = matches
    assert profiles(w, bell)[a.bobs] == query and int(bobs) == w.count("B")
    if not a.find:
        assert (bell, direction, w) == (a.bell, "forward", word)
        print("Recovered the example exactly.")


if __name__ == "__main__":
    main()
