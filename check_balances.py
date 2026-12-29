"""Search beyond the census by keeping only local differences of joint counts.

See local-sign.md for definitions and the scope of the check.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
from sys import argv

from check_fields import canonical, counts, cube, forbidden
from check_kinds import SRC, TR, matchings, read_kinds
from check_parts import BELLS, EVEN

# Use one table of 24 joint counts for each unordered set of four bells.
SETS = ["".join(x) for x in combinations(BELLS, 4)]
PERMS = ["".join(x) for x in permutations("0123")]
JOINTS = [["".join(s[int(x)] for x in p) for p in PERMS] for s in SETS]
INDEX = {q: (i, j) for i, row in enumerate(JOINTS) for j, q in enumerate(row)}
FACES = [[s.replace(x, "") for x in s] for s in SETS]


def incoming(q):
    """For outgoing joint caeb, the incoming one at the same corner is abce."""
    return q[1] + q[3] + q[0] + q[2]


TAU = [PERMS.index(incoming(q)) for q in PERMS]


def tables():
    """The two 4-by-4 count matrices for a four-set, one per orientation."""
    halves = []
    for parity in (0, 1):
        indices = [j for j, p in enumerate(PERMS)
                   if sum(a > b for a, b in combinations(p, 2)) % 2 == parity]
        rows = [[j for j in indices if PERMS[j][2] == c] for c in "0123"]
        cols = [[j for j in indices if PERMS[j][3] == c] for c in "0123"]
        options = [p for p in product(range(4), repeat=3) if sum(p) == 3]
        good = []
        for weights in product(options, repeat=4):
            z = [0] * 24
            for row, w in zip(rows, weights):
                for j, v in zip(row, w):
                    z[j] = v
            if all(sum(z[j] for j in col) == 3 for col in cols):
                good.append(z)
        assert len(good) == 138
        halves.append(good)
    for a, b in product(*halves):
        yield tuple(x + y for x, y in zip(a, b))


def balances(z):
    """Six differences per face, ordered lexicographically by the letters cab."""
    diff = [z[j] - z[i] for i, j in enumerate(TAU)]
    return tuple(tuple(diff[j] for j, p in enumerate(PERMS) if p[2] == c) for c in "0123")


OPTIONS = defaultdict(list)
for table in tables():
    OPTIONS[balances(table)].append(table)
assert len(OPTIONS) == 15597 and max(map(len, OPTIONS.values())) == 10


def check_distance():
    """Any five oriented corner triples distinguish all 15,597 balance tables."""
    groups = ((0, 3, 4), (1, 2, 5))  # Even and odd orders on a face.
    vectors = [
        tuple(tuple(face[i] for i in group) for face in h for group in groups)
        for h in OPTIONS
    ]
    assert all(sum(corner) == 0 for v in vectors for corner in v)
    for keep in combinations(range(8), 5):
        assert len({tuple(v[j] for j in keep) for v in vectors}) == len(OPTIONS)


@lru_cache(None)
def lookup(fixed):
    """Possible balance tables for any specified subset of their faces."""
    groups = defaultdict(list)
    for h in OPTIONS:
        groups[tuple(h[f] for f in fixed)].append(h)
    if len(fixed) == 3:
        assert all(len(group) == 1 for group in groups.values())
    return groups


def supports(size):
    """Each changed table needs at least two faces shared with changed tables."""
    for omitted in range(4):
        lookup(tuple(f for f in range(4) if f != omitted))
    names = sorted(set().union(*FACES))
    bits = [sum(1 << names.index(f) for f in row) for row in FACES]
    for subset in combinations(range(35), size):
        seen = shared = 0
        for k in subset:
            shared |= seen & bits[k]
            seen |= bits[k]
        if all((shared & bits[k]).bit_count() >= 2 for k in subset):
            yield subset


def alternatives(base, subset):
    """All balance changes on exactly this subset with zero sum on every face."""
    last = {f: k for k in subset for f in FACES[k]}
    missing = defaultdict(lambda: (0,) * 6)
    result = list(base)

    def walk(depth):
        if depth == len(subset):
            assert not any(any(v) for v in missing.values())
            yield tuple(result)
            return
        k = subset[depth]
        faces = FACES[k]
        fixed = tuple(i for i, f in enumerate(faces) if last[f] == k)
        old = base[k]
        before = [missing[f] for f in faces]
        target = tuple(tuple(x + y for x, y in zip(old[i], before[i])) for i in fixed)
        for new in lookup(fixed).get(target, ()):
            if new == old:
                continue
            result[k] = new
            for i, f in enumerate(faces):
                missing[f] = tuple(x + y - z for x, y, z in zip(before[i], old[i], new[i]))
            yield from walk(depth + 1)
        result[k] = old
        missing.update(zip(faces, before))

    yield from walk(0)


# A front cube has a directed edge e -> d for each pair of distinct outside
# bells. Its colour chooses one of the three ordered prefixes.
CUBES = sorted({cube(r) for r in EVEN})
OUTSIDE = ["".join(x for x in BELLS if x not in c) for c in CUBES]
EDGES = [(a, b) for a in range(4) for b in range(4) if a != b]
ROW = {}
for r in EVEN:
    c = CUBES.index(cube(r))
    u = OUTSIDE[c]
    edge = EDGES.index((u.index(r[4]), u.index(r[3])))
    ROW[r] = c, edge * 3 + CUBES[c].index(r[0])
assert len(set(ROW.values())) == 2520


def corners():
    """Locate the eight adjacent front-cube corners of each four-set."""
    result = [[] for s in SETS]
    for c, (front, ext) in enumerate(zip(CUBES, OUTSIDE)):
        for i, e in enumerate(ext):
            keys = []
            for j in range(3):
                a, b, x = front[j:] + front[:j]
                k, p = INDEX[x + a + e + b]
                keys.append(p)
            result[k].append((c, i, tuple(keys)))
    assert all(len(v) == 8 for v in result)
    return result


INCIDENCE = corners()


@lru_cache(None)
def colourings():
    """Group all 3^12 cube colourings by the four incoming minus outgoing triples."""
    result = defaultdict(list)
    # Signed base 7 is injective for differences between -3 and 3.
    # The third difference at each corner is minus the other two.
    place = [49**i for i in range(4)]
    delta = [place[d] - place[e] for e, d in EDGES]
    for colours in product(range(3), repeat=12):
        key = sum(v * (1, 7, 0)[a] for v, a in zip(delta, colours))
        result[key].append(colours)
    return result


@lru_cache(None)
def masks(signature):
    """Bits for individual starts and for outgoing colour counts at each corner."""
    assignments = colourings().get(signature, ())
    used = [0] * 36
    out = defaultdict(int)
    for j, assignment in enumerate(assignments):
        bit = 1 << j
        for p, a in enumerate(assignment):
            used[p*3 + a] |= bit
        for i in range(4):
            triple = assignment[3*i:3*i + 3]
            out[i, triple.count(0), triple.count(1)] |= bit
    return (1 << len(assignments)) - 1, used, out


def domains(choices):
    """Compute all local choices, requiring agreement on every four-set table."""
    signatures = [0] * 70
    for corners, options in zip(INCIDENCE, choices):
        z = options[0]
        for c, i, keys in corners:
            a, b, _ = keys
            x = z[TAU[a]] - z[a]
            y = z[TAU[b]] - z[b]
            signatures[c] += 49**i * (x + 7*y)
    data = [masks(key) for key in signatures]
    dom = [m for m, u, out in data]
    blocks = []
    for corners, options in zip(INCIDENCE, choices):
        labels = []
        for z in options:
            labels.append({c: data[c][2].get((i, z[a], z[b]), 0)
                           for c, i, (a, b, _) in corners})
        for c, i, keys in corners:
            # The outgoing counts at any one corner identify the whole
            # count table when its balances are fixed.
            assert len({(z[keys[0]], z[keys[1]]) for z in options}) == len(options)
            dom[c] &= sum(group[c] for group in labels)
            if not dom[c]:
                return None
        blocks.append(labels)
    return dom, [u for m, u, out in data], blocks


@lru_cache(None)
def singleton_pairs(k, z):
    """For each ordered pair of cubes, collect their shared singleton constraints."""
    links = defaultdict(list)
    for q, n in zip(JOINTS[k], z):
        if n == 1:
            pairs = []
            for r in sorted(SRC[q]):
                c, u = ROW[r]
                d, v = ROW[forbidden(r)]
                pairs.append((u, v))
            links[c, d].append(pairs)
            links[d, c].append([(v, u) for u, v in pairs])
    return links


def rules(choices, starts, blocks):
    """If no bit in 'need' survives at c, remove those bits at d."""
    forbid = [[] for _ in CUBES]
    for k, options in enumerate(choices):
        for z, group in zip(options, blocks[k]):
            for (c, d), constraints in singleton_pairs(k, z).items():
                # For each selection of the singleton positions at d, test
                # whether any colouring of c can satisfy them simultaneously.
                for selection in product(*constraints):
                    need, remove = group[c], group[d]
                    for u, v in selection:
                        need &= ~starts[c][u]
                        remove &= starts[d][v]
                    if remove:
                        forbid[c].append((need, d, remove))
    return forbid


class Search:
    """Try all count tables at the given balances. Stop at any unexpected cover."""

    def __init__(self, h, reference=None):
        self.options = [OPTIONS[q] for q in h]
        self.reference = reference
        self.found_reference = False
        self.nodes = 0
        self.data = domains(self.options)
        if self.data is None:
            return
        dom, starts, self.blocks = self.data
        self.forbid = rules(self.options, starts, self.blocks)
        self.incident = [[] for c in CUBES]
        for k, lists in enumerate(self.blocks):
            for j, group in enumerate(lists):
                for c, mask in group.items():
                    self.incident[c].append((k, 1 << j, mask))

    def restrict(self, k, keep, allowed, dom, todo):
        """Remove table choices at all eight incident corners."""
        diff = allowed[k] ^ keep
        allowed[k] = keep
        while diff:
            bit = diff & -diff
            diff ^= bit
            for c, mask in self.blocks[k][bit.bit_length() - 1].items():
                if dom[c] & mask:
                    dom[c] &= ~mask
                    if not dom[c]:
                        return False
                    todo.add(c)
        return True

    def propagate(self, allowed, dom, todo):
        while todo:
            c = todo.pop()
            x = dom[c]
            for k, bit, mask in self.incident[c]:
                if allowed[k] & bit and not x & mask:
                    if allowed[k] == bit:
                        return False
                    if not self.restrict(k, allowed[k] ^ bit, allowed, dom, todo):
                        return False
            for need, d, remove in self.forbid[c]:
                if not x & need and dom[d] & remove:
                    dom[d] &= ~remove
                    if not dom[d]:
                        return False
                    todo.add(d)
        return True

    def walk(self, allowed, dom, todo):
        self.nodes += 1
        if not self.propagate(allowed, dom, todo):
            return
        pending = [k for k, bits in enumerate(allowed) if bits.bit_count() > 1]
        if pending:
            def order(k):
                impact = sum(len(self.forbid[c]) / dom[c].bit_count() for c in self.blocks[k][0])
                return allowed[k].bit_count(), -impact
            k = min(pending, key=order)
            bits = allowed[k]
            while bits:
                bit = bits & -bits
                bits ^= bit
                a, d, q = allowed.copy(), dom.copy(), set()
                if self.restrict(k, bit, a, d, q):
                    self.walk(a, d, q)
            return

        nums = [opts[a.bit_length() - 1] for opts, a in zip(self.options, allowed)]
        if nums == self.reference:
            self.found_reference = True
            return
        # Counts are settled. Drop constraints satisfied for every remaining
        # pair of colourings, then try individual colourings.
        tests = [[(need, d, remove) for need, d, remove in row
                  if dom[d] & remove and dom[c] & ~need]
                 for c, row in enumerate(self.forbid)]
        self.fixed(nums, dom, set(), tests)

    def fixed(self, nums, dom, todo, tests):
        while todo:
            c = todo.pop()
            for need, d, remove in tests[c]:
                if not dom[c] & need and dom[d] & remove:
                    dom[d] &= ~remove
                    if not dom[d]:
                        return
                    todo.add(d)
        order = sorted((v.bit_count(), c) for c, v in enumerate(dom) if v & (v-1) and tests[c])
        for _, c in order:
            if any(dom[d] & remove and dom[c] & ~need for need, d, remove in tests[c]):
                bits = dom[c]
                while bits:
                    bit = bits & -bits
                    bits ^= bit
                    new = dom.copy()
                    new[c] = bit
                    self.fixed(nums, new, {c}, tests)
                return
        # Every remaining pair is compatible. Check a witness from the original calls.
        starts = {r for r, (c, j) in ROW.items()
                  if (dom[c] & -dom[c]) & self.data[1][c][j]}
        assert len(starts) == len({r[3:] for r in starts}) == 840
        assert all(matchings(starts, q) for q in SRC)
        assert numbers(starts) == nums
        raise AssertionError(("Another feasible count pattern", sorted(starts)))

    def check_example(self, starts):
        """Check that a known witness survives the full propagation rules."""
        dom = self.data[0].copy()
        for r in starts:
            c, j = ROW[r]
            dom[c] &= self.data[1][c][j]
        assert all(mask.bit_count() == 1 for mask in dom)
        allowed = [(1 << len(g)) - 1 for g in self.options]
        assert self.propagate(allowed, dom, set(range(70)))
        assert all(mask.bit_count() == 1 for mask in allowed)
        assert [g[mask.bit_length()-1] for g, mask in zip(self.options, allowed)] == numbers(starts)

    def run(self):
        if self.data is not None:
            allowed = [(1 << len(g)) - 1 for g in self.options]
            self.walk(allowed, self.data[0].copy(), set(range(70)))
        assert self.found_reference == (self.reference is not None)
        return self.nodes


def numbers(starts):
    n = counts(starts)
    return [tuple(n[q] for q in row) for row in JOINTS]


def stabilizer(nums):
    """Images of the ordered joint coordinates under even symmetries of the input."""
    n = dict(zip((q for row in JOINTS for q in row), (x for z in nums for x in z)))
    order = [q for row in JOINTS for s in BELLS for q in row if q[2] == s]
    index = {q: j for j, q in enumerate(order)}
    assert len(index) == 840
    for g in TR:
        if all(n[k] == n[k.translate(g)] for k in n):
            yield [index[k.translate(g)] for k in order]


def orbits(base, subsets, group):
    """Take representatives of balance changes under the even input symmetries."""
    seen = set()
    for subset in subsets:
        for h in alternatives(base, subset):
            delta = [(24*k + 6*i + j, a - b)
                     for k in subset for i in range(4)
                     for j, (a, b) in enumerate(zip(h[k][i], base[k][i])) if a != b]
            key = tuple(sorted(delta))
            if key not in seen:
                seen.update(tuple(sorted((g[j], x) for j, x in delta)) for g in group)
                yield h


def main(path, radius):
    check_distance()
    subsets = {n: list(supports(n)) for n in range(3, radius + 1)}
    print("Possible supports by size", {n: len(s) for n, s in subsets.items()})
    seen = set()
    probes = Counter()
    for (i, *_), starts, _ in read_kinds(path):
        key, _ = canonical(starts)
        if key in seen:
            continue
        seen.add(key)
        nums = numbers(starts)
        base = tuple(map(balances, nums))
        group = list(stabilizer(nums))
        search = Search(base, nums)
        search.check_example(starts)
        total = search.run()
        here = Counter()
        for n, cases in subsets.items():
            for h in orbits(base, cases, group):
                total += Search(h).run()
                here[n] += 1
        probes.update(here)
        print(f"Kind {i:2}  changes by size {dict(here)}  search nodes {total}", flush=True)
    assert len(seen) == 34
    print("Additional balance patterns tested up to even input symmetry", dict(probes))
    print("Only the original count patterns are feasible.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    main(argv[1], int(argv[2]) if len(argv) > 2 else 4)
