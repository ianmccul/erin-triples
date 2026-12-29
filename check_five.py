"""Audit five_bells.py using independent row and matching calculations.

The only solver-specific claim is UNSAT for the generated instances.
This checks the translation to clauses, without needing a SAT library.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product

import five_bells as fb
from check_parts import EVEN, ring

G = str.maketrans('3546', '5364')
H = str.maketrans('36475', '64753')
J = str.maketrans('3645', '6354')
B = str.maketrans('12', '21')
moves = {}
previous = defaultdict(list)
back = {}
for u in EVEN:
    v = list(ring(u, '31313'))[-1]
    back[u] = v.translate(B)
    # For the auxiliary third successor swap 12,34,57.
    moves[u] = (list(ring(v, '7'))[-1], list(ring(v, '5'))[-1],
                ''.join(v[i] for i in (1, 0, 3, 2, 6, 5, 4)))
    for j, w in enumerate(moves[u]):
        previous[w].append((u, j))


def endpoints(gap):
    """Look for simultaneous transitions directly on the original rows."""
    ends = {r for r in EVEN if set(r[4:]) == set('347')}
    for r in ends:
        options = []
        for a, b in ((G, H), (H, G)):
            choices = []
            for u, j in previous[r]:
                for k, v in enumerate(moves[u.translate(a)]):
                    if v == r.translate(b):
                        assert j != k
                        choices.append((u, int(2 in (j, k))))
            assert sorted(z for _, z in choices) == [0, 1, 1]
            options.append(choices)
        yield r, options


def audit_cases(batch, gap):
    pairs = dict(endpoints(gap))
    expected = set()
    histogram = Counter()
    for a, d in product(pairs, repeat=2):
        for (q, x), (t, y) in product(pairs[a][0], pairs[d][1]):
            if x+y != gap:
                continue
            r = d.translate(G)
            ends = (r, q, a, t, d, q.translate(G), a.translate(H), t.translate(H))
            size = len({v[3:] for v in ends})
            histogram[size] += 1
            if size == 8 - 2*(r == q) - 2*(a == t):
                assert size == 8
                expected.add(ends)
    full = set()
    for c in batch:
        e = fb.starts(c)
        for f in [e, tuple(v.translate(J) for v in e[4:]+e[:4])]:
            for w in (f, tuple(back[f[i]] for i in (5, 4, 3, 2, 1, 0, 7, 6))):
                full.add(w)
    assert expected == full
    print('Direct pairs by distinct suffix count', dict(sorted(histogram.items())))
    print('Checked', len(full), 'ordered endpoint lists using', len(batch), 'representatives')


@cache
def prime_clauses(n, good):
    """Truth table to prime clauses, without using the joint rule."""
    signed = [(i, s) for i in range(1, n+1) for s in (-1, 1)]
    result = []
    for k in range(1, n+1):
        for q in combinations(signed, k):
            if len({i for i, s in q}) < k:
                continue
            clause = frozenset(i*s for i, s in q)
            if all(clause & row for row in good) and not any(t <= clause for t in result):
                result.append(clause)
    return result


def signs(values):
    return frozenset(i if v else -i for i, v in enumerate(values, 1))


@cache
def constraints():
    """Construct all constraints before cutting any paths."""
    v = {}
    sets = []
    for u in sorted(EVEN):
        for s in (u, u[3:]):
            for layer in (0, 1):
                k = (layer, s if layer else min(s, s.translate(G)))
                v.setdefault(k, len(v)+1)

    def name(layer, s):
        return v[layer, s if layer else min(s, s.translate(G))]

    def add(keys, good):
        assert len(keys) == len(set(keys))
        for clause in prime_clauses(len(keys), frozenset(good)):
            sets.append(tuple((keys[abs(i)-1], 1 if i > 0 else -1) for i in clause))

    by_suffix = defaultdict(set)
    for u in EVEN:
        by_suffix[u[3:]].add(u)
    cover = defaultdict(set)
    special = {}
    for side in (0, 1):
        for s, group in by_suffix.items():
            if not side and s > s.translate(G):
                continue
            k = name(side, s)
            for label in (s, s.translate(H if side else G)):
                cover[label].add(k)
            bits = [name(side, u) for u in sorted(group)] + [k]
            add(bits, [signs(x) for x in product((0, 1), repeat=4) if sum(x[:3]) == x[3]])
        # Build components of the bipartite graph of actual P/B edges.
        ed = defaultdict(set)
        for u in EVEN:
            for w in moves[u][:2]:
                a, b = name(side, u), -name(side, w)
                ed[a].add(b)
                ed[b].add(a)
        seen = set()
        for e in sorted(ed):
            if e in seen:
                continue
            part = [e]
            seen.add(e)
            for w in part:
                for z in ed[w]:
                    if z not in seen:
                        part.append(z)
                        seen.add(z)
            assert len(part) == 6 and all(len(ed[w]) == 2 for w in part)
            left = sorted(x for x in part if x > 0)
            right = sorted(x for x in part if x < 0)
            keys = left + right
            # Take all partial injective maps from sources to adjacent targets.
            good = set()
            for k in range(4):
                for src in combinations(left, k):
                    for dst in permutations(right, k):
                        if all(w in ed[u] for u, w in zip(src, dst)):
                            good.add(signs(z in src+dst for z in keys))
            assert len(good) == 17
            at = len(sets)
            add(keys, good)
            for x in keys:
                assert x not in special
                special[x] = at, len(sets)
    assert len(cover) == 840
    for group in cover.values():
        assert len(group) == 3
        add(sorted(group), [signs(x) for x in product((0, 1), repeat=3) if sum(x) == 1])
    assert len(v) == 5040

    def normalize(row):
        return tuple(sorted(abs(k)*s for k, s in row))
    common = Counter(map(normalize, sets))
    return v, name, sets, special, common


def audit_formula(c):
    v, name, sets, special, base = constraints()
    r, q, a, t = fb.starts(c)[:4]
    # A missing target is marked with a negative index, a missing source positive.
    off = {-name(0, r), name(0, q), -name(1, a), name(1, t)}
    counter = base.copy()
    for u in off:
        counter[abs(u),] += 1
    for l, h in {special[u] for u in off}:
        for clause in sets[l:h]:
            counter[tuple(sorted(abs(k)*s for k, s in clause))] -= 1
            if all(k not in off or s > 0 for k, s in clause):
                counter[tuple(sorted(abs(k)*s for k, s in clause if k not in off))] += 1
    ids, clauses = fb.formula(c)
    assert ids.keys() == v.keys()
    reorder = {s*i: s*v[k] for k, i in ids.items() for s in (-1, 1)}
    actual = Counter(tuple(sorted(map(reorder.get, row))) for row in clauses)
    assert actual == counter, c


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gap', action='store_true')
    parser.add_argument('--all', action='store_true')
    args = parser.parse_args()
    batch = fb.cases(args.gap)
    audit_cases(batch, args.gap)
    tests = batch if args.all else batch[:3]+batch[-3:]
    for i, c in enumerate(tests):
        audit_formula(c)
        if i % 200 == 199:
            print('Progress', i+1, flush=True)
    print('Checked clauses in', len(tests), 'instances')
