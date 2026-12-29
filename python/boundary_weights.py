"""Check integral transition inequalities without an optimizer. See boundary.md.

The optional kinds60.txt argument also tests equality for the specified
families and all their possible starts at each labelled suffix.
"""

from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import ceil
from pathlib import Path
from sys import argv

from boundary import B, BOBS, P, PLAINS
from check_fields import components
from check_kinds import read_kinds
from check_parts import BELLS, EVEN


# Generators for compressing each table, one distinguished course head,
# expected group order, number of distinguished courses, integral bound.
TABLES = {
    13: (("2347156", "1254376"), "1237465", 168, 24, 32),
    14: (("2347156", "1375642"), "1475236", 21, 3, 8),
    33: (("2314675", "1674523"), "1234756", 12, 12, 12),
}


def group(generators):
    g = [str.maketrans(BELLS, s) for s in generators]
    orbit, todo = {BELLS}, [BELLS]
    while todo:
        r = todo.pop()
        for t in g:
            w = r.translate(t)
            if w not in orbit:
                assert w in EVEN
                orbit.add(w)
                todo.append(w)
    return [str.maketrans(BELLS, s) for s in sorted(orbit)]


def read_tables():
    tables = {}
    path = (Path(__file__).resolve().parents[1] / 'data' / "boundary-weights.txt")
    for line in path.read_text(encoding="ascii").splitlines():
        if line.startswith("kind "):
            k, norm, reward = map(int, line.split()[1:])
            assert k not in tables and norm > 0 and reward > 0
            weights = {}
            tables[k] = norm, reward, weights
        else:
            r, g, v = line.split()
            assert r in EVEN and r not in weights
            weights[r] = int(g), int(v)
    assert tables.keys() == TABLES.keys()
    return tables


def check(k, table, reference=None):
    generators, head, order, size, bound = TABLES[k]
    norm, reward, weights = table
    action = group(generators)
    assert len(action) == order
    # Expand the coefficient tables by even relabelling. The covers are arbitrary.
    scores, potential = {}, {}
    for (r, (g, v)), transform in product(weights.items(), action):
        w = r.translate(transform)
        assert scores.setdefault(w, g) == g
        assert potential.setdefault(w, v) == v
    assert scores.keys() == EVEN and max(map(abs, scores.values())) == norm
    assert all(sum(scores[r] for r in c) == 0 for c in PLAINS + BOBS)
    first = next(c for c in PLAINS if head in c)
    distinguished = {r.translate(t) for t in action for r in first}
    assert len(distinguished) == 7*size
    assert all(P[r] in distinguished for r in distinguished)

    # Every six must pay at least its minimum over the six possible arcs.
    costs = defaultdict(list)
    for r, step in product(EVEN, (P, B)):
        value = scores[r] + potential[r] - potential[step[r]]
        if step is P and r in distinguished:
            value += reward
        costs[r[3:]].append(value)
    assert len(costs) == 840 and all(len(v) == 6 for v in costs.values())
    floor = sum(min(v) for v in costs.values()) - len(distinguished)*reward
    assert ceil(Fraction(size*reward, norm)) == bound

    if reference is not None:
        groups = list(components(reference))
        allowed = reference | set().union(*(d for g in groups for d in g))
        assert len(allowed) == {13: 840, 14: 840, 33: 984}[k]
        assert sum(scores[r] for r in reference) == floor
        # Any start set supported here has this score, irrespective of counts.
        by_suffix = {r[3:]: scores[r] for r in reference}
        assert all(scores[r] == by_suffix[r[3:]] for r in allowed)
        assert distinguished <= reference and all(B[r] not in allowed for r in distinguished)
    print(f"Kind {k:2}   {size:2} courses   floor {floor:13}   reward {reward:12}"
          f"   max |g| {norm:12}   integral bound {bound}")
    return floor, scores, distinguished


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks")
    refs = {}
    if len(argv) > 1:
        refs = {k: s for (k, *_), s, _ in read_kinds(argv[1]) if k in TABLES}
        assert refs.keys() == TABLES.keys()
    for kind, coefficients in read_tables().items():
        check(kind, coefficients, refs.get(kind))
