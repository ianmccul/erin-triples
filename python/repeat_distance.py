"""Compare the known 5,039s and Weeks's family of 5,002s with repeated plans.

With no arguments, check repeat-calls.txt and every row of each example.
See repeat-distance.md for the scope of the two censuses.
"""
import argparse
from collections import Counter, defaultdict
from io import StringIO
from itertools import groupby
from pathlib import Path
from subprocess import run
from textwrap import wrap

from boundary import B, D
import check_kinds as ck
from check_parts import BELLS, SLOW, ring
from check_fields import canonical
from open_5039 import ROWS
from two_blocks import prepare, setting
from weeks_5002 import replay, route, weeks


# (period in calls, distance, number attaining, fewest bobs among them,
#  longest exact section of ordinary calls, distance at minimum bobs)
EXPECTED = {
    (839, 2): (420, 37, 2, 436, 308, 131),
    (839, 3): (280, 85, 2, 439, 124, 150),
    (839, 5): (168, 88, 4, 448, 42, 201),
    (839, 7): (120, 204, 2, 421, 6, 232),
    (834, 2): (417, 74, 1, 432, 277, 187),
    (834, 3): (278, 113, 1, 471, 91, 157),
    (834, 139): (6, 339, 1, 471, None, 384),
}
FILE = (Path(__file__).resolve().parents[1] / 'data' / "repeat-calls.txt")


def emit(data, f):
    case = prepare({h[0]: (h, s, b) for h, s, b in ck.read_kinds(data)})
    w = weeks()[0][::-1]
    inserted = verify("PB"+w[1:]+"BPBB", 839)
    assert canonical(set(inserted[::6])) == canonical(case.starts)
    print(len(case.classes), file=f)
    for m, copies in case.classes.items():
        starts, fixed = setting(case, m)
        print(m, copies, file=f)
        rows = case.sources+sorted(starts-set(case.sources))
        index = {r: i for i, r in enumerate(rows)}
        for r in rows:
            if r in case.pos:
                print(*(index[w] for w in ck.NEXT[r]), file=f)
            else:
                print(index[fixed[r]], int(fixed[r] == B[r]), file=f)
        cuts = []
        for x in rows:
            for c in (0, 1):
                y = D[x] if c == 0 else D[D[x]]
                assert ck.NEXT[x][1-c] == ck.NEXT[y][c]
                assert ck.NEXT[x][c] not in ck.NEXT[y]
                if x in fixed:
                    if fixed[x] != ck.NEXT[x][c] or fixed.get(y) != ck.NEXT[y][c]:
                        continue
                elif c:
                    # At a full joint count just the all-plain parent.
                    continue
                cuts.append((index[x], index[y]))
        print(len(cuts), file=f)
        for pair in cuts:
            print(*pair, file=f)


def distance(w, p):
    length = 834 if len(w) == 834 else 840
    assert length % p == 0 and len(w) in (834, 839)
    width = length // p
    cols = [w[i::width] for i in range(width)]
    return sum(min(v.count("P"), v.count("B")) for v in cols)


def common(w, p):
    gap = len(w) == 839
    width = (len(w)+gap)//p
    good = [len(set(w[i::width])) == 1 for i in range(int(not gap), width-gap)]
    return max((len(list(g)) for b, g in groupby(good) if b), default=0)


def notation(w):
    return "".join(SLOW+("5" if c == "B" else "7") for c in w)


def verify(w, n):
    assert set(w) == {"P", "B"} and len(w) == n
    if n == 839:
        rows = list(ring(BELLS, notation(w)+SLOW))
        assert len(rows) == len(set(rows)) == 5040 and set(rows) == ROWS
        assert rows[-1] == "2143765" and w.count("B") % 3 == 1
    else:
        assert n == 834 and w[0] == "P" and w.count("B") % 3 == 0
        rows = list(ring(BELLS, "3137"+notation(w[1:])))
        assert rows[::-1] == replay(w[::-1])
        old = weeks()[1]
        assert set(rows) == set(old)
        assert Counter(r[:4] for r in route(old)) == Counter(r[:4] for r in route(rows[::-1]))
        verify("PB"+w[1:]+"BPBB", 839)
    return rows


