"""Check the separate-round-block proposal for bobs-only Erin Triples.

Run with start_symmetry.cpp compiled as in singles-and-parts.md.
No input catalogue, precomputed callings or known counts are used.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
from subprocess import run

from check_parts import BELLS, EVEN, SLOW, ring

NEXT = {r: tuple(list(ring(r, SLOW + c))[-1] for c in '75') for r in EVEN}
SRC = defaultdict(set)
by_suffix = defaultdict(list)
for r, (p, b) in NEXT.items():
    assert p[:4] == b[:4]
    SRC[p[:4]].add(r)
    by_suffix[r[3:]].append(r)
assert all(len(v) == 3 for v in by_suffix.values())
GENERATORS = {7: '2345671', 5: '1245673'}


def count(graph):
    pending = set(graph)
    n = 0
    while pending:
        u = r = next(iter(pending))
        while u in pending:
            pending.remove(u)
            u = graph[u]
        assert u == r
        n += 1
    return n


def classify(starts):
    """Match directly. Test block parity once and keep every forced plain."""
    graph, forced = {}, set()
    for q, sources in SRC.items():
        src = sorted(sources & starts)
        dst = sorted(r for r in targets[q] if r in starts)
        assert len(dst) == len(src)
        options = [p for p in permutations(dst) if all(t in NEXT[r] for r, t in zip(src, p))]
        assert len(options) == 1 + (len(src) == 3)
        if len(options) == 2:
            assert all(u != v for u, v in zip(*options))
            # The only two matchings of a full joint differ by a 3-cycle.
            assert set(options) == {tuple(NEXT[r][i] for r in src) for i in (0, 1)}
        graph.update(zip(src, options[0]))
        if len(options) == 1:
            forced.update(r for r in src if graph[r] == NEXT[r][0])
    assert graph.keys() == set(graph.values()) == starts
    courses = 0
    for r in sorted(forced):
        if r not in forced:
            continue
        circuit = [r]
        for _ in range(6):
            circuit.append(NEXT[circuit[-1]][0])
        assert len(set(circuit)) == 7 and NEXT[circuit[-1]][0] == r
        if set(circuit) <= forced:
            forced.difference_update(circuit)
            courses += 1
    return count(graph) % 2, courses


targets = {q: {NEXT[r][0] for r in src} for q, src in SRC.items()}
assert len(targets) == 840 and all(len(v) == 3 for v in targets.values())


def prepare(p):
    """Build a binary table for each orbit of joints from the place notation."""
    tr = str.maketrans(BELLS, GENERATORS[p])

    def copies(s):
        orbit = [s]
        for _ in range(1, p):
            orbit.append(orbit[-1].translate(tr))
        assert orbit[-1].translate(tr) == s and len(set(orbit)) == p
        return orbit

    owner, rows = {}, []
    for suffix in sorted(by_suffix):
        if suffix == min(copies(suffix)):
            for r in sorted(by_suffix[suffix]):
                group = copies(r)
                assert {t[3:] for t in group} == set(copies(suffix))
                for u in group:
                    assert u not in owner
                    owner[u] = len(rows)
                    assert tuple(t.translate(tr) for t in NEXT[u]) == NEXT[u.translate(tr)]
                rows.append(group)
    assert owner.keys() == EVEN and len(rows)*p == 2520

    # The solver chooses exactly one of each consecutive triple of bits.
    # A joint uses at most six of the bits. Try every pattern there and
    # keep it precisely when the selected rows admit an ordinary matching.
    tables = []
    for q in sorted(SRC):
        if q != min(copies(q)):
            continue
        cols = sorted({owner[r] for r in SRC[q] | targets[q]})
        mask = 0
        for i in range(1 << len(cols)):
            yes = {j for h, j in enumerate(cols) if i >> h & 1}
            if len({j//3 for j in yes}) != len(yes):
                continue
            if any(all(3*(j//3)+k in cols and 3*(j//3)+k not in yes
                       for k in range(3)) for j in cols):
                continue
            a = [r for r in SRC[q] if owner[r] in yes]
            b = [r for r in targets[q] if owner[r] in yes]
            if len(a) == len(b) and any(all(t in NEXT[r] for r, t in zip(a, z))
                                        for z in permutations(b)):
                mask |= 1 << i
        tables.append(' '.join(map(str, [len(cols), mask, *cols])))
    n = 840//p
    assert len(tables) == n
    data = '\n'.join([f'{n} {n} 0', '', *tables, '1 0', '']).encode()
    return rows, data


def verify(p, rows, lines):
    tr = str.maketrans(BELLS, GENERATORS[p])
    result, seen = Counter(), set()
    for line in lines:
        weight, digits = line.split()
        assert int(weight) == 1 and len(digits)*p == 840 and set(digits) <= set(b'012')
        assert digits not in seen
        seen.add(digits)
        s = {r for i, c in enumerate(digits) for r in rows[3*i+c-48]}
        assert len(s) == len({r[3:] for r in s}) == 840
        assert {r.translate(tr) for r in s} == s
        result[classify(s)] += 1
    expected = {5: {(0, 0): 792, (0, 60): 1},
                7: {(0, 0): 32, (0, 24): 2, (1, 3): 2}}
    assert result == expected[p]
    print('Order', p, 'start sets', len(seen), flush=True)
    for (parity, forced), n in sorted(result.items()):
        print(n, 'start sets,', ['even', 'odd'][parity], 'blocks,',
              forced, 'forced plain courses', flush=True)
        assert not parity or forced


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solver')
    parser.add_argument('--seven-only', action='store_true')
    args = parser.parse_args()
    for p in ([7] if args.seven_only else [7, 5]):
        rows, data = prepare(p)
        out = run([args.solver], input=data, check=True, capture_output=True)
        lines = out.stdout.splitlines()
        nodes, leaves, tasks = map(int, out.stderr.split())
        assert leaves == len(lines) and tasks == 0
        verify(p, rows, lines)
