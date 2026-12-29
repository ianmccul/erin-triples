"""Block parity from double joints, and the affine rule for break positions.

See cube-parity.md. The local enumeration uses no census. With kinds60.txt
also compare the rule with actual permutations. Python 3.10+, no packages.
"""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product
from sys import argv

from boundary import B, D, P, breakable
from check_balances import CUBES, EDGES, ROW
from check_fields import canonical, components, counts, forbidden
from check_kinds import BACK, SRC, count, read_kinds
from check_parts import BELLS, EVEN
from local_sign import OUTSIDE, TRIPLES, alternatives, bob_complete, corner, crossings, tables

# Left and right vertices in K(4,4) minus its diagonal. The colours of
# the three edges at each vertex are listed in order of the other end.
VERTICES = [tuple(j for j, e in enumerate(EDGES) if e[side] == i)
            for side in (0, 1) for i in range(4)]
TRIPLES3 = list(product(range(3), repeat=3))
TYPE = [tuple(t.count(i) for i in range(3)) for t in TRIPLES3]
RAIN = [corner(t) for t in TRIPLES3]
LONE = [next((i for i, x in enumerate(t) if t.count(x) == 1), -1)
        if len(set(t)) == 2 else -1 for t in TRIPLES3]
SIZE = [[sum(a != b for a, b in zip(t, u)) for u in TRIPLES3] for t in TRIPLES3]
INDEX = {v: r for r, v in ROW.items()}


def words(edges):
    return tuple(9*edges[a] + 3*edges[b] + edges[c] for a, b, c in VERTICES)


def colours(w):
    return sum((TRIPLES3[x] for x in w[:4]), ())


def orientation(w):
    return sum(RAIN[a] for a in w) % 2


def doubled(key):
    return [j for j, c in enumerate(key) if 2 in c]


def theta(w, v):
    d = [SIZE[x][y] for x, y in zip(w, v)]
    return abs(d[:4].count(3) - d[4:].count(3)) == 2


# Each square joins two left corners to the complementary two right corners.
FACES = [pair + tuple(4+i for i in range(4) if i not in pair)
         for pair in combinations(range(4), 2)]
DUAL = [tuple(k for k, face in enumerate(FACES) if i in face and j+4 in face)
        for i, j in EDGES]


def face_change(w, v):
    """Recover face potentials and test the cut-free rule in the proof."""
    delta = [(a+1) ^ (b+1) for a, b in zip(colours(w), colours(v))]
    t = {0: 0}
    while len(t) < 6:
        before = len(t)
        for (f, g), z in zip(DUAL, delta):
            if f in t:
                t[g] = z ^ t[f]
            elif g in t:
                t[f] = z ^ t[g]
        assert len(t) > before
    assert all(t[f] ^ t[g] == z for (f, g), z in zip(DUAL, delta))
    p = [(a+1) ^ (b+1) ^ (c+1) for a, b, c in (TRIPLES3[j] for j in w)]
    value = 0
    for f, (i, j, k, l) in enumerate(FACES):
        u = p[i] ^ p[j] ^ p[k] ^ p[l]
        value ^= bool(u and t[f] and u != t[f])
    return value


def solve(rows):
    """A binary linear equation is given by a coefficient mask and its RHS."""
    pivots = {}
    for a, b in rows:
        while a:
            j = a.bit_length()-1
            if j not in pivots:
                pivots[j] = (a, b)
                break
            m, v = pivots[j]
            a ^= m
            b ^= v
        else:
            if b:
                return None
    answer = 0
    for j in sorted(pivots):
        a, b = pivots[j]
        if (answer & a).bit_count() % 2 != b:
            answer |= 1 << j
    return answer


def selector(pairs, positions):
    """Select at most two positions whose parity is the prescribed one."""
    for size in (0, 1, 2):
        for take in combinations(positions, size):
            m = sum(1 << i for i in take)
            if all((a & m).bit_count() % 2 == b for a, b in pairs):
                return take
    raise AssertionError("No sparse rule")


