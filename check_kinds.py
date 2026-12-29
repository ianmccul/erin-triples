"""Check the 60 supplied Erin kinds and their minima. See exact-parts.md."""

import argparse
import re
from collections import defaultdict
from itertools import combinations, permutations, product

from check_parts import BELLS, EVEN, ROWS, SLOW, ring

TR = [str.maketrans(BELLS, g) for g in sorted(EVEN)]
SWAP = str.maketrans("12", "21")
NEXT = {r: tuple(list(ring(r, SLOW + c))[-1] for c in "75") for r in EVEN}
BACK = {r: list(ring(r, SLOW))[-1].translate(SWAP) for r in EVEN}
# A joint consists of three potential sources and three potential targets.
# Its name is the common ordered prefix of the targets.
SRC, DST = defaultdict(set), defaultdict(set)
for r, (plain, bob) in NEXT.items():
    assert plain[:4] == bob[:4]
    SRC[plain[:4]].add(r)
    DST[r[:4]].add(r)
    assert NEXT[BACK[plain]][0] == NEXT[BACK[bob]][1] == BACK[r]


def exchanges():
    """All relabellings and both directions of the four-six move."""
    moves = set()
    for tr in TR:
        a = frozenset(s.translate(tr) for s in ("1234567", "1236745", "2314756", "2316574"))
        b = frozenset(s[1:3] + s[0] + s[3:] if s[:3] == BELLS[:3].translate(tr)
                      else s[2] + s[:2] + s[3:] for s in a)
        assert a | b <= EVEN
        moves.update(((a, b), (b, a)))
    assert len(moves) == 2520
    for a, b in moves:
        assert (frozenset(map(BACK.get, a)), frozenset(map(BACK.get, b))) in moves
    return sorted(moves, key=lambda move: tuple(sorted(move[0])))


MOVES = exchanges()
TOUCH = {a: {k for r in a for k in (r[:4], NEXT[r][0][:4])} for a, b in MOVES}


def matchings(active, key):
    """All legal bijections at this joint, as maps on the sixes."""
    sources = sorted(active & SRC[key])
    targets = sorted(active & DST[key])
    if len(sources) != len(targets):
        return []
    return [{u[3:]: v[3:] for u, v in zip(sources, order)}
            for order in permutations(targets)
            if all(v in NEXT[u] for u, v in zip(sources, order))]


def possible(active, a, b):
    changed = (active - a) | b
    return all(matchings(changed, j) for j in TOUCH[a] | TOUCH[b])


def switches(active, base):
    """Prove closure under arbitrary move sequences and extract independent switches."""
    free = [(a, b) for a, b in MOVES if a <= active and possible(active, a, b)]
    union = active.copy()
    affected = {}
    changes = []
    for i, (a, b) in enumerate(free):
        assert not union & b
        union.update(b)
        alt = {}
        for j in TOUCH[a] | TOUCH[b]:
            assert j not in affected
            affected[j] = i
            assert len(matchings(active, j)) == 1
            only, = matchings((active - a) | b, j)
            alt.update(only)
        changes.append({u: v for u, v in alt.items() if base[u] != v})
    assert len(set().union(*(a for a, b in free))) == 4 * len(free)

    # Could an initially unavailable move become available? Only switches
    # meeting one of its affected joints can influence the answer.
    for a, b in MOVES:
        if not a <= union or (a, b) in free or (b, a) in free:
            continue
        local = [free[i] for i in {affected[j] for j in TOUCH[a] | TOUCH[b] if j in affected}]
        for bits in product((0, 1), repeat=len(local)):
            state = active.copy()
            for bit, (x, y) in zip(bits, local):
                if bit:
                    state = (state - x) | y
            assert not (a <= state and possible(state, a, b))

    for j in sorted(SRC):
        opts = matchings(active, j)
        assert len(opts) in (1, 2)
        if len(opts) == 2:
            assert j not in affected and len(opts[0]) == 3
            other, = [p for p in opts if any(base[u] != v for u, v in p.items())]
            changes.append(other)
    used = set()
    for alt in changes:
        assert alt and not used.intersection(alt)
        assert {base[u] for u in alt} == set(alt.values())
        used.update(alt)
    return free, union, changes


