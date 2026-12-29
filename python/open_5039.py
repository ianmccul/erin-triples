"""Ring the open extents with 391, 394, 406, 424 or 469 bobs. No census or external libraries.

With --rows, print just the successive rows (initial rounds included).
With --details, print the changes and the start of every six.
"""

import argparse
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

ROUNDS = "1234567"
ROWS = {"".join(x) for x in permutations(ROUNDS)}
# Number the input places from 1. An F would exchange 5 and 7 across 6.
NOTATION = {"3": "2135476", "1": "1325476", "7": "2143657", "5": "2143576"}
WEIGHT = (3, 2, 4, 1, 0, 0, 0)


def change(r, c):
    return "".join(r[int(i)-1] for i in NOTATION[c])


def record(word):
    rows, totals, sixes = [ROUNDS], defaultdict(Counter), set()
    assert len(word) == 839 and set(word) <= {"P", "B"}
    for k, call in enumerate(word + "-"):
        r = rows[-1]
        assert r[3:] not in sixes
        sixes.add(r[3:])
        t = r[3] + r[5:]
        totals[min(t, t[1:]+t[0], t[2]+t[:2])][call] += 1
        for c in "31313" + {"P": "7", "B": "5", "-": ""}[call]:
            rows.append(change(rows[-1], c))
        if k < 839:
            assert rows[-1][:4] == r[2] + r[0] + r[4] + r[1]
    assert len(sixes) == 840 and len(rows) == 5040 and set(rows) == ROWS
    assert rows[-6] == "2417356" and rows[-1] == "2143765"
    assert change(rows[-1], "7") == "1234675"
    if word.count("B") == 391:
        assert word.count("P") == 448 and rows[2520] == "1425763"
        assert change(rows[-1], "5") == rows[192] == "1234756"
        assert rows.index("1234675") == 3352
        # Restore the two bobs at the cuts and count the resulting circuits.
        assert word[31] == "P" and change(rows[191], "5") == ROUNDS
        assert word[:31]+"B" == "PBPBBBBPPPBBBBPB"*2
        assert word[32:].count("B")+1 == 373
        assert word[390:613] == word[614:837]
        assert len({word[i:i+14] for i in range(0, 826, 14)}) == 26
    elif word.count("B") == 394:
        assert word.count("P") == 445 and word[31]+word[809] == "BP"
        assert word.count("PBBBBPBPBPBBBBPPPBBBBPBPBPBBBBP") == 10
        assert rows[192] == "1234675" and rows[4860] == "1234756"
        for n, c, place, bobs in ((32, "P", "7", (20, 373)),
                                   (810, "B", "5", (386, 10))):
            assert change(rows[6*n-1], place) == ROUNDS
            assert change(rows[-1], place) == rows[6*n]
            assert tuple(x.count("B") for x in (word[:n-1]+c, word[n:]+c)) == bobs
    elif word.count("B") == 406:
        assert word.count("P") == 433 and word[419]+word[807] == "PB"
        assert rows[2520] == "1234756" and rows[4848] == "1234675"
        assert (rows[2519], rows[4847]) == ("2143576", "2143657")
        # At either cut, replacing the call also closes the second piece
        # when the same replacement is put in the gap at the end.
        for n, c, place, bobs in ((420, "B", "5", (183, 225)),
                                   (808, "P", "7", (385, 20))):
            assert change(rows[6*n-1], place) == ROUNDS
            assert change(rows[-1], place) == rows[6*n]
            assert tuple(x.count("B") for x in (word[:n-1]+c, word[n:]+c)) == bobs
        assert word[808:]+"P" == "PBBBBPBPBPBBBBPP"*2
        assert len({word[i:i+14] for i in range(0, 840, 14)}) == 39
    elif word.count("B") == 469:
        assert word.count("P") == 370 and word[209] == "P"
        assert change(rows[1259], "5") == ROUNDS
        assert change(rows[-1], "5") == rows[1260] == "1234756"
        assert rows.index("1234675") == 4660
        assert ((word[:209]+"B").count("B"), (word[210:]+"B").count("B")) == (120,351)
        assert word.count("PBBBBPBPBPBBBBP") == 19
    else:
        assert word.count("B") == 424 and word.count("P") == 415
        assert change(rows[-1], "5") == rows[2520] == "1234756"
        assert rows.index("1234675") == 2998
    expected = (10, 1) if word.count("B") in (394, 406) else (7, 4)
    assert len(totals) == 70 and totals["567"] == {"P": expected[0], "B": expected[1], "-": 1}
    for table in totals.values():
        assert sum(table.values()) == 12
        assert (table["P"] - table["-"]) % 3 == (table["B"] - table["-"]) % 3 == 0
    return rows


