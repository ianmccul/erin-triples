"""Draw any nonempty subset of the ten lines of Wren's pentagon.

Check the 71 shapes and ring the four callings for each. Python 3.10+.
No solver, network or catalogue of six starts. Do not disable assertions.
See notes/pentagon/ten-lines.md for the construction and the price bounds.
"""
import argparse
from collections import Counter, defaultdict
import csv
from math import factorial
from functools import cache
from io import StringIO
from itertools import combinations, permutations
from pathlib import Path

import check_394 as open_check
from check_393 import check_exchanges, read_table, structure
from weeks_5002 import SHORT, replay, route, weeks

DATA = Path(__file__).resolve().parents[1] / 'data'
BELLS = '1234567'
RIM = '12634'
LINES = tuple(''.join(p) for p in combinations(sorted(RIM), 2))
ALL = frozenset(''.join(x) for x in permutations(BELLS))
U = 'PBBBBPBPBPBBBBP'
V = 'PPPBPPBPPPPBBPPPPPBPPBPBPB'
# At a full Q-set use the first four at the *next* start as its name.
TEN = frozenset('1364 1463 1632 2134 2346 3124 3612 4162 4261 4326'.split())
PAIRS = ('1236 3612', '4162 6241', '2346 4623', '4261 6142', '1632 3216',
         '1364 6413', '2134 3421', '2431 3124', '1463 6314', '2643 4326')
ADDED = frozenset('1325476 1372456 3215764 3514276 4751362 5437162 7143562'.split())
# Q-set to leave plain, bob to omit, bob to make plain, two plains for the 7ths join.
PLANS = {'A': ('3612', '1352467', '1356472', '2465317', '6325417'),
         'B': ('4261', '5314267', '5316274', '4261357', '6341257')}
KINDS = ('5002', '5039', '5040-6', '5040-7')
PRICES = dict(zip(KINDS, (387, 385, 386, 387)))
MOVES = {'3': '2135476', '1': '1325476', 'P': '2143657', 'B': '2143576', 'S': '2143567'}


def step(x, letter):
    return ''.join(x[int(i)-1] for i in MOVES[letter])


def end(r):
    a, b, c, d, e, f, g = r
    return a+c+b+e+d+g+f


@cache
def after(r, short):
    if short and r == SHORT:
        for p in '313':
            r = step(r, p)
        return step(r, 'P'), step(r, 'B')
    return open_check.nxt(r)


def line(x, y):
    return ''.join(sorted(x+y))


def names(S):
    return ' '.join(sorted(S))


WALK = '26341642312'
CHAIN = [frozenset(line(a, b) for a, b in zip(WALK, WALK[1:n+1])) for n in range(1, 11)]


def paths(good):
    """Count line orders by their last line. Then try all continuous walks."""
    tally = {frozenset(['26']): 1}
    for n in range(2, 11):
        for g in good:
            if len(g) == n:
                tally[g] = sum(tally.get(g-{e}, 0) for e in g)
    assert tally[frozenset(LINES)] == 575
    def extend(w, used, valid):
        if len(used) == 10:
            assert w[0] == w[-1]
            yield w, valid
            return
        for x in RIM:
            edge = line(w[-1], x)
            if x == w[-1] or edge in used:
                continue
            g = used | {edge}
            yield from extend(w+x, g, valid and g in good)
    wins = []
    for first in ('26', '62'):
        tries = list(extend(first, frozenset(['26']), frozenset(['26']) in good))
        assert len(tries) == len(set(tries)) == 132
        wins.extend(w for w, ok in tries if ok)
    assert wins == [WALK] and set(CHAIN) <= good and len(good) == 121
    print('All four on 121 drawings with rule B and the ten. 575 of', factorial(9), 'orders work.')
    print('Only one of the 264 continuous walks works at every step', WALK)


