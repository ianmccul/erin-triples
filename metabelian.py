"""Check the obstruction for a right shift in a metabelian group.

No input file or group-theory packages are needed. See group-counters.md.
"""
from collections import Counter
from itertools import combinations, permutations, product

BELLS = range(1, 7)
ZERO = (0,) * 5
T = 1


def moved(word, power=1):
    return tuple(a + ((a-1) % 3 + power) % 3 - (a-1) % 3 for a in word)


def bracket(a, b, c):
    """[g^j(abc)] = t^(-j) [abc] t^j, where abc is the least rotation by g."""
    x = a, b, c
    base = min(moved(x, i) for i in range(3))
    num = 100*base[0] + 10*base[1] + base[2]
    if num in (123, 456):
        return (T,)
    if num in (132, 465):
        return (-T,)
    j = next(i for i in (0, 1, -1) if moved(base, i) == x)
    return (-j, num, j) if j else (num,)


def relators():
    """Products around triangles and squares, with t^3 included."""
    yield (T, T, T)
    for a, b, c in permutations(BELLS, 3):
        yield bracket(a,b,c) + bracket(b,c,a) + bracket(c,a,b)
    for a, b, c, d in permutations(BELLS, 4):
        yield bracket(a,b,c) + bracket(c,d,b) + bracket(c,d,a) + bracket(a,b,d)


def plus(x, y):
    return tuple(i+j for i,j in zip(x,y))


def weights():
    def rep(pair):
        return min(moved(pair, j) for j in range(3))

    def pair(a, b):
        u, v = rep((a,b)), rep((b,a))
        return tuple((p == u)-(p == v) for p in basis)

    basis = sorted({min(rep(p), rep(p[::-1])) for p in combinations(BELLS, 2)})
    assert basis == [(1,2), (1,4), (1,5), (1,6), (4,5)]
    w = {T: ZERO}
    for a, b, c in permutations(BELLS, 3):
        v = plus(pair(c,a), pair(c,b))
        x = next((i for i in bracket(a,b,c) if i > T), T)
        assert w.setdefault(x, v) == v
    return w


def reduce(rows, period=0, target=None):
    """Integer elimination with a checkable record of elementary row operations.

    Columns 0 through period-1 have order three. Use the integer
    Euclidean algorithm on each remaining column. A swap and a row
    subtraction only ever produce integer combinations of input rows.
    """
    basis = {}
    source = {}
    steps = []
    for j, row in enumerate(rows):
        v = {i: (x+1) % 3 - 1 if i < period else x
             for i,x in row.items() if (x % 3 if i < period else x)}
        at = ~j
        while v:
            i = max(v)
            if i not in basis:
                basis[i], source[i] = v, at
                break
            if abs(v[i]) < abs(basis[i][i]):
                v, basis[i] = basis[i], v
                at, source[i] = source[i], at
            a, b = v[i], basis[i][i]
            q = (2*a+b)//(2*b)  # nearest integer to a/b
            assert q and abs(a-q*b) < abs(b)
            steps.append((at, source[i], q))
            at = len(steps)-1
            for k, t in basis[i].items():
                y = v.get(k, 0) - q*t
                if k < period:
                    y = (y+1) % 3 - 1
                if y:
                    v[k] = y
                else:
                    v.pop(k, None)
        if target in basis:
            # Expand the derivation and check it against the original rows.
            coeff = Counter({source[target]: 1})
            for i in reversed(range(len(steps))):
                m = coeff.pop(i, 0)
                if m:
                    a, b, q = steps[i]
                    coeff[a] += m
                    coeff[b] -= m*q
            total = Counter()
            for j, m in coeff.items():
                assert j < 0
                for i, value in rows[~j].items():
                    total[i] += m*value
            assert total[target] % 3
            assert all(i == target or (not value if i >= period else not value % 3)
                       for i, value in total.items())
            return sum(bool(m) for m in coeff.values())
    assert target is None
    return basis


def check_abelianization(rels, w):
    eqs = []
    for r in rels:
        v = Counter()
        for i in r:
            v[abs(i)] += 1 if i > 0 else -1
        assert all(sum(v[x]*w[x][k] for x in v) == 0 for k in range(5))
        eqs.append({i: c for i,c in v.items() if c})
    base = reduce(eqs)
    assert len(w) == 37 and len(base) == 32
    assert all(abs(base[i][i]) == 1 for i in base)
    assert len(reduce([{j: a for j,a in enumerate(t) if a} for t in w.values()])) == 5
    print("Abelianization has rank 5 and no torsion")


def translated_rows(rels, w):
    """Trace each closed walk that fits inside the 131 chosen vertices."""
    def size(v):
        return sum(map(abs, v)), sum(i*i for i in v)

    vertices = {v for v in product(range(-2, 3), repeat=5)
                if not sum(v) % 2 and size(v)[1] <= 4}
    assert len(vertices) == 131

    def key(edge):
        x, v = edge
        a, b = size(v)
        c, d = size(plus(v, w[x]))
        return x != T, max(a,c), max(b,d), x, v

    edges = sorted(((x, v) for x in w for v in vertices if plus(v,w[x]) in vertices),
                   key=key)
    assert edges[0] == (T, ZERO)
    ind = {e: i for i,e in enumerate(edges)}
    rows = set()
    for word in rels:
        for start in vertices:
            v = start
            values = Counter()
            for i in word:
                # The only inverses here are powers of t, of weight zero.
                assert i > 0 or i == -T
                end = plus(v, w[abs(i)])
                if end not in vertices:
                    break
                values[ind[abs(i), v]] += 1 if i > 0 else -1
                v = end
            else:
                assert v == start
                row = tuple(sorted((i,t) for i,t in values.items() if t))
                if row:
                    rows.add(row)
    return len(vertices), len(edges), [dict(r) for r in sorted(
        rows, key=lambda r: (r[-1][0], len(r), r))]


def main():
    rels, w = list(relators()), weights()
    check_abelianization(rels, w)
    m, n, rows = translated_rows(rels, w)
    print(m, "vertices,", n, "edges,", len(rows), "distinct walks by edge counts")
    count = reduce(rows, period=m, target=0)
    print("Verified integer combination of", count, "rows giving t or its inverse")


if __name__ == "__main__":
    main()
