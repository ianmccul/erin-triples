"""Compare the supplied Richard Weeks 5,002 with round-5002.txt.

Run without arguments to check the 13 changes of plan. --show prints
the callings after each step. --all counts the 8,192 possible mixtures.
Only Python and the files in this folder are needed.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations

from check_parts import BELLS, ROWS, ring
from round_5002 import check, full, read

# Transcribed from the supplied composition, Richard Weeks, 5 May 2024.
# https://complib.org/composition/124721
COURSES = """
7562143 a  7461325 b  3674125 c  7463521 d  3152674 e  4563217 f
1756324 g  5367124 h  3426517 i  7514362 a  7613245 b  2641537 j
7536214 a  7132465 b  4371265 c  7134562 d  4256371 e  1472635 k
7241536 d  1632475 l  3456712 m  4315726 n  6413275 o  1254763 m
2165734 n  4261375 o  6352741 m  3645712 n  2346175 o  4153726 m
1425763 n  3124675 o  2651734 m  6235741 n  3217456 p  4532761 q
2167435 r  6147352 s  3561724 q  6721354 t  2345167 u  5713462 v
1743256 w  4265317 u  5732614 v  5164327 x  2716435 g  1463572 y
6123754 z  1275634 aa 4326571 ab 2416753 z  4175263 aa 3612574 ab
5146237 ac 7231564 a  1756243 ad 5213647 ae 7642531 a  3124567 af
"""
POSITIONS = """
a 2.4-7.9.11.13.14     b 1.2.4.6.9.10.12       c 3-6.10.12.13
d 2.4-7.12.14          e 1.4.6.8-11.13          f 1.3-6.10-13
g 1.3.5-8.10.12.14     h 1.4.6-9.14             i 2.3.6.11.12.14
j 3-6.8.11.12.14       k 1.3-6.8.10.12.13       l 1.4.9.10.12.14
m 2-5.7.9.11-14        n 2.4.7.8.10             o 1-4.6.9.10.12.14
p 1-4.8.10.11.14       q 2-5.10.12.13           r 2.4.6-9.11.13
s 1-4.6.8.10.11.14     t 2.7.8.10.12.14         u 1-3.5.7.9-12.14
v 2.5.6.8.13.14        w 1.2.4.7.8.10.12.14     x 1.2.4.6.9.11.12
y 1-3.7-10.12.14       z 2-5.7.9.11.12         aa 1.3-6.11.13.14
ab 3.5.7-10.12.14     ac 2-5.9-12.14           ad 3.5-8.13
ae 1.2.5.7.9-12.14    af 3.5-7
"""
# The last three changes of this fragment are the actual end.
SHORT = "3215476"
FIRST = "2143657"


def weeks():
    fields = POSITIONS.split()
    units = {}
    for name, positions in zip(fields[::2], fields[1::2], strict=True):
        unit = ["P"] * (8 if name == "af" else 14)
        for interval in positions.split("."):
            pair = list(map(int, interval.split("-")))
            for i in range(pair[0], pair[-1]+1):
                assert unit[i-1] == "P"
                unit[i-1] = "B"
        units[name] = "".join(unit)
    fields = COURSES.split()
    ends, names = fields[::2], fields[1::2]
    assert len(ends) == 60 and len(units) == 32
    word = "".join(units[x] for x in names)
    assert len(word) == 834 and word.count("B") == 468
    rows = replay(word)
    # The bracketed last course end includes two un-rung changes.
    augmented = rows + list(ring(rows[-1], "13"))[1:]
    assert [augmented[min(84*i, 5004)] for i in range(1, 61)] == ends
    return word, rows


def replay(word):
    """Start with the call, then 833 ordinary sixes, then 3.1.3."""
    assert len(word) == 834 and word[0] == "P"
    rows = list(ring(BELLS, "7" + full(word[1:]) + "313"))
    assert rows[-1] == BELLS and len(rows) == 5003 and len(set(rows)) == 5002
    assert rows[1] == FIRST and rows[-4] == SHORT
    return rows


def route(rows):
    starts = [SHORT] + rows[1:-4:6]
    assert len(starts) == len({r[3:] for r in starts}) == 834
    return dict(zip(starts, starts[1:]+starts[:1]))


def options(r):
    return tuple(list(ring(r, ("313" if r == SHORT else "31313")+c))[-1] for c in "75")


def calling(successor):
    letters, r = [], SHORT
    while not letters or r != SHORT:
        t = successor[r]
        letters.append("PB"[options(r).index(t)])
        r = t
        assert len(letters) <= 834
    assert len(letters) == 834
    return "".join(letters)


# Swap the two front rotations in four sixes. Positions refer to
# Weeks in the printed direction. Each list has two of each rotation.
ENTRY = {
    "A": "1572634 1574362 5712346 5714623",
    "B": "1752364 1754632 5172643 5174326",
    "C": "3574126 3576214 5734261 5736142",
    "D": "2571436 2576341 5721364 5726413",
}
ORDER = "A B 6142 2134 C 3421 D 1364 1463 1632 1236 3124 2346".split()


def switch(old, name):
    if name not in ENTRY:
        rset = {r for r, t in old.items() if t[:4] == name}
        assert len(rset) == 3
        new = old.copy()
        for r in rset:
            p, b = options(r)
            assert old[r] == (p if name == "2134" else b)
            new[r] = b if old[r] == p else p
    else:
        changed = ENTRY[name].split()
        heads = {r[:3] for r in changed}
        assert len(heads) == 2 and old.keys() >= set(changed)
        new_set = set(old) - set(changed)
        for r in changed:
            h, = heads - {r[:3]}
            new_set.add(h+r[3:])
        src, dst = defaultdict(list), defaultdict(list)
        for r in sorted(new_set):
            src[options(r)[0][:4]].append(r)
            dst[r[:4]].append(r)
        assert src.keys() == dst.keys()
        new = {}
        for joint, sources in src.items():
            if len(sources) == 3:
                # These choices survive every change of entry unchanged.
                assert {old[r] for r in sources} == set(dst[joint])
                new.update((r, old[r]) for r in sources)
            else:
                matches = [dict(zip(sources, t, strict=True)) for t in permutations(dst[joint])
                           if all(y in options(x) for x, y in zip(sources, t, strict=True))]
                unique, = matches
                new.update(unique)
    assert new.keys() == set(new.values()) and len(new) == 834
    return new


def check_parent(t, split):
    """Recover the open 5,039, then undo the single crossed joint."""
    w = "PB" + t[1:] + "BPBB"
    rows = list(ring(BELLS, full(w) + "31313"))
    assert len(rows) == 5040 and set(rows) == ROWS and rows[-1] == "2143765"
    starts = rows[::6]
    assert starts[split-1] == "2416375" and starts[-1] == "2417356"
    assert starts[split] == "1234675"
    # The two plains restore the two circuits.
    assert options(starts[split-1])[0] == BELLS
    assert options(starts[-1])[0] == starts[split]
    assert options(starts[split-1])[1] == starts[split]
    return w.count("B")


def all_settings(start, changes):
    """Use suffixes to count the blocks in each mixture of the switches."""
    def by_suffix(g):
        return {r[3:]: t[3:] for r, t in g.items()}

    initial = by_suffix(start)
    moves = []
    used, joints = set(), set()
    for new in changes:
        touched = {t[:4] for r, t in new.items() ^ start.items()}
        assert not (joints & touched)
        joints.update(touched)
        assert {r[3:] for r in new} == {r[3:] for r in start}
        step = {k: t for k, t in by_suffix(new).items() if initial[k] != t}
        assert not (step.keys() & used)
        used.update(step)
        assert set(step.values()) == {initial[r] for r in step}
        moves.append(step)
    assert len(used) == 67
    blocks, paths = Counter(), {0: 1}
    for mask in range(1 << len(moves)):
        p = initial.copy()
        for i, step in enumerate(moves):
            if mask >> i & 1:
                p.update(step)
        k = 0
        while p:
            r = next(iter(p))
            while r in p:
                r = p.pop(r)
            k += 1
        blocks[k] += 1
        if k == 1 and mask:
            paths[mask] = sum(paths.get(mask ^ (1 << i), 0) for i in range(len(moves)) if mask >> i & 1)
    assert blocks == {1: 1304, 3: 5068, 5: 1743, 7: 76, 9: 1}
    assert paths[8191] == 3323934
    print("Mixtures by number of blocks", sorted(blocks.items()))
    print("Orders staying in one block", paths[8191])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--missing", action="store_true")
    args = ap.parse_args()
    w, rows = weeks()
    u = read()
    closed, _ = check(u)
    assert closed[::-1] == replay(u[::-1]) and set(rows) == set(closed)
    assert sum(x != y for x, y in zip(w, u[::-1])) == 367
    assert len(set(zip(rows, rows[1:])) & set(zip(closed[::-1], closed[-2::-1]))) == 4919
    a, b = route(rows), route(closed[::-1])
    assert len(a.keys() & b.keys()) == 818 and len(a.items() & b.items()) == 767
    print("All 60 course ends checked. The same 38 rows are omitted.")
    if args.missing:
        print(*sorted(ROWS-set(closed)), sep="\n")
    assert check_parent(w[::-1], 200) == 472 and check_parent(u, 166) == 427
    g, moves = a, []
    for i, name in enumerate(ORDER, 1):
        moves.append(switch(a, name))
        g = switch(g, name)
        word = calling(g)
        trace = replay(word)
        assert set(trace) == set(rows) and route(trace) == g
        print(f"{i:2}  {name:4}  {word.count('B')} bobs")
        if args.show:
            print(" ".join(word[j:j+10] for j in range(0, len(word), 10)))
    assert g == b and word == u[::-1]
    if args.all:
        all_settings(a, moves)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
