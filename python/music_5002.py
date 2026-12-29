"""Four positions of the 393, their music and possible omissions.

Run with Python 3.10 or later and the files listed in music-5002.md.
For each actual example check the row counts directly. For the universal
bounds enumerate all 184 candidate lists, including their changes of start.
"""
import argparse
from collections import Counter
from itertools import permutations

from back_calls import candidates, omitted, WEEKS, OTHER, CLASSES, TWO, suffix
from different_5002 import ALL, ROUNDS, HERE, ordered, ring, courses, expanded

NAMED = dict(Whittingtons="1275346", Queens="1357246", Tittums="1526374",
             Kings="7531246", Backrounds="7654321")
RUNS = ("1234","2345","3456","4567","4321","5432","6543","7654")
CRUS = tuple(a+b+"7" for a,b in permutations("456",2))
BASES = (ROUNDS, "2135476", "2314567", "3215476")
NAMES = ("Printed 393", "One earlier", "Two earlier", "Reverse")
HEADS = ("", "3", "13", "")
TAILS = ("313", "31", "3", "313")


def shifted(rows, i):
    rule = str.maketrans(BASES[i], ROUNDS)
    return {r.translate(rule) for r in rows}


def music(rows):
    return (sum(r.endswith("567") for r in rows),
            sum(r.endswith("657") for r in rows),
            sum(r.endswith(CRUS) for r in rows),
            sum(r.startswith(RUNS) for r in rows),
            sum(r.endswith(RUNS) for r in rows),
            sum(r.endswith("46") for r in rows),
            *(int(r in rows) for r in NAMED.values()))


FULL = music(ALL)
assert FULL==(24,24,144,48,48,120,1,1,1,1,1)


def from_gaps(gaps):
    return tuple(a-b for a,b in zip(FULL,music(gaps)))


def positions(w):
    """The last set of rows is given in the reverse direction for ease of use."""
    pn = ordered(w)
    old = ring(pn)
    assert old[-1::-1][:4] == list(BASES)
    assert ALL-set(old)==omitted(WEEKS)
    for i in range(4):
        changes = pn[-i:]+pn[:-i]
        word = w if i!=3 else w[::-1]
        direct = HEADS[i]+"31313".join("7" if x=="P" else "5" for x in word)+TAILS[i]
        assert changes==(direct if i!=3 else direct[::-1])
        rows = ring(direct)
        assert rows[0]==rows[-1]==ROUNDS and len(rows)==5003
        assert len(set(rows[1:]))==5002
        gap = ALL-set(rows)
        assert gap==shifted(omitted(WEEKS),i)
        if i==3:
            assert gap==omitted(OTHER)
        assert music(rows[1:])==from_gaps(gap)
        yield rows


def common_group(m):
    """Inspect the three wholly missing sixes with only high bells in the back two."""
    high = set("4567")
    t, = high - {s[0] for s in m}
    assert all(t in s[2:] for s in m)
    labels = {s for s in m if set(s[2:])<=high}
    assert len(labels)==3
    a, = (s for s in labels if set(s)==high)
    u,k = a[:2]
    v, = set(a[2:])-{t}
    assert {(s[:2], frozenset(s[2:])) for s in labels}=={
        (u+k, frozenset(v+t)),("2"+v,frozenset(u+t)),(v+"2",frozenset(k+t))}
    assert all(set(s[2:])=={"2",t} for s in set(m)-labels)
    g = CLASSES[a]
    sets = [shifted(omitted(m),i) for i in range(4)]
    assert set.intersection(sets[0],sets[2])==g
    assert {r for r in sets[0] if set(r[:3])==set("123")}==g|TWO
    fixed = set(a[:2]) in (set("45"),set("67"))
    assert (shifted(g,3)==g) == fixed
    z = 6 if fixed else 0
    common = g if fixed else set()
    assert sets[0]&sets[1]==common
    assert sets[0]&sets[3]==common|TWO
    assert [[len(b&c) for b in sets] for c in sets]==[
        [38,z,6,z+2],[z,38,z+2,6],[6,z+2,38,z],[z+2,6,z,38]]
    assert len(set.union(*sets))==136-z
    assert len(set.intersection(*sets))==z
    return a,fixed


def individual_test(counts,i):
    """Exactly the support of the lists. A positive test does not prove existence."""
    avoid = "13" if i==0 else "23"
    middle = "2" if i==0 else "1"
    more = {"5427","5462"} if i==0 else {"5417","5461"}
    must = TWO if i==0 else {"2314567","3215476"}
    def possible(r):
        if suffix(r)=="4567":
            return r in must
        if suffix(r) in more:
            return False
        if any(x in r[-2:] for x in avoid):
            return False
        return middle in r[-2:] or not any(x in r[3:5] for x in avoid)
    assert set(counts)=={r for r in ALL if possible(r)}
    assert Counter(counts[r] for r in ALL)=={
        0:3664,1:48,2:804,4:24,8:402,16:24,17:24,18:48,184:2}
