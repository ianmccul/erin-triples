"""Two 396-bob 5,002s. See two-switches.md. Use Python 3.10+ with assertions."""
from collections import Counter
from itertools import combinations
from pathlib import Path

from back_calls import WEEKS, candidates, omitted
from different_5002 import ALL, ROUNDS, ordered, ring
from move46 import differences, match, reach, refine, reverse, step


def pair():
    source = (Path(__file__).resolve().parents[1] / 'callings' / "5002-pair-396.txt")
    pieces = {}
    for section in source.read_text().strip().split("\n\n")[2:]:
        info, *lines = section.splitlines()
        name, n, _, k, _ = info.rsplit(maxsplit=4)
        w = "".join("".join(lines).split())
        assert set(w) == set("PB") and len(w) == int(n) and w.count("B") == int(k)
        pieces[name.strip()] = w
    return tuple(pieces["Common start"] + pieces[c+" first"] + pieces["Common middle"]
                 + pieces[c+" second"] + pieces["Common finish"] for c in "AB")


def truth(w):
    rows = ring(ordered(w))
    assert rows[-1] == ROUNDS and len(rows) == 5003 and len(set(rows)) == 5002
    assert ALL-set(rows) == omitted(WEEKS)
    return rows


def exchange(x, y):
    assert x.count("B") == y.count("B") == 396
    assert x not in y+y and x[::-1] not in y+y
    for letter in "BP":
        moves = differences(x, y, letter)
        assert len(moves) == 16
        print("Drop" if letter == "B" else "Add", *moves)
    a, b = map(truth, (x, y))
    assert a[:387*6+1] == b[:387*6+1] and a[789*6:] == b[789*6:]
    assert a[387*6] == "2163745" and a[789*6] == "4617235"
    assert sum(c != d for c, d in zip(x[387:426], y[387:426])) == 19
    rename = str.maketrans(ROUNDS, "2641537")
    assert x[426:750] == y[426:750]
    assert all(a[i].translate(rename) == b[i] for i in range(426*6, 750*6+1))
    u, v = a[:-1:6], b[:-1:6]
    assert len(set(u)) == 834 and set(u) == set(v)
    change = {r for r in u if x[u.index(r)] != y[v.index(r)]}
    assert len(change) == 6 and change == {r for r in u if r[:4] in ("2163", "1426")}
    marks = [i+1 for i, r in enumerate(u) if r in change]
    assert marks == [388, 481, 610, 696, 748, 789]
    assert [v.index(u[i-1])+1 for i in marks] == [388, 789, 696, 567, 481, 429]
    for i, r in enumerate(u):
        assert step(r, x[i]) == (u[i+1] if i < 833 else "3124567")
    # Cut after each changed decision. Reverse the order of the
    # intervening pieces, preserving all their internal changes.
    strips = [u[i:j] for i, j in zip(marks, marks[1:])]
    assert v[388:789] == sum(reversed(strips), [])
    for i, j in zip(marks, marks[1:]):
        k = v.index(u[i])
        print(f"{i+1}-{j} at {k+1}-{k+j-i} with last letter changed")
        assert a[6*i:6*(j-1)+1] == b[6*k:6*(k+j-i-1)+1]


def complete(x, y):
    # The first 387 and last 45 letters are the only givens.
    left = [ROUNDS]
    for c in x[:387]:
        left.append(step(left[-1], c))
    assert x[-1] == "P"
    right = [ring("3137")[-1]]
    for c in x[-2:-46:-1]:
        right.append(reverse(right[-1], c))
    s, t = left[-1], right[-1]
    used = {r[3:] for r in left+right}
    assert len(used) == 433
    remaining = [q for q in candidates() if not used.intersection(q)]
    assert len(remaining) == 6
    counts, viable = [], []
    for q in remaining:
        blocked = used.union(q)
        allowed = reach(s, t, blocked, step) & reach(t, s, blocked, reverse)
        counts.append(len({r[3:] for r in allowed}))
        if counts[-1] == 403:
            viable.append((q, allowed))
    assert sorted(counts) == [388, 392, 393, 394, 400, 403]
    (lost, allowed), = viable
    assert lost == WEEKS and len(allowed) == 703
    out = refine(s, t, allowed, size=403, steps=378)
    groups, paths = match(s, t, out, switches=8)
    assert groups == "1243 1426 2163 2614 3641 4136 4312 6234".split()
    print("Free triples", *groups)
    words = {x[:387]+m+x[789:]: settings for m, settings in paths.items()}
    assert Counter(w.count("B") for w in words) == {393: 3, 396: 5}
    assert words[x] == "BBPBPBPP" and words[y] == "BPBBPBPP"
    for w in sorted(words, key=words.get):
        truth(w)
        print(words[w], w.count("B"), sum(c != d for c, d in zip(x, w)),
              "same middle" if w[426:750] == x[426:750] else "other middle")
    assert {w for w in words if w[426:750] == x[426:750]} == {x, y}
    assert sorted(sum(c != d for c, d in zip(a, b)) for a, b in combinations(words, 2))[:2] == [32, 90]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use assertions")
    for row in ALL:
        for c, pn in (("P", "731313"), ("B", "531313")):
            nxt = ring(pn)[-1].translate(str.maketrans(ROUNDS, row))
            assert step(row, c) == nxt and reverse(nxt, c) == row
    exchange(*pair())
    complete(*pair())
