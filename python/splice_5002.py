"""How to join two complete blocks of Erin Triples, leaving out 38 rows.

Python 3.10 or later. Run without options to verify the joins, the
four local possibilities, and the printed callings. See splice-5002.md.
"""
import argparse
from itertools import product

from different_5002 import (ALL, HERE, K, ROUNDS, SHORT, TWO, missing, ordered,
                            ring, text_calling, tsv)

OTHER = {r.translate(str.maketrans(ROUNDS,SHORT)) for r in missing()}

# i.e. before the first crossed call, before the other crossed call,
# the two old pieces in that order, and the two new calls.
FOUR = {
    ("1637452","2351467","PBBPP","PPP","B","B"),
    ("1734652","2351746","PBBPB","BPP","B","P"),
    ("1637524","2351467","BBBPP","PPB","P","B"),
    ("1734526","2351746","BBBPB","BPB","P","P"),
}


def run(row, pn):
    rename = str.maketrans(ROUNDS, row)
    return [t.translate(rename) for t in ring(pn)]


def spaced(w):
    return "31313".join(K[c] for c in w)


def ordinary(w,start=ROUNDS):
    """The given starting row is just BEFORE the first call."""
    rows = run(start, spaced(w)+"31313")
    assert rows[-1] == start and len(set(rows)) == 6*len(w)
    return rows


def four_cuts():
    """Old fragments taken up to but not including the new destinations."""
    used = set()
    tries = 0
    for i in range(7):
        for letters in product("PB", repeat=10):
            # i whole classes and the extra two rows in A.
            # Six minus i whole classes in B. The old words have
            # i+1 and (6-i)+1 letters. The other two are new calls.
            x = "".join(letters[:i+1])
            y = "".join(letters[i+1:8])
            e,d = letters[8:]
            tries += 1
            a = run(SHORT, (spaced(x)+"31")[::-1])[-1]
            b = run(SHORT, K[d])[-1]
            dest = run(a, K[e])[-1]
            if run(b, spaced(y))[-1] != dest:
                continue
            assert i == 4
            used.add((a,b,x,y,e,d))
            old_a = run(a, spaced(x)+"31")
            old_b = run(b, spaced(y))
            assert old_a[-1] == SHORT and old_b[-1] == dest
            assert len(set(old_a+old_b)) == len(old_a)+len(old_b)
            lost = set(old_a[1:-1]+old_b[1:-1])
            assert len(lost) == 38
            assert (lost == missing()) == (d == "P")
            if d == "B":
                assert lost == (TWO | set().union(*(set(run(z,"31313")) for z in [
                    # Use an even representative for each of the six whole classes.
                    next(t for t in lost if t[3:] == suffix and
                         sum(p>q for j,p in enumerate(t) for q in t[j+1:])%2 == 0)
                    for suffix in "1624 2746 3124 5324 6574 7245".split()
                ])))
    assert tries == 7168 and used == FOUR
    print(tries, "tests,",len(used),"local matches, always 26 and 12")


def verify(w,reverse=False):
    s = ring(ordered(w))
    assert len(w) == 834 and w[0] == w[-1] == "P"
    assert len(s) == 5003 and s[-1] == ROUNDS
    assert ALL-set(s) == (OTHER if reverse else missing())
    assert len(set(s)) == 5002 and OTHER & missing() == TWO
    return s


def common_plan():
    """The same word in two blocks, following both in the original direction."""
    block = (HERE / 'callings' / "two-covers.txt").read_text().split("# Exchanged by")[1].split("#")[0]
    rows = block.splitlines()[1:]
    w = "".join("".join(rows[1:8]).split())
    assert rows[0] == ROUNDS and rows[8] == "1564237"
    assert w == "".join("".join(rows[9:16]).split())
    assert len(w) == 420 and w.count("B") == 213
    a = run(ROUNDS, "31313"+spaced(w))
    b = run("1564237", "31313"+spaced(w))
    assert a[0] == a[-1] and b[0] == b[-1] and set(a+b) == ALL
    assert [a[i] for i in (405,432)] == ["3514276","1732645"]
    assert [b[i] for i in (1535,1548)] == ["7123654","5341726"]
    assert run(a[405],"7")[-1] == b[1548] and run(b[1535],"5")[-1] == a[432]
    z = "P"+w[258:]+w[:255]+"B"+w[72:]+w[:67]
    assert z.count("B") == 423
    actual = verify(z,True)
    rename = str.maketrans(a[405],ROUNDS)
    joined = [a[405]]+b[1548:-1]+b[:1536]+a[432:-1]+a[:406]
    assert actual == [r.translate(rename) for r in joined]
    assert [actual[i] for i in (0,1,2508,2509,5002)] == [
        ROUNDS,"2143657","6351724","3615742",ROUNDS]
    lost = a[406:432]+b[1536:1548]
    assert len(lost) == 38 and {r.translate(rename) for r in lost} == OTHER
    # This very word is also given by the general construction below.
    def rotate(s,k):
        return s[k:]+s[:k]
    assert splice(rotate(w,67)[::-1],rotate(w,258)[::-1],False) == z[::-1]
    return w,z