def independent(columns):
    """Return a nonempty set with zero XOR, or the empty set if independent."""
    pivots = {}
    for k, value in enumerate(columns):
        used = 1 << k
        while value:
            pos = value.bit_length()
            if pos not in pivots:
                pivots[pos] = value, used
                break
            m, t = pivots[pos]
            value ^= m
            used ^= t
        else:
            return used
    return 0


def reduce_probes(rule, lists):
    """Remove redundant questions using only single-cube implications."""
    bit, probes = rule
    for local in lists:
        while True:
            labels = sorted(probes.intersection(local))
            redundant = independent([local[r][0] for r in labels])
            if not redundant:
                break
            for j, r in enumerate(labels):
                if redundant >> j & 1:
                    probes.remove(r)
                    bit ^= local[r][1]
    return bit, probes


def rule_size(options, key, stats):
    """Certify all pairs at fixed counts, and every possible star restriction."""
    double = doubled(key)
    sign = [orientation(w) for w in options]
    omitted = [tuple(LONE[w[i]] for i in double) for w in options]
    rows = [(1 + sum(2 << (3*i+a) for i, a in enumerate(z)), b)
            for z, b in zip(omitted, sign)]
    weights = solve(rows)
    assert weights is not None
    assert all((m & weights).bit_count() % 2 == b for m, b in rows)
    pairs = []
    for i, j in combinations(range(len(options)), 2):
        x, y = options[i], options[j]
        d = [SIZE[a][b] for a, b in zip(x, y)]
        mask = sum(1 << k for k, (a, b) in enumerate(zip(omitted[i], omitted[j])) if a != b)
        special = theta(x, y)
        assert face_change(x, y) == sign[i] ^ sign[j]
        assert (sign[i] ^ sign[j] ^ (mask.bit_count() % 2)) == special == (d.count(2) % 2)
        if special:
            assert mask and sorted(d) == [0, 2, 2, 2, 2, 2, 3, 3]
        stats['pairs'] += 1
        stats['theta'] += special
        pairs.append((i, j, mask, special))
    if len(set(omitted)) == 1:
        return 0
    # A star fixes one occurrence of the repeated colour, ruling out
    # that slot for the lone colour. Two stars only restrict further.
    subsets = {(1 << len(options))-1}
    for k in range(len(double)):
        masks = {sum(1 << i for i, z in enumerate(omitted) if z[k] != p)
                 for p in range(3)}
        subsets = {a & m for a in subsets for m in masks if (a & m).bit_count() > 1}
    maximum = 0
    for part in subsets:
        conditioned = [(mask, t) for i, j, mask, t in pairs if part >> i & part >> j & 1]
        cost = len(selector(conditioned, range(len(double))))
        columns = []
        for k in range(len(double)):
            col = sum(((a >> k) & 1) << j for j, (a, _) in enumerate(conditioned))
            if not independent(columns + [col]):
                columns.append(col)
        assert 2*len(columns) + cost <= 6
        stats['restricted', len(columns), cost] += 1
        maximum = max(maximum, cost)
    if maximum == 2:
        assert len(double) == 2 and double[0]+4 == double[1]
    return maximum


