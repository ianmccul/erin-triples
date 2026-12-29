"""Order-three covers for the known counts. See three-shift.md.

Track the residue on every path in the 280-six quotient. No SAT solver.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import prod
from sys import argv

from boundary import P
from check_fields import components, counts
from check_kinds import BACK, SRC, SWAP, count, read_kinds
from check_parts import BELLS, EVEN, ROWS
from local_sign import bob_complete
from parity_symmetry import JOINT, labelled
from three_shift import G, orbit, rep, shift

REPS = {r[3:] for r in EVEN if rep(r[3:]) == r[3:]}
LOC = {v: (j, d) for j, s in enumerate(sorted(REPS)) for d, v in enumerate(orbit(s))}
assert len(LOC) == 840 and len(REPS) == 280


def name(q, g):
    if g not in EVEN:
        q = q[1]+q[0]+q[3]+q[2]
    return q.translate(str.maketrans(BELLS, g))


def group():
    """All relabellings normalizing the cyclic group, with reversal if odd."""
    for g in sorted(ROWS):
        t = str.maketrans(BELLS, g)
        if g.translate(G) in {u.translate(t) for u in orbit(BELLS)[1:]}:
            yield g


def classes(path):
    """One count vector from each normalizer orbit, with a sample filling."""
    sym = list(group())
    assert len(sym) == 36
    examples = {k: s for (k, *_), s, _ in read_kinds(path)}
    seen = set()
    all_fixed = set()
    for raw, k in labelled(path).values():
        n = dict(zip(JOINT, raw, strict=True))
        if any(n[q] != n[q.translate(G)] for q in n):
            continue
        all_fixed.add(raw)
        if raw in seen:
            continue
        copies = {bytes(n[name(q, g)] for q in JOINT) for g in sym}
        assert not seen & copies and raw in copies
        seen.update(copies)
        s = examples[k]
        ref = counts(s)
        g = next(g for g in sorted(ROWS) if all(n[name(q, g)] == ref[q] for q in JOINT))
        t = str.maketrans(BELLS, g)
        s = {(r if g in EVEN else BACK[r].translate(SWAP)).translate(t) for r in s}
        assert counts(s) == Counter(n)
        residues = Counter(shift(dict(zip(JOINT, x, strict=True))) for x in copies)
        assert set(residues) in ({0}, {1, 2}) and residues[1] == residues[2]
        yield k, n, s, residues
    assert seen == all_fixed


def fixed_choices(s):
    """The fixed sets of starts, as a product on disjoint supports."""
    choices = [set(map(frozenset, z)) for z in components(s)]
    area = [set().union(*z) for z in choices]
    fixed = s - set().union(*area)
    assert all(x.translate(G) in fixed for x in fixed)
    used = set()
    groups = []
    for j, part in enumerate(area):
        if j in used:
            continue
        region = set().union(*(orbit(x) for x in part))
        ids = [i for i, a in enumerate(area) if a & region]
        assert not used & set(ids) and set().union(*(area[i] for i in ids)) == region
        assert len(ids) in (1, 3)
        assert any({r.translate(G) for r in part} == area[h] for h in ids)
        used.update(ids)
        options = []
        for d in choices[j]:
            block = (s ^ d) & part
            whole = set().union(*(orbit(x) for x in block))
            if whole & part != block:
                continue
            if all(frozenset((whole ^ s) & area[i]) in choices[i] for i in ids):
                options.append(whole)
        assert options and len(options) == len(set(map(frozenset, options)))
        assert all({x[3:] for x in v} == {x[3:] for x in options[0]} for v in options)
        groups.append(sorted(options, key=sorted))
    return fixed, groups


def quotient(s):
    """Bob complete joints and keep both the destination and shift."""
    assert len(s) == len({x[3:] for x in s}) == 840
    assert all(x.translate(G) in s for x in s)
    calls = bob_complete(s)
    assert set(calls.values()) == s
    q = {LOC[x[3:]][0]: LOC[y[3:]] for x, y in calls.items() if x[3:] in REPS}
    assert set(q) == {v for v, d in q.values()} == set(range(280))
    return q


def alternatives(n, fixed, groups):
    """Make independent switches. Merge any start choices sharing a joint."""
    base = fixed.union(*(v[0] for v in groups))
    assert counts(base) == Counter(n)
    default = quotient(base)
    val = shift(n)
    assert sum(d for v, d in default.values()) % 3 == val
    active = set()
    switches = []
    contact = [{q for x in set().union(*v) for q in (x[:4], P[x][:4])} for v in groups]
    todo = set(range(len(groups)))
    while todo:
        ids = [min(todo)]
        todo.remove(ids[0])
        for i in ids:
            new = [j for j in todo if contact[i] & contact[j]]
            ids.extend(new)
            todo.difference_update(new)
        stable = base - set().union(*(groups[i][0] for i in ids))
        variants = []
        for blocks in product(*(groups[i] for i in ids)):
            v = stable.union(*blocks)
            q = quotient(v)
            assert sum(d for y, d in q.values()) % 3 == val
            variants.append(q)
        cells = {u for u in default if any(q[u] != default[u] for q in variants)}
        assert not cells & active
        active.update(cells)
        switches.append([{u: q[u] for u in cells} for q in variants])
    for q in JOINT:
        if n[q] == 3 and rep(q) == q:
            cells = [x for h in orbit(q) for x in SRC[h] if x[3:] in REPS]
            alt = {LOC[x[3:]][0]: LOC[P[x][3:]] for x in cells}
            assert len(alt) == 3 and not active & alt.keys()
            active.update(alt)
            switches.append([{u: default[u] for u in alt}, alt])
    for vs in switches:
        assert all(v.keys() == vs[0].keys() and
                   {x for x, _ in v.values()} == {x for x, _ in vs[0].values()} for v in vs)
    switches.append([{u: p for u, p in default.items() if u not in active}])
    a, b, c = paths(default)[1]
    assert count(bob_complete(base)) == 3*a+b+c
    return default, switches


def paths(mapping):
    """Suppress paths and give the three cycle counts by total shift."""
    exits = {v for v, _ in mapping.values()}
    assert len(exits) == len(mapping)
    out = []
    seen = set()
    for u in sorted(mapping.keys() - exits):
        v, a = u, 0
        while v in mapping:
            seen.add(v)
            v, d = mapping[v]
            a += d
        out.append((u, v, a % 3))
    cycles = [0, 0, 0]
    for u in mapping:
        if u in seen:
            continue
        v, a = u, 0
        while v not in seen:
            seen.add(v)
            v, d = mapping[v]
            a += d
        assert u == v
        cycles[a % 3] += 1
    return tuple(out), tuple(cycles)


def initial(switch):
    result = defaultdict(Counter)
    for v in switch:
        p, c = paths(v)
        result[p][c] += 1
    return result


def combine(a, b):
    """Concatenate the two sets of paths. Equal routings add multiplicities."""
    result = defaultdict(Counter)
    for p, pc in a.items():
        for q, qc in b.items():
            y, (u, v, w) = paths({i: (j, d) for i, j, d in p+q})
            f = result[y]
            for (i, j, k), z in pc.items():
                for (l, m, r), x in qc.items():
                    f[u+i+l, v+j+m, w+k+r] += x*z
    return result


def distribution(switches):
    # Distribute the paths of the constant part among the switches.
    # This preserves separations between the remaining parts.
    fixed, cycles = paths(switches[-1][0])
    exits = {u: (v, d) for u, v, d in fixed}
    tables = [{(): Counter({cycles: 1})}]
    for switch in switches[:-1]:
        small = []
        for opt in switch:
            new = {}
            for u, (v, d) in opt.items():
                w, e = exits.get(v, (v, 0))
                new[u] = w, (d+e) % 3
            small.append(new)
        tables.append(initial(small))
    while len(tables) > 1:
        ends = [({x for x, y, d in next(iter(h))}, {y for x, y, d in next(iter(h))})
                for h in tables]

        def priority(pair):
            i, j = pair
            a, b = ends[i]
            c, d = ends[j]
            links = len(a & d) + len(b & c)
            cost = len(tables[i])*len(tables[j])
            return bool(links), min(len(tables[i]), len(tables[j])) == 1, links, -cost

        i, j = max(combinations(range(len(tables)), 2), key=priority)
        tables.append(combine(tables.pop(j), tables.pop(i)))
    assert list(tables[0]) == [()]
    ans = tables[0][()]
    assert sum(ans.values()) == prod(len(x) for x in switches)
    return ans


def main(path):
    starts, calls = Counter(), Counter()
    nclasses = nvectors = 0
    for k, n, s, weights in classes(path):
        nclasses += 1
        nvectors += sum(weights.values())
        fixed, groups = fixed_choices(s)
        choices = prod(map(len, groups))
        default, switches = alternatives(n, fixed, groups)
        hist = distribution(switches)
        assert all((b-c) % 3 == shift(n) for a, b, c in hist)
        assert paths(default)[1] in hist
        nq = sum(t == 3 for t in n.values()) // 3
        assert sum(hist.values()) == choices * (1 << nq)
        per_sign = Counter()
        for (a, b, c), num in hist.items():
            per_sign[(a+b+c) % 2] += num
            for d, copies in weights.items():
                height = a+b+c
                actual = 3*a+b+c
                calls[d, height, actual] += num*copies
        for parity, n_calls in per_sign.items():
            assert n_calls % (1 << nq) == 0
            for d, copies in weights.items():
                starts[d, parity] += (n_calls >> nq)*copies
        odd = per_sign[1]
        print("kind", k, "fields", sum(weights.values()), "shift", shift(n),
              "starts", choices, "qsets", nq, "odd starts", odd // (1 << nq),
              "minimum", min(map(sum, hist)), min(3*a+b+c for a, b, c in hist), flush=True)
    print("Count orbits", nclasses, "labelled", nvectors)
    print("Starts", sum(starts.values()), dict(starts))
    print("Callings", sum(calls.values()))
    for d in range(3):
        for parity in range(2):
            part = {(h, a): t for (y, h, a), t in calls.items() if y == d and h % 2 == parity}
            if not part:
                continue
            print("shift", d, "parity", parity, "callings", sum(part.values()),
                  "minimum", min(q for q, k in part), min(k for q, k in part))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    main(argv[1])