def endpoints():
    """Exhaustively check the place-weight rule and the final possibilities."""
    for head in ROWS:
        if sum(x > y for i, x in enumerate(head) for y in head[i+1:]) % 2:
            continue
        end = head
        for c in "31313":
            end = change(end, c)
        for call in "75":
            t = change(end, call)
            for i, bell in enumerate(head):
                assert WEIGHT[t.index(bell)] - WEIGHT[i] == (-1, -1, -1, -1, 4, 0, 0)[i]
    possible = {"".join(x) for x in permutations(ROUNDS)
                if sum(a > b for i, a in enumerate(x) for b in x[i+1:]) % 2
                and change(x, "7")[:4] == ROUNDS[:4]}
    assert possible == {"2143657", "2143576", "2143765"}


def formatted(word):
    rows = record(word)
    lines = [
        f"5039 Erin Triples with {word.count('B')} bobs",
        "Start at rounds. Each P is 3.1.3.1.3.7 and each B is 3.1.3.1.3.5.",
        "The final dash is 3.1.3.1.3 only. No closing change is rung.",
        "",
        "Sixes      Calls in groups of ten                                               End row",
    ]
    for start in range(0, 840, 60):
        w = (word+"-")[start:start+60]
        group = " ".join(w[i:i+10] for i in range(0, 60, 10))
        last = min(5039, 6*(start+60))
        lines.append(f"{start+1:3}-{start+60:3}    {group}    {rows[last]}")
    return "\n".join(lines)+"\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    flags = ap.add_mutually_exclusive_group()
    flags.add_argument("--rows", action="store_true")
    flags.add_argument("--details", action="store_true")
    ap.add_argument("--bobs", type=int, choices=(391, 394, 406, 424, 469), default=424,
                    help="select the calling to ring (default 424)")
    args = ap.parse_args()
    name = "open-5039.txt" if args.bobs == 424 else f"open-5039-{args.bobs}.txt"
    table = (Path(__file__).resolve().parents[1] / 'callings' / name).read_text(encoding="utf8")
    fields = [line.split() for line in table.splitlines()[5:]]
    calls = "".join("".join(x[-7:-1]) for x in fields)
    assert calls[-1:] == "-" and len(calls) == 840
    word = calls[:-1]
    assert word.count("B") == args.bobs and formatted(word) == table
    rows = record(word)
    endpoints()
    if args.rows:
        print(*rows, sep="\n")
    elif args.details:
        print("Six  Start    Call  Rows after successive changes")
        for i, c in enumerate(calls):
            print(f"{i+1:3}  {rows[6*i]}    {c}   ", *rows[6*i+1:6*i+7])
    else:
        print("Checked all 5,040 rows in 5,039 changes, including initial rounds")
        print(f"{args.bobs} bobs, {839-args.bobs} plains, then five internal changes")
        print("After 2,520 changes", rows[2520])
        print("Final six", *rows[-6:])
        for c, fixed in (("Plain", "7"), ("Bob", "5")):
            t = change(rows[-1], fixed)
            print(c, "would repeat", t, "from change", rows.index(t))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
