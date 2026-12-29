"""Four-start tests for orbit classes. See orbit-rectangles.md.

Python 3.10+, assertions enabled. Only the optional cover searches need
python-sat. The zero case needs no catalogue.
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
from time import monotonic

from boundary import B, BOBS, D, JOINTS, P, PLAINS, PREV, P_ORDER, marks, quadratic
from boundary_space import N, POS, SIX, basis, combine, indices, insert, mask, reduce_by, span
from check_kinds import BACK, TR
from check_parts import BELLS, EVEN
from orbit_classes import F, H, Y, block, colouring, cover_clauses

TRIPLES = tuple(''.join(t) for t in combinations(BELLS, 3))
PAIRS = ('13', '24', '67')


def walk(p, b, n):
    r = BELLS
    circuit = []
    for _ in range(n):
        circuit.append(r)
        for _ in range(p):
            r = P[r]
        circuit.append(r)
        for _ in range(b):
            r = B[r]
    assert r == BELLS and len(set(circuit)) == 2*n
    return tuple(circuit)


SQUARE = walk(5, 2, 2)
HEXAGON = walk(4, 1, 3)


def translate(seq, tr):
    return tuple(r.translate(tr) for r in seq)


def rectangles():
    """Independently enumerate all 4-cycles in the simple bipartite graph."""
    edges = {(H[r], F[r]): r for r in EVEN}
    assert len(edges) == N
    common = defaultdict(list)
    for l, c in enumerate(BOBS, 361):
        for i, j in combinations(sorted(H[r] for r in c), 2):
            common[i, j].append(l)
    direct = {mask((edges[i, a], edges[i, b], edges[j, b], edges[j, a]))
              for (i, j), group in common.items() for a, b in combinations(group, 2)}
    cycles = {mask(translate(SQUARE, t)): translate(SQUARE, t) for t in TR}
    assert len(cycles) == 1260 and direct == cycles.keys()
    assert Counter(r for c in cycles.values() for r in c) == {r: 2 for r in EVEN}
    assert all(mask(BACK[r] for r in c) in direct for c in cycles.values())
    return list(cycles.values())


def triple(r, places):
    return ''.join(sorted(r[int(j)-1] for j in places))


def vector(r, positions):
    return sum(1 << TRIPLES.index(triple(r, c)) for c in positions)


Z = {r: vector(r, ('236', '237')) for r in P_ORDER}
FLOW = {r: vector(r, ('156', '236')) for r in P_ORDER}
DUAL = {r: vector(r, ('147', '156', '236', '237')) for r in P_ORDER}


def xor_rows(rows, table):
    a = 0
    for r in rows:
        a ^= table[r]
    return a


def dual(starts):
    return xor_rows(starts, DUAL)


def transversals():
    """35 columns indexed by triples, one test per matching of three pairs."""
    values = {}
    for tr in TR:
        c = translate(HEXAGON, tr)
        pairing = tuple(sorted(''.join(sorted(p)) for p in translate(PAIRS, tr)))
        z = xor_rows(c, Z)
        assert values.setdefault(pairing, z) == z
    assert len(values) == 105
    for pairing, z in values.items():
        assert z == sum(1 << j for j, t in enumerate(TRIPLES)
                        if all(len(set(p) & set(t)) == 1 for p in pairing))
    assert len(basis(values.values())) == 14
    return {t: sum(1 << i for i, a in enumerate(sorted(values)) if values[a] >> j & 1)
            for j, t in enumerate(TRIPLES)}


def independent(columns):
    pivots = {}
    for label, word in columns.items():
        if reduce_by(word, pivots):
            insert(pivots, word)
            yield label


def cosets(columns):
    """All 2^14 classes, using shortest expressions, then orbits under A7."""
    choices = {0: ()}
    for t, a in columns.items():
        for b, expr in list(choices.items()):
            if b ^ a not in choices or len(choices[b ^ a]) > len(expr)+1:
                choices[b ^ a] = expr+(t,)
    assert len(choices) == 2**14
    actions = [{t: columns[''.join(sorted(t.translate(tr)))] for t in columns} for tr in TR]
    todo = set(choices)
    representatives = []
    while todo:
        z = min(todo, key=lambda x: (len(choices[x]), x))
        expr = choices[z]
        images = {xor_rows(expr, perm) for perm in actions}
        assert z in images <= todo
        todo -= images
        representatives.append(expr)
    assert len(representatives) == 31 and representatives[0] == ()
    return representatives


def pivot_add(pivots, v, label):
    """Column reduction, retaining an expression for each dependency."""
    while v:
        i = v.bit_length()-1
        if i not in pivots:
            pivots[i] = v, label
            return None
        a, b = pivots[i]
        v ^= a
        label ^= b
    return label


def check_lifts(circuits, vectors):
    """A is the signed circuit matrix. Compute the two successive obstructions."""
    cols = [0]*N
    data = []
    for j, c in enumerate(circuits):
        data.append((mask(c[::2]), mask(c[1::2])))
        for r in c:
            cols[POS[r]] |= 1 << j
    pivots = {}
    for i, v in enumerate(cols):
        pivot_add(pivots, v, 1 << i)
    assert len(pivots) == 1643

    def divided(column, divisor):
        assert all(x % divisor == 0 for x in column)
        return sum(((x//divisor) % 2) << j for j, x in enumerate(column))

    def signed(x):
        return [(a & x).bit_count() - (b & x).bit_count() for a, b in data]

    second = [signed(v) for v in vectors]
    lifts = []
    for i, z in enumerate(second):
        dependency = pivot_add(pivots, divided(z, 2), 1 << (N+i))
        if dependency is not None:
            # 2A times 0/1 corrections plus an integer sum of the AZ_i.
            v = [2*a for a in signed(dependency & ((1 << N)-1))]
            for j in indices(dependency >> N):
                v = [a+b for a, b in zip(v, second[j])]
            lifts.append(divided(v, 4))
    assert len(pivots) == 1649 and len(lifts) == 8
    for v in lifts:
        assert pivot_add(pivots, v, 0) is None
    assert len(pivots) == 1657
    print("Independent columns modulo 2 and after divisions by 2 and 4:", 1643, 6, 8)


def check_algebra():
    rect = rectangles()
    signed = [tuple(x for r in c for x in (r, P[r])) for c in JOINTS]
    a = list(map(mask, rect))
    b = list(map(mask, signed))
    faces = list(map(mask, PLAINS+BOBS))
    assert len(basis(faces)) == 863
    assert len(basis(a)) == 1259 and len(basis(a+b)) == 1643
    assert len(basis(b+SIX)) == 1589 and len(basis(a+b+SIX)) == 2309
    assert all(not xor_rows(c, Z) for c in rect+signed)
    columns = transversals()
    vectors = [mask(r for r in P_ORDER if Z[r] >> j & 1) for j in range(35)]
    assert len(basis(faces+vectors)) == N-1643
    assert len(basis(a+b+list(map(mask, [translate(HEXAGON, tr) for tr in TR])))) == 1657
    print("Rectangles", len(a), "kernel", N-1643, "orbit span", 863, "extra", 14)
    for r in P_ORDER:
        assert FLOW[r] ^ FLOW[PREV[r]] == DUAL[r]
        assert Z[P[D[r]]] == FLOW[D[r]] ^ Z[r] ^ FLOW[r]
    for j, v in enumerate(vectors):
        s = {P_ORDER[i] for i in indices(v)}
        assert dual(s) == 0 and quadratic(marks(s)) == 0
    # The dual observables have full rank even on differences satisfying
    # the binary suffix equations. Their span is the transversal code.
    tags = [mask(r for r in P_ORDER if DUAL[r] >> j & 1) for j in range(35)]
    assert len(basis(b+SIX+tags)) == 1589+14
    assert len(basis(a+b+tags)) == 1643
    balance = basis(b+SIX)
    for t, tag in zip(TRIPLES, tags):
        # The 134 count on a full cover. Check the affine offset as well.
        h = mask(r for r in P_ORDER if triple(r, '134') == t)
        assert not (tag ^ h).bit_count() % 2
        assert not reduce_by(tag ^ h, balance)
    code = span(basis(xor_rows(translate(HEXAGON, t), Z) for t in TR).values())
    weights = Counter(x.bit_count() for x in code)
    for x in code:
        if x.bit_count() == 28:
            lines = [t for j, t in enumerate(TRIPLES) if not x >> j & 1]
            assert len({p for t in lines for p in combinations(t, 2)}) == 21
    assert weights == {0: 1, 8: 105, 12: 630, 14: 2640, 16: 4235, 18: 3360,
                       20: 3388, 22: 1680, 24: 315, 28: 30}
    print("Weights of 35-bit test", dict(sorted(weights.items())))
    check_lifts(rect+signed, [vectors[TRIPLES.index(t)] for t in independent(columns)])
    tests = cosets(columns)
    print("Cosets under even relabelling", len(tests))
    return tests


def example():
    """Build the disjoint union of 60 plain courses and 84 bob orbits."""
    gen = [str.maketrans(BELLS, g) for g in ('1365472', '2164537')]
    group = [BELLS]
    for g in group:
        for t in gen:
            if g.translate(t) not in group:
                group.append(g.translate(t))
    assert len(group) == 20
    maps = [str.maketrans(BELLS, g) for g in group]
    p = {H[r.translate(t)] for t in maps for r in ('1235647', '1236457', '1245367')}
    b = {F[r.translate(t)] for t in maps
         for r in ('1234675', '1243576', '1245736', '1256347', '1263754')}
    assert (len(p), len(b)) == (60, 84)
    s = {r for r in EVEN if H[r] in p or F[r] in b}
    assert len({r[3:] for r in s}) == len(s) == 840
    assert all(not set(c) <= s for c in JOINTS)
    return s


def zero_blocks(s):
    images = {frozenset(translate(s, t)) for t in TR}
    assert len(images) == 126
    assert frozenset(BACK[r] for r in s) in images
    through = [colouring(u) for u in images if BELLS in u]
    assert len(set(through)) == len(through) == 42
    return [block(v) for v in sorted(through, key=sorted)]


def xor_clauses(bits, parity):
    for w in range(1 << len(bits)):
        if w.bit_count() % 2 != parity:
            yield [-x if (w >> i) & 1 else x for i, x in enumerate(bits)]


def zero_search(tests, solver, arcs):
    from pysat.solvers import Solver
    clauses = list(cover_clauses(arcs))
    clauses.append([-1])  # normalize the first plain course
    forbidden = zero_blocks(example())
    for i, expr in enumerate(tests):
        t = monotonic()
        out = clauses.copy()
        if not expr:
            out.append([Y[BELLS]])
            out.extend(forbidden)
        z = sum(1 << TRIPLES.index(a) for a in expr)
        for r, y in Y.items():
            out.extend(xor_clauses((y, H[r], F[r]), (Z[r] & z).bit_count() % 2))
        with Solver(name=solver, bootstrap_with=out) as sat:
            if sat.solve() is not False:
                raise RuntimeError((i, expr, sat.get_model()))
        print(i, *expr, 'UNSAT', round(monotonic()-t, 3), flush=True)


def main():
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zero', action='store_true')
    parser.add_argument('--solver', default='cadical195')
    parser.add_argument('--arcs', action='store_true')
    args = parser.parse_args()
    tests = check_algebra()
    print("Images through rounds", len(zero_blocks(example())))
    if args.zero:
        zero_search(tests, args.solver, args.arcs)


if __name__ == '__main__':
    main()