def symmetry(active, free, union):
    """Bound the group by the union of possible starts, then realize that bound."""
    group = [g for g in TR if all(r.translate(g) in union for r in union)]
    fixed = active - set().union(*(a for a, b in free))
    for a, b in free:
        if not (a | b) & fixed:
            fixed.update(r.translate(g) for r in a for g in group)
    assert all((a <= fixed) != (b <= fixed) for a, b in free)
    assert len(fixed) == len({r[3:] for r in fixed}) == 840
    assert all(r.translate(g) in fixed for g in group for r in fixed)
    # Choose all complete Q-sets plain. All other matchings are unique.
    assert all(matchings(fixed, j) for j in SRC)
    return len(group)


def canonical(union):
    """Lexicographically maximal membership vector under relabelling and reversal."""
    backward = {BACK[r] for r in union}
    candidates = [(s, g) for s in (union, backward) for g in TR]
    for r in sorted(EVEN):
        keep = [(s, g) for s, g in candidates if r.translate(g) in s]
        if keep:
            candidates = keep
        if len(candidates) == 1:
            break
    s, g = candidates[0]
    return frozenset(r for r in EVEN if r.translate(g) in s)


def summarize(mapping):
    """Suppress internal vertices of a partial permutation. Keep all closed cycles."""
    assert len(set(mapping.values())) == len(mapping)
    paths = {}
    seen = set()
    for start in mapping.keys() - set(mapping.values()):
        u = start
        while u in mapping:
            seen.add(u)
            u = mapping[u]
        paths[start] = u
    cycles = 0
    for u in mapping:
        if u not in seen:
            cycles += 1
            while u not in seen:
                seen.add(u)
                u = mapping[u]
    return cycles, paths


def count(mapping):
    cycles, paths = summarize(mapping)
    assert not paths
    return cycles


def distance(p, q):
    """Transposition distance between routings with identical ends."""
    assert p.keys() == q.keys() and set(p.values()) == set(q.values())
    return len(p) - count({p[u]: q[u] for u in p})


def reduce_switches(base, changes):
    """Remove forced paths and freeze switches whose local cost covers any gain."""
    fixed = 0
    while True:
        active = set().union(*(change.keys() for change in changes))
        cycles, paths = summarize({u: v for u, v in base.items() if u not in active})
        fixed += cycles

        def compress(p):
            return {u: paths.get(p[u], p[u]) for u in p if u in active}

        base = compress(base)
        kept = []
        for change in changes:
            alt = compress(change)
            ca, a = summarize({u: base[u] for u in alt})
            cb, b = summarize(alt)
            if abs(ca - cb) < distance(a, b):
                kept.append(alt)
            elif ca > cb:
                base.update(alt)
        if len(kept) == len(changes):
            return fixed, base, kept
        changes = kept


def components(base, changes):
    """Connect switches if a choice at one can lead to the other."""
    owner = {u: i for i, d in enumerate(changes) for u in d}
    links = defaultdict(set)
    for u, v in base.items():
        x, y = owner[u], owner[v]
        links[x].add(y)
        links[y].add(x)
    unseen = set(links)
    while unseen:
        group = {min(unseen)}
        todo = list(group)
        while todo:
            new = links[todo.pop()] - group
            todo.extend(new)
            group.update(new)
        unseen -= group
        local = [changes[i] for i in sorted(group)]
        yield {u: base[u] for p in local for u in p}, local


def enumerate_minimum(base, changes):
    """Directly try every remaining setting of a small component."""
    best = len(base)
    for bits in product((0, 1), repeat=len(changes)):
        current = base.copy()
        for bit, change in zip(bits, changes):
            if bit:
                current.update(change)
        best = min(best, count(current))
    return best


def merge(left, right, budget):
    """Join two regions, retaining the cheapest way to route each set of paths."""
    costs = {}
    for (ca, a), (cb, b) in product(left, right):
        assert not a.keys() & b.keys()
        cycles, paths = summarize(a | b)
        total = ca + cb + cycles
        if total + bool(paths) > budget:
            continue  # Any remaining path will eventually be in a cycle.
        key = tuple(sorted(paths.items()))
        costs[key] = min(total, costs.get(key, total))
    # A more expensive routing must save at least its extra cost outside.
    kept = []
    for price in sorted(set(costs.values())):
        tier = []
        for key, cost in costs.items():
            if cost == price:
                paths = dict(key)
                if not any(cost - k >= distance(paths, p) for k, p in kept):
                    tier.append((cost, paths))
        kept.extend(tier)
    return kept


