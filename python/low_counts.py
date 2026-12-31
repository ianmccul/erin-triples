"""Check the returned starts against the sixes and against the five count tables.

The individual sets for one pentagon system are encoded in sorted order
by a string of digits each, one digit per orbit of ordered back fours.
The compressed copies are for checking the positives, not for searching.
"""
import csv
import lzma
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations

from pairing_drawings import DATA, IN, NAMES, NEXT, OUT, STARTS, TAILS, act, pairs
from fewer_pairings import (GENERATORS, PAIRINGS, all_pairs, cyclic, normalizer,
                            problem, rename)

JOINTS = sorted(IN)


def even(x):
    return sum(a>b for i,a in enumerate(x) for b in x[i+1:]) % 2 == 0


def pentagons(g):
    systems = [a for a in combinations(PAIRINGS, 5) if all_pairs(a) and rename(a, g) == a]
    assert len(systems) == {2: 2, 3: 3, 5: 1}[len(cyclic(g))]
    assert {rename(systems[-1], t) for t in normalizer(g)} == set(systems)
    return systems


def permitted(g, keep):
    a = pentagons(g)[-1]
    return a if keep else tuple(x for x in PAIRINGS if x not in a)


@lru_cache(maxsize=1)
def labels():
    with (DATA/'first-four-counts.tsv').open() as f:
        header, *ns = csv.reader(f, delimiter='\t')
    assert [row[0] for row in ns] == JOINTS
    result = {}
    # For a positive it suffices to supply one renaming giving its counts.
    # An odd renaming reverses the blocks too, swapping abcd with badc.
    for table, bell in [(4,'5'), (6,'5'), (7,'5'), (27,'5'), (30,'4')]:
        col = header.index(f'Kind {table}')
        for reverse in (False, True):
            q = [(a[1]+a[0]+a[3]+a[2] if reverse else a, int(row[col]))
                 for a, row in zip(JOINTS, ns)]
            for perm in permutations(NAMES):
                if perm[int(bell)-1] != '7' or even(perm) == reverse:
                    continue
                name = ''.join(perm)
                tr = str.maketrans(NAMES, name)
                n = {w.translate(tr): k for w,k in q}
                code = bytes(n[w] for w in JOINTS)
                old = result.setdefault(code, (table, name))
                assert old[0] == table
    return result


def signs(one, hit):
    """Build one legal permutation of the selected starts, in each column.

    At a joint with three sources there are two matchings. They differ by
    a 3-cycle, so either has the same sign. All other matchings are unique.
    """
    to = defaultdict(int)
    for q in JOINTS:
        src, dst = OUT[q], IN[q]
        total = 0
        for n in range(4):
            for a in combinations(src, n):
                for b in combinations(dst, n):
                    ways = [v for v in permutations(b)
                            if all(y in NEXT[x] for x,y in zip(a,v))]
                    assert len(ways) == (2 if n == 3 else int(n != 1 or b[0] in NEXT[a[0]]))
                    if not ways:
                        continue
                    mask = one
                    for x in src:
                        mask &= hit(x) if x in a else ~hit(x)
                    for y in dst:
                        mask &= hit(y) if y in b else ~hit(y)
                    assert not total & mask
                    total |= mask
                    for x,y in zip(a, ways[0]):
                        to[x,y] |= mask
        assert total == one

    # Read sources from last to first. For each destination, add modulo
    # two the number of earlier (already visited) destinations below it.
    # A Fenwick tree stores the parities of prefixes, for all words at once.
    rank = {x:i+1 for i,x in enumerate(STARTS)}
    tree = [0]*(1+len(rank))
    odd = 0
    for x in reversed(STARTS):
        a,b = NEXT[x]
        assert to[x,a] + to[x,b] == hit(x)
        for y in (a,b):
            mask = to[x,y]
            i = rank[y]-1
            while i:
                odd ^= mask & tree[i]
                i -= i & -i
            i = rank[y]
            while i < len(tree):
                tree[i] ^= mask
                i += i & -i
    assert odd == 0


