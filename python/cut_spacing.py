"""How near could two true cuts of a 5,002 be?

The default Python check needs no compiler. It treats all passages of
length at most 36 and checks the eight survivors by ringing them.
Use --input to prepare the C++ search, --audit with its output files.
See cut-spacing.md.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path

from back_calls import BELLS, ROUNDS, WEEKS, OTHER, candidates
from different_5002 import ordered, ring
from rotate_calls import FRONT, CUTS, PURE, TAU, image, orbit, rename, special

LISTS = sorted(m for m in candidates() if PURE not in m)
assert len(LISTS) == len(set(LISTS)) == 184
LENGTHS = (36, 42, 48, 51, 54, 57, 60, 63, 66, 69, 72, 75, 78, 81, 84)
SIZES = (8, 4, 8, 52, 8, 16, 204, 76, 344, 336, 736, 1944, 2064, 5528, 7248)


@cache
def orders(h):
    # Relabel the back four only, in the inverse order at the cut.
    return '123'+''.join(BELLS[h.index(x)] for x in PURE)


@cache
def shift(s):
    return rename(s, TAU)


def direct_check(w, h, m):
    """Read the short passage with full steps and compare the actual sets."""
    rows = list(passage(w))
    if len(w) <= 36 or w[0] == w[-1] == 'P':
        assert rows == ring(ordered(w)+'13')[::6]
    assert rows[0] == ROUNDS and rows[-1] == h
    assert h[:3] in FRONT and h[3:] in CUTS[1:]
    seen = {r[3:] for r in rows[:-1]}
    assert len(seen) == len(w) and not seen.intersection(m)
    assert h[3:] not in seen and h[3:] not in m
    after = {shift(s) for s in seen}
    remaining = (seen | set(m))-after
    assert len(remaining) == 6 and remaining == set(image(m, h[:3]+PURE))
    return image(m, orders(h))


def small():
    """A different implementation. Use actual sets and the single bound +10."""
    @cache
    def members(s):
        return orbit(s)

    @cache
    def steps(r):
        return tuple(rename(ring(letter+'31313')[-1], r) for letter in '75')

    answers = set()
    limit = 36
    seen = set()

    def visit(r, word, touched):
        s = r[3:]
        if s in seen:
            return
        if word and r[:3] in FRONT:
            # Any shifted labels newly needed must come from the six
            # omissions. Check the names directly, independently of cost.
            shifted = {shift(v) for v in seen}
            extra = shifted-seen
            if len(extra) <= 5:
                for k, m in enumerate(LISTS):
                    if s in m or seen.intersection(m) or not extra.issubset(m):
                        continue
                    if (seen | set(m))-shifted == set(image(m, r[:3]+PURE)):
                        answers.add((word, r, k))
        if len(word) >= limit:
            return
        enlarged = touched | members(s)
        if len(enlarged) > limit+10:
            return
        seen.add(s)
        p, b = steps(r)
        visit(p, word+'P', enlarged)
        visit(b, word+'B', enlarged)
        seen.remove(s)

    visit(ROUNDS, '', frozenset())
    assert len(answers) == 8 and {len(w) for w, _, _ in answers} == {36}
    return answers


def load(files):
    jobs = {}
    common = None
    answers = set()
    totals = Counter()
    for file in files:
        with file.open() as f:
            pending = []
            for line in f:
                fields = line.split()
                if fields[0] == 'path':
                    _, n, h, k, w = fields
                    assert len(w) == int(n) and set(w) <= {'P', 'B'} and 0 <= int(k) < 184
                    pending.append((w, h, int(k)))
                else:
                    assert fields[0] == 'done'
                    d, p, q, simple, seen, closed, tested, count = map(int, fields[1:])
                    assert simple in [0, 1] and d >= 36 and 0 <= p < q <= 256
                    assert p not in jobs and len(pending) == count and seen >= closed >= tested
                    if common is None:
                        common = (d, q, simple)
                    assert common == (d, q, simple)
                    jobs[p] = count
                    for w, h, k in pending:
                        idx = int(w[:8].replace('P', '0').replace('B', '1'), 2)
                        assert idx % q == p and len(w) <= d
                        assert (w, h, k) not in answers
                        answers.add((w, h, k))
                    totals.update(visited=seen, cut=closed, tested=tested, matches=count)
                    pending = []
            assert not pending
    limit, parts, simple = common
    assert len(jobs) == parts and sum(jobs.values()) == len(answers)
    print('Length limit', limit, 'parts', parts, 'simple', bool(simple))
    print('Totals', dict(totals))
    return limit, answers


def pattern(w):
    """Recognize the representative beginning with a plain."""
    if w[:4] != 'PPBB':
        return False
    x = w[4]
    y = 'B' if x == 'P' else 'P'
    k = (len(w)-6)//3
    u = w[5:4+k]
    return w == 'PPBB'+x+2*(u+y)+u+x+'B'


def family(w):
    return {(w, '2316745', 143), (w[::-1], '2316745', 140),
            ('B'+w[1:], '2315647', 146), (w[:0:-1]+'B', '2315764', 140)}


@cache
def standard_step(r, letter):
    return rename(ring(('7' if letter == 'P' else '5')+'31313')[-1], r)


def passage(w):
    r = ROUNDS
    yield r
    for c in w:
        r = standard_step(r, c)
        yield r


def unfinished(w, m):
    """Try to rule out the remaining passage using only local necessities.

    Return True if a contradiction has not been found. The predecessor
    of rounds must actually reach TAU with the extra 1.3 restored.
    """
    from collections import defaultdict
    from different_5002 import ALL
    from rotate_calls import even

    rows = {r for r in ALL if even(r) and r[3:] not in m
            and (r[3:] != PURE or r == ROUNDS)}
    groups, before, after = (defaultdict(set) for _ in range(3))
    for r in sorted(rows):
        groups[r[3:]].add(r)
        for c in 'PB':
            s = standard_step(r, c)
            if s[3:] == PURE:
                if s != TAU:
                    continue
                s = ROUNDS
            if s in rows:
                after[r].add(s)
                before[s].add(r)
    assert len(groups) == 834
    seq = list(passage(w))
    used = set(seq)
    if not used <= rows:
        return False

    def force(a, b):
        for x in after[a]-{b}:
            before[x].discard(a)
        for x in before[b]-{a}:
            after[x].discard(b)
        after[a] &= {b}
        before[b] &= {a}

    for a, b in zip(seq, seq[1:]):
        force(a, b)
    while True:
        last = len(rows), len(used), sum(map(len, after.values()))
        for g in groups.values():
            if not g & rows or len(g & used) > 1:
                return False
            if len(g & rows) == 1:
                used |= g & rows
            if g & used:
                rows -= g-used
        for r in sorted(rows):
            for forwards, graph in ((True, after), (False, before)):
                options = graph[r] & rows
                if not options:
                    if r in used:
                        return False
                    rows.remove(r)
                    break
                if r in used and len(options) == 1:
                    s, = options
                    used.add(s)
                    if forwards:
                        force(r, s)
                    else:
                        force(s, r)
        if last == (len(rows), len(used), sum(map(len, after.values()))):
            return True


def pure_check():
    """The small graph used in the bound of eight true cuts."""
    from back_calls import triple
    from itertools import permutations, combinations
    from rotate_calls import even

    def edge(s):
        d, e, f, g = s
        return triple(d+f+g), triple(e+f+g)

    edges = {''.join(t): edge(''.join(t)) for t in permutations(PURE)}
    assert len(edges) == len(set(edges.values())) == 24
    left = {x for s, (x, y) in edges.items() if even(s)}
    right = {x for s, (x, y) in edges.items() if not even(s)}
    assert len(left) == len(right) == 4 and not left & right
    for s, (x, y) in edges.items():
        assert (x in left) == even(s) == (y in right)
    for size in (1, 3):
        for rest in combinations(sorted(set(edges)-{PURE}), size-1):
            count = Counter()
            for s in (PURE, *rest):
                x, y = edges[s]
                count[x] += 1
                count[y] -= 1
            for h in CUTS[1:]:
                if h not in rest:
                    delta = count.copy()
                    delta[edges[PURE][0]] -= 1
                    delta[edges[h][0]] += 1
                    assert any(v % 3 for v in delta.values())
    assert all(2*n+p >= 204 for n in range(99, 835) for p in range(1, 24)
               if p not in (1, 3) and (n-p) % 3 == 0)
    assert 2*36+1 + 2*96+1 + 7*204 > 2*834+23


def audit(limit, answers, quick):
    assert {r for r in answers if len(r[0]) <= 36} == quick
    sizes, structure, minima = Counter(), Counter(), {}
    digest = sha256()
    bank, plain, open_plain = set(), [], []
    for w, h, k in sorted(answers):
        n = len(w)
        m = LISTS[k]
        z = direct_check(w, h, m)
        assert z in LISTS and m != z
        j = LISTS.index(z)
        sizes[n] += 1
        key = w[0]+w[-1], h, k, j
        structure[key] += 1
        minima[key] = min(minima.get(key, n), n)
        digest.update(f'{w} {h} {k}\n'.encode())
        if n <= 84 and pattern(w):
            bank.update(family(w))
        if w[0] == w[-1] == 'P':
            plain.append((n, k, j))
            if unfinished(w, m):
                open_plain.append((n, k, j))
        if n <= 98:
            p, t = special(m)
            u, v = special(z)
            assert h[:3] == '231' and p.index(t) == u.index(v)
            if p.index(t) == 3:
                assert k == 140 or (k == 139 and n == 96)
            else:
                assert j == 170 or (j == 179 and n == 96)
    print('Lengths and survivors', sorted(sizes.items()))
    print('Ends, cut row, lists, minimum and number')
    for a, b, k, j in sorted(structure):
        key = a, b, k, j
        print(a, b, k, j, minima[key], structure[key])
    print('Digest of ordered passages', digest.hexdigest())
    print('Plain at both ends', sorted(Counter(plain).items()))
    print('Still possible at both plains', sorted(Counter(open_plain).items()))
    assert bank == {v for v in answers if len(v[0]) <= 84}
    assert not any(n <= 98 for n, _, _ in open_plain)
    assert LISTS[146] == OTHER and LISTS[176] == WEEKS
    if limit >= 84:
        assert {n: c for n, c in sizes.items() if n <= 84} == dict(zip(LENGTHS, SIZES))
    if limit >= 98:
        assert {n: c for n, c in sizes.items() if 84 < n <= 98} == {
            87: 13900, 90: 25892, 93: 40400, 96: 85400}
        assert Counter(v for v in plain if v[0] <= 98) == {(96, 140, 161): 3, (96, 143, 170): 3}
        pure_check()
        print('Checked the bound of eight cuts')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--input', type=Path)
    mode.add_argument('--audit', type=Path, nargs='+')
    args = p.parse_args()
    if args.input:
        args.input.write_text(''.join(' '.join(m)+'\n' for m in LISTS))
        return
    quick = small()
    for w, h, k in sorted(quick):
        print(w, h, k, 'to', LISTS.index(direct_check(w, h, LISTS[k])))
    if args.audit:
        limit, answers = load(args.audit)
    else:
        limit, answers = 36, quick
    audit(limit, answers, quick)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    main()
