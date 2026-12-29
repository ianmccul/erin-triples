"""Check the search for another 5,002 close to an actual calling.

Build letter_distance.cpp with C++17 and -O3, keeping assertions enabled.
Use --control to run small positive checks, --emit to write the inputs,
or give one or more detailed result files from the C++ program.
"""
import argparse
from collections import defaultdict
from pathlib import Path
from subprocess import run

from different_5002 import ALL, ROUNDS, missing, ordered, ring
from two_lines import references


def flip(w, changes):
    t = list(w)
    for i in changes:
        t[i] = "PB"[t[i] == "P"]
    return "".join(t)


def distance(a,b):
    return sum(x!=y for x,y in zip(a,b,strict=True))


def verify(w):
    assert len(w)==834 and set(w)=={"P","B"}
    r = ring(ordered(w))
    assert len(r)==5003 and r[0]==r[-1]==ROUNDS and len(set(r))==5002
    return ALL-set(r)


def finish(out, expected):
    """Check that all roots were visited once and the totals agree."""
    data = defaultdict(dict)
    found = defaultdict(set)
    for content in out:
        roots, solutions = {}, []
        for line in content.splitlines():
            kind, name, *rest = line.split()
            if kind == "root":
                i, n = map(int,rest)
                assert 0<=i<834 and i not in roots and n>=0
                roots[i] = (name,n)
            elif kind == "found":
                d, w = rest
                verify(w)
                assert 0<int(d)==distance(w,expected[name])
                solutions.append((name,int(d),w))
            else:
                assert kind=="result"
                bound,first,stride,count,total,hits,uniq = map(int,rest[:-1])
                key = name,bound
                assert hits>=uniq==len(solutions) and bool(hits)==bool(uniq)
                assert len(roots)==count and sorted(roots)==[first+j*stride for j in range(count)]
                assert sum(r[1] for r in roots.values())==total
                assert all(n==name for n,_ in roots.values())
                assert not data[key].keys() & roots.keys()
                data[key].update(roots)
                for n,d,w in solutions:
                    assert n==name and d<=bound
                    found[key].add(w)
                roots,solutions = {}, []
        assert not roots and not solutions
    assert data
    for (name,bound),counts in sorted(data.items()):
        assert set(counts)==set(range(834))
        answers = found[name,bound]
        total = sum(n for _,n in counts.values())
        print(name,"bound",bound,"roots",len(counts),"nodes",total,"different callings",len(answers))
        for w in sorted(answers):
            print("Distance",distance(w,expected[name]),"bobs",w.count("B"),
                  "common omissions with Weeks",len(verify(w)&missing()))
    return dict(found)


def control(exe,refs):
    # Make an invalid input by changing calls in the true compositions.
    # Each true composition must be rediscovered. Include positions on
    # both sides of rounds and a pair of equally spaced disagreements.
    groups = [(0,), (833,), (0,417), (0,1,2,300,832,833),
              tuple(range(0,834,139)), (128,246,505,620,735,804,811,821)]
    for changes in groups:
        trials = {k:flip(w,changes) for k,w in refs.items()}
        assert all(len(set(ring(ordered(t))))!=5002 or
                   ring(ordered(t))[-1]!=ROUNDS for t in trials.values())
        src = "".join(f"{k} test {w}\n" for k,w in trials.items())
        def solve(first,stride):
            return run([exe.resolve(),str(len(changes)),str(first),str(stride),"834","detail"],
                       text=True,input=src,capture_output=True,check=True).stdout
        found = finish([solve(i,3) for i in range(3)],trials)
        assert found == {(k,len(changes)):{w} for k,w in refs.items()}
    print("Recovered all",len(groups)*len(refs),"known callings from altered inputs.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--control",type=Path,help="compiled C++ checker")
    p.add_argument("--emit",action="store_true")
    p.add_argument("--names",default="393,468",help="comma-separated names from two_lines.py or f1,f2 for the pair of 396s")
    p.add_argument("logs",nargs="*",type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("keep assertions enabled")
    words = references()
    names = args.names.split(",")
    if {"f1", "f2"}.intersection(names):
        from pair396 import pair
        words.update(zip(("f1", "f2"), pair(), strict=True))
    refs = {k:words[k] for k in names}
    for name,w in refs.items():
        assert verify(w)==missing()
        if args.emit:
            print(name,"all",w)
    if args.control:
        control(args.control,refs)
    if args.logs:
        results = finish([v.read_text() for v in args.logs],words)
        for name in ("f1", "f2"):
            if (name,32) in results:
                assert results[name,32] == {words["f2" if name == "f1" else "f1"]}
    if not (args.control or args.emit or args.logs):
        p.error("give --control, --emit or at least one detailed log")


if __name__ == "__main__":
    main()
