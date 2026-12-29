"""Two ways to change exactly 108 starts within one binary class.

Check 3 x 396, the lower bound on common starts, the choices at
equality, and four examples in a single circuit. See orbit-exchange.md.
"""

from collections import Counter, defaultdict
from pathlib import Path

from boundary import JOINTS, P, B
from boundary_space import SUFFIX
from check_fields import counts
from check_kinds import BACK, NEXT, TR, components, count, minimum, reduce_switches, switches
from check_parts import BELLS, EVEN, SLOW, ring
from local_sign import bob_complete
from orbit_classes import colouring
from same_place import fixed_bell_orbit

HEADS = ('1523764', '1534762', '1542763')
WORDS = ('BBPPPPPBBPBBBBPBBBBPPP', 'PPPPPBBPPPBBBBPBBBBPBB')
CHANGED = set('BABBAA1 ABAAB1B BA1BABA BAAAB1B AABBA1B A1BBABA '
              'ABBBAA1 ABBABA1 BBAABA1 BAABA1B BA1BAAB A1BBAAB'.split())
COMMON = set('1BAABBA ABBA1BA ABBAA1B BAA1BBA BAABBA1'.split())


def letters(r):
    return ''.join('1' if x == '1' else 'A' if x in '234' else 'B' for x in r)


Z = {r for r in EVEN if letters(r) in CHANGED}
SHARED = {r for r in EVEN if letters(r) in COMMON}


def ring_all(heads, word, times):
    assert set(word) == {'P', 'B'}
    seen = set()
    steps = {}
    parts = {}
    for head in heads:
        r = head
        part = []
        for _ in range(times):
            for call in word:
                assert r in EVEN and r not in steps
                *six, end = ring(r, SLOW + ('5' if call == 'B' else '7'))
                assert len(set(six)) == 6 and not seen.intersection(six)
                seen.update(six)
                steps[r] = end
                assert end == (P if call == 'P' else B)[r]
                r = end
            part.append(r)
        assert r == head
        parts[head] = part
    assert len(steps) == len({r[3:] for r in steps}) == len(heads)*times*len(word)
    return seen, set(steps), parts


def witness():
    assert len(Z) == 216 and len(SHARED) == 90
    labels = colouring(Z)
    assert Counter(i <= 360 for i in labels) == {True: 18, False: 54}
    assert len(fixed_bell_orbit(Z)) == 20
    assert Counter(r[0] for r in Z) == {b: 36 for b in '234567'}
    (a, x, h), (b, y, k) = [ring_all(HEADS, w, 3) for w in WORDS]
    assert a == b and len(a) == 1188
    assert x ^ y == Z and x & y == SHARED
    assert len({r[3:] for r in Z}) == 108
    assert counts(x) != counts(y)
    for head in HEADS:
        assert h[head] == [k[head][1], k[head][0], head]
        for p, g in zip((h, k), ('1342675', '1423756')):
            assert p[head][0] == head.translate(str.maketrans(BELLS, g))
        print(head, *h[head], '/', *k[head])
    s = str.maketrans(BELLS, '1567234')
    def rev(r):
        a, b, c, d, e, f, g = r
        return (a+c+b+e+d+g+f).translate(s)
    assert {rev(r) for r in x} == y
    return x, y


