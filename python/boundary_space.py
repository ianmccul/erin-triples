"""Exact binary linear algebra for the Erin mark formula. See boundary.md.

Usage: python3 -B boundary_space.py [path/to/kinds60.txt]
The input is needed only for the final test on known covers.
"""

from collections import Counter, defaultdict
from sys import argv

from boundary import B, BOBS, D_ORDER, JOINTS, PLAINS, POS, PREV, P_ORDER, P, marks, quadratic
from check_kinds import TR, count, read_kinds
from check_parts import BELLS, EVEN
from local_sign import bob_complete, forced_plain

N = len(P_ORDER)


def indices(word):
    while word:
        bit = word & -word
        yield bit.bit_length() - 1
        word ^= bit


def mask(rows):
    return sum(1 << POS[r] for r in rows)


def rows(word):
    return {P_ORDER[i] for i in indices(word)}


def combine(word, vectors):
    result = 0
    for i in indices(word):
        result ^= vectors[i]
    return result


def insert(pivots, word):
    while word:
        j = word.bit_length() - 1
        if j not in pivots:
            pivots[j] = word
            return
        word ^= pivots[j]


def basis(vectors):
    pivots = {}
    for v in vectors:
        insert(pivots, v)
    return pivots


def reduce_by(v, pivots):
    for j in sorted(pivots, reverse=True):
        if (v >> j) & 1:
            v ^= pivots[j]
    return v


def solve(pivots, seed):
    """Back substitution with arbitrary initial values on the free columns."""
    for i in sorted(pivots):
        if (seed & pivots[i]).bit_count() % 2:
            seed ^= 1 << i
    return seed


def kernel(eq, size):
    pivots = basis(eq)
    return [solve(pivots, 1 << i) for i in range(size) if i not in pivots]


def span(generators):
    v = [0]
    for g in generators:
        v += [g ^ x for x in v]
    return v


COURSE = {r: i for i, c in enumerate(PLAINS) for r in c}
SUFFIX = defaultdict(list)
for r in P_ORDER:
    SUFFIX[r[3:]].append(r)
assert len(SUFFIX) == 840 and all(len({COURSE[r] for r in s}) == len(s) == 3
                                  for s in SUFFIX.values())
SIX = [mask(s) for s in SUFFIX.values()]
PLAIN = [mask(c) for c in PLAINS]
JOINT = [mask(c) for c in JOINTS]
# Column and row masks for the map X -> U, with U[r] = X[r] + X[P r].
BOUNDARY = [(1 << i) | (1 << POS[PREV[r]]) for i, r in enumerate(P_ORDER)]
EDGE = [(1 << i) | (1 << POS[P[r]]) for i, r in enumerate(P_ORDER)]
AT_COURSE = [sum(1 << COURSE[r] for r in s) for s in SUFFIX.values()]
COURSE_KERNEL = kernel(AT_COURSE, len(PLAINS))


def recover(marked):
    """Return the unique balanced set of starts, or None. Matchings are a separate test."""
    u = mask(marked)
    if any((u & v).bit_count() % 2 for v in PLAIN + JOINT):
        return None
    x = 0
    for c in PLAINS:
        selected = 0
        for r in c:
            x |= selected << POS[r]
            selected ^= int(r in marked)
        assert not selected
    # Bit 0 is the right hand side. Other bits indicate course heads.
    eq = basis((v << 1) | (1 ^ ((s & x).bit_count() & 1))
               for s, v in zip(SIX, AT_COURSE))
    if 0 in eq:
        return None
    heads = solve(eq, 1) >> 1
    answer = None
    for change in span(COURSE_KERNEL):
        y = x ^ combine(change ^ heads, PLAIN)
        if any((y & v).bit_count() != 1 for v in SIX):
            continue
        if any((y & v).bit_count() != (y & target).bit_count()
               for v, target in zip(JOINT, TARGET)):
            continue
        assert answer is None
        answer = rows(y)
        assert marks(answer) == marked
    return answer


