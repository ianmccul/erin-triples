"""A certificate for at least 192 bobs when there is no plain block.

See plain-runs.md. This uses only integer arithmetic, Python's standard
library, the local checker of the place notation and the weight table.
"""
from collections import Counter
from pathlib import Path

from check_parts import BELLS, EVEN, SLOW, ring

P = {r: list(ring(r, SLOW+'7'))[-1] for r in EVEN}
B = {r: list(ring(r, SLOW+'5'))[-1] for r in EVEN}
PREVIOUS = {b: r for r, b in B.items()}
assert set(P.values()) == set(PREVIOUS) == EVEN
LENGTH = range(1, 8)
ROOT = BELLS
SCALE = 24000
SUFFIXES = {x[3:] for x in EVEN}


def read_table():
    table = {}
    for line in (Path(__file__).resolve().parents[1] / 'data' / 'plain-run-weights.txt').read_text().splitlines():
        key, *w = line.split()
        assert key not in table and len(w) == (7 if len(key) == 4 else 14)
        table[key] = (0, *map(int, w))
        assert all(value >= 0 for value in table[key][8:])
    assert set(table) == SUFFIXES | EVEN
    return table


def run(x, n):
    rows = [x]
    for _ in range(n-1):
        rows.append(P[rows[-1]])
    return tuple(rows)


def requirements(rows):
    """Partial incoming and outgoing call prescriptions on the two ends as well."""
    first, last = rows[0], rows[-1]
    # The predecessor has to take a bob. The following start has to
    # receive a bob. An unspecified call is represented by a dash.
    desc = {r[3:]: (r, 'B' if r == first else 'P', 'B' if r == last else 'P')
            for r in rows}
    x, y = PREVIOUS[first], B[last]
    desc[x[3:]] = (x, '-', 'B')
    desc[y[3:]] = (y, 'B', '-')
    assert len(desc) == len(rows)+2
    return desc


def consistent(left, right):
    for s in left.keys() & right.keys():
        for a, b in zip(left[s], right[s]):
            if a != b and '-' not in (a, b):
                return False
    return True


def check():
    w = read_table()

    def score(i, rows):
        u, v = w[rows[0]], w[B[rows[-1]]]
        # Each long run must pass its charge on to a short one.
        bonus = u[7+i] if len(rows) <= 3 else -v[7+i]
        return sum(w[x[3:]][i] for x in rows) + u[i] - v[i] + bonus

    roots = {i: run(ROOT, i) for i in LENGTH}
    used = {i: {x[3:] for x in roots[i]} for i in LENGTH}
    fixed = {i: requirements(roots[i]) for i in LENGTH}
    for i in LENGTH:
        net = sum(w[s][i] for s in SUFFIXES) - score(i, roots[i])
        gap = net - SCALE*(189*i-840)
        assert gap > 0
        print("Length", i, "net", net, "margin", gap)

    trials = Counter()
    largest = None
    for x in sorted(EVEN):
        # The second run becomes the reference run when x goes to rounds.
        t = str.maketrans(x, ROOT)
        images = {i: tuple(r.translate(t) for r in roots[i]) for i in LENGTH}
        for j in LENGTH:
            other = run(x, j)
            need = requirements(other)
            suffixes = {r[3:] for r in other}
            for i in LENGTH:
                if used[i] & suffixes or not consistent(fixed[i], need):
                    continue
                value = score(i, other) + score(j, images[i])
                assert value < 0, (i, j, x, value)
                largest = value if largest is None else max(largest, value)
                trials[i, j] += 1
    assert all(trials[i, j] == trials[j, i] for i in LENGTH for j in LENGTH)
    assert sum(trials.values()) == 119359 and largest == -2
    print("Checked", sum(trials.values()), "pairs, maximum score", largest)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    check()
