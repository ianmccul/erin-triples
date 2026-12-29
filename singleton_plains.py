"""A singleton plain in Erin Triples. See singleton-plains.md.

The short check uses Python only. Pass --solver /path/to/singleton_search
to check the stronger bound for each bell. Neither check needs example data.
"""

import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations
from math import comb
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

from boundary import B, D, P
from check_kinds import BACK, SWAP, TR
from check_parts import BELLS, EVEN, ROWS as ALL_ROWS
from local_sign import TRIPLES, cyclic
from product_tests import ROWS, SUFFIX, WORDS

PAIRS = [''.join(p) for p in permutations(BELLS, 2)]
CENTRE = [p for p in PAIRS if '1' in p]
AROUND = [t for t in TRIPLES if '1' in t]
assert AROUND == TRIPLES[:30] and len(CENTRE) == 12
assert all(len(SUFFIX[s]) == 3 and SUFFIX[s] == sorted(SUFFIX[s]) for s in SUFFIX)


def rear(r):
    return cyclic(r[3] + r[5:])


def mirror(r):
    return (r[:5] + r[6] + r[5]).translate(SWAP)


def check_actions():
    for r in EVEN:
        u = mirror(r)
        assert u in EVEN and mirror(u) == r
        assert mirror(B[r]) == B[u]
        assert mirror(P[r]) == B[D[u]] and mirror(B[D[r]]) == P[u]
        assert BACK[r] == ''.join(r[i] for i in (0, 2, 1, 4, 3, 6, 5)).translate(SWAP)
        for step in P, B:
            v = step[r]
            assert step[BACK[v]] == BACK[r]
            assert BACK[r][:4] == (v[1]+v[0]+v[3]+v[2]).translate(SWAP)
            assert rear(BACK[v]) == cyclic(rear(r)[::-1].translate(SWAP))


def profiles():
    """Enumerate matchings of the 12 input slots to the 12 output slots.

    A slice word contains four outgoing trits followed by four incoming
    trits, least significant first. Each digit skips its own index.
    """
    result = {}
    word = [0]*3
    count = [0]*16
    used_plain = [False]*16
    total = 0
    steps = [[] for _ in range(12)]
    for j in range(12):
        d, e = divmod(j, 4)
        for x in (d, (d-1) % 3):
            for b in range(4):
                if b != e:
                    steps[j].append((1 << (4*x+b), 4*e+b, x,
                                     3**e * (b-(b > e)), 3**(4+b) * (e-(e > b))))

    def visit(j, used):
        nonlocal total
        if j == 12:
            total += 1
            k = sum(c == 1 and p for c, p in zip(count, used_plain))
            key = tuple(word)
            assert result.setdefault(key, k) == k
            return
        d = j//4
        for bit, h, x, a, b in steps[j]:
            if used & bit:
                continue
            if not count[h]:
                used_plain[h] = d != x
            count[h] += 1
            word[d] += a
            word[x] += b
            visit(j+1, used | bit)
            word[x] -= b
            word[d] -= a
            count[h] -= 1

    visit(0, 0)
    assert total == 190_992 and len(result) == 178_473
    assert Counter(result.values()) == {0: 4353, 1: 19368, 2: 37944, 3: 45912,
                                        4: 33480, 5: 17856, 6: 15528, 7: 1584,
                                        8: 216, 9: 2208, 12: 24}
    print("Local permutations", total, "distinct profiles", len(result), flush=True)
    return result