def originals():
    """Make all 5,040 rows in twenty blocks and verify the two halves."""
    half = {}
    starters = [('6314527', (U+'P')*2), ('1623547', V[::-1]*2),
                ('6142357', (U+'P')*2), ('1325476', V*2)]
    rows = []
    for i, (x, w) in enumerate(starters):
        block = open_check.ring(x, w)
        assert block[-1] == x
        for k in range(5):
            f = str.maketrans(RIM, RIM[k:]+RIM[:k])
            a = [y.translate(f) for y in block[:-1]]
            rows.extend(a)
            half.update((y, i//2) for y in a[::6])
    assert len(rows) == 5040 and set(rows) == ALL
    assert Counter(half.values()) == {0: 420, 1: 420}
    base = frozenset(half)
    g, triples, cost = match(base)
    assert cost == 360 and len(triples) == 20
    for src in triples.values():
        assert len({half[x] for x in src}) == 1
    assert all(half[x] == half[y] for x, y in g.items())
    return base


def exchanges(base):
    """At each corner there is one diagonal and one side to draw."""
    moves = {}
    for i, a in enumerate(RIM):
        near = line(RIM[i-1], RIM[(i+1) % 5])
        far = line(RIM[i-2], RIM[(i+2) % 5])
        eligible = {x for x in base if set(x[:3]) == set(a+'57')
                    and x[3] in near and x[4] in far}
        assert len(eligible) == 8
        for link, u, v in [(near, a+'57', '57'+a), (far, a+'75', '5'+a+'7')]:
            old = {x for x in eligible if x[:3] in (u, v)}
            assert Counter(x[:3] for x in old) == {u: 2, v: 2}
            assert {x[3:5] for x in old} == {x+y for x in near for y in far}
            new = {(u if x[:3] == v else v)+x[3:] for x in old}
            assert not base.intersection(new)
            moves[link] = old | new
    assert set(moves) == set(LINES) and len(set.union(*moves.values())) == 80
    return moves


def starts(base, moves, graph):
    s = base
    for link in graph:
        s = s ^ moves[link]
    return s


def maps(base, moves):
    """Twenty permutations preserving our Wren table, ten with reversal."""
    table = Counter(x[:4] for x in base)
    group = set()
    for name in ALL:
        perm = str.maketrans(BELLS, name)
        odd = open_check.parity(name)
        if all(table[(q[1]+q[0]+q[3]+q[2] if odd else q).translate(perm)] == n
               for q, n in table.items()):
            group.add(name)
    assert len(group) == 20
    result = []
    for a in (1, 4, 2, 3):
        for b in range(5):
            perm = str.maketrans(RIM, ''.join(RIM[(a*i+b) % 5] for i in range(5)))
            group.remove(BELLS.translate(perm))
            def image(s):
                return {(end(x) if a in (2, 3) else x).translate(perm) for x in s}
            action = {q: line(*q.translate(perm)) for q in LINES}
            assert image(base) == base
            assert all(image(moves[q]) == moves[action[q]] for q in LINES)
            result.append(action)
    assert len({tuple(d.values()) for d in result}) == 20
    return result


def drawings():
    for n in range(11):
        for subset in combinations(LINES, n):
            yield frozenset(subset)


def orbits(actions):
    seen = set()
    for g in drawings():
        if g not in seen:
            copies = {frozenset(d[x] for x in g) for d in actions}
            assert not copies & seen and g in copies and len(actions) % len(copies) == 0
            seen.update(copies)
            yield sorted(copies, key=names)
    assert len(seen) == 1024


def match(s, short=False):
    """Match starts at each joint, keeping the complete Q-sets plain."""
    src, dst = defaultdict(list), defaultdict(list)
    for x in sorted(s):
        p, b = after(x, short)
        assert p[:4] == b[:4]
        src[p[:4]].append(x)
        dst[x[:4]].append(x)
    assert src.keys() == dst.keys()
    g, triples = {}, {}
    for q, v in src.items():
        assert len(dst[q]) == len(v)
        if len(v) == 3:
            for j in (0, 1):
                assert {after(x, short)[j] for x in v} == set(dst[q])
            triples[q] = v
            g.update((x, after(x, short)[0]) for x in v)
        else:
            hits, = (p for p in permutations(dst[q])
                     if all(y in after(x, short) for x, y in zip(v, p)))
            g.update(zip(v, hits))
    assert set(g) == set(g.values()) == s
    return g, triples, sum(y == after(x, short)[1] for x, y in g.items())


def bob(g, triples, chosen, short=False):
    assert chosen <= triples.keys()
    return g | {x: after(x, short)[1] for q in chosen for x in triples[q]}


def trace(g, x, last, short=False):
    """Follow calls up to, but not including, the call at last."""
    letters, heads = [], []
    while x != last:
        assert len(heads) < len(g)
        heads.append(x)
        letters.append('PB'[after(x, short).index(g[x])])
        x = g[x]
    return ''.join(letters), heads+[last]


def all_three(plain, triples, plan):
    """Make the 5,039, then the peals with a common bell in sixths and sevenths."""
    omit, gap, change, a, b = PLANS[plan]
    g = bob(plain, triples, TEN-{omit})
    assert g[gap] == after(gap, False)[1] == after(change, False)[0]
    first = g[change]
    assert first == after(change, False)[1] and first not in after(gap, False)
    opened = g | {change: g[gap]}
    word, heads = trace(opened, first, gap)
    if len(heads) != 840:
        return {}
    out = {'5039': (first, word)}

    # Y S reverse(Z) B reverse(X) S, on renaming the initial row of X to rounds.
    sub = str.maketrans(BELLS, first)
    x, y = (r.translate(sub) for r in ('1326475', '1327456'))
    i, j = heads.index(x), heads.index(y)
    assert word[i] == word[j] == 'P'
    if i < j:
        out['5040-6'] = (heads[i+1], word[i+1:j]+'S'+word[j+1:][::-1]+'B'+word[:i][::-1]+'S')

    # Two different blocks, each opened at a plain. Join the two pairs of ends.
    assert g[a] == after(a, False)[0] and g[b] == after(b, False)[0]
    assert step(end(a), 'S') == end(b) and step(g[a], 'S') == g[b]
    u, A = trace(g, g[a], a)
    v, B = trace(g, g[b], b)
    assert set(A).isdisjoint(B) and sorted(map(len, [A, B])) == [32, 808]
    out['5040-7'] = (g[a], u+'S'+v[::-1]+'S')
    return out


def short_tests(g, triples):
    """Try all 1,024 ways of bobbing exactly one Q-set in each pair."""
    src = [x for pair in PAIRS for q in pair.split() for x in triples[q]]
    assert len(set(src)) == len(src) == 60
    where = {x: i for i, x in enumerate(src)}
    for x in g:
        trail = []
        while x not in where:
            trail.append(x)
            assert len(trail) <= 774
            x = g[x]
        for y in trail:
            where[y] = where[x]
    edge = [[where[y] for y in after(x, True)] for x in src]
    for j in range(0, 60, 3):
        assert {x for x, y in edge[j:j+3]} == {y for x, y in edge[j:j+3]}
    # The two full Q-sets of each 192. Both plain would leave a separate block.
    for i in range(0, 60, 6):
        small = [j for j in range(i, i+3) if i+3 <= edge[j][0] < i+6 and
                 edge[edge[j][0]][0] == j]
        assert len(small) == 1
        v = u = src[small[0]]
        cells = []
        while v not in cells:
            cells.append(v)
            v = g[v]
        assert v == u and len(cells) == 32 and SHORT not in cells
    for pattern in range(1024):
        k = n = 0
        while True:
            k = edge[k][int((pattern >> (k//6) & 1) == k//3 % 2)]
            n += 1
            if not k:
                break
            assert n < 60
        if n == 60:
            yield pattern


def mask_of(names):
    return sum(1 << i for i, pair in enumerate(PAIRS) if pair.split()[1] in names)


def pick_exits(base):
    """Make the ten Q-sets from the rim alone. Keep 6 off the lead."""
    by_corner = {}
    pairs = set()
    for i, h in enumerate(RIM):
        a, b, c, d = (RIM[(i+j) % 5] for j in range(1, 5))
        chosen = []
        for q, tail in ((d+c+a+b, '5'+h+'7'), (a+c+d+b, h+'57')):
            other = q[2:]+q[:2]
            for u, v in ((q, other), (other, q)):
                assert u+tail in base and open_check.ring(u+tail, U+'P')[-1] == v+tail
            pairs.add(frozenset((q, other)))
            chosen.append(other if q[0] == '6' else q)
        by_corner[h] = ' '.join(chosen)
    assert pairs == {frozenset(p.split()) for p in PAIRS}
    assert by_corner == {'1': '4326 2346', '2': '1463 1364', '6': '2134 3124',
                         '3': '4162 4261', '4': '3612 1632'}
    assert set(' '.join(by_corner.values()).split()) == TEN


def five_drawings(shapes, best, original_q):
    """Five drawings force the list. Every four still allow another answer."""
    tests = ['26', names(LINES), '12 14 26 34 36', '13 14 24 26 34 46',
             '12 13 14 16 23 26 34 46']
    forms = {g: i for i, copies in enumerate(shapes, 1) for g in copies}
    allowed = [sum(1 << k for k in range(1024) if i in best[k]) for i in range(1, 72)]
    left = (1 << 1024)-1
    for q, want, positions, total in zip(tests, [1, 71, 43, 48, 69], [1, 1, 1, 3, 4],
                                         [40, 18, 7, 2, 1]):
        i = forms[frozenset(q.split())]
        assert i == want and sum('26' in g for g in shapes[i-1]) == positions
        left &= allowed[i-1]
        assert left.bit_count() == total
        if total == 2:
            assert left == (1 << 593) | (1 << 641)
    assert left == 1 << mask_of(TEN)
    assert min((a & b & c & d).bit_count() for a, b, c, d in combinations(allowed, 4)) == 2
    # Restrict to Q-sets already fully bobbed by Weeks and require all ten lines.
    exits = {k: {p.split()[k >> j & 1] for j, p in enumerate(PAIRS)} for k in range(1024)}
    direct = [k for k in exits if exits[k] <= original_q and 71 in best[k]]
    assert len(direct) == 74
    assert [k for k in direct if len(best[k]) >= 69] == [593]
    assert set(range(1, 72))-best[593] == {65, 69}
    assert original_q-exits[593] == set('1236 1632 3124 4623 6142 6314 6413'.split())
    assert TEN-original_q == {'2134'}
    print('Five drawings leave 40, 18, 7, 2, 1 lists. No four suffice.')


def verify_short(base, moves, shapes):
    """Check the Weeks conditions and find a single list of Q-sets for all shapes."""
    _, original = weeks()
    cheap, rows = read_table()
    assert set(original) == set(rows)
    weeks_map, printed = route(original), route(rows)
    choices = structure(weeks_map, printed)
    check_exchanges(printed, choices)
    printed_q = {t[:4] for x, t in printed.items() if t[:4] in {q for p in PAIRS for q in p.split()}
                 and after(x, True)[1] == t}
    assert len(printed_q) == 10 and mask_of(printed_q) == 720
    assert set(weeks_map) == set(base ^ set.union(*moves.values()))-ADDED | {SHORT}
    assert set(printed) == set(base ^ moves['26'])-ADDED | {SHORT}
    assert {frozenset(x for p in group for x in p) for group in choices} == {
        frozenset(v) for k, v in moves.items() if k != '26'}
    assert all(len(TEN.intersection(p.split())) == 1 for p in PAIRS)
    pick_exits(base)
    selected = mask_of(TEN)
    assert selected == 641
    original_q = {v[:4] for u, v in weeks_map.items() if v[:4] in set(' '.join(PAIRS).split())
                  and after(u, True)[1] == v}
    assert len(original_q) == 17
    products, best, winning = Counter(), defaultdict(set), {}
    pairs = Counter()
    tested = 0
    for number, copies in enumerate(shapes, 1):
        for graph in copies:
            s = starts(base, moves, graph)
            assert ADDED <= s and SHORT not in s
            if '26' not in graph:
                continue
            tested += 1
            short = s-ADDED | {SHORT}
            g, triples, cost = match(short, True)
            assert cost == 357 + 6*len(graph)
            assert g[SHORT] == '2143657'
            successes = set(short_tests(g, triples))
            assert successes
            if len(graph) == 10:
                def picks(i):
                    return {pair.split()[i >> k & 1] for k, pair in enumerate(PAIRS)}
                from_weeks = [picks(i) for i in successes if picks(i) <= original_q]
                assert len(from_weeks) == 74
                seven = set('3124 3216 3612 4623 6142 6314 6413'.split())
                assert original_q-seven in from_weeks
                assert len(successes) == 534
            products.update(successes)
            pairs[len(graph)] += len(successes)
            for setting in successes:
                best[setting].add(number)
            if selected in successes:
                t = bob(g, triples, TEN, True)
                word = 'P' + trace(t, t[SHORT], SHORT, True)[0]
                assert len(word) == 834 and set(replay(word)) == set(original)
                winning[graph] = (SHORT, word)
    assert tested == 512
    assert sum(pairs.values()) == 88536 and pairs[1] == 40
    assert [key for key, v in best.items() if len(v) == 71] == [selected]
    assert len(winning) == products[selected] == 216
    assert len(best[720]) == 63 and products[720] == 160
    assert winning[frozenset(['26'])][1] != cheap
    five_drawings(shapes, best, original_q)
    print('All 512 positions containing 26 work at minimum cost. 88,536 successful choices.')
    print('One list of Q-sets reaches all 71 shapes. It works in 216 positions.')
    return winning


def ring(k, first, word, starts, edges):
    """Ring the actual changes. Keep the odd end in the original Wren names."""
    assert word.count('B') == PRICES[k]+6*edges
    assert word.count('S') == 2*int(k.startswith('5040'))
    assert first in starts
    r = first
    rows, heads, singles = [], [], []
    for i, letter in enumerate(word + ('-' if k == '5039' else '')):
        heads.append(r)
        for p in '313' if k == '5002' and not i else '31313':
            rows.append(r)
            r = step(r, p)
        if letter == 'S':
            singles.append(r[4:])
        rows.append(r)
        if letter != '-':
            r = step(r, letter)
    assert len(set(rows)) == len(rows) == int(k[:4]) + (k == '5039')
    if k == '5002':
        assert r == SHORT and rows[3] == BELLS and word[0] == 'P'
        # The short group was taken first, from three changes before rounds.
        assert rows[3:]+rows[:3] == list(replay(word))[:-1]
        assert set(heads) == starts
    else:
        assert set(rows) == ALL
        if k == '5039':
            assert r.translate(str.maketrans(first, BELLS)) == '2143765'
        else:
            assert r == first and word[-1] == 'S'
            assert [5+i for i, (x, y) in enumerate(zip(*singles)) if x == y] == [int(k[-1])]
        assert {r if open_check.parity(r) else end(r) for r in heads} == starts


def write_table(shapes, base, moves, winning):
    out = StringIO()
    writer = csv.writer(out, delimiter='\t', lineterminator='\n')
    writer.writerow(['Shape', 'Canonical lines', 'Symmetries', 'Form', 'Bobs', 'Plan',
                     'Lines used', 'Start in Wren names', 'Letters from rounds'])
    counts, shape_counts, good = Counter(), Counter(), set()
    records, coverage = {}, defaultdict(set)
    for number, copies in enumerate(shapes, 1):
        found = {}
        for graph in copies:
            ordinary = starts(base, moves, graph)
            g, triples, price = match(ordinary)
            assert price == 360 + 6*len(graph)
            for plan in PLANS:
                result = all_three(g, triples, plan)
                for k in result:
                    counts[plan, k] += 1
                    coverage[plan, k].add(number)
                if len(result) == 3:
                    found[plan, graph] = result
        for rule, graph in found:
            if rule == 'B' and graph in winning:
                good.add(graph)
        shape_counts[min(rule for rule, graph in found)] += 1
        # Prefer the continuous walk, then a placement shared by all four.
        plan, full = min(found, key=lambda p: (not (p[0] == 'B' and p[1] in CHAIN),
                                                p[1] not in winning, p[0], names(p[1])))
        short = min((g for g in copies if g in winning), key=lambda g: (g != full, names(g)))
        entries = found[plan, full] | {'5002': winning[short]}
        records[number] = []
        for k in KINDS:
            x, w = entries[k]
            graph = short if k == '5002' else full
            chosen = starts(base, moves, graph)
            if k == '5002':
                chosen = chosen-ADDED | {SHORT}
            ring(k, x, w, chosen, len(graph))
            writer.writerow([number, names(copies[0]), 20//len(copies), k, w.count('B'),
                             'Ten' if k == '5002' else plan, names(graph),
                             BELLS if k == '5002' else x, w])
            records[number].append((k, w))
    paths(good)
    assert [len(coverage['A', k]) for k in KINDS[1:]] == [71, 66, 71]
    assert len(coverage['B', '5040-6']) == 60
    assert shape_counts == {'A': 66, 'B': 5}
    assert counts == {('A', '5039'): 297, ('A', '5040-6'): 177, ('A', '5040-7'): 297,
                      ('B', '5039'): 317, ('B', '5040-6'): 147, ('B', '5040-7'): 317}
    print('First rule covers 66 shapes, second covers the remaining 5. Rang and checked all 284 callings.')
    return out.getvalue(), records


def totals(shapes):
    """Recover counts by number of lines from the three earlier distributions."""
    t = Counter()
    for k in KINDS:
        file = {'5002': '5002-qsets', '5039': '5039-qsets'}.get(k, 'peals-by-bobs')
        with (DATA/(file+'.tsv')).open(newline='') as fp:
            for r in csv.DictReader(fp, delimiter='\t'):
                if r['Bobs'] == 'Total':
                    continue
                b = int(r['Bobs'])
                if k.startswith('5040'):
                    if r['Same place'] != k[-1]:
                        continue
                    options = [(int(r['Fully bobbed Q-sets']), int(r['Peals']))]
                else:
                    options = [(int(x[2:]), int(y)) for x, y in r.items() if x.startswith('Q=')]
                for q, n in options:
                    if not n:
                        continue
                    plain = b-3*q
                    adj = {'5002': -3, '5039': (1 if plain % 6 == 1 else -2),
                           '5040-6': -1, '5040-7': 0}[k]
                    e, mod = divmod(plain-360-adj, 6)
                    assert mod == 0 and 1 <= e <= 10 and b >= PRICES[k]+6*e
                    t[k, e] += n
                    if b == PRICES[k]+6*e:
                        t[k+'min', e] += n
    assert [sum(t[k, e] for e in range(1, 11)) for k in KINDS] == [2670882, 97374548, 5592660, 4431282]
    assert sum(t['5002min', e] for e in range(1, 11)) == 88536
    out = StringIO()
    writer = csv.writer(out, delimiter='\t', lineterminator='\n')
    writer.writerow(['Lines', 'Shapes', *KINDS, *(k+' at minimum' for k in KINDS)])
    for e in range(1, 11):
        writer.writerow([e, sum(len(s[0]) == e for s in shapes),
                         *(t[k, e] for k in KINDS), *(t[k+'min', e] for k in KINDS)])
    print('Counts by lines agree with the earlier four totals.')
    return out.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', type=Path, help='create the two TSVs in this directory')
    p.add_argument('--lines', nargs='+', help='also print the four words for a drawing, e.g. 12 36')
    args = p.parse_args()
    base = originals()
    moves = exchanges(base)
    actions = maps(base, moves)
    shapes = list(orbits(actions))[1:]
    assert len(shapes) == 71 and len(list(orbits(actions[:10]))) == 136
    assert all(any('26' in d for d in s) for s in shapes)
    assert sum(len(s) for s in shapes) == 1023
    count = Counter(x[:4] for x in base)
    given, _, start_394 = open_check.printed()
    assert count == given and start_394 == base ^ moves["16"]
    assert {starts(base, moves, g) for g in drawings()} == open_check.all_sets(count)
    print('Ten exchanges and all 1,024 settings checked, 71 nonempty shapes.')
    winning = verify_short(base, moves, shapes)
    body, examples = write_table(shapes, base, moves, winning)
    for file, content in [('ten-lines.tsv', body), ('ten-line-counts.tsv', totals(shapes))]:
        if args.write:
            with (args.write/file).open('x', newline='') as fp:
                fp.write(content)
        else:
            assert (DATA/file).read_bytes() == content.encode()
    html = DATA.parent/'callings'/'ten-lines.html'
    if not args.write:
        embedded = html.read_text(encoding='utf-8').split('<script type="text/plain" id="callings">\n')
        assert len(embedded) == 2 and embedded[1].split('</script>')[0] == body
        print('The offline page has exactly the checked TSV.')
    if args.lines:
        if any(len(word) != 2 or ''.join(sorted(word)) not in LINES for word in args.lines):
            p.error('pick pairs of distinct corners from 1, 2, 6, 3 and 4')
        wanted = frozenset(line(*q) for q in args.lines)
        number, = (i for i, copies in enumerate(shapes, 1) if wanted in copies)
        print('Shape', number, names(wanted))
        for k, word in examples[number]:
            print(k, word.count('B'), 'bobs')
            print(word)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O. Assertions are part of the check.')
    main()
