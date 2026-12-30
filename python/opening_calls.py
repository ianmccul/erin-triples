"""Which single calls tell the two sets of omissions apart?

Without arguments, check the first courses and the six positions.
With the executable, also recount every entry and the closest words.
See opening-calls.md for the scope of both results.
"""
import argparse
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryFile

from check_393 import cheapest, options, read_table, reduction, route, structure, weeks
from different_5002 import ROUNDS, SHORT, TWO, missing, ordered, ring, ALL, tsv, text_calling
from erin5002 import generate,read_grid
from one_bell import emit

HERE = Path(__file__).resolve().parents[1]


def plan():
    w, r = weeks()
    v, s = read_table()
    a, b = route(r), route(s)
    base, pairs = reduction(a,b)
    groups = structure(a,b)
    # Use the ten maps (base and one change at a time) to allow
    # either setting at every exchange. Their supports are disjoint.
    deltas = []
    for group in groups:
        new = set(base)-{x for x,y in group} | {y for x,y in group}
        alt, cost = cheapest(new)
        assert cost == 369
        deltas.append((base.items()-alt.items(), alt.items()-base.items()))
    assert len(set().union(*(x for x,y in deltas))) == 90
    assert len(set().union(*(y for x,y in deltas))) == 90
    return base, pairs, deltas, (v,w)


def explore(base, pairs, deltas):
    """Grow the first course from one end and then the other."""
    free = set(sum(pairs, []))
    edges = {step: None for step in base.items()}
    for i, (remove, add) in enumerate(deltas):
        for step in remove:
            assert edges[step] is None
            edges[step] = (i,0)
        for step in add:
            assert step not in edges
            edges[step] = (i,1)
    out, back = defaultdict(list), defaultdict(list)
    for (r,t), condition in edges.items():
        if t[:4] in free:
            assert condition is None and t == options(r)[0]
            choices = options(r)
        else:
            choices = (t,)
        for u in choices:
            label = "PB"[options(r).index(u)]
            out[r].append((u,label,condition))
            back[u].append((r,label,condition))

    def prefixes(arcs, n, same_switch):
        def extend(r, seen, w, switches):
            if len(w) == n:
                yield w
                return
            for t, c, test in arcs[r]:
                if t[3:] in seen:
                    continue
                assigned = switches.copy()
                if test and same_switch:
                    j, value = test
                    if assigned.setdefault(j,value) != value:
                        continue
                yield from extend(t, seen | {t[3:]}, w+c, assigned)
        return set(extend(SHORT, {SHORT[3:]}, "", {}))

    assert prefixes(out,7,False) == {"PBPBBBB", "PPPBBBB"}
    assert prefixes(back,7,False) == {"PBBBPBP", "PBBBPPP", "PPPBPBP"}
    assert prefixes(out,14,False) == {"PBPBBBBPBPBPBB","PPPBBBBPPPPBPB","PPPBBBBPPPPBBP"}
    first = prefixes(out,14,True)
    last = prefixes(back,14,True)
    assert len(first) == 2 and len(last) == 9
    # Both ends cannot begin PPPB because they would repeat 7654213.
    assert ring("7313137313137313135")[-1] == "7654213"
    # Read back through 3.1.3 to the last post-call row, and undo calls.
    assert ring("313"+"731313"*3)[-1] == "7654213"
    return {(u,v) for u in first for v in last if not u.startswith("PPPB") or not v.startswith("PPPB")}


def expand(base,pairs,deltas,mask,switches):
    """Decode a witness in the nine exchanges and the ten Q-set pairs."""
    assert len(mask) == 9 and len(switches) == 10
    edges = set(base.items())
    for bit, (remove,add) in zip(mask, deltas, strict=True):
        assert bit in "01"
        if bit == "1":
            edges -= remove
            edges |= add
    bob = {j for digit,pair in zip(switches,pairs,strict=True)
           for k,j in enumerate(pair) if int(digit) & (1 << k)}
    g = {r:(options(r)[1] if t[:4] in bob else t) for r,t in edges}
    assert len(edges) == len(g) == len(set(g.values())) == 834
    assert Counter(x[:4] for x in g) == Counter(x[:4] for x in base)
    w, r = "", SHORT
    while not w or r != SHORT:
        w += "PB"[options(r).index(g[r])]
        r = g[r]
        assert len(w) <= 834
    assert len(w) == 834
    return w


