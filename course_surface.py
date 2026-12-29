"""The surface of the 360 plain courses. See course-surface.md.

The geometric tests use no examples. Optionally supply kinds60.txt.
"""
from collections import Counter, deque
from sys import argv

from boundary import B, D, JOINTS, P, PLAINS, PREV, ordered_cycles
from check_kinds import read_kinds
from check_parts import BELLS, EVEN
from heptagon import F, STEPS, T

COURSE = {r: v for v, c in enumerate(PLAINS) for r in c}
JOINT = {r: j for j, c in enumerate(JOINTS) for r in c}
THIRD = {r: P[P[P[r]]] for r in EVEN}
SUFFIX_JOINT = {r: JOINT[THIRD[r]] for r in EVEN}
EDGE = {r: (COURSE[r], COURSE[F[r]]) for r in EVEN}
OTHER = {r: P[F[r]] for r in EVEN}
WHITE = ordered_cycles(OTHER, 3)
LINES = ordered_cycles(F, 7)


def from_sixes():
    by_suffix = {}
    for r in sorted(EVEN):
        by_suffix.setdefault(r[3:], set()).add(COURSE[r])
    assert len(by_suffix) == 840
    adj = [set() for _ in PLAINS]
    for t in by_suffix.values():
        assert len(t) == 3
        for v in t:
            adj[v].update(t-{v})
    return by_suffix, adj


SIXES, ADJ = from_sixes()


def link(v):
    """Neighbour order. Minus, plus at each joint, joints taken two at a time."""
    c = PLAINS[v]
    return [COURSE[r] for k in range(7) for x in [c[2*k % 7]]
            for r in (D[D[x]], D[x])]


def distances(v):
    d = [-1]*360
    d[v] = 0
    pending = deque([v])
    while pending:
        i = pending.popleft()
        for j in ADJ[i]:
            if d[j] < 0:
                d[j] = d[i]+1
                pending.append(j)
    assert Counter(d) == {0: 1, 1: 14, 2: 98, 3: 196, 4: 51}
    return d


def degrees(v):
    far = {u for u, d in enumerate(distances(v)) if d == 4}
    return {u: len(ADJ[u] & far) for u in far}


def partner(v):
    """Use only shared sixes to choose seven vertices, then orient the edges."""
    counts = degrees(v)
    assert Counter(counts.values()) == {0: 2, 2: 21, 4: 7, 6: 14, 8: 7}
    outer = {u for u in counts if counts[u] == 4}
    assert all(len(ADJ[u] & outer) == 2 for u in outer)
    edges = {r for u in outer for r in PLAINS[u] if EDGE[r][1] in outer}
    assert len(edges) == 7 and {F[r] for r in edges} == edges
    assert {COURSE[r] for r in edges} == outer
    return frozenset(edges)


def geometry():
    assert len(set(map(frozenset, EDGE.values()))) == 2520
    assert len(SIXES) == len(WHITE) == len(JOINTS) == 840
    assert len(LINES) == 360 and all(len({COURSE[r] for r in c}) == 7 for c in LINES)
    for r in EVEN:
        assert EDGE[r] == (COURSE[r], COURSE[D[D[r]]])
        assert {COURSE[r], COURSE[D[r]], COURSE[D[D[r]]]} == SIXES[P[THIRD[r]][3:]]
        assert OTHER[r] == P[P[D[D[r]]]]
        # The three rows of the six correspond to the same joint.
        assert all(SUFFIX_JOINT[u] == JOINT[r] for x in JOINTS[JOINT[r]]
                   for u in (P[THIRD[x]],))
    faces = set()
    for group in (JOINTS, WHITE):
        for c in group:
            tri = frozenset(COURSE[r] for r in c)
            assert len(tri) == 3 and tri not in faces
            faces.add(tri)
            assert {EDGE[r][1] for r in c} == tri
    assert {frozenset(q) for q in SIXES.values()} <= faces
    for v in range(360):
        around = link(v)
        assert len(around) == 14 and set(around) == ADJ[v]
        for i, u in enumerate(around):
            assert ADJ[u] & ADJ[v] == {around[i-1], around[(i+1) % 14]}
            assert frozenset((u, v, around[i-1])) in faces
        for r in PLAINS[v]:
            # The incoming and outgoing forbidden edges are opposite.
            out = around.index(COURSE[F[r]])
            before = D[PREV[r]]
            assert F[before] == r and around[(out+7) % 14] == COURSE[before]
            # The shared six of the marked face lies halfway along the
            # arc of the link from the incoming to the outgoing neighbour.
            assert around[(out-4) % 14] == COURSE[D[D[THIRD[r]]]]
            assert around[(out-3) % 14] == COURSE[D[THIRD[r]]]
    print("360 vertices, 2520 edges, 1680 triangles, 360 straight heptagons.")
    partners = [partner(v) for v in range(360)]
    assert set(partners) == set(map(frozenset, LINES))
    for v in range(360):
        assert partners[v] == {T[r] for r in PLAINS[v]}
        d, h = distances(v), degrees(v)
        for k, change in STEPS.items():
            stats = {(d[COURSE[change[r]]], h.get(COURSE[change[r]])) for r in PLAINS[v]}
            assert stats == { {3: (4, 4), 5: (3, None), 6: (4, 6)}[k] }
    print("All 360 partners recovered from distances and degrees. Only step three fits.")
    print("The partner at rounds, in straight order")
    x = T[BELLS]
    for _ in range(7):
        print(x, min(PLAINS[COURSE[x]]))
        x = F[x]


def inspect(path):
    from heptagon import single_courses
    from local_sign import exponent
    swap = {partner(v): v for v in range(360)}
    count = 0
    for (_, *_), starts, _ in read_kinds(path):
        assert Counter(SUFFIX_JOINT[r] for r in starts) == Counter(range(840))
        chosen = {COURSE[min(c)] for c in single_courses(starts)}
        score = sum(r in starts and F[r] in starts
                    for c, v in swap.items() if v in chosen for r in c)
        assert score % 2 == exponent(starts)
        count += 1
    print("The geometric count agrees with parity on", count, "examples.")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    geometry()
    if len(argv) > 1:
        inspect(argv[1])