def minimum(base, changes):
    """Exact minimization by joining regions with many connections first."""
    upper = count(base)
    assert all(distance({u: base[u] for u in c}, c) % 2 == 0 for c in changes)
    # All settings have the same parity. Search only for a strict improvement.
    if upper <= 2:
        return upper
    regions = [[summarize({u: base[u] for u in c}), summarize(c)] for c in changes]
    while len(regions) > 1:
        ends = [(set(g[0][1]), set(g[0][1].values())) for g in regions]

        def priority(pair):
            i, j = pair
            a, b = ends[i]
            c, d = ends[j]
            shared = len(a & d) + len(b & c)
            x, y = len(regions[i]), len(regions[j])
            return bool(shared), min(x, y) == 1, shared, -x*y, -len(a)-len(c)

        i, j = max(combinations(range(len(regions)), 2), key=priority)
        right, left = regions.pop(j), regions.pop(i)
        rest = sum(min(k for k, p in g) for g in regions)
        joined = merge(left, right, upper - 2 - rest)
        if not joined:
            return upper
        regions.append(joined)
    assert all(not p for k, p in regions[0])
    return min(upper, min(k for k, p in regions[0]))


def read_kinds(path):
    with open(path, encoding="utf-8") as data:
        header = None
        for line in data:
            if line.startswith("# kind "):
                header = tuple(map(int, re.findall(r"\d+", line)))
            if line.startswith("#") or not line.strip():
                continue
            assert header and len(header) == 5
            words = line.split()
            assert len(words) == 840 and all(re.fullmatch("[1-7]{7}[bp]", w) for w in words)
            active, rows, base = set(), set(), {}
            for w in words:
                r = w[:7]
                assert r in EVEN
                active.add(r)
                *six, end = ring(r, SLOW + ("7" if w[-1] == "p" else "5"))
                rows.update(six)
                base[r[3:]] = end[3:]
            assert rows == ROWS and len(active) == len(base) == 840
            assert all(NEXT[w[:7]][w[-1] == "b"] in active for w in words)
            assert count(base) == header[1]
            yield header, active, base
            header = None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", help="path to the author's kinds60.txt")
    parser.add_argument("--enumerate-five", action="store_true",
                        help="also check the five trial minima by direct enumeration")
    args = parser.parse_args()
    assert len(SRC) == len(DST) == 840 and SRC.keys() == DST.keys()
    assert all(len(SRC[j]) == len(DST[j]) == 3 for j in SRC)
    trial = {2, 20, 23, 24, 29}
    keys, results = set(), {}
    symmetric = settings = 0
    for (i, expected, nq, ne, ns), active, base in read_kinds(args.data):
        free, union, changes = switches(active, base)
        assert len(free) == ne and len(changes) == ne + nq
        key = canonical(union)
        assert key not in keys and i not in results
        keys.add(key)
        size = symmetry(active, free, union)
        assert size == ns
        symmetric += size >= 5
        fixed, reduced, kept = reduce_switches(base, changes)
        parts = []
        for p, choices in components(reduced, kept):
            m = minimum(p, choices)
            if i in trial and args.enumerate_five:
                assert m == enumerate_minimum(p, choices)
                settings += 2**len(choices)
            parts.append((len(choices), m))
        result = fixed + sum(m for n, m in parts)
        print(f"Kind {i:2}  minimum {result:3}  fixed {fixed:3}  "
              f"(switches, minimum) {sorted(parts)}", flush=True)
        assert result == expected, (i, result, expected)
        results[i] = result
    assert set(results) == set(range(1, 61)) and symmetric == 36
    print("Verified 60 distinct kinds, including 36 with at least five symmetries.")
    print("Five trial minima", {i: results[i] for i in sorted(trial)})
    if args.enumerate_five:
        print("Component settings tried directly", settings)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so that the checks are enabled.")
    main()