def digits(word):
    return [(word//3**j) % 3 for j in range(8)]


def mismatches(word):
    a = digits(word)
    left = {(e, b+(b >= e)) for e, b in enumerate(a[:4])}
    right = {(e+(e >= b), b) for b, e in enumerate(a[4:])}
    delta = left ^ right
    if len({e for e, b in delta}) == len({b for e, b in delta}) == len(delta):
        return len(delta)//2
    return None


@cache
def letters(fg):
    return ''.join(t for t in BELLS if t not in fg)


@cache
def ports(fg):
    """For each possible d give the triple, rotation and four conversion tables.

    A trit pair at outside letter e specifies the two starts for defg and
    edfg. The same pair read at e instead of d must have reversed order.
    """
    result = []
    for d in letters(fg):
        t = cyclic(d+fg)
        table = []
        for e in letters(fg).replace(d, ''):
            out = SUFFIX[d+e+fg]
            inc = SUFFIX[e+d+fg]
            other = letters(fg).replace(d, '').replace(e, '')
            assert ''.join(sorted(r[1] for r in out)) == ''.join(sorted(r[2] for r in inc)) == other
            side = [3*next(i for i, r in enumerate(out) if r[1] == a)
                    + next(i for i, r in enumerate(inc) if r[2] == c)
                    for c in other for a in other]
            assert sorted(side) == list(range(9))
            table.append(side)
        result.append((TRIPLES.index(t), t.index(d), table))
    return result


def pair_rows(fg, signals):
    """Join all five slice words, checking the two trits at every meeting."""
    codes, index = [], []
    for j, (_, _, table) in enumerate(ports(fg)):
        options = {}
        match = defaultdict(list)
        for u in signals:
            a = digits(u)
            key = tuple(col[a[h] + 3*a[h+4]] for h, col in enumerate(table))
            options[u] = key
            match[key[:j]].append(u)
        codes.append(options)
        index.append(match)

    def visit(w):
        j = len(w)
        if j == 5:
            yield w
            return
        v = [codes[i][u][j-1] for i, u in enumerate(w)]
        for u in index[j][tuple((q % 3)*3 + q//3 for q in v)]:
            yield from visit(w+(u,))

    ans = list(visit(()))
    assert len(ans) == len(set(ans)) == 1290
    return ans


@cache
def selected(fg, w):
    choices = []
    for i, d in enumerate(letters(fg)):
        a = digits(w[i])
        for h, e in enumerate(letters(fg).replace(d, '')):
            j = ports(fg)[i][2][h][a[h]+3*a[h+4]]//3
            choices.append(SUFFIX[d+e+fg][j])
    return frozenset(choices)


def representatives(fg, words, group):
    """Take orbits of pair choices under even relabellings fixing fg."""
    by_set = {selected(fg, w): w for w in words}
    assert len(by_set) == len(words)
    unseen = set(words)
    for a, w in by_set.items():
        if w not in unseen:
            continue
        orbit = {by_set[frozenset(r.translate(g) for r in a)] for g in group}
        assert w in orbit <= unseen
        unseen -= orbit
        yield w, len(orbit)
    assert not unseen


def masks(words, i):
    result = defaultdict(int)
    for j, w in enumerate(words):
        result[w[i]] |= 1 << j
    return result


def short_check(tables, pair):
    """Enforce agreement on a whole word at each pair/triple incidence."""
    edges = defaultdict(list)
    other = [masks(tables, k) for k in range(3)]
    for p, fg in enumerate(PAIRS):
        for i, (t, k, _) in enumerate(ports(fg)):
            q = 42+t
            a, b = masks(pair[fg], i), other[k]
            assert a.keys() <= b.keys()
            edges[p].append((q, [(a[x], b[x]) for x in b]))
            edges[q].append((p, [(b[x], a[x]) for x in b]))

    def reduce(allowed, todo):
        while todo:
            i = todo.pop()
            for j, table in edges[i]:
                new = allowed[j]
                for a, b in table:
                    if not a & allowed[i]:
                        new &= ~b
                if not new:
                    return False
                if new != allowed[j]:
                    allowed[j] = new
                    todo.add(j)
        return True

    domains = [(1 << 1290)-1]*42 + [(1 << len(tables))-1]*70
    assert reduce(domains, set(range(42)))
    assert [x.bit_count() for x in domains] == [804]*42 + [1716]*70
    assert all(sum(bool(a & domains[i]) for a, b in table) == 180
               for i in edges for j, table in edges[i])
    root = PAIRS[0]
    remaining = [w for j, w in enumerate(pair[root]) if domains[0] >> j & 1]
    group = [g for g in TR if root.translate(g) == root]
    cases = list(representatives(root, remaining, group))
    assert len(cases) == 18 and sum(n for w, n in cases) == 804
    for w, n in cases:
        candidate = domains.copy()
        candidate[0] = 1 << pair[root].index(w)
        assert not reduce(candidate, {0})
    print("No singleton plains: 804 pair choices, 1716 triple choices,"
          " 18 root orbits, all contradictory.", flush=True)


def action(g):
    """Action on oriented triples containing 1, with reversal for odd g."""
    tr = str.maketrans(BELLS, g)
    return tuple(AROUND.index((t if g in EVEN else '1'+t[2]+t[1]).translate(tr))
                 for t in AROUND)


ACTIONS = [action(g) for g in ALL_ROWS if g[0] == '1']
assert len(set(ACTIONS)) == 720


def orbits(k):
    seen = set()
    for exc in combinations(range(30), k):
        if exc in seen:
            continue
        orbit = {tuple(sorted(a[j] for j in exc)) for a in ACTIONS}
        assert exc in orbit and not seen.intersection(orbit)
        seen.update(orbit)
        yield exc
    assert len(seen) == comb(30, k)


def root_cases(exc, pair):
    bad = {AROUND[t] for t in exc}
    full = [p for p in CENTRE if all(p not in t+t for t in bad)]
    group = [g for g in TR if '1'.translate(g) == '1'
             and {t.translate(g) for t in bad} == bad]

    def rate(p):
        neighbours = sum(p[1] == q[0] and p[0] != q[1] or
                         p[0] == q[1] and p[1] != q[0] for q in full)
        return sum(p.translate(g) == p for g in group), neighbours

    p = max(full, key=rate)
    stabilizer = [g for g in group if p.translate(g) == p]
    return p, list(representatives(p, pair[p], stabilizer))


def row_index(r):
    fg = r[5:]
    other = letters(fg)
    i = other.index(r[3])
    j = other.replace(r[3], '').index(r[4])
    return 60*PAIRS.index(fg)+12*i+3*j+SUFFIX[r[3:]].index(r)


def geometry(stream, local):
    print(len(local), file=stream)
    for w, k in local.items():
        print(*w, k, file=stream)
    for fg in CENTRE:
        print(PAIRS.index(fg), file=stream)
        for t, k, table in ports(fg):
            print(t, k, *(v for row in table for v in row), file=stream)
    write_joints(stream)


def write_joints(stream):
    print(*WORDS, file=stream)
    assert {row_index(r) for r in EVEN} == set(range(2520))
    for row in ROWS[:840]:
        t = rear(row[0])
        assert all(rear(r) == t for r in row[:3])
        assert all(cyclic(r[4:]) == t for r in row[3:])
        print(TRIPLES.index(t), *map(row_index, row), file=stream)


def check_bell(solver, local, pair, low, high):
    cases = []
    with TemporaryFile(mode="w+") as stream:
        geometry(stream, local)
        for k in range(low, high+1):
            choices = list(orbits(k))
            assert len(choices) == [1, 1, 4, 13, 58, 235][k]
            for exc in choices:
                p, reps = root_cases(exc, pair)
                cases.append(exc)
                print(k, *exc, CENTRE.index(p), len(reps), file=stream)
                for w, size in reps:
                    print(*w, size, file=stream)
        print(-1, file=stream)
        stream.seek(0)
        totals = defaultdict(Counter)
        with Popen([solver], stdin=stream, stdout=PIPE, text=True) as proc:
            for exc in cases:
                line = proc.stdout.readline()
                fields = line.split()
                assert fields and fields[0] == "checked", (exc, line)
                values = list(map(int, fields[1:]))
                k = len(exc)
                assert tuple(values[:k+1]) == (k, *exc)
                leaves, raw, probes, nodes = values[k+1:]
                totals[k].update(cases=1, leaves=leaves, labelled=raw, probes=probes, nodes=nodes)
                print("Checked", *(AROUND[t] for t in exc), "leaves", leaves,
                      "labelled", raw, "needing probes", probes, "branches", nodes, flush=True)
            assert not proc.stdout.read() and proc.wait() == 0
        for k, stats in totals.items():
            print(k, dict(stats), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", type=Path, help="compiled singleton_search.cpp")
    parser.add_argument("--through", type=int, choices=range(6), default=3,
                        help="largest number of exceptional triples to test at bell 1")
    parser.add_argument("--first", type=int, choices=range(6), default=0,
                        help="skip smaller cases for a separate batch")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep Python assertions enabled.")
    if args.first > args.through:
        parser.error("--first exceeds --through")
    check_actions()
    local = profiles()
    tables = [w for w, k in local.items() if not k]
    signals = sorted({a for w in tables for a in w})
    delta = {w: mismatches(w) for w in range(3**8)}
    assert Counter(delta.values()) == {None: 6276, 0: 9, 1: 216, 2: 60}
    assert signals == [w for w, h in delta.items() if h is not None]
    pair = {p: pair_rows(p, signals) for p in PAIRS}
    short_check(tables, pair)
    if args.solver:
        check_bell(args.solver.resolve(), local, pair, args.first, args.through)


if __name__ == "__main__":
    main()