def fixed_cube(options, key, rev):
    """At invariant corner counts check existence and the adjusted sign."""
    g = (0, 1, 2, 3) if rev else (1, 0, 3, 2)
    counterpart = [(i+4) % 8 if rev else 4*(i//4)+g[i%4] for i in range(8)]
    perm = (0, 2, 1) if rev else (0, 1, 2)
    if any(key[v] != tuple(key[u][k] for k in perm) for v, u in enumerate(counterpart)):
        return False
    transport = [EDGES.index((b, a) if rev else (g[a], g[b])) for a, b in EDGES]
    signs, fixed = set(), 0
    for w in options:
        a = colours(w)
        other = words(tuple(perm[a[j]] for j in transport))
        assert other in options
        fixed += (w == other)
        differences = sum(w[i] != other[i] for i in doubled(key) if i < counterpart[i])
        signs.add(orientation(w) ^ (differences % 2))
    assert fixed and len(signs) == 1
    return True


def local_check():
    # Label the three positions so that the forbidden pairing is the
    # identity. The omissions are a,b. The matching type depends on
    # b-a mod 3 and the stars are the other positions.
    pos = {0, 1, 2}
    for a, b, c, d in product(pos, repeat=4):
        total = (a != c) + (b != d) + (a == b) + (c == d)
        disjoint = (pos - {a, b}).isdisjoint(pos - {c, d})
        assert total % 2 == (disjoint and (b-a) % 3 != (d-c) % 3)
    by_count = defaultdict(list)
    for a in product(range(3), repeat=12):
        w = words(a)
        by_count[tuple(TYPE[i] for i in w)].append(w)
    assert len(by_count) == 401_674
    stats, sizes = Counter(), Counter()
    for key, options in by_count.items():
        sizes[rule_size(options, key, stats) if len(options) > 1 else 0] += 1
        for rev in (False, True):
            stats['fixed', rev] += fixed_cube(options, key, rev)
    assert sizes == {0: 394_030, 1: 7_620, 2: 24}
    assert (stats['pairs'], stats['theta']) == (195_234, 11_664)
    assert [stats['fixed', v] for v in (False, True)] == [298, 556]
    print("Cube colourings", 3**12, "tables", len(by_count), "by maximum probes", dict(sizes))
    print("Local checks", dict(stats), flush=True)


@cache
def names(c):
    """The joint for each of three colours at each of the eight corners."""
    def entry(v, col):
        def q(edge):
            r = INDEX[c, 3*edge+col]
            return (P[r] if v < 4 else r)[:4]
        name, = {q(e) for e in VERTICES[v]}
        return name
    return tuple(tuple(entry(v, i) for i in range(3)) for v in range(8))


@cache
def fillings(key):
    out = []
    for a in key[:4]:
        out.append(sorted(set(permutations([i for i, n in enumerate(a) for _ in range(n)]))))
    result = []
    for rows in product(*out):
        w = words(sum(rows, ()))
        if all(TYPE[w[i]] == key[i] for i in range(4, 8)):
            result.append(w)
    assert result
    return result


def starts_at(c, w):
    return {INDEX[c, 3*j+k] for j, k in enumerate(colours(w))}


def absolute_terms(s):
    """K+R with the original orders. No test at singleton joints here."""
    out, inc = tables(s)
    total = 0
    for t in TRIPLES:
        total += crossings(Counter((i, b) for (i, d), b in out[t].items()))
        total += sum(corner([tab[i, d] for d in t]) for i in OUTSIDE[t]
                     for tab in (out[t], inc[t]))
    return total % 2


def break_rule(n, z):
    """Return (bit, rows) with block parity = bit XOR parity of Y on rows.

    Only n and the set z of star positions are read. Both may refer to
    any cover. A fictitious reference here need only satisfy the counts
    and contain the prescribed factors on each side separately.
    """
    known = {a for r in z for a in (D[D[r]], B[r])}
    stars = {q: z & SRC[q] for q in SRC}
    assert all(len(stars[q]) in ((0,), (0,), (1, 2), (3,))[n[q]] for q in SRC)
    bit = sum(len(m) == 2 for m in stars.values()) % 2  # M
    reference, probes, lists = set(), set(), []
    for c in range(70):
        key = tuple(tuple(n[q] for q in qs) for qs in names(c))
        choices = []
        need = {r for r in known if ROW[r][0] == c}
        for w in fillings(key):
            s = starts_at(c, w)
            if need <= s:
                choices.append((w, s))
        assert choices
        first, base = choices[0]
        reference |= base
        read = []
        for i in doubled(key):
            q = names(c)[i][key[i].index(2)]
            if len(stars[q]) == 1:
                r, = stars[q]
                read.append((r, r if i < 4 else P[r]))
        def data(s):
            return sum(1 << j for j, (_, a) in enumerate(read) if a in s)
        origin = data(base)
        changes = []
        for w, s in choices:
            diff = origin ^ data(s)
            assert (orientation(first) ^ orientation(w) ^ (diff.bit_count() % 2)) == theta(first, w)
            changes.append((diff, theta(first, w)))
        take = selector(changes, range(len(read)))
        lists.append({r: (sum(((a >> j) & 1) << k for k, (a, _) in enumerate(changes)),
                          (origin >> j) & 1) for j, (r, _) in enumerate(read)})
        # Every pure double contributes its actual Y bit at both ends.
        # They cancel globally. The reference ends need not agree.
        bit ^= origin.bit_count() % 2
        for j in take:
            probes ^= {read[j][0]}
            bit ^= (origin >> j) & 1
    bit, probes = reduce_probes((bit, probes), lists)
    assert counts(reference) == n and len(probes) <= 84
    return bit ^ absolute_terms(reference), probes


def read_rule(rule, y):
    return rule[0] ^ (len(rule[1] & y) % 2)


def omission_positions(n, q, s):
    assert n[q] == 2
    a, = SRC[q] - s
    b, = (r for r in SRC[q] if forbidden(r) not in s)
    return a, b


def triangle(n, q, s, t):
    a, b = omission_positions(n, q, s)
    c, d = omission_positions(n, q, t)
    return ((a != c) + (b != d) + (a == b) + (c == d)) % 2


def by_cube(s):
    ans = [[None]*12 for _ in CUBES]
    for r in s:
        c, i = ROW[r]
        ans[c][i//3] = i%3
    return list(map(words, ans))


def involutions():
    for g in permutations(BELLS):
        h = str.maketrans(BELLS, ''.join(g))
        if ''.join(g).translate(h) != BELLS:
            continue
        size = sum(a != b for a, b in zip(g, BELLS))
        if size in (2, 4):
            yield h, size == 2


def symmetry_check(n, s, parity, stats):
    for g, rev in involutions():
        def image(q):
            return (q[1]+q[0]+q[3]+q[2] if rev else q).translate(g)
        if any(n[q] != n[image(q)] for q in n):
            continue
        if rev:
            # BACK already includes (12). Undo it before applying g.
            swap = str.maketrans('12', '21')
            t = {BACK[r].translate(swap).translate(g) for r in s}
        else:
            t = {r.translate(g) for r in s}
        assert counts(t) == n
        a, b = by_cube(s), by_cube(t)
        exceptional = sum(theta(x, y) for x, y in zip(a, b))
        triangles = sum(triangle(n, q, s, t) for q in n if n[q] == 2)
        assert exceptional % 2 == triangles % 2 == 0
        assert (exceptional//2 + triangles//2) % 2 == parity
        stats[rev, parity] += 1


def data_check(path):
    from product_inclusions import bounds

    stats, queries, known = Counter(), Counter(), set()
    rejected = 0
    for (kind, *_), s, _ in read_kinds(path):
        n = counts(s)
        z = {r for r in EVEN if alternatives(r, s)}
        rule = break_rule(n, z)
        queries[len(rule[1])] += 1
        parity = count(bob_complete(s)) % 2
        assert read_rule(rule, breakable(s)) == parity
        symmetry_check(n, s, parity, stats)
        key, _ = canonical(s)
        if key in known:
            continue
        known.add(key)
        # Even just requiring the factors of the common products removes
        # every exceptional comparison, before singleton matching.
        low, _ = bounds(s)
        required = {u for r in low for u in (D[D[r]], B[r])}
        for c in range(70):
            local = tuple(tuple(n[q] for q in qs) for qs in names(c))
            need = {r for r in required if ROW[r][0] == c}
            for x, y in combinations(fillings(local), 2):
                if theta(x, y):
                    assert not need <= starts_at(c, x) & starts_at(c, y)
                    rejected += 1
        # Each cube belongs to at most one independent component.
        base, owners = by_cube(s), set()
        for group in components(s):
            affected = {ROW[r][0] for diff in group for r in diff}
            assert not owners & affected
            owners |= affected
            variants = [by_cube(s ^ diff) for diff in group]
            for c in affected:
                assert all(not theta(a[c], b[c]) for a, b in combinations(variants, 2))
                assert base[c] in {a[c] for a in variants}
    assert len(known) == 34 and sum(queries.values()) == 60
    assert rejected == 842 and queries == {0: 60}
    assert stats == {(False, 0): 240, (True, 0): 28, (False, 1): 15}
    print("Break probes on the 60 examples", dict(queries))
    print("Involutions by reversal and block parity", dict(stats))
    print("Common stars exclude all", rejected, "exceptional comparisons at the 34 patterns.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    local_check()
    if len(argv) > 1:
        data_check(argv[1])
