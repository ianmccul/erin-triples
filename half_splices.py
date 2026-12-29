"""Join pairs on the 787 known divisions into equal halves.

Use the data arguments of half_paths.py. First generate all possible
halves from the divisions alone. The only search after that is for
short strings in the two words and the corresponding rows.
"""
import argparse
from collections import Counter
from itertools import product
from pathlib import Path

from half_choices import routes
from long_repeat import play
from row_partitions import SUFFIXES, partitions, setup
from check_parts import BELLS

# First old word, next old word, respective source rows,
# replacement calls from these sources. See splice-5002.md.
CASES = [
    ("PBBPP","PPP","1637452","2351467","B","B"),
    ("PBBPB","BPP","1734652","2351746","B","P"),
    ("BBBPP","PPB","1637524","2351467","P","B"),
    ("BBBPB","BPB","1734526","2351746","P","P"),
]


def directions(half):
    r, w = half
    t, end = play(r,w)
    assert end == r and len(set(t)) == len(w) == 420
    # Forward pre-call rows are five internal changes after t.
    before = [x[0]+x[2]+x[1]+x[4]+x[3]+x[6]+x[5] for x in t]
    # In the other direction start with the last call, undone at r.
    return (before, w), ([r]+t[:0:-1], w[::-1])


def words(u,v):
    for left, right in zip(u,v,strict=True):
        for (a,x), (b,y) in [(left,right),(right,left)]:
            yy, xx = y*2, x*2
            positions = {r:i for i,r in enumerate(b)}
            for k, (p,q,s,t,e,d) in enumerate(CASES):
                i = xx.find(p)
                while 0 <= i < 420:
                    target = t.translate(str.maketrans(s,a[i]))
                    j = positions.get(target)
                    if j is not None and yy.startswith(q,j):
                        z = xx[i+len(p):i+420]+e+yy[j+len(q):j+420]+d
                        assert len(z) == 834
                        yield k, z
                    i = xx.find(p,i+1)


def destination(x, lost):
    # Read from the following pre-call row back to a possible entry.
    # Columns correspond to 31313, 313 and 3, all involutions.
    if lost == 0:
        return x[0]+x[2]+x[1]+x[4]+x[3]+x[6]+x[5]
    if lost == 2:
        return x[2]+x[1]+x[0]+x[4]+x[3]+x[6]+x[5]
    assert lost == 4
    return x[1]+x[0]+x[2]+x[4]+x[3]+x[6]+x[5]


def exits(x):
    """Only changing the call can leave this side."""
    before, w = x
    for i,r in enumerate(before):
        a,b,c,d,e,f,g = r
        if w[i] == "P":
            yield i,b+a+d+c+e+g+f,"B"
        else:
            yield i,b+a+d+c+f+e+g,"P"


def handovers(x,y):
    lookup = {destination(r,h):(j,h) for j,r in enumerate(y[0]) for h in [0,2,4]}
    assert len(lookup) == 1260
    edges = {h:[] for h in [0,2,4]}
    for i,t,letter in exits(x):
        if t in lookup:
            j,h = lookup[t]
            edges[h].append((i,j,letter))
    return edges


def literal(u,v):
    """Try all cross-links directly, without the table of four cases."""
    loss = 5040
    hits = []
    for left,right in zip(u,v,strict=True):
        ab = handovers(left,right)
        ba = handovers(right,left)
        for x,y,outward,inward in [(left,right,ab,ba),(right,left,ba,ab)]:
            for i,z,e in outward[0]:
                for h, entries in inward.items():
                    for j,t,d in entries:
                        # Retain t..i in x and z..j in y.
                        a = 6*((t-i-1)%420)+h
                        b = 6*((z-j-1)%420)
                        loss = min(loss,a+b)
                        if a+b == 38:
                            assert (a,b,h) == (26,12,2)
                            hits.append((x[1]*2)[t:t+415]+e+(y[1]*2)[z:z+417]+d)
    return loss, sorted(hits)


def check(case,data,save,replay):
    losses = Counter()
    divisions = Counter()
    exceptions = []
    options = Counter()
    names = Counter()
    totals = Counter()
    ways = Counter()
    counts = Counter()
    all_words = set()
    for row,side in partitions(case,data,halves=True):
        _, x, _ = routes(side)
        _, y, _ = routes(set(SUFFIXES)-side)
        assert len(x)*len(y) == row[3]
        xs = [directions(u) for u in x]
        ys = [directions(u) for u in y]
        here = set()
        seen = Counter()
        joins = set()
        for u,v in product(xs,ys):
            hits = list(words(u,v))
            minimum, second = literal(u,v)
            assert second == sorted(s for k,s in hits)
            here.add(minimum)
            losses[minimum] += 1
            options[len(hits)] += 1
            names.update(k for k,s in hits)
            values = frozenset(s for k,s in hits)
            if values:
                seen[values] += 1
                joins.update(values)
            totals["pairs"] += 1
        assert not (all_words & joins)
        all_words.update(joins)
        assert len(seen) <= row[4]
        assert all(row[2]%n == 0 for n in seen.values())
        assert sum(map(len,seen)) == len(joins)
        ways.update(len(p) for p in seen)
        ways[0] += row[4]-len(seen)
        assert here == ({38} if joins else {46})
        if not joins:
            exceptions.append((row[5],row[6]))
        divisions[len(joins)] += 1
        counts.update(s.count("B") for s in joins)
        if len(joins):
            totals["useful"] += 1
        if len(seen) == row[4]:
            totals["all"] += 1
        if len(joins) and min(w.count("B") for w in joins) == 405:
            totals["cheapest"] += 1
        if sum(divisions.values())%100 == 0:
            print("Divisions",sum(divisions.values()),"words",len(all_words),flush=True)
    print("Rows lost at the longest join on each fixed pair",losses)
    print("Exceptions, given by the two masks in the records",exceptions)
    print("Totals", totals, "Cases", names)
    print("Words per division",sorted(divisions.items()))
    print("Splices per fixed pair",sorted(options.items()))
    print("Words per inequivalent pair",sorted(ways.items()))
    print("By bobs",sorted(counts.items()))
    print("Unique words",len(all_words))
    assert sum(divisions.values()) == 787 and sum(options.values()) == 1938
    assert sum(ways.values()) == 1809
    assert losses == {38:1921,46:17}
    assert names == {1:11747} and ways[0] == 16 and divisions[0] == 6
    assert len(all_words) == 10471 and totals["all"] == totals["useful"] == 781
    assert min(counts) == 405 and counts[405] == 7 and max(counts) == 465
    if replay:
        from different_5002 import ALL, ROUNDS, ring, ordered, missing
        from check_393 import read_table
        reference = Counter(s[:4] for s in read_table()[1][1::6])
        goal = ALL-missing()
        for w in all_words:
            rows = ring(ordered(w))
            assert len(rows)==5003 and rows[-1]==ROUNDS and set(rows)==goal
            assert rows[2490:2492] == ["1734652","7143625"]
            assert Counter(s[:4] for s in rows[1::6]) == reference
        print("Replayed all",len(all_words),"words, and checked their joint counts")
    if save:
        save.write_text("".join(s+"\n" for s in sorted(all_words)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("records",type=Path)
    p.add_argument("--save",type=Path)
    p.add_argument("--replay", action="store_true", help="also ring every one of the resulting callings")
    a = p.parse_args()
    if not __debug__:
        p.error("keep assertions enabled")
    rows = [tuple(map(int,line.split())) for line in a.records.read_text().splitlines()]
    check(setup(a.data),rows,a.save,a.replay)


if __name__ == "__main__":
    main()
