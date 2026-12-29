"""Replay the closed 5,002 and recover its open 5,039 using only the calling.

The first letter stands for four changes. The remaining 833 letters
stand for complete sixes. Use --rows, --missing or --parent for details.
"""
import argparse
from pathlib import Path

from check_parts import BELLS, ROWS, ring

CALL = {"P": "7", "B": "5"}


def full(word):
    return "".join("31313" + CALL[c] for c in word)


def check(u):
    assert len(u) == 834 and u[0] == "P" and u.count("B") == 423
    # Independent expansion of both callings by swapping adjacent pairs.
    short = list(ring(BELLS, "3137" + full(u[1:])))
    assert short[0] == short[-1] and len(short) == 5003
    assert len(set(short)) == 5002 and len(ROWS - set(short)) == 38
    w = "PB" + u[1:] + "BPBB"
    assert len(w) == 839 and w.count("B") == 427
    parent = list(ring(BELLS, full(w) + "31313"))
    assert len(parent) == 5040 and set(parent) == ROWS
    assert parent[12] == "5371246" and parent[5010] == "1534762"
    assert parent[-1] == "2143765"
    assert list(ring(parent[5013], "7"))[-1] == parent[12]
    rename = str.maketrans(parent[5010], BELLS)
    linked = parent[5010:5014] + parent[12:5011]
    assert [r.translate(rename) for r in linked] == short
    return short, parent


def formatted(u):
    rows, _ = check(u)
    lines = [
        "5002 Erin Triples with 423 bobs",
        "Begin at rounds two changes into a six. The first P is just 3.1.3.7.",
        "Thereafter P is 3.1.3.1.3.7 and B is 3.1.3.1.3.5. Finish at rounds.",
        "",
        "Calls      In groups of ten                                                     End row",
    ]
    for i in range(0, len(u), 60):
        end = min(i+60, len(u))
        group = " ".join(u[j:min(j+10, end)] for j in range(i, end, 10))
        lines.append(f"{i+1:3}-{end:3}    {group:65}    {rows[6*end-2]}")
    return "\n".join(lines) + "\n"


def read():
    table = (Path(__file__).resolve().parents[1] / 'callings' / "round-5002.txt").read_text(encoding="utf8")
    u = "".join(line[11:76].replace(" ", "") for line in table.splitlines()[5:])
    assert formatted(u) == table
    return u


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--rows", action="store_true", help="including both rounds")
    flags.add_argument("--missing", action="store_true", help="all 38 unused rows")
    flags.add_argument("--parent", action="store_true", help="all 5,040 rows of the open path")
    args = parser.parse_args()
    u = read()
    rows, parent = check(u)
    if args.rows:
        print(*rows, sep="\n")
    elif args.missing:
        print(*sorted(ROWS-set(rows)), sep="\n")
    elif args.parent:
        print(*parent, sep="\n")
    else:
        print("Open 5,039 with 427 bobs, all 5,040 rows distinct")
        print("Changes 12 and 5,010", parent[12], parent[5010])
        print("Four changes to close", *parent[5010:5014], parent[12])
        print("Closed 5,002 with 423 bobs, 38 rows omitted")
        print("First four changes", *rows[:5])
        print("Last six", *rows[-7:])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