def check_examples():
    cases = set()
    for entry in FILE.read_text().strip().split("\n\n"):
        first, *lines = entry.splitlines()
        n, p, calls, score = map(int, first.split())
        w = "".join(lines)
        rows = verify(w, n)
        assert (n, p) not in cases
        cases.add((n, p))
        assert w.count("B") == calls and distance(w, p) == score
        assert (calls, score) == (EXPECTED[n, p][3], EXPECTED[n, p][1])
        print(len(rows)-1, "changes", calls, "bobs", p, "copies", score, "differences")
        if p == 2:
            assert common(w, 2) == EXPECTED[n, 2][4]
            j, k = (26, 334) if n == 839 else (46, 323)
            width = EXPECTED[n, 2][0]
            assert w[j:k] == w[j+width:k+width]
            shift = 0 if n == 839 else -2
            moved = ("2346", "3264") if n == 839 else ("1634", "6143")
            tr = str.maketrans(*moved)
            assert all(rows[i].translate(tr) == rows[6*width+i]
                       for i in range(6*j+shift, 6*k+shift+1))
            for a in (j, k):
                print(a+1 if a == j else a, rows[6*a+shift], rows[6*(a+width)+shift])
    assert cases == EXPECTED.keys()


def check_output(report, print_words=False):
    scores = defaultdict(dict)
    witnesses = defaultdict(dict)
    longest = {}
    tallies = defaultdict(dict)
    status = []
    for line in report.splitlines():
        kind, *a = line.split()
        if kind == "complete":
            status.append(tuple(map(int, a)))
        elif kind in ("bobs", "short"):
            v, b, count = map(int, a)
            assert v == (839 if kind == "bobs" else 0)
            den = 10 if v == 839 else 20
            assert count % den == 0 and b not in tallies[kind]
            tallies[kind][b] = count//den
        elif kind == "score":
            n, p, d, count = map(int, a)
            den = 10 if n == 839 else 20
            assert count % den == 0 and d not in scores[n, p]
            scores[n, p][d] = count//den
        elif kind == "best":
            n, p, b, d = map(int, a[:4])
            w = a[4]
            assert b == w.count("B") and d == distance(w, p)
            assert b not in witnesses[n, p] and len(w) == n
            witnesses[n, p][b] = d, w
        else:
            assert kind == "same"
            n, p, d = map(int, a[:3])
            w = a[3]
            assert d == common(w, p) and (n, p) not in longest
            verify(w, n)
            longest[n, p] = d
    assert status == [(37655176, 973745480, 68206688, 53417640)]
    assert scores.keys() == EXPECTED.keys() == witnesses.keys()
    assert sum(tallies["bobs"].values()) == 97374548
    assert sum(tallies["short"].values()) == 2670882
    for (n, p), expected in EXPECTED.items():
        by_cost = witnesses[n, p]
        dist = scores[n, p]
        total = tallies["bobs" if n == 839 else "short"]
        assert sum(dist.values()) == sum(total.values())
        assert by_cost.keys() == total.keys()
        d = min(dist)
        value, calls, w = min((v, k, t) for k, (v, t) in by_cost.items())
        assert value == d
        result = ((n+int(n == 839))//p, d, dist[d], calls, longest.get((n, p)),
                  by_cost[min(total)][0])
        assert result == expected
        verify(w, n)
        if print_words:
            print(n, p, calls, d)
            print(*wrap(w, 70), sep="\n", end="\n\n")
        else:
            print(n, p, result, "checked")


def main():
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path, nargs="?")
    p.add_argument("--solver", type=Path)
    p.add_argument("--words", action="store_true")
    args = p.parse_args()
    if args.solver:
        if not args.data:
            p.error("Supply the 60 kinds as well as --solver")
        f = StringIO()
        emit(args.data, f)
        output = run([args.solver.resolve()], input=f.getvalue(), text=True,
                     capture_output=True, check=True)
        check_output(output.stdout, args.words)
    else:
        check_examples()


if __name__ == "__main__":
    main()