TARGET = [mask(P[r] for r in c) for c in JOINTS]


def check_unique():
    """Rule out all 255 possible nonempty symmetric differences of two reconstructions."""
    assert len(COURSE_KERNEL) == 8
    tally = Counter()
    for change in span(COURSE_KERNEL)[1:]:
        z = combine(change, PLAIN)
        tally[change.bit_count()] += 1
        # On the courses not flipped, the common choices must balance separately.
        # On a suffix with two flipped rows the third must be absent.
        pivots = {}
        for s in SIX:
            assert (s & z).bit_count() in (0, 2)
            insert(pivots, ((s & ~z) << 1) | int(not (s & z)))
        for j, t in zip(JOINT, TARGET):
            insert(pivots, ((j ^ t) & ~z) << 1)
        assert pivots.get(0) == 1  # 0 = 1
    assert tally == {168: 120, 192: 135}
    print("All possible ambiguities contradict balance.", dict(tally))


def before(order):
    earlier = [0]*N
    seen = 0
    for r in order:
        earlier[POS[r]] = seen
        seen |= 1 << POS[r]
    return earlier


# A pair contributes once if its order is reversed. The diagonal accounts
# for the polar form of half the weight, on even-weight vectors.
POLAR = [x ^ y ^ (1 << i) for i, (x, y) in enumerate(zip(before(P_ORDER), before(D_ORDER)))]


def polar(v):
    return combine(v, POLAR)


def split_form(generators):
    """Split off planes with mutual pairing one. Return the rank and Arf invariant."""
    todo = [(v, polar(v), quadratic(rows(v))) for v in generators]
    rank, arf = 0, 0
    while todo:
        x, dx, qx = todo.pop()
        j = next((i for i, (y, _, _) in enumerate(todo) if (dx & y).bit_count() & 1), None)
        if j is None:
            assert qx == quadratic(rows(x)) == 0
            continue
        y, dy, qy = todo.pop(j)
        assert qx == quadratic(rows(x)) and qy == quadratic(rows(y))
        assert quadratic(rows(x ^ y)) == qx ^ qy ^ 1
        rank += 2
        arf ^= qx & qy
        rest = []
        for v, dv, qv in todo:
            a = (v & dy).bit_count() & 1
            b = (v & dx).bit_count() & 1
            if a:
                v ^= x
                dv ^= dx
                qv ^= qx ^ b
            if b:
                v ^= y
                dv ^= dy
                qv ^= qy
            rest.append((v, dv, qv))
        todo = rest
    return rank, arf


def check_spaces():
    graph_eq = PLAIN + JOINT
    all_marks = kernel(graph_eq, N)
    assert len(all_marks) == 1321
    faces = [mask(marks(set(c))) for c in BOBS]
    face_basis = basis(faces)
    assert len(face_basis) == 503
    eq = basis(graph_eq)
    for f in faces:
        assert f.bit_count() == 10 and quadratic(rows(f)) == 0
        assert all((f & e).bit_count() % 2 == 0 for e in graph_eq)
        assert reduce_by(polar(f), eq) == 0
    # The all-ones vector satisfies the affine suffix and joint equations
    # modulo two and maps to zero. Hence their mark image is a vector space.
    starts = kernel(SIX + [j ^ t for j, t in zip(JOINT, TARGET)], N)
    linear_marks = basis(combine(x, BOUNDARY) for x in starts)
    assert len(starts) == 931 and len(linear_marks) == 923
    for name, vectors, dim, rank in (("All even incidences", all_marks, 818, 818),
                                     ("With suffix equations", linear_marks.values(), 734, 650)):
        reduced = basis(reduce_by(x, face_basis) for x in vectors)
        assert len(reduced) == dim
        assert split_form(reduced.values()) == (rank, 0)
        print(name, "dimension", len(vectors), "modulo bob cycles", dim,
              "polar rank", rank, "Arf invariant 0")
    return linear_marks


