"""Recover the missing rows in 5,002 of Erin Triples from small tallies.

Python 3.10+, standard library. No search through 5,002s needed.
The first calling position is at change one. Positions are counted just before
each plain or bob. Use --help for the definitions. See back-calls.pdf.
"""
import argparse
from collections import Counter
from itertools import permutations,product
from pathlib import Path

BELLS = "1234567"
ROUNDS = BELLS
TWO = {"1325476","3124567"}
HERE = Path(__file__).resolve().parents[1]
ALL = {"".join(p) for p in permutations(BELLS)}
ORIGINAL = (40,41,37,39,117,1)
REVERSE = (41,40,39,37,120,1)
WEEKS = tuple("1726 2467 3126 4265 5326 7546".split())
OTHER = tuple("1472 2547 3172 4675 5267 6372".split())


def suffix(r):
    """Even rows give the name. Odd rows swap 45 and 67 first."""
    odd = sum(a>b for i,a in enumerate(r) for b in r[i+1:])%2
    return r[4]+r[3]+r[6]+r[5] if odd else r[3:]


CLASSES = {}
for row in ALL:
    CLASSES.setdefault(suffix(row),set()).add(row)
assert len(CLASSES)==840 and all(len(s)==6 for s in CLASSES.values())


def omitted(m):
    return TWO | set().union(*(CLASSES[s] for s in m))


def triple(t):
    return min(t,t[1:]+t[0],t[2:]+t[:2])


def candidates():
    """Generate from the three balance rules without assuming the answer.

    The four places defg label an even row immediately BEFORE a call.
    They are also the conventional label of its class of six.
    The short group starts 3215476, so the corrections on 1,2,3
    are -1,2,-1 in that order.
    """
    gain = dict(zip(BELLS,(-1,2,-1,0,0,0,0)))
    for t in BELLS:
        active = BELLS.replace(t,"")
        demand = {x:6+gain[x]-5*(x in active) for x in BELLS}
        if demand[t] not in range(7) or demand[t]==5:
            continue
        assert demand[t]==6
        letters = "".join(x*demand[x] for x in active)
        assert sorted(letters)==sorted("222"+active[3:])
        choices = sorted(set(permutations(letters)))
        for p in permutations(active):
            if any(x==y for x,y in zip(active,p)):
                continue
            ab = [x+y for x,y in zip(active,p)]
            for order in choices:
                if any(x in b for b,x in zip(ab,order)):
                    continue
                if sorted("".join(sorted(x+z)) for x,z in zip(active,order)) != sorted(
                        "".join(sorted(y+z)) for y,z in zip(p,order)):
                    continue
                for bits in product((1,-1),repeat=6):
                    m = tuple(b+(z+t)[::i] for b,z,i in zip(ab,order,bits))
                    if sorted(triple(d+f+g) for d,e,f,g in m)==sorted(
                            triple(e+f+g) for d,e,f,g in m):
                        yield m


def pair(x,y):
    return min(x+y,y+x)


def predict(m):
    """Start with the complete tables. Subtract each absent label."""
    crossed = Counter({x+y:20 for x,y in permutations(BELLS,2)})
    fourth = crossed.copy()
    sixth = Counter({x:120 for x in BELLS})
    still = sixth.copy()
    for d,e,f,g in m:
        crossed[e+f] -= 1
        crossed[f+g] -= 1
        crossed[d+f] += 1
        fourth[d+e] -= 1
        sixth[f] -= 1
        still[e] -= 1
    return crossed,fourth,sixth,still


def totals(stats):
    crossed,fourth,sixth,still = stats
    return (*(crossed["2"+x]+crossed[x+"2"] for x in "4567"),
            sixth["2"], fourth["13"]-fourth["31"])


def decode(numbers):
    """Return the six missing labels using just four comparisons and two tallies."""
    if len(numbers)!=6 or sorted(numbers[:4])!=[37,39,40,41]:
        raise ValueError("the first four counts must be 37, 39, 40, 41 in some order")
    who = dict(zip(numbers[:4],"4567"))
    t,v = who[37],who[40]
    j = 120-numbers[4]
    if j not in range(4):
        raise ValueError("the second must be in sixths before 117 to 120 calls")
    u,k = (who[39],who[41]) if j%2 else (who[41],who[39])
    diff = numbers[5]
    if diff not in (-1,0,1) or (diff and j in (1,2)):
        raise ValueError("the difference for 13 and 31 is inconsistent")
    last = {0:("3","1",u), -1:("3",u,"1"), 1:(u,"1","3")}[diff]
    head = {"2":v, u:k, v:"2", **dict(zip(("1","3",k),last))}
    extra = {"2":u, u:v, v:k, k:"2", "1":"2", "3":"2"}
    end = {x:(j%2==1) for x in (u,k)}
    end.update({x:(j%2==0) for x in ("2",v)})
    end["1"]=end["3"]=(j>=2)
    m = tuple(sorted(x+head[x]+(extra[x]+t if end[x] else t+extra[x]) for x in head))
    if "4567" in m:
        raise ValueError("this would omit the class containing rounds")
    assert totals(predict(m))==tuple(numbers)
    return m


