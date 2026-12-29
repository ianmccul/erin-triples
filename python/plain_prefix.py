"""Check the short call-word bounds in plain-runs.md. No examples needed."""
from collections import Counter

from check_parts import BELLS, EVEN, SLOW, ring

P = {r: list(ring(r, SLOW+'7'))[-1] for r in EVEN}
B = {r: list(ring(r, SLOW+'5'))[-1] for r in EVEN}


def play(word, r=BELLS):
    for c in word:
        r = (P if c == 'P' else B)[r]
    return r


def check_local():
    for r in EVEN:
        assert play('PPPPPPP', r) == r
        assert play('PPPBPPP', r) == r[1:3]+r[0]+r[3:]
        assert play('PPPPPPBPPB'*6, r) == r
    print("All three call-word identities checked at every even start.")


def prefixes(cap):
    """Count all prefixes, including the initial position, with the given bound."""
    seen = set()
    reached = Counter()

    def visit(x, i, bobs):
        if x[3:] in seen:
            return
        assert i < 839, 'An 840th distinct six needs separate examination.'
        reached[i] += 1
        seen.add(x[3:])
        visit(P[x], i+1, bobs)
        if 840*(bobs+1) <= cap*(i+1):
            visit(B[x], i+1, bobs+1)
        seen.remove(x[3:])

    visit(BELLS, 0, 0)
    return sum(reached.values()), max(reached)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    check_local()
    for b, result in [(168, (86, 59)), (171, (156, 97)), (174, (4630, 214)),
                      (177, (2303632, 344))]:
        assert prefixes(b) == result
        print("Bound", b, "prefixes", result[0], "longest in calls", result[1])
