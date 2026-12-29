"""Keep only the counts of a symmetric selection at 5,004 or 5,010.

This is a short check using the 58 witnesses. The independent long
search for the whole list of counts is near_parts.py. See near-parts.md.
"""
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path

import check_fields as cf
import check_kinds as ck
from check_parity import JOINT
from check_parts import BELLS, EVEN
from near_count_check import cube_domains, selected, verify
from near_extent import omissions
from near_parity import forced

# Omission list identified by its first entry. Each row gives the
# generator, number of vectors and minimum for that list.
DATA = {
    '1234': ('2534671', 7, 25),
    '1247': ('2315647', 12, 36),
    '1274': ('2315647', 39, 24),
}
# One-based line numbers and masks of the bobs on complete Q-set orbits.
SHARP = {4: 19, 7: 11, 10: 0, 32: 87}


def attain(starts, tr, mask, minimum):
    """A bit per orbit in order of its least joint name, low bit first."""
    free = set()
    succ = {}
    for q in JOINT:
        choices = ck.matchings(starts, q)
        if len(choices) == 2:
            free.add(q)
        else:
            only, = choices
            succ.update(only)
    while free:
        q = min(free)
        while q in free:
            free.remove(q)
            for r in ck.SRC[q]:
                v = ck.NEXT[r][mask & 1]
                assert r in starts and v in starts
                succ[r[3:]] = v[3:]
            q = q.translate(tr)
        mask >>= 1
    assert mask == 0 and set(succ) == set(succ.values()) == {r[3:] for r in starts}
    assert all(succ[u.translate(tr)] == v.translate(tr) for u, v in succ.items())
    assert ck.count(succ) == minimum


@cache
def records():
    entries = {}
    done = set()
    lists = {k: omissions(k, 0) for k in (5, 6)}
    path = (Path(__file__).resolve().parents[1] / 'data' / 'near-symmetric.txt')
    for i, line in enumerate(path.read_text().splitlines(), 1):
        length, *words = line.split()
        m = tuple(words[:-70])
        code = list(map(int, words[-70:]))
        assert m in lists[len(m)]
        generator, _, bound = DATA[m[0]]
        assert generator in EVEN and generator != BELLS
        tr = str.maketrans(BELLS, generator)
        n = verify(int(length), m, code)
        starts = selected(m, code)
        assert all(t.translate(tr) in starts for t in starts)
        assert (m, n) not in entries
        entries[m, n] = bound
        if i in SHARP:
            attain(starts, tr, SHARP[i], bound)
            done.add(m)
    assert done == {m for m, n in entries} and len(done) == 3
    assert Counter(m[0] for m, n in entries) == {q: x[1] for q, x in DATA.items()}
    return entries


def partitions(holes, n):
    """All remaining fillings, grouped by singleton constraints."""
    options, domain, bad = cube_domains(holes, n)
    todo = {u for u in domain if len(domain[u]) > 1}
    groups = []
    while todo:
        group = {min(todo)}
        queue = list(group)
        while queue:
            u = queue.pop()
            more = {y for x, y in bad if x == u} - group
            group.update(more)
            queue.extend(more)
        todo -= group
        choices = [set().union(*(options[u][j] for u, j in a.items()))
                   for a in cf.assignments(group, domain, bad)]
        assert choices
        groups.append(choices)
    fixed = set().union(*(options[u][min(v)] for u, v in domain.items() if len(v) == 1))
    return fixed, groups


def regions(holes, n):
    """All routings on each of several disjoint sets of joints."""
    fixed, groups = partitions(holes, n)
    affected = []
    for g in groups:
        changes = set.union(*g) - set.intersection(*g)
        affected.append({q for r in changes for q in (r[:4], ck.NEXT[r][0][:4])})
    free = {q for q, x in zip(JOINT, n, strict=True) if x == 3}
    # Checked only in the cases requiring this test.
    assert len(free) + sum(map(len, affected)) == len(free.union(*affected))
    starts = fixed.union(*(g[0] for g in groups))

    def arcs(t, names):
        return {u: v for q in names for u, v in ck.matchings(t, q)[0].items()}

    base = arcs(starts, JOINT)
    assert len(base) == 840-len(holes) and set(base) == set(base.values())
    choices = []
    for g, names in zip(groups, affected, strict=True):
        choices.append([arcs((starts-g[0]) | a, names) for a in g])
    choices.extend(ck.matchings(starts, q) for q in sorted(free))

    # Contract all edges that are constant across a region.
    active = set()
    for g in choices:
        h = g[0]
        assert all(d.keys() == h.keys() and set(d.values()) == set(h.values()) for d in g)
        assert all(base[u] == v for u, v in h.items())
        assert active.isdisjoint(h)
        active.update(u for u, v in h.items() if any(d[u] != v for d in g))
    closed, paths = ck.summarize({u: v for u, v in base.items() if u not in active})

    def contract(d):
        return {u: paths.get(v, v) for u, v in d.items() if u in active}

    return closed, contract(base), [[contract(d) for d in g] for g in choices]


def excludes(holes, n, bound):
    """Prove that every remaining choice needs at least bound blocks."""
    closed, base, groups = regions(holes, n)
    budget = bound - 1 - closed
    if all(ck.distance(g[0], d) % 2 == 0 for g in groups for d in g[1:]):
        budget -= (budget - ck.count(base)) % 2
    parts = [[ck.summarize(d) for d in g] for g in groups]
    while True:
        ends = [(set(g[0][1]), set(g[0][1].values())) for g in parts]
        low = sum(min(t for t, p in g) for g in parts)
        if low + any(u for u, v in ends) > budget:
            return True
        if len(parts) < 2:
            return False

        def priority(pair):
            i, j = pair
            a, b = ends[i]
            c, d = ends[j]
            shared = len(a & d) + len(b & c)
            x, y = len(parts[i]), len(parts[j])
            return bool(shared), min(x, y) == 1, shared, -x*y, -len(a)-len(c)

        i, j = max(combinations(range(len(parts)), 2), key=priority)
        right, left = parts.pop(j), parts.pop(i)
        rest = sum(min(t for t, p in g) for g in parts)
        joined = ck.merge(left, right, budget - rest)
        if not joined:
            return True
        parts.append(joined)


def check():
    if not __debug__:
        raise ValueError("Keep assertions enabled.")
    summary = Counter()
    for (holes, n), bound in records().items():
        _, _, fixed = forced(holes, n, False)
        low = ck.summarize(fixed)[0] + (len(fixed) < 840-len(holes))
        if low < bound:
            assert excludes(holes, n, bound)
        summary[holes[0], low < bound] += 1
    for k, (_, size, bound) in DATA.items():
        print(k, 'vectors', size, 'forced', summary[k, False],
              'further tests', summary[k, True], 'sharp minimum', bound)
    assert sum(summary.values()) == 58 and sum(summary[k, True] for k in DATA) == 27


if __name__ == '__main__':
    check()