def all_candidates():
    """Any true 5,002 is in one of the four positions of the short group."""
    lists = [m for m in candidates() if "4567" not in m]
    pairs = [common_group(m) for m in lists]
    assert Counter(a for a,b in pairs)=={"".join(v):8 for v in permutations("4567") if "".join(v)!="4567"}
    assert Counter(b for a,b in pairs)=={True:56,False:128}
    print("Whole group with 123 in front. Preserved in all four positions",56,"changed on reversal",128)
    cases = [omitted(m) for m in lists]
    assert len(cases)==184
    by = [{frozenset(shifted(a,i)) for a in cases} for i in range(4)]
    assert by[0]==by[3] and by[1]==by[2] and not by[0]&by[1]
    counts = []
    for i,sets in enumerate(by[:2]):
        assert len(sets)==184 and len(set().union(*sets))==1376
        force = frozenset.intersection(*sets)
        assert force==({"1325476","3124567"} if i==0 else {"2314567","3215476"})
        stats = Counter(map(from_gaps,sets))
        assert len(stats)==(26 if i==0 else 35)
        assert Counter(c[2] for c in stats.elements())=={137:44,140:92,143:48}
        assert {c[0] for c in stats}=={20,23}
        assert {c[1] for c in stats}=={21,24}
        assert {c[3] for c in stats}==set(range(45 if i==0 else 42,49))
        assert {c[4] for c in stats}=={44,47}
        assert {c[5] for c in stats}=={117,120}
        assert all(c[6:7]+c[8:]==(1,1,1,1) for c in stats)
        assert sum(n for c,n in stats.items() if c[7]==0)==(8 if i==0 else 0)
        assert max(c[3]+c[4] for c in stats)==95
        print("Position",i,"lists",len(sets),"forced omissions",*sorted(force),
              "forced rows",len(ALL-set().union(*sets)))
        counts.append(Counter(r for a in sets for r in a))
        individual_test(counts[-1],i)
    assert set(counts[0])&set(counts[1])=={r for r in ALL if set(r[:3])==set("123")}-CLASSES["4567"]
    assert len(ALL-set(counts[0])-set(counts[1]))==2426
    print("Forced in all four starting positions",2426)
    return counts


def make_files():
    word,_,_ = expanded()
    rows = list(positions(word))
    gaps = [ALL-set(rr) for rr in rows]
    assert [len(g & gaps[0]) for g in gaps]==[38,0,6,2]
    assert gaps[2] & gaps[0]==set("1237546 1325764 2135764 2317546 3127546 3215764".split())
    assert rows[2][1:4]==["1325476","3124567","1342657"]
    assert rows[2][-3:]==["1253746","2135476",ROUNDS]
    assert word.count("B")==393 and len(word)==834
    print("Start, overlap, 567s, 657s, CRUs, runs at front and back, 46s, named rows")
    table = []
    for label,rr,g in zip(NAMES,rows,gaps):
        c = music(rr[1:])
        print(label,len(g & gaps[0]),*c)
        assert all(c[6:])
        table.append(c[:6])
    assert table==[(23,24,140,48,47,117),(23,24,137,42,47,120),
                   (23,24,140,48,47,117),(23,24,137,47,47,120)]
    counts = all_candidates()
    def grid(a):
        return "\n".join("\t".join(str(v) for v in line) for line in a)+"\n"
    cols = [("Row",*NAMES,"Times absent in 184 lists for first call at 1 or 4",
             "Times absent in 184 lists for first call at 2 or 3")]
    lookups = [{r:k for k,r in enumerate(rr[1:],1)} for rr in rows]
    for r in sorted(ALL):
        cols.append((r,*(lt.get(r,"") for lt in lookups),counts[0][r],counts[1][r]))
    missing = [NAMES,*zip(*(sorted(g) for g in gaps),strict=True)]
    title = ["5002 Erin Triples with 393 bobs", "Generated by Erin5002", "After Richard Weeks", "",
             "Begin with 1.3 from rounds, then a plain at change 3.",
             "Finish with 3 after the last plain at change 5001.",
             "P means 7 and B means 5. Ring 3.1.3.1.3 between successive letters.",
             "The end rows are at 84-change intervals. The last line has 46 changes.",
             "", "No.  End row    Calls           Bob positions"]
    for n,end,part,pos in courses(word,rows[2]):
        title.append(f"{n:2}   {end}    {part:14}  {pos}")
    title.extend(["","23 567s, 24 657s, 140 CRUs, 95 four-bell runs (48 front, 47 back), 117 46s.",
                  "Named rows by change number, counting the final rounds as 5002."])
    for name,r in NAMED.items():
        title.append(f"{name:12} {r}   {lookups[2][r]:4}")
    return {"5002-two-earlier.txt":"\n".join(title)+"\n",
            "5002-four-lists.tsv":grid(missing),"5002-row-check.tsv":grid(cols)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true",help="regenerate the three output files")
    p.add_argument("--weeks",action="store_true",help="also compare the transcribed 468")
    p.add_argument("--row",help="look up one row by change number in each of the four versions")
    a=p.parse_args()
    if not __debug__:
        p.error("Enable Python assertions")
    files=make_files()
    for fn,data in files.items():
        if a.write:
            (HERE / ('callings' if fn.endswith('.txt') else 'data') / fn).write_text(data)
        else:
            assert (HERE / ('callings' if fn.endswith('.txt') else 'data') / fn).read_text()==data,fn
    if a.weeks:
        from weeks_5002 import weeks
        w=weeks()[0]
        assert len(w)==834 and w.count("B")==468
        for rr,vv in zip(positions(w),positions(expanded()[0]),strict=True):
            assert set(rr)==set(vv)
        print("Richard Weeks's 468 and the 393 agree on the rows at every start.")
    if a.row:
        if a.row not in ALL:
            p.error("Use each of 1234567 once")
        line = next(s for s in files["5002-row-check.tsv"].splitlines() if s.startswith(a.row))
        _,*values=line.split("\t")
        for name,val in zip(NAMES,values):
            print(name,a.row,val or "omitted")
        print("Lists omitting this row out of 184 for each of the two positions",*values[-2:])


if __name__=="__main__":
    main()
