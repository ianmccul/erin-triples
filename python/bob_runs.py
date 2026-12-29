"""Plain exits from runs of bobs in Erin Triples.

See bob-runs.md. With --solver give the compiled bob_runs.cpp.
No lists of known solutions are required.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from boundary import BOBS, P, PREV
from check_parts import BELLS, EVEN, ROWS
from local_sign import TRIPLES, cyclic

PAIRS = [''.join(q) for q in permutations(BELLS, 2)]
AT = {q: i for i, q in enumerate(TRIPLES)}
TRIANGLES = [tuple(PAIRS.index((q+q)[j:j+2]) for j in range(3)) for q in TRIPLES]
ORBIT = [c for c in BOBS if c[0].endswith('67')]
assert len(ORBIT) == 12


def masks():
    """All partial matchings e -> b on four letters with e != b."""
    for k in range(5):
        for source in combinations(range(4), k):
            for target in permutations(range(4), k):
                if all(x != y for x, y in zip(source, target)):
                    yield sum(1 << (4*x+y) for x, y in zip(source, target))


MATCH = sorted(masks(), key=lambda x: (x.bit_count(), x))
assert Counter(x.bit_count() for x in MATCH) == {0: 1, 1: 12, 2: 42, 3: 44, 4: 9}
LABEL = {v: j for j, v in enumerate(MATCH)}
HEIGHT = bytes(m.bit_count() for m in MATCH)
LOW = [HEIGHT.index(k) for k in range(5)]
WIDTH = [HEIGHT.count(k) for k in range(5)]


@cache
def lookup(order):
    """Apply a permutation of the four outside letters to a matching."""
    assert sorted(order) == list(range(4))
    return bytes(LABEL[sum(1 << (4*order[x]+order[y]) for x, y in permutations(range(4), 2)
                           if m >> (4*x+y) & 1)] for m in MATCH)


def rowbit(r):
    a, b, c, _, e, _, _ = r
    outside = sorted(a+b+c+e)
    return 1 << (4*outside.index(e)+outside.index(b))


def intervals(c):
    """All 25 ways to take a nonempty run ending in one plain."""
    names = [''.join(x) for x in permutations('12345', 2)]
    for j in range(5):
        u = c[j]
        prev = PREV[u]
        used = 0
        assert prev[3] == '6' and prev[5:] == '7'+u[4]
        for d in range(5):
            v = c[(j+d) % 5]
            used |= 1 << names.index(v[3:5])
            # Distinct next suffixes b g d f and previous suffixes f c g e.
            next_key = 1 << names.index(v[1]+v[3])
            prev_key = 1 << names.index(u[2]+u[4])
            yield (used, next_key, prev_key, 2*int(v[3])-2, rowbit(v),
                   2*int(u[4])-1, rowbit(prev))


def pack(m):
    assert all(m[j].bit_count() == m[j+1].bit_count() for j in range(0, 10, 2))
    return bytes(LABEL[z] for z in m)


def six_runs():
    """Choose the six active pentagons first, then one interval in each."""
    full = (1 << 20)-1
    runs = [list(intervals(c)) for c in ORBIT]
    masks = [r[4][0] for r in runs]

    def union(active):
        w = 0
        for i in active:
            w |= masks[i]
        return w

    assert all(union(s) != full for s in combinations(range(12), 5))
    found, raw, sets = [], 0, 0
    a = [0]*10

    def choose(todo, used, nexts, prevs, valid):
        nonlocal raw
        if not todo:
            if used != full:
                return
            raw += 1
            if valid:
                found.append(pack(a))
            return
        for m, y, z, i, x, j, w in todo[0]:
            if used & m:
                continue
            good = valid and not (y & nexts or z & prevs)
            a[i] ^= x
            a[j] ^= w
            choose(todo[1:], used | m, nexts | y, prevs | z, good)
            a[i] ^= x
            a[j] ^= w

    for selection in combinations(range(12), 6):
        if union(selection) != full:
            continue
        sets += 1
        opts = []
        for i in selection:
            required = full ^ union(set(selection)-{i})
            assert required
            opts.append([r for r in runs[i] if r[0] & required == required])
        choose(sorted(opts, key=len), 0, 0, 0, True)
    assert (sets, raw, len(found)) == (112, 44880, 26520)
    assert len(found) == len(set(found))
    print("Six runs in one ordered last pair", sets, "subsets", raw,
          "partitions", len(found), "with distinct ends", flush=True)
    return sorted(found)


def profile(w):
    return tuple(HEIGHT[a] for a in w[::2])


def shapes(words):
    return Counter(''.join(map(str, sorted(profile(w)))) for w in words)


def support(pairs):
    """Which pairs of matchings occur at a vertex of a consistent triangle?"""
    before, after = defaultdict(set), defaultdict(set)
    for x, y in pairs:
        before[x].add(y)
        after[y].add(x)
    return {(x, y) for x, y in pairs if before[y] & after[x]}


def regular_slices(words):
    # For the pair 67 the outside four can be ordered so that those
    # four followed by d67 give an even permutation.
    maps = [lookup((0, 1, 3, 2) if i % 2 else (0, 1, 2, 3)) for i in range(5)]
    ports = [{(m[w[2*i]], m[w[2*i+1]]) for w in words} for i, m in enumerate(maps)]
    assert all(p == ports[0] for p in ports)
    # Any other even ordering differs by an element of A4.
    for g in sorted(EVEN):
        if g[4:] != '567':
            continue
        code = lookup(tuple(int(x)-1 for x in g[:4]))
        assert {(code[a], code[b]) for a, b in ports[0]} == ports[0]
    good = support(ports[0])
    assert len(ports[0]) == 859 and len(good) == 691
    return [{(m[x], m[y]) for x, y in good} for m in maps]


def regular(words, ports):
    assert shapes(words) == {'00222': 240, '01113': 1920,
                             '01122': 12480, '11112': 11880}
    allowed = [w for w in words if all((w[2*i], w[2*i+1]) in p for i, p in enumerate(ports))]
    assert shapes(allowed) == {'01122': 11160, '11112': 11460}
    per = Counter(profile(w) for w in allowed)
    assert Counter(per.values()) == {372: 30, 2292: 5}
    print("After the triple test", dict(shapes(allowed)), flush=True)
    return allowed


def orientation(fg, first=None):
    """An even relabelling taking 67 to fg, optionally fixing the first slot."""
    return min(g for g in EVEN if g.endswith(fg) and (first is None or g[0] == first))


def geometry(f, maps):
    """Record all 210 incidences, both neighbours and the 4-letter actions."""
    for tri in TRIANGLES:
        print(*tri, file=f)
    near = []
    for fg, g in zip(PAIRS, maps, strict=True):
        assert g in EVEN and g[5:] == fg
        near.append([PAIRS.index(edge) for d in g[:5] for edge in (d+fg[0], fg[1]+d)])
    for i, (fg, g) in enumerate(zip(PAIRS, maps, strict=True)):
        print(*(AT[cyclic(d+fg)] for d in g[:5]), file=f)
        for j in near[i]:
            print(j, near[j].index(i), file=f)
        for d in g[:5]:
            four = g[:5].replace(d, '')
            code = lookup(tuple(sorted(four).index(x) for x in four))
            assert bytes(HEIGHT[y] for y in code) == HEIGHT
            print(*(v - LOW[HEIGHT[v]] for v in code), file=f)
        # Check the two incidence conventions on every row.
        move = str.maketrans(BELLS, g)
        for c in ORBIT:
            for row in c:
                r = row.translate(move)
                a = 2*g.index(r[3])
                b = 2*g.index(r[4])+1
                assert near[i][a] == PAIRS.index(P[r][5:])
                assert near[i][b] == PAIRS.index(PREV[r][5:])
                for name, slot in ((row, a), (PREV[row], b)):
                    four = g[:5].replace(g[slot//2], '')
                    code = lookup(tuple(sorted(four).index(x) for x in four))
                    assert code[LABEL[rowbit(name)]] == LABEL[rowbit(name.translate(move))]


def write_domains(f, words):
    d = defaultdict(list)
    for w in words:
        d[profile(w)].append(bytes(a-LOW[HEIGHT[a]] for a in w))
    print(len(d), file=f)
    for p, rows in sorted(d.items()):
        print(*p, len(rows), file=f)
        for row in rows:
            print(*row, file=f)


def permute(g):
    t = str.maketrans(BELLS, g)
    return [AT[cyclic((q if g in EVEN else q[::-1]).translate(t))] for q in TRIPLES]


def write_actions(f):
    group = [permute(g) for g in sorted(ROWS)]
    assert len(set(map(tuple, group))) == 5040
    assert list(TRIPLES[:5]) == ['12'+x for x in '34567']
    print(len(group), file=f)
    for p in group:
        print(*p, file=f)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--solver', type=Path, help='compiled bob_runs.cpp')
    parser.add_argument('--layouts', action='store_true', help='stop after the distributions')
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    words = six_runs()
    ports = regular_slices(words)
    data = regular(words, ports)
    if args.solver:
        with TemporaryFile(mode='w+') as f:
            geometry(f, [orientation(fg) for fg in PAIRS])
            write_domains(f, data)
            write_actions(f)
            f.seek(0)
            cmd = [args.solver.resolve()]
            if args.layouts:
                cmd.append('--layouts')
            run(cmd, stdin=f, check=True)


if __name__ == '__main__':
    main()
