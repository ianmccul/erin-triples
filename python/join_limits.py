"""Longest joins of two complementary round blocks, keeping one stretch of each.

Build row_partitions.cpp with -std=c++20 -O3 -DENUMERATE_JOINS.
See splice-5002.md and join-limits.md.
"""
import argparse
from collections import Counter
from pathlib import Path
import sys

from check_kinds import NEXT,SWAP
from check_fields import canonical
from half_splices import destination
from near_blocks import change
from row_partitions import inputs,setup
from two_blocks import setting


def emit(case, out):
    base = iter(inputs(case).splitlines())
    for m, weight in case.classes.items():
        first = [next(base) for _ in range(5)]
        assert first[0] == f"{m} {weight}"
        print(*first, sep="\n", file=out)
        for _ in range(int(first[-1])):
            print(next(base), file=out)
        starts, fixed = setting(case,m)
        rows = case.sources+sorted(starts - set(case.sources))
        index = {r:i for i,r in enumerate(rows)}
        for i,r in enumerate(rows):
            x,y = NEXT[r]
            if i < 60:
                print(index[x],index[y],-1,file=out)
            else:
                c = int(fixed[r]==y)
                assert fixed[r] == NEXT[r][c]
                print(-1 if c else index[x],index[y] if c else -1,c,file=out)
        # In the original direction the pre-call rows are the last rows
        # of their groups. In the other direction they are the first.
        for rev,pre in enumerate(([destination(r,0) for r in rows],rows)):
            entries = {destination(r,h):3*j+h//2 for j,r in enumerate(pre) for h in (0,2,4)}
            assert len(entries)==2520
            for i,r in enumerate(pre):
                t = [entries[change(r,p)] for p in "75"]
                if not rev:
                    for c in (0,1):
                        if i<60 or NEXT[rows[i]][c]==fixed[rows[i]]:
                            assert t[c]==3*index[NEXT[rows[i]][c]]
                print(*t,file=out)
    assert not list(base)


def forced(case):
    """Every 5,002 at the given counts has both crossings. Restoring
    the two complete circuits gives a fixed vector of joint counts."""
    from opening_calls import plan,summary
    from splice_5002 import split,ordinary,verify,run,OTHER,TWO
    from check_parts import EVEN
    base,pairs,deltas,refs = plan()
    assert {s[3:] for s in (OTHER-TWO)&EVEN}==set("1472 2547 3172 4675 5267 6372".split())
    assert "1375462" not in base
    assert all(r!="1375462" for remove,insert in deltas for r,t in insert)
    free = set(sum(pairs,[]))
    for x,post,expected in [("1734652","1376425","7143625"),
                            ("2351746","2537164","3215476")]:
        assert run(x,"31313")[-1]==post
        assert base[post]==expected and expected[:4] not in free
        assert all((post,expected) not in remove for remove,insert in deltas)
    # Restoring both passages replaces the short start by seven old
    # starts. The list depends only on the crossings.
    for w in refs:
        u,v = split(w)
        original = set(ordinary(u)[1::6]+ordinary(v,"2351746")[1::6])
        joined = set(verify(w)[1::6])
        assert joined-original == {"3215476"}
        assert original-joined == set("3215764 7143562 5437162 4751362 1372456 1325476 3514276".split())
        # Our post-call rows are odd. Put the names in even order.
        starts = {r.translate(SWAP) for r in original}
        assert len(starts)==840 and starts<=EVEN
        assert canonical(starts)==canonical(case.starts)
    print("Both steps forced. Restored count pattern is kind 6.")
    return summary()[1]


def check(case,path,records):
    sizes = forced(case)
    seen = {}
    entries = []
    losses = {}
    for line in path.read_text().splitlines():
        first,*v = line.split()
        if first=="size":
            a,n,b,c,r = map(int,v)
            assert a not in seen
            seen[a]=[5040-a,n,b,c,r]
        elif first=="loss":
            loss,n = map(int,v)
            assert loss not in losses
            losses[loss]=n
        else:
            row = tuple(map(int,[first]+v))
            assert len(row)==13
            small,stab,total,copies,pairs,m,calls,slots,lo,hi,ways,successful,joins = row
            assert 0<small<=420 and 0<=successful<=pairs and 0<=ways<=copies
            assert (ways==0)==(successful==0)==(joins==0)==(lo>38)
            assert (ways==copies)==(successful==pairs)==(hi==38)
            assert 38<=lo<=hi<=150 and 0<=successful<=joins
            entries.append(row)
    if records:
        assert [r[:8] for r in entries]==[tuple(map(int,k.split())) for k in records.read_text().splitlines()]
    assert losses=={38:807876,46:370368,50:32,74:390308,92:12717,106:144100,
                    124:8820,128:10844,132:113330,150:24670}
    assert seen=={k:v[:-1] for k,v in sizes.items()}
    print("All",len(seen),"parent lengths match split-choices.tsv")
    print("By shortest loss on a fixed pair", sorted(losses.items()))
    def counts(lo):
        data = [t for t in entries if t[0]>=lo]
        hist = Counter(t[8] for t in data)
        totals = (len(data),sum(t[9]==38 for t in data),hist[38],
                  sum(t[4] for t in data),sum(t[11] for t in data),sum(t[12] for t in data))
        print("Lengths at least",6*lo,totals,"best loss on a division",sorted(hist.items()))
        return totals
    assert counts(0)==(67743,67314,67411,1883065,807876,2670882)
    assert counts(120)==(67690,67271,67365,425401,420791,1931698)
    assert counts(168)==(67236,66846,66928,330469,328416,1640869)
    assert counts(420)==(787,781,781,1809,1793,10471)
    assert len({t[0] for t in entries})==312
    assert {6*t[0] for t in entries}-{6*t[0] for t in entries if t[10]}=={192,312,324,558}
    assert sum(losses.values())==sum(t[4] for t in entries)
    assert Counter(t[8] for t in entries)=={38:67411,46:324,50:7,74:1}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("--check",type=Path,help="verify the totals in this output")
    p.add_argument("--records",type=Path,help="also check the original row-partition records")
    args = p.parse_args()
    if not __debug__:
        p.error("keep assertions enabled")
    case = setup(args.data)
    if args.check:
        check(case,args.check,args.records)
    else:
        emit(case,sys.stdout)


if __name__ == "__main__":
    main()