def splice(u,v,announce=True):
    """Join blocks of any sizes with the printed four rows at the cuts."""
    assert u.endswith("PBBPB") and v.startswith("BPP")
    m,n = 6*len(u),6*len(v)
    a = ordinary(u)
    b = ordinary(v,"2351746")
    assert m+n == 5040 and set(a+b) == ALL
    assert a[-31] == "1734652" and b[13] == "7143625" and a[-4] == SHORT
    assert run(a[-31],"5")[-1] == b[13] and run(b[-1],"7")[-1] == a[-4]
    z = u[:-5]+"B"+v[3:]+"P"
    assert z.count("B") == (u+v).count("B")-3
    assert verify(z) == a[:-30]+b[13:]+a[-4:]
    assert set(a[-30:-4]+b[1:13]) == missing()
    verify(z[::-1],True)
    if announce:
        print("Blocks",m,n,"with",u.count("B"),v.count("B"),"bobs, joined",z.count("B"))
    return z


def split(z,announce=False):
    """Undo the PBBPB, BPP join. The cuts are on pre-call rows."""
    s = verify(z)
    a, b = s.index("1734652"), s.index("2351746")
    i, j = a//6, b//6
    assert a==6*i and b==6*j==4998
    assert z[i]=="B" and z[j]=="P"
    u = z[:i]+"PBBPB"
    v = "BPP"+z[i+1:j]
    assert splice(u,v,announce) == z
    return u,v


def printed():
    """Locate both cuts using the two printed callings alone."""
    from weeks_5002 import weeks
    w = "".join((HERE / 'callings' / "5002-393.txt").read_text().split("\n\n")[-1].split())
    u,v = split(w,True)
    assert len(u)==810 and u.count("B")==386 and v=="BPPPPBBPPPBPBPP"*2
    x,y = split(weeks()[0],True)
    assert len(x)==640 and x.count("B")==355 and len(y)==200 and y.count("B")==116


def cheaper():
    """Use the two true halves underlying the already printed open 406."""
    rows = (HERE / 'callings' / "open-5039-406.txt").read_text().splitlines()
    word = "".join("".join(t.split()[-7:-1]) for t in rows[5:])
    assert len(word) == 840 and word.endswith("-") and word[419] == "P"
    x,y = word[:419]+"B",word[420:839]+"B"
    assert (x.count("B"),y.count("B")) == (183,225)
    return splice(y[274:]+y[:274],x[4:]+x[:4])


def five_parts():
    """Plan B in five-part-pairs.txt, both blocks read backwards."""
    parts = (HERE / 'callings' / "five-part-pairs.txt").read_text().split("\n\n")
    s,t = ["".join("".join(p.splitlines()[1:]).split()) for p in parts
           if p.startswith("B ")]
    assert len(s) == 42 and len(t) == 126
    u = (s[16:]+s[:16])[::-1]
    v = (t[59:]+t[:59])[::-1]
    ret = splice(u*5, (v[-7:]+v[:-7])*5)
    assert ret == u*4+u[:-5]+"BPPBP"+v*4+v[:-7]+"P"
    letters = [ret[i:i+14] for i in range(0,834,14)]
    names = list(dict.fromkeys(letters))
    assert "".join(chr(65+names.index(a)) for a in letters) == (
        "ABC"*4+"ABD"+"EFGHIJKAL"*4+"EFGHIJKAM")
    assert len(names) == 13 and ret.count("B") == 462
    return ret


def files():
    w,z = common_plan()
    q = cheaper()
    v = five_parts()
    out = {}
    for name,word,source in [
            ("5002-halves-423",z,"From the same 420 calls rung in two halves"),
            ("5002-halves-405",q,"From the two halves of the open 406-bob calling"),
            ("5002-five-462",v,"From two five-part blocks of 1260 and 3780"),
            ("5002-five-462-reversed",v[::-1],"From two five-part blocks of 1260 and 3780")]:
        s = ring(ordered(word))
        text = text_calling(word,s).replace("393 bobs",str(word.count("B"))+" bobs")
        out[name+".txt"] = text.replace("After Richard Weeks",source)
        out[name+".tsv"] = tsv(word)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true",help="write the four text callings and grids")
    p.add_argument("--rows",choices=["423","405","462","462R"],help="print rows for a chosen calling")
    args = p.parse_args()
    if not __debug__:
        p.error("keep assertions enabled")
    if args.rows:
        name = {"423":"5002-halves-423","405":"5002-halves-405","462":"5002-five-462",
                "462R":"5002-five-462-reversed"}[args.rows]
        word = "".join(t.split()[2] for t in (HERE / 'callings' / (name+".txt")).read_text().splitlines()[10:])
        print(*verify(word,args.rows in ("423","462R")),sep="\n")
        return
    four_cuts()
    printed()
    out = files()
    for name,s in out.items():
        path = HERE / ('callings' if name.endswith('.txt') else 'data') / name
        if name.endswith(".txt"):
            word = "".join(t.split()[2] for t in s.splitlines()[10:])
            split(word[::-1] if "423" in name or "reversed" in name else word)
        if args.write:
            path.write_text(s)
        assert path.read_text() == s, name
    print("Verified four 5,002s and both sets of omissions")


if __name__ == "__main__":
    main()