def check_word(w, count, reverse):
    rows = ring(ordered(w))
    assert len(rows) == 5003 and rows[-1] == ROUNDS and len(set(rows)) == 5002
    rem = ALL-set(rows)
    assert (rem & missing()) == (TWO if reverse else missing())
    if reverse:
        assert rem == {r.translate(str.maketrans(ROUNDS,SHORT)) for r in missing()}
        rows = ring(ordered(w[::-1]))
    assert Counter(r[:4] for r in rows[1::6]) == count


def witnesses(base,pairs,deltas):
    data = (HERE / 'data' / "opening-calls.txt").read_text().splitlines()[1:]
    table, examples = {}, []
    count = Counter(r[:4] for r in base)
    for line in data:
        u,v,n,b,t,x,y = line.split()
        w = expand(base,pairs,deltas,x,y)
        assert (w[:14], w[::-1][:14], w.count("B")) == (u,v,int(b))
        for d in [False,True]:
            check_word(w[::-1] if d else w, count, d)
        examples.append(w)
        if n != "-":
            assert (u,v) not in table
            table[u,v] = (int(n),int(b),int(t))
    cols = list(map(set,zip(*examples)))
    fixed = [i for i,s in enumerate(cols,1) if not s & cols[-i]]
    assert fixed == [5,7,10,825,828,830]
    return table, fixed


def types(w):
    return len({w[i:i+14] for i in range(0,834,14)})


def differences(x,y):
    return sum(a!=b for a,b in zip(x,y,strict=True))


def second(refs,base):
    best = generate(weeks()[0])
    assert best[0]==refs[0] and len(best)==40
    assert [i for i,w in enumerate(best) if types(w[::-1]) == 31]==[0,1]
    assert min(types(w[::-1]) for w in best)==31
    w = best[1][::-1]
    assert differences(w,refs[0])==438 and w!=refs[0][::-1]
    assert ordered(w) not in ordered(refs[0])*2 and ordered(w) not in ordered(refs[0])[::-1]*2
    assert w[:423]==best[0][::-1][:423] and w[423]!=best[0][::-1][423]
    assert (HERE / 'callings' / "5002-second-393.txt").read_text()==text_calling(w,ring(ordered(w)))
    assert (HERE / 'data' / "5002-second-393.tsv").read_text()==tsv(w) and read_grid(tsv(w))[0]==w
    check_word(w,Counter(r[:4] for r in base),True)


def other(refs,base):
    by_cost = {}
    for r in refs:
        k = r.count("B")
        name = "5002-other-"+str(k)
        grid = (HERE / 'data' / (name+".tsv")).read_text()
        w = read_grid(grid)[0]
        assert grid == tsv(w) and w.count("B") == k
        assert w not in r+r and w not in (r+r)[::-1]
        assert ordered(w) not in ordered(r)*2 and ordered(w) not in ordered(r)[::-1]*2
        u = text_calling(w,ring(ordered(w))).replace("393 bobs",f"{k} bobs")
        assert u == (HERE / 'callings' / (name+".txt")).read_text()
        check_word(w, Counter(d[:4] for d in base), True)
        d,n = {393:(390,52),468:(338,25)}[k]
        assert (differences(w,r),types(w)) == (d,n)
        assert sum(c==b=="B" for c,b in zip(w,r)) == k-d//2
        by_cost[k] = w
    return by_cost


def read_summary(name):
    rows = [list(map(int,v.split())) for v in (HERE / 'data' / name).read_text().splitlines()[1:]]
    assert len({v[0] for v in rows}) == len(rows)
    return {v[0]:v[1:] for v in rows}