def counts(g, allowed, owner, raw, review=None):
    """Check as columns. Each byte independently stores one 0, 1, 2 or 3."""
    p = len(cyclic(g))
    width = 840//p
    size, extra = divmod(len(raw), width)
    assert size and not extra and set(raw) <= set(b'012')
    words = [raw[i:i+width] for i in range(0, len(raw), width)]
    assert words == sorted(set(words))
    one = int.from_bytes(b'\1'*size, 'little')
    test = [bytes(int(x == d+48) for x in range(256)) for d in range(3)]
    bits = [int.from_bytes(raw[i::width].translate(m), 'little')
            for i in range(width) for m in test]
    def hit(x):
        return bits[owner[x]]
    pred = defaultdict(list)
    for x, (a, b) in NEXT.items():
        pred[a].append(x)
        pred[b].append(x)
    for suffix, rows in TAILS.items():
        assert sum(hit(x) for x in rows) == one
        for x in rows:
            assert owner[x] == owner[act(x, g)]
            if x[5] == '7' and pairs(x) not in allowed:
                assert hit(x) == 0
    counts = {}
    for q in JOINTS:
        m = sum(hit(x) for x in OUT[q])
        assert len(IN[q]) == len(OUT[q]) == 3
        assert m == sum(hit(y) for y in IN[q])
        for x in OUT[q]:
            a, b = NEXT[x]
            assert not hit(x) & ~(hit(a) | hit(b))
        for x in IN[q]:
            a, b = pred[x]
            assert not hit(x) & ~(hit(a) | hit(b))
        counts[q] = m.to_bytes(size, 'little')
    # The only choices in a 3-by-3 joint are two matchings at count three.
    # With one target we checked adjacency. With two, a perfect matching
    # always exists because the three missing edges are disjoint.
    for q in JOINTS:
        assert {frozenset(set(IN[q])-set(NEXT[x])) for x in OUT[q]} == {
            frozenset({x}) for x in IN[q]}
    signs(one, hit)
    by_pair = defaultdict(int)
    for x in STARTS:
        by_pair[x[5], pairs(x)] |= hit(x)
    for b in NAMES:
        totals = sum(v for (c, a), v in by_pair.items() if c == b).to_bytes(size, 'little')
        if b == '7':
            assert set(totals) == {len(allowed)}
        else:
            assert set(totals) == {15}
    # Keep only one column per joint orbit, after checking equality.
    reps = [q for q in JOINTS if min(act(q, h) for h in cyclic(g)) == q]
    assert len(reps) == width
    order = {act(q,h): i for i,q in enumerate(reps) for h in cyclic(g)}
    assert all(counts[q] == counts[act(q,g)] for q in JOINTS)
    seen = Counter(map(bytes, zip(*(counts[q] for q in reps))))
    found = {}
    for entry, freq in seen.items():
        code = bytes(entry[order[q]] for q in JOINTS)
        table, name = labels()[code]
        assert table in ((4,6) if len(allowed) == 5 else (7,27,30))
        found[(table, name, code.count(3))] = freq
    assert sum(found.values()) == size
    if review is not None:
        review(g, allowed, hit, counts)
    return found


def rename_words(raw, owner, t):
    """Apply an even renaming that preserves the cyclic subgroup."""
    width = len(set(owner.values()))//3
    action = {owner[x]:owner[act(x,t)] for x in STARTS}
    assert all(action[owner[x]] == owner[act(x,t)] for x in STARTS)
    assert sorted(action.values()) == list(range(3*width))
    out = bytearray(len(raw))
    for i in range(width):
        v = [action[3*i+k] for k in range(3)]
        j, = {w//3 for w in v}
        table = bytes.maketrans(b'012', bytes(48+w%3 for w in v))
        out[j::width] = raw[i::width].translate(table)
    return bytes(out)


FREQUENCIES = {
    (2,5): [(4, 0, 65536), (6, 20, 64), (6, 20, 64)],
    (3,5): [(4, 0, 1024)],
    (5,5): [(4, 0, 64), (6, 20, 4)],
    (2,10): [(7, 40, 64), (7, 40, 64), (27, 0, 1024), (30, 0, 1)],
    (3,10): [(27, 0, 64), (27, 0, 64), (30, 0, 1), (30, 0, 1)],
    (5,10): [(7, 40, 4)]}


def solutions(cap, review=None):
    import struct
    from hashlib import sha256
    from fewer_pairings import label
    raw = {}
    with lzma.open(DATA/'symmetric-starts.xz', 'rb') as f:
        while v := f.read(6):
            p, n, size = struct.unpack('>BBI', v)
            assert (p, n) in FREQUENCIES and (p, n) not in raw
            raw[p,n] = f.read(size*(840//p))
            assert size == sum(k for _,_,k in FREQUENCIES[p,n])
    result = {}
    for (p,n), expected in sorted(FREQUENCIES.items()):
        if n > cap:
            continue
        g = GENERATORS[p]
        allowed = permitted(g, n == 5)
        _, owner = problem(g, allowed)
        s = raw[p,n]
        found = counts(g, allowed, owner, s, review)
        assert sorted((t, q, count) for (t, _, q), count in found.items()) == expected
        w = 840//p
        if (p,n) == (2,10):
            words = [s[i:i+w].decode() for i in range(0,len(s),w)]
            assert sha256(''.join(v+'\n' for v in sorted(words)).encode()).hexdigest() == (
                '6c1c1ea37efb44562068d8b84f6606a3fd518fb55e1a08a009ad7644e3e8427a')
        for (t, name, q), count in sorted(found.items()):
            print(f'Order {p}, {n:2d} pairings, table {t:2d} renamed {name}, {q:2d} Q-sets, {count:,} choices')
        for system in pentagons(g):
            t = min(t for t in normalizer(g) if rename(pentagons(g)[-1], t) == system)
            a = rename(allowed,t)
            choices = rename_words(s, owner, t)
            hashes, names = [], Counter()
            positions = sorted({i//3 for x,i in owner.items() if x[5] == '7'})
            lists = {}
            for i in range(0,len(s),w):
                word = choices[i:i+w]
                hashes.append(sha256(word).digest())
                key = bytes(word[j] for j in positions)
                if key not in lists:
                    part = {x for x, k in owner.items() if x[5] == '7' and word[k//3] == 48+k%3}
                    lists[key] = label(g,a,part)
                names[lists[key]] += 1
            assert len(set(hashes)) == len(hashes) and len(lists) == len(names)
            result[g,a] = (hashes, names)
    return result