def fixed_classes(perm, start_basis, orbits):
    """Solve (1+g)x in the span of whole orbits, directly on starting rows."""
    tr = str.maketrans(BELLS, perm)

    def act(r):
        if perm not in EVEN:
            a, b, c, d, e, f, g = r
            r = a + c + b + e + d + g + f  # Last row of the six
        return r.translate(tr)

    assert all(act(act(r)) == r for r in P_ORDER)
    for step in (P, B):
        if perm in EVEN:
            assert all(act(step[r]) == step[act(r)] for r in P_ORDER)
        else:
            assert all(step[act(step[r])] == act(r) for r in P_ORDER)

    move = [(1 << i) ^ (1 << POS[act(r)]) for i, r in enumerate(P_ORDER)]
    # Each column is (1+g)x for one basis vector, reduced modulo the orbits.
    eq = [0]*N
    for i, x in enumerate(start_basis):
        for j in indices(reduce_by(combine(x, move), orbits)):
            eq[j] |= 1 << i
    fixed = [combine(v, start_basis) for v in kernel(eq, len(start_basis))]
    reps = list(basis(reduce_by(x, orbits) for x in fixed).values())
    assert all(reduce_by(combine(v, move), orbits) == 0 for v in reps)
    return len(fixed), [combine(v, BOUNDARY) for v in reps]


def check_symmetry():
    """Test every conjugacy type of involution, including the negative control."""
    orbits = basis(PLAIN + [mask(c) for c in BOBS])
    starts = kernel(SIX + [j ^ t for j, t in zip(JOINT, TARGET)], N)
    assert len(orbits) == 863 and len(starts) == 931
    assert len(basis(reduce_by(x, orbits) for x in starts)) == 734
    for perm, size, dim, rank in (("2143567", 565, 368, 0),
                                  ("2134567", 567, 370, 0),
                                  ("2143657", 569, 372, 2)):
        raw, reps = fixed_classes(perm, starts, orbits)
        assert raw == size and len(reps) == dim
        q = [quadratic(rows(u)) for u in reps]
        pairing = [sum(((polar_u & v).bit_count() & 1) << j for j, v in enumerate(reps))
                   for polar_u in map(polar, reps)]
        assert len(basis(pairing)) == rank
        if rank == 0:
            assert not any(q)
        else:
            # A formal solution of the linear equations need not be a cover.
            # Here there is even a radical vector with nonzero quadratic value.
            assert any(quadratic(rows(combine(v, reps))) for v in kernel(pairing, dim))
        print(perm, "fixed before quotient", raw, "after quotient", dim,
              "polar rank", rank, "quadratic form vanishes", not any(q) and rank == 0)


def check_examples(path, linear_marks):
    pivots = {}
    origin = None
    seen = set()
    for (kind, n, *_), s, _ in read_kinds(path):
        assert kind not in seen
        seen.add(kind)
        u = marks(s)
        assert recover(u) == s and quadratic(u) == n % 2
        if kind == 14:
            exact = sum(all(r.translate(g) in s for r in s) for g in TR)
            assert n % 2 and exact == 21
            print("Kind 14 attains the bound of 21 even relabellings.")
        if kind not in (6, 12, 25):
            continue
        assert not forced_plain(s) and count(bob_complete(s)) % 2 == 0
        if origin is None:
            origin = mask(u)
        for g in TR:
            insert(pivots, origin ^ mask(r.translate(g) for r in u))
        assert len(pivots) == {6: 809, 12: 879, 25: 923}[kind]
        print("Affine dimension through kind", kind, len(pivots))
    assert seen == set(range(1, 61))
    assert len(pivots) == len(linear_marks)
    assert all(reduce_by(v, linear_marks) == 0 for v in pivots.values())
    print("All 60 reconstructed. The three families span the entire linear mark space.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks")
    check_unique()
    space = check_spaces()
    check_symmetry()
    if len(argv) > 1:
        check_examples(argv[1], space)
