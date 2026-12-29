"""Independently check both layouts of the 393-bob 5,002.

The lower bound uses the 38 omitted rows and the counts of the first
four bells at the six starts in the supplied Richard Weeks example.
No census, external data or non-standard Python modules are needed.
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path

from open_5039 import ROUNDS, ROWS, change
from weeks_5002 import SHORT, check_parent, options, replay, route, weeks

TABLE = (Path(__file__).resolve().parents[1] / 'callings' / "5002-393.txt")


def read_table():
    _, heads, units, _, letters = TABLE.read_text(encoding="utf8").strip().split("\n\n")
    positions = {}
    for line in units.splitlines():
        name, marks = line.split(" = ")
        pos = ["P"] * (8 if marks.endswith(" (8)") else 14)
        for call in marks.split()[0].split("."):
            pair = list(map(int, call.split("-")))
            for i in range(pair[0], pair[-1]+1):
                assert pos[i-1] == "P"
                pos[i-1] = "B"
        assert name not in positions
        positions[name] = "".join(pos)
    assert len(positions) == 31
    rows, word = [ROUNDS], ""
    for line in heads.splitlines()[1:]:
        head, name = line.split()
        for letter in positions[name]:
            for c in ("5" if letter == "B" else "7") + "31313":
                rows.append(change(rows[-1], c))
            word += letter
        assert head.strip("()") == rows[-1]
    assert head == "(3124567)" and len(heads.splitlines()) == 61
    assert rows[-3:] == [ROUNDS, "1325476", "3124567"]
    rows = rows[:-2]
    assert len(rows) == 5003 and len(set(rows)) == 5002
    assert word == "".join(letters.split()) and len(word) == 834 and word.count("B") == 393
    assert replay(word) == rows
    return word, rows


def rotations(starts):
    """A short six starting with 3215476, three choices for each whole one."""
    for r in starts:
        yield r
        if r != SHORT:
            yield r[1:3]+r[0]+r[3:]
            yield r[2]+r[:2]+r[3:]


def domains(starts):
    """Reject locally impossible choices at the 834 sixes and 840 joints."""
    cnt = Counter(r[:4] for r in starts)
    choices = set(rotations(starts))
    suffix, src, dst = defaultdict(set), defaultdict(set), defaultdict(set)
    calls = {r: options(r) for r in choices}
    for r, (p, b) in calls.items():
        assert p[:4] == b[:4]
        suffix[r[3:]].add(r)
        src[p[:4]].add(r)
        dst[r[:4]].add(r)
    tests = [(t, [{r} for r in t]) for t in suffix.values()]
    assert len(tests) == 834 and len(choices) == 2500
    for j in map("".join, permutations(ROUNDS, 4)):
        states = []
        for x in combinations(sorted(src[j]), cnt[j]):
            for y in permutations(dst[j], cnt[j]):
                if all(t in calls[r] for r, t in zip(x, y)):
                    states.append(set(x+y))
        tests.append((src[j] | dst[j], states))
    active, forced = choices.copy(), set()
    while True:
        before = len(active), len(forced)
        for group, states in tests:
            left = [s for s in states if forced & group <= s <= active]
            assert left
            active -= group - set.union(*left)
            forced |= set.intersection(*left)
        if before == (len(active), len(forced)):
            break
    assert len(active) == 870 and len(forced) == 798
    return active, forced


def structure(a, b):
    """Find the exchange groups directly by comparing the two tables."""
    assert Counter(r[:4] for r in a) == Counter(r[:4] for r in b)
    active, forced = domains(a)
    assert active == a.keys() | b.keys() and forced == a.keys() & b.keys()
    alt = {r[3:]: r for r in a}
    groups = defaultdict(list)
    for r in b.keys() - a.keys():
        s = alt[r[3:]]
        groups[tuple(sorted((r[:3], s[:3])))].append((r, s))
    assert len(groups) == 9 and all(len(g) == 4 for g in groups.values())
    return [sorted(v) for k, v in sorted(groups.items())]


def corners(r):
    return {r[:4], options(r)[0][:4]}


def check_exchanges(start, groups):
    """With a common set of counts, each group is an all-or-none choice."""
    cnt = Counter(r[:4] for r in start)
    triples = {j for j in cnt if cnt[j] == 3}
    used = set()
    for pairs in groups:
        joints = set().union(*(corners(r) | corners(s) for r, s in pairs))
        assert len(joints) == 8 and joints.isdisjoint(used | triples)
        used |= joints
        good = []
        for mask in range(16):
            result = set(start)
            for i, (r, s) in enumerate(pairs):
                if mask >> i & 1:
                    result.remove(r)
                    result.add(s)
            incoming = Counter(r[:4] for r in result)
            outgoing = Counter(options(r)[0][:4] for r in result)
            if incoming == outgoing:
                assert incoming == cnt
                good.append(mask)
        assert good == [0, 15]
    assert len(triples) == 20
    return triples, used


def cheapest(starts):
    """All full joints plain. Determine every other match by enumeration."""
    src, dst = defaultdict(list), defaultdict(list)
    calls = {r: options(r) for r in starts}
    for r in starts:
        src[calls[r][0][:4]].append(r)
        dst[r[:4]].append(r)
    assert src.keys() == dst.keys()
    g = {}
    for j in src:
        x = src[j]
        assert len(x) == len(dst[j])
        matches = [dict(zip(x, y)) for y in permutations(dst[j])
                   if all(v in calls[r] for r, v in zip(x, y))]
        if len(x) == 3:
            assert len(matches) == 2
            assert all({r: calls[r][i] for r in x} in matches for i in (0, 1))
            g.update({r: calls[r][0] for r in x})
        else:
            only, = matches
            g.update(only)
    assert set(g) == set(g.values()) == set(starts)
    return g, sum(t == calls[r][1] for r, t in g.items())


def cycles(g):
    todo = set(g)
    while todo:
        x = min(todo)
        block = []
        while x in todo:
            todo.remove(x)
            block.append(x)
            x = g[x]
        assert block[0] == x
        yield block


def reduction(a, b):
    groups = structure(a, b)
    triples, _ = check_exchanges(b, groups)
    changed = set()
    base, cost = cheapest(b)
    assert cost == 363
    for pairs in groups:
        new = (set(b) - {r for r, s in pairs}) | {s for r, s in pairs}
        alt, other = cheapest(new)
        assert other == cost + 6
        local = set().union(*(corners(r) | corners(s) for r, s in pairs))
        assert all(t[:4] in local for r, t in alt.items() ^ base.items())
        changed.update(r for r, t in base.items() - alt.items())
    blocks = list(cycles(base))
    assert sorted(map(len, blocks)) == [7]+[32]*10+[52]*7+[143]
    pairs = []
    for block in blocks:
        if len(block) != 32:
            continue
        assert SHORT not in block and changed.isdisjoint(block)
        word = "".join("PB"[options(r).index(base[r])] for r in block)
        assert min(word[i:]+word[:i] for i in range(32)) == "BBBBPBPBPBBBBPPP"*2
        ends = sorted(base[r][:4] for r in block if base[r][:4] in triples)
        assert len(ends) == 2
        pairs.append(ends)
    assert Counter(j for pair in pairs for j in pair) == Counter(triples)
    return base, pairs


def minimum_words(base, pairs):
    """At equality choose exactly one Q-set from each pair."""
    paths = {}
    for choice in product(*pairs):
        selected = set(choice)
        g = {r: options(r)[1] if t[:4] in selected else t for r, t in base.items()}
        seen, x, word = set(), SHORT, []
        while x not in seen:
            seen.add(x)
            word.append("PB"[options(x).index(g[x])])
            x = g[x]
        assert x == SHORT
        if len(seen) == 834:
            s = "".join(word)
            assert s.count("B") == 393 and s not in paths
            paths[s] = tuple(sorted(selected))
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    flags = ap.add_mutually_exclusive_group()
    flags.add_argument("--rows", action="store_true")
    flags.add_argument("--missing", action="store_true")
    flags.add_argument("--words", action="store_true", help="all 40 minimal callings")
    args = ap.parse_args()
    word, rows = read_table()
    _, original = weeks()
    assert set(original) == set(rows)
    assert check_parent(word[::-1], 30) == 397
    a, b = route(original), route(rows)
    base, pairs = reduction(a, b)
    words = minimum_words(base, pairs)
    assert len(words) == 40 and word in words
    for s in words:
        assert set(replay(s)) == set(rows)
    assert min(len({s[k:k+14] for k in range(0, 834, 14)}) for s in words) == 31
    if args.rows:
        print(*rows, sep="\n")
    elif args.missing:
        print(*sorted(ROWS - set(rows)), sep="\n")
    elif args.words:
        print(*sorted(words), sep="\n")
    else:
        print("5,002 distinct rows, return to rounds, all 60 end rows checked")
        print("393 bobs, 441 plains, same 38 omissions as Weeks")
        print("At these counts and omissions, 798 starts forced, nine groups of four")
        print("363 bobs before joining, ten separate circuits of 32 sixes")
        for p, q in sorted(pairs):
            print(p, q, "choose", p if p in words[word] else q)
        print("Minimum 393. Checked all 40 words at equality.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