def walk(w):
    """Direct replay, taking measurements on the pre-call rows."""
    assert len(w)==834 and set(w)<={"P","B"}
    r = ROUNDS
    rows = [r]
    crossed,fourth,sixth,still = Counter(),Counter(),Counter(),Counter()
    for i,c in enumerate(w):
        d,e,f,g = r[3:]
        fourth[d+e]+=1
        sixth[f]+=1
        crossed[e+f if c=="P" else f+g]+=1
        still[g if c=="P" else e]+=1
        for p in ("7" if c=="P" else "5")+("313" if i==833 else "31313"):
            a=list(r)
            k=int(p)-1
            for q in list(range(0,k,2))+list(range(k+1,7,2)):
                a[q],a[q+1]=a[q+1],a[q]
            r="".join(a)
            rows.append(r)
    assert rows[-1]==ROUNDS and len(rows)==5003 and len(set(rows))==5002
    stats = crossed,fourth,sixth,still
    m = decode(totals(stats))
    assert omitted(m)==ALL-set(rows) and predict(m)==stats
    return stats


def check():
    lists = list(candidates())
    assert len(set(lists))==len(lists)==192
    valid = [m for m in lists if "4567" not in m]
    assert len(valid)==184
    index = {}
    one,two = [],[]
    for m in valid:
        stats = predict(m)
        x,y,f,s = stats
        numbers = totals(stats)
        assert decode(numbers)==m
        assert numbers not in index
        index[numbers]=m
        t = "4567"[numbers[:4].index(37)]
        assert all(t in a[2:] for a in m)
        assert s[t]==120 and all(s[a]==119 for a in BELLS if a!=t)
        assert len(omitted(m))==38 and all(t in r[-2:] for r in omitted(m)-TWO)
        pairs = Counter(x[a+b]+x[b+a] for a in BELLS for b in BELLS if a<b)
        assert pairs=={37:1,39:5,40:13,41:2}
        assert x["21"]+x["12"]==x["23"]+x["32"]==40
        if x["74"]==21 and y["53"]==19:
            one.append(m)
        if x["56"]==21 and y["14"]==19:
            two.append(m)
    assert one==[WEEKS] and two==[OTHER]
    assert index[ORIGINAL]==WEEKS and index[REVERSE]==OTHER
    # Check every possible input in the small ranges, including
    # rejecting the eight otherwise admissible uses of class 4567.
    accepted = {}
    for counts in permutations((37,39,40,41)):
        for n,b in product(range(117,121),range(-1,2)):
            key = (*counts,n,b)
            try:
                accepted[key]=decode(key)
            except ValueError:
                pass
    assert accepted==index
    print("192 lists before removing rounds, 184 afterwards. Every tally decodes uniquely.")
    return index


def examples():
    from weeks_5002 import weeks
    v = "".join((HERE / 'callings' / "5002-393.txt").read_text().split("\n\n")[-1].split())
    for w in [v,weeks()[0]]:
        for s,expect in [(w,ORIGINAL),(w[::-1],REVERSE)]:
            stats=walk(s)
            assert totals(stats)==expect
            print(s.count("B"),"bobs",*expect,"  missing",*decode(expect))
    return v


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--counts",nargs=6,type=int,metavar=("X4","X5","X6","X7","S","D"),
                   help="back crossings of 2 with 4,5,6,7, times 2 is in sixths, and 13 minus 31 in fourths and fifths")
    p.add_argument("--word",type=Path,help="a file containing the 834 P/B letters, ignoring whitespace")
    p.add_argument("--table",action="store_true",help="print all 184 candidate lists")
    args=p.parse_args()
    if not __debug__:
        p.error("keep assertions enabled")
    if args.counts or args.word:
        if args.counts and args.word:
            p.error("use --counts or --word")
        if args.word:
            word="".join(args.word.read_text().split())
            if len(word)!=834 or not set(word)<={"P","B"}:
                p.error("expected 834 letters P or B")
            args.counts=totals(walk(word))
        try:
            m=decode(args.counts)
        except ValueError as error:
            p.error(str(error))
        print("Counts",*args.counts)
        print("Six omitted classes",*m)
        print("38 missing rows")
        print(*sorted(omitted(m)),sep="\n")
    elif args.table:
        print("X4 X5 X6 X7 S D Missing")
        for m in sorted(candidates()):
            if "4567" not in m:
                print(*totals(predict(m)),*m)
    else:
        check()
        examples()


if __name__=="__main__":
    main()
