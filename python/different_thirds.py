"""Two singles with different pairs in thirds. See notes/singles/different-thirds.md.

Run from anywhere with Python 3.10+ and assertions enabled. The row check
needs only fifths.py and the calling. The subsequent fixed-count proof
uses the joint and front-cube routines, without the catalogue of 60 kinds.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path

from fifths import BELLS, end, even, ring, single, verify

CALLING = Path(__file__).resolve().parents[1] / 'callings' / '2904-different-thirds.txt'
X, Y = '1234567', '2143567'
R, S = end('3412765'), end('4321765')


def outgoing(t):
    return single(end(t))[:4]


def replay():
    blocks = [tuple(line.split()) for line in CALLING.read_text().splitlines()
              if line and not line.startswith('#')]
    sizes = [2904, 696, 468, 168, 42, 42] + [30]*24
    z = verify('Erin', blocks, sizes, 422, ['567', '765'])
    for (start, w), half in zip(blocks[:4], (242, 58, 39, 14), strict=True):
        assert w == w[:half]*2
    assert blocks[0][0] == X
    assert [(i, a, b) for i, j, a, p, b in ring(*blocks[0]) if p == '567'] == [
        (242, end(R), end(S)), (484, Y, X)]
    n = Counter(t[:4] for t in z)
    m = Counter(map(outgoing, z))
    assert n-m == Counter(['1234', '2143']) and m-n == Counter(['3412', '4321'])
    for group in combinations(BELLS, 4):
        key = ''.join(group)
        first = Counter(t[2] for t in z if sorted(t[:4]) == list(group))
        other = Counter(q[2] for q in m.elements() if sorted(q) == list(group))
        assert other == dict.fromkeys(key, 6)
        if key == '1234':
            assert first == dict(zip(key, (5, 5, 7, 7)))
            print('Thirds on', key, *[first[b] for b in key], 'against 6 6 6 6')
        else:
            assert first == other
    return z, n, m


def cuts(n):
    """Derive the possible pairs of singles from the first list alone."""
    # The four discrepancies force {3,4} in thirds at the even single
    # and {1,2} in thirds at the odd single. The front parities agree.
    even_pairs = [q for q in ('1234', '1243') if n[q] and n[single(q+'567')[:4]]]
    assert even_pairs == ['1234']
    tails = [''.join(p) for p in permutations('567')]
    for a in tails:
        if not even('1234'+a):
            continue
        for b in tails:
            if even('3412'+b):
                continue
            x, y = '1234'+a, '2143'+a
            r, s = end('3412'+b), end('4321'+b)
            assert single(x) == y and single(end(r)) == end(s)
            yield x, y, r, s


def filter_options(options, cut, n, m):
    """Reserve the four ends, then propagate incompatible singleton choices."""
    from check_fields import cube
    from check_kinds import DST, NEXT, SRC
    x, y, r, s = cut
    d = {k: [a for a in choices if all(t in a for t in cut if cube(t) == k)]
         for k, choices in options.items()}
    if not all(d.values()):
        return None
    rules = []
    for q in SRC:
        a, b = cube(min(SRC[q])), cube(min(DST[q]))
        assert a != b
        left, right = SRC[q]-{r,s}, DST[q]-{x,y}
        size = m[q] - len(SRC[q] & {r,s})
        assert size == n[q] - len(DST[q] & {x,y})
        assert all(len(w & left) == size for w in d[a])
        assert all(len(w & right) == size for w in d[b])
        if size == 1:
            rules.append((a, b, left, right))
    while True:
        before = sum(map(len, d.values()))
        for a, b, left, right in rules:
            good = [(u,v) for u in d[a] for v in d[b]
                    if next(iter(v & right)) in NEXT[next(iter(u & left))]]
            if not good:
                return None
            d[a] = sorted({u for u,v in good}, key=sorted)
            d[b] = sorted({v for u,v in good}, key=sorted)
        if before == sum(map(len, d.values())):
            break
    # Every combination must now be compatible, not just each choice
    # with some choice on the opposite side.
    for a,b,left,right in rules:
        assert all(next(iter(v & right)) in NEXT[next(iter(u & left))]
                   for u in d[a] for v in d[b])
    return d


def exchanges(z, n, m):
    from check_fields import cube, fillings
    grouped = defaultdict(set)
    for t in z:
        grouped[cube(t)].add(t)
    assert len(grouped) == 70
    options = {k: fillings(v) for k,v in grouped.items()}
    # Each joint side belongs to a single cube. For each fixed fifth
    # bell the multiset of front rotations is fixed by the second list.
    for k, choices in options.items():
        counts = Counter(map(outgoing, grouped[k]))
        assert all(Counter(map(outgoing, a)) == counts for a in choices)
    candidates = list(cuts(n))
    assert len(candidates) == 9
    kept = {t: d for t in candidates if (d := filter_options(options, t, n, m))}
    assert set(kept) == {(X,Y,R,S)}
    d = kept[X,Y,R,S]
    assert Counter(map(len, d.values())) == {1:40, 2:24, 4:6}
    changes = []
    for k, choices in d.items():
        diffs = [grouped[k] ^ a for a in choices]
        small = [v for v in diffs if len(v) == 8]
        assert len(small) <= 2 and len(choices) == 2**len(small)
        assert all(len(t & z) == 4 and len({r[3:] for r in t}) == 4 for t in small)
        assert all(not a & b for a,b in combinations(small, 2))
        assert set(map(frozenset, diffs)) == {
            frozenset().union(*u) for j in range(len(small)+1) for u in combinations(small,j)}
        changes.extend(small)
    assert len(changes) == 36
    print('One pair of singles out of nine. Independent exchanges', len(changes))
    return changes


def routing(z):
    """Ordinary calls with all complete Q-sets plain. Close the paths artificially."""
    from check_kinds import DST, NEXT, SRC
    g, full = {}, {}
    assert {X,Y,R,S} <= z
    for q in sorted(SRC):
        a, b = sorted((z & SRC[q])-{R,S}), sorted((z & DST[q])-{X,Y})
        assert len(a) == len(b)
        opts = [dict(zip(a, t)) for t in permutations(b)
                if all(v in NEXT[u] for u,v in zip(a,t))]
        if len(a) == 3:
            p, h = ({u:NEXT[u][i] for u in a} for i in (0,1))
            assert len(opts) == 2 and p in opts and h in opts
            g.update(p)
            full[q] = {u[3:]:v[3:] for u,v in h.items()}
        else:
            only, = opts
            g.update(only)
    assert sum(NEXT[u][1] == v for u,v in g.items()) == 374
    assert len(g) == 838 and len(full) == 20
    g.update({R:X, S:Y})  # Bookkeeping links only. Neither is a call.
    assert g.keys() == set(g.values()) == z
    return {t[3:]:v[3:] for t,v in g.items()}, full


def components(base, changes):
    """Undirected components of all possible arrows on the 840 suffixes."""
    edges = defaultdict(set)
    for p in [base] + changes:
        for a,b in p.items():
            edges[a].add(b)
            edges[b].add(a)
    todo = set(base)
    while todo:
        group = {min(todo)}
        queue = list(group)
        for a in queue:
            for b in edges[a] - group:
                group.add(b)
                queue.append(b)
        todo -= group
        here = [p for p in changes if p.keys() & group]
        assert all(p.keys() <= group for p in here)
        yield {u:base[u] for u in group}, here


def settings(base, changes):
    """Minimum and maximum circuits in a small piece."""
    from check_kinds import count
    assert len(changes) <= 6
    counts = []
    for flags in product((0,1), repeat=len(changes)):
        h = base.copy()
        for yes, p in zip(flags, changes):
            if yes:
                h.update(p)
        counts.append(count(h))
    return min(counts), max(counts)


def bounds(z, moves):
    base, full = routing(z)
    touched = set(full)
    changes = []
    for v in moves:
        joints = {q for t in v for q in (t[:4], outgoing(t))}
        assert len(joints) == 8 and not joints & touched
        touched.update(joints)
        h, f = routing(z ^ v)
        assert f == full
        changes.append({u:t for u,t in h.items() if base[u] != t})
    all_changes = changes + list(full.values())
    assert len(set().union(*all_changes)) == sum(map(len, all_changes))
    assert all({base[u] for u in p} == set(p.values()) for p in all_changes)
    # R -> X and S -> Y close two separate paths in every setting.
    # Putting back the two real singles joins the paths in one block.
    groups = list(components(base, all_changes))
    assert Counter((len(b),len(d)) for b,d in groups) == {
        (5,0):24, (42,3):1, (78,5):1, (116,8):1, (242,20):2}
    assert not any(X[3:] in b and Y[3:] in b for b,d in groups)
    b, d = next((b,d) for b,d in groups if len(b) == 42)
    assert settings(b,d) == (3,3)
    lower = len(groups)-1+2
    assert lower == 30
    # At 374 bobs there are just the 36 exchanges. The largest
    # enumeration now has 64 possibilities.
    plain = list(components(base, changes))
    cases = Counter((len(b),len(d),*settings(b,d)) for b,d in plain)
    assert cases == {(5,0,1,1):24, (18,0,1,1):10, (42,3,3,3):7,
                     (74,3,2,4):1, (86,6,3,7):2}
    minimum = sum(k*copies for (size,j,k,t),copies in cases.items()) - 1
    assert minimum == 62
    assert 374 + 3*((minimum-lower)//2) == 422
    print('Minimum blocks', lower, 'and at that minimum at least 422 bobs.')
    print('With the 20 Q-sets plain, 374 bobs and at least', minimum, 'blocks.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--rows-only', action='store_true', help='Skip the fixed-count proof')
    parser.add_argument('--starts', type=Path, help='Write the 840 even starts on one line')
    args = parser.parse_args()
    starts, n, m = replay()
    if args.starts:
        args.starts.write_text(' '.join(sorted(starts))+'\n')
    if not args.rows_only:
        bounds(starts, exchanges(starts, n, m))