def obligations(*, details=False):
    """Disjoint sets each requiring a common selected row."""
    all_types = Counter()
    need = defaultdict(list)
    graph = defaultdict(set)
    for c in JOINTS:
        src, dst = set(c), {P[r] for r in c}
        s, t = src & Z, dst & Z
        all_types[len(s), len(t)] += 1
        if not s and not t:
            continue
        a, b = s | t
        graph[a].add(b)
        graph[b].add(a)
        if not s or not t:
            changed, fixed = (s, dst) if s else (t, src)
            assert len(changed) == 2 and len(fixed) == 3
            pos, = {r.index('1')+1 for r in fixed}
            # At count one both changed rows must match the sole common row.
            shared, = [r for r in fixed if all(
                r in NEXT[u] or u in NEXT[r] for u in changed)]
            assert shared in SHARED
            if pos == 1 and s:
                continue
            need[pos].append(fixed)
        else:
            u, = s
            v, = t
            if v not in NEXT[u]:
                # They must occur in the same cover, so the joint also
                # needs an unchanged source and an unchanged target.
                need['source'].append(src - Z)
                need['target'].append(dst - Z)
    assert all_types == {(0, 0): 624, (1, 1): 144, (0, 2): 36, (2, 0): 36}
    assert {key: len(v) for key, v in need.items()} == {
        1: 18, 4: 18, 5: 18, 'source': 18, 'target': 18}
    demands = [t for v in need.values() for t in v]
    assert sum(map(len, demands)) == len(set.union(*demands))
    assert all(len(t & SHARED) == 1 for t in demands)
    for tag in ('source', 'target'):
        for t in need[tag]:
            # At equality fourths and fifths are already full.
            assert {r for r in t if '1' not in r[3:5]} == t & SHARED

    for tri in SUFFIX.values():
        changed = set(tri) & Z
        if changed:
            a, b = changed
            graph[a].add(b)
            graph[b].add(a)
    assert set(graph) == Z
    remaining = set(graph)
    parts = []
    while remaining:
        todo = [min(remaining)]
        block = set(todo)
        while todo:
            near = graph[todo.pop()] - block
            block.update(near)
            todo.extend(near)
        parts.append(frozenset(block))
        remaining -= block
    assert sorted(map(len, parts)) == [8]*9 + [144]
    if details:
        return parts, demands
    return {u for u in parts if len(u) == 8}


def choices(x, small):
    base = {r[3:]: v[3:] for r, v in bob_complete(x).items()}
    assert count(base) == 21
    free, _, changes = switches(x, base)
    assert len(free) == 9 and {a | b for a, b in free} == small
    assert len(changes) == 18 and sum(n == 3 for n in counts(x).values()) == 9
    fixed, compressed, pending = reduce_switches(base, changes)
    data = [(len(c), len(t), minimum(c, t)) for c, t in components(compressed, pending)]
    assert fixed == 0 and data == [(24, 3, 1)]*3


def join_extra(head, word, index):
    """Add three 60s and one 270 to three 396s, then change three Q-sets."""
    calls = {}

    def include(start, plan):
        r = start
        for c in plan:
            assert r not in calls
            calls[r] = c
            r = NEXT[r][c == 'B']
        assert r == start

    for r in HEADS:
        include(r, WORDS[index]*3)
    for r in ('1563427', '1673425', '1753426'):
        include(r, 'PBPBBPBPBB')
    include('1324576', 'BBBPPPPBBBPPBPB'*3)
    assert len(calls) == len({r[3:] for r in calls}) == 273
    assert Counter(calls.values())['B'] == 150
    joints = ('4532 4632 4732', '2567 2675 2756')[index].split()
    totals = [7]
    for j in joints:
        at = [r for r in calls if P[r][:4] == j]
        assert len(at) == 3 and all(calls[r] == 'B' for r in at)
        for r in at:
            calls[r] = 'P'
        totals.append(count({r: NEXT[r][c == 'B'] for r, c in calls.items()}))
    assert totals == [7, 5, 3, 1]
    r = head
    for c in word*3:
        assert calls.pop(r) == c
        r = NEXT[r][c == 'B']
    assert r == head and not calls


def single_blocks():
    text = (Path(__file__).resolve().parents[1] / 'data' / 'orbit-blocks.txt').read_text()
    results = []
    for entry in text.strip().split('\n\n'):
        label, first, second = entry.splitlines()
        _, length, repeat = label.split()
        n = {'once': 1, 'thrice': 3}[repeat]
        rows = []
        starts = []
        calls = []
        for j, line in enumerate((first, second)):
            head, word = line.split()
            a, s, parts = ring_all([head], word, n)
            assert len(a) == int(length)
            if length == "1638":
                join_extra(head, word, j)
            rows.append(a)
            starts.append(s)
            calls.append(n*word.count('B'))
            print(length, head, parts[head], calls[-1], "bobs")
        x, y = starts
        assert rows[0] == rows[1] and x ^ y == Z
        for s in (x, {BACK[r] for r in x}):
            assert not any(all(r.translate(t) in y for r in s) for t in TR)
        results.append((int(length), calls))
    assert results == [(1638, [141, 141]), (3336, [288, 288]),
                       (1962, [171, 171]), (3456, [318, 291])]


if __name__ == '__main__':
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    pair = witness()
    small = obligations()
    for side in pair:
        choices(side, small)
    print("108 sixes changed, 90 common starts, minimum three blocks at equality")
    single_blocks()