def summary():
    costs = read_summary("course-choices.tsv")
    assert list(costs) == list(range(393,475,3))
    assert min((v[i],k,v[i+1]) for k,v in costs.items() for i in [0,2]) == (13,462,1)
    assert costs[393] == [31,1,31,2] and costs[462] == [13,1,15,2]
    lengths = read_summary("split-choices.tsv")
    assert len(lengths) == 613
    assert all(i+v[0]==5040 and i%6==0 and v[1]>=v[4]>0 and v[2]<=v[3]
               for i,v in lengths.items())
    assert sum(v[1] for v in lengths.values()) == 2670882
    assert [(i,v[4]) for i,v in lengths.items() if v[2]==393] == [(1470,4),(3630,4),(4860,32)]
    assert lengths[2520] == [2520,10471,405,465,7,42]
    return costs,lengths


def test_counts(solver, table, base, refs, examples, costs, lengths):
    with TemporaryFile(mode="w+") as f:
        for r in refs:
            print(r,file=f)
        emit(f)
        f.seek(0)
        result = subprocess.run([solver.resolve()], stdin=f, text=True,
                                check=True, stdout=subprocess.PIPE).stdout
    actual, best, compact, splits = {}, {}, {}, {}
    for line in result.splitlines():
        tag, *fields = line.split()
        if tag == "opening":
            u,v,n,b,c = fields
            actual[u,v] = (int(n),int(b),int(c))
        elif tag == "short":
            d,k,t,n = map(int,fields[:-1])
            w = fields[-1]
            check_word(w, Counter(r[:4] for r in base), d)
            assert (w.count("B"),types(w)) == (k,t)
            assert n>0 and (d,k) not in compact
            compact[d,k] = [t,n]
            if t==13:
                from splice_5002 import five_parts
                assert w==five_parts()
        elif tag == "cuts":
            a,n,b,c,m,t = map(int,fields[:-1])
            w = fields[-1]
            assert a not in splits and (w.count("B"),types(w))==(b,t)
            assert w[(a-30)//6] == "B"
            from splice_5002 import verify
            rows = verify(w)
            assert rows[a-30]=="1734652" and rows[-5]=="2351746"
            splits[a] = [5040-a,n,b,c,m,t]
        else:
            assert tag == "nearest"
            w = fields[-1]
            k,d,same,dist,ties = map(int,fields[:-1])
            r, = [r for r in refs if r.count("B") == k]
            assert len(w) == len(r) == 834 and set(w) == {"P","B"}
            assert sum(a != b for a,b in zip(r,w)) == dist and dist > 0 and ties >= 1
            assert not same or w.count("B") == k
            check_word(w, Counter(r[:4] for r in base), d)
            best[k,d,same] = (dist,ties,w)
            print(k, "reverse" if d else "forward", "same bobs" if same else "any bobs",
                  dist, "differences,", ties, "at this distance,",w.count("B"),"bobs in example")
    assert actual == table and len(best) == 8
    assert sum(n for n,b,t in actual.values()) == 2670882
    assert splits==lengths
    assert len(compact)==56 and {k:compact[0,k]+compact[1,k] for k in costs} == costs
    for k in examples:
        assert best[k,1,1][1:] == (1,examples[k])
    actual = [best[key][:2] for key in sorted(best)]
    assert actual == [(v,1) for v in (133,138,287,390,79,112,270,338)]
    print("Verified the minimum course counts, all 613 splits and the closest callings.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("solver", nargs="?", type=Path, help="compiled opening_calls.cpp")
    args = ap.parse_args()
    if not __debug__:
        ap.error("use assertions")
    base,pairs,deltas,refs = plan()
    allowed = explore(base,pairs,deltas)
    table, fixed = witnesses(base,pairs,deltas)
    assert len(allowed) == 15 and set(table) == allowed
    print("First courses in the two directions", len({w for w,v in allowed}), len({v for w,v in allowed}))
    print("Possible combinations",len(allowed))
    print("Distinguishing calling positions",*fixed)
    second(refs,base)
    examples = other(refs,base)
    costs,lengths = summary()
    if args.solver:
        test_counts(args.solver,table,base,refs,examples,costs,lengths)


if __name__ == "__main__":
    main()
