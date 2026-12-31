"""The four 4,410s on table 11 of Erin Triples, up to rotation and reversal.

Requires Python 3.10 or later and only the standard library. The sole input
is the column of first-four counts. All the calls, diagrams and 21 compulsory
blocks are recovered from this column. Use --write only on new files.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
from pairing_tables import BELLS, NAMES, EVEN, FRONTS, groups, fillings, tables, check

ROOT = Path(__file__).resolve().parents[1]
TABLE = dict(tables())[11]
RINGS = {
    'A': '123 234 347 476 576 165 125'.split(),
    'B': '137 375 275 245 246 146 136'.split(),
    'C': '172 267 263 356 354 154 174'.split(),
}
LARGE = '273 167 142 457 153 364 256'.split()
# Each of these has A as the one going in the opposite direction.
# 0 goes forward on the printed ring, 1 goes backward.
RECIPES = [((1, 0, 0), (1, 2)), ((1, 0, 0), (1, 3)),
           ((0, 1, 1), (1, 3)), ((0, 1, 1), (1, 3, 5))]


def strike(r, pn):
    out = list(r)
    for i in range(0, pn-1, 2):
        out[i], out[i+1] = r[i+1], r[i]
    for i in range(pn, 7, 2):
        out[i], out[i+1] = r[i+1], r[i]
    return ''.join(out)


def six(x):
    rows = [x]
    for pn in (3, 1, 3, 1, 3):
        rows.append(strike(rows[-1], pn))
    return tuple(rows), (strike(rows[-1], 7), strike(rows[-1], 5))


SIX, NEXT = {}, {}
SOURCES, TARGETS = defaultdict(list), defaultdict(list)
for X in sorted(EVEN):
    SIX[X], NEXT[X] = six(X)
    P, B = NEXT[X]
    check(P[:4] == B[:4] and P != B and P in EVEN and B in EVEN, 'call')
    SOURCES[P[:4]].append(X)
    TARGETS[X[:4]].append(X)


def front(x):
    a, b, c = x[:3]
    return min(a+b+c, b+c+a, c+a+b)


def geometry():
    check(set(SOURCES) == set(TARGETS) == set(FRONTS), 'joint names')
    by_tail = defaultdict(list)
    for x in EVEN:
        by_tail[x[3:]].append(x)
    check(len(by_tail) == 840, 'suffix count')
    extent = []
    for a, b, c in by_tail.values():
        check(front(a) == front(b) == front(c) and
              set(SIX[a]) == set(SIX[b]) == set(SIX[c]), 'rotations')
        extent.extend(SIX[a])
    check(tuple(sorted(extent)) == NAMES, 'the 840 sixes must partition the rows')
    check(Counter(TABLE.values()) == {0: 231, 1: 378, 2: 231}, 'table 11')


def domains():
    """Each cyclic front three has 12 sixes. Use the numbers on both sides."""
    d = {k: list(fillings(k, layout, TABLE)) for k, layout in groups()}
    check(Counter(map(len, d.values())) == {1: 21, 2: 49}, 'initial choices')
    # At a joint used once reject an option with no possible partner.
    changed = True
    while changed:
        changed = False
        for q, n in TABLE.items():
            if n != 1:
                continue
            a, b = SOURCES[q], TARGETS[q]
            left, = {front(x) for x in a}
            right, = {front(y) for y in b}
            check(left != right, 'loop')
            good = [(u, v) for u in d[left] for v in d[right]
                    if any(y in v for x in a if x in u for y in NEXT[x])]
            for j, key in enumerate((left, right)):
                keep = [u for u in d[key] if any(pair[j] == u for pair in good)]
                if keep != d[key]:
                    check(keep, ('lost all choices at', key))
                    d[key] = keep
                    changed = True
    widths = {k: len(a-b) for k, opts in d.items() if len(opts) == 2 for a, b in [opts]}
    check(Counter(widths.values()) == {4: 21, 9: 7}, 'switch sizes')
    check(sorted(k for k, w in widths.items() if w == 4) == sorted(sum(RINGS.values(), []))
          and sorted(k for k, w in widths.items() if w == 9) == sorted(LARGE), 'ring labels')
    return d


def joints(d):
    """Try every local choice. Record the condition for each possible bob."""
    tests, conditions = [], {}
    score = Counter()
    for q, n in TABLE.items():
        if not n:
            continue
        s, t = SOURCES[q], TARGETS[q]
        keys = sorted({front(x) for x in s+t if len(d[front(x)]) == 2})
        opts = {}
        bobs = defaultdict(list)
        for bits in product((0, 1), repeat=len(keys)):
            given = dict(zip(keys, bits))

            def selected(x):
                k = front(x)
                return x in d[k][given.get(k, 0)]

            a, b = [x for x in s if selected(x)], [x for x in t if selected(x)]
            check(len(a) == len(b) == n, ('counts', q))
            perms = [order for order in permutations(b) if all(y in NEXT[x] for x, y in zip(a, order))]
            check(len(perms) == 1, ('no unique matching', q, bits))
            arcs = dict(zip(a, perms[0]))
            opts[bits] = arcs
            for x, y in arcs.items():
                if y == NEXT[x][1]:
                    bobs[x].append(set(given.items()))
        tests.append((keys, opts))
        for x, assignments in bobs.items():
            need = set.intersection(*assignments)
            # This identifies the whole condition, not just its forced bits.
            check(len(assignments) == 2**(len(keys)-len(need)), 'nonrectangular condition')
            conditions[x] = need
        # The bob total is a constant plus a sum of terms on individual keys.
        costs = {bs: sum(NEXT[x][1] == y for x, y in arcs.items()) for bs, arcs in opts.items()}
        baseline = costs[(0,)*len(keys)]
        score['base'] += baseline
        delta = [costs[tuple(int(i == j) for j in range(len(keys)))]-baseline for i in range(len(keys))]
        for k, z in zip(keys, delta):
            score[k] += z
        check(all(c == baseline + sum(b*w for b, w in zip(bs, delta))
                  for bs, c in costs.items()), 'interaction in bob total')
    check(all(score[k] == 0 for k in sum(RINGS.values(), [])), 'small changes affect score')
    check(all(abs(score[k]) == 6 for k in LARGE), 'nine-six cost')
    low = {k: int(score[k] < 0) for k in LARGE}
    check(score['base'] + sum(score[k]*low[k] for k in LARGE) == 483, 'base score')
    return tests, conditions, low


def bob_blocks(conditions):
    """List the 504 potential blocks of five bobs, identifying the 42 possible."""
    forced, extras = [], {}
    seen = set()
    for x in sorted(EVEN):
        if x in seen:
            continue
        loop = [x]
        for _ in range(4):
            loop.append(NEXT[loop[-1]][1])
        check(len(set(loop)) == 5 and NEXT[loop[-1]][1] == x and
              not seen.intersection(loop), 'five bobs')
        seen.update(loop)
        if not all(y in conditions for y in loop):
            continue
        need = set().union(*(conditions[y] for y in loop))
        if len(dict(need)) != len(need):
            continue
        if not need:
            forced.append(x)
        else:
            check(len(need) == 2 and frozenset(need) not in extras, 'unexpected extra block')
            extras[frozenset(need)] = x
    check(len(seen)//5 == 504 and len(forced) == len(extras) == 21, 'bob blocks')
    check(len({''.join(sorted(x[5:])) for x in forced}) == 21, 'tail pairs')
    # Every small choice points to exactly one neighbour. An extra five
    # occurs exactly when two adjacent points are pointing at one another.
    forward, edges = {}, {}
    for ring in RINGS.values():
        for u, v in zip(ring, ring[1:]+ring[:1]):
            need, = [q for q in extras if set(dict(q)) == {u, v}]
            edges[u, v] = extras[need]
            forward[u] = dict(need)[u]
    for u, v in edges:
        check(extras[frozenset([(u, forward[u]), (v, 1-forward[v])])] == edges[u, v],
              'neighbour rule')
    return sorted(forced), edges, forward


def circuits(given, tests):
    nxt = {}
    for keys, opts in tests:
        nxt.update(opts[tuple(given[k] for k in keys)])
    check(len(nxt) == 840 and set(nxt) == set(nxt.values()), 'not a permutation')
    seen = set()
    for x in nxt:
        if x in seen:
            continue
        loop = []
        while x not in seen:
            seen.add(x)
            loop.append(x)
            x = nxt[x]
        check(x == loop[0], 'open circuit')
        yield loop


def run(x, word):
    rows = []
    for letter in word:
        check(letter in 'PB', 'call')
        rows.extend(SIX[x])
        x = NEXT[x][letter == 'B']
    check(x == rows[0], 'not round')
    return rows


def word(loop):
    return ''.join('PB'[NEXT[x].index(y)] for x, y in zip(loop, loop[1:]+loop[:1]))


def rotations(w):
    return [w[j:]+w[:j] for j in range(len(w))]


def canonical(w):
    return min(rotations(w)+rotations(w[::-1]))


def predicted():
    """A cycle of the three rings doubles the distances on the large seven."""
    result = {}
    for i, (directions, marks) in enumerate(RECIPES, 1):
        for j in range(3):
            dirs = directions[-j:] + directions[:-j]
            for offset in range(7):
                high = tuple(sorted(1 + ((a-1)*2**j+offset) % 7 for a in marks))
                check((dirs, high) not in result, 'repeated prediction')
                result[dirs, high] = i
    return result


def check_generators(d, forward, low):
    """Act on the actual choices, including the rows where no change is possible."""
    ordered = forward | low
    rings = list(RINGS.values())
    for g, shift, factor, turn in [('4765321', 1, 1, 0), ('1375642', 0, 2, 1)]:
        tr = str.maketrans(BELLS, g)
        check(g in EVEN and all(TABLE[q.translate(tr)] == n for q, n in TABLE.items()),
              'table symmetry')
        for i, ring in enumerate(rings):
            moved = [front(k.translate(tr)) for k in ring]
            target = rings[(i+turn) % 3]
            first = target.index(moved[0])
            check(moved == target[first:]+target[:first], 'ring direction')
        for i, key in enumerate(LARGE):
            check(front(key.translate(tr)) == LARGE[(factor*i+shift) % 7], 'position')
        for k, opts in d.items():
            j = front(k.translate(tr))
            for b, rows in enumerate(opts):
                translated = {x.translate(tr) for x in rows}
                check(translated == d[j][b ^ ordered.get(k, 0) ^ ordered.get(j, 0)],
                      'transformed choices')
    check(len({''.join(sorted(pair)) for k in LARGE for pair in permutations(k, 2)}) == 21,
          'pairs of bells on the seven triples')


def winners(d, tests, low, forced, forward):
    answer = {}
    totals = {}
    for directions in product((0, 1), repeat=3):
        small = {k: forward[k] ^ b for b, ring in zip(directions, RINGS.values()) for k in ring}
        tally = Counter()
        for bits in product((0, 1), repeat=7):
            marks = tuple(j+1 for j, b in enumerate(bits) if b)
            given = small | {k: low[k] ^ b for k, b in zip(LARGE, bits)}
            loops = list(circuits(given, tests))
            check(sorted(min(z) for z in loops if len(z) == 5) == forced, 'extra or missing five')
            if len(loops) != 22:
                continue
            long, = [z for z in loops if len(z) != 5]
            w = word(long)
            check(len(w) == 735 and w.count('B') == 378 + 6*len(marks), 'length or bobs')
            starts = set().union(*(v[given.get(k, 0)] for k, v in d.items()))
            check({r for z in loops for r in z} == starts, 'wrong starts')
            extent = run(long[0], w)
            for x in forced:
                extent.extend(run(x, 'BBBBB'))
            check(tuple(sorted(extent)) == NAMES and Counter(x[:4] for x in starts) == Counter(TABLE),
                  'not a true extent on table 11')
            tally[w.count('B')] += 1
            answer[directions, marks] = long
        totals[directions] = tally
    recipe = predicted()
    check(answer.keys() == recipe.keys() and len(answer) == 84, 'different solutions')
    classes = {key: canonical(word(answer[key])) for key in RECIPES}
    check(len(set(classes.values())) == 4, 'coincident classes')
    for key, long in answer.items():
        check(canonical(word(long)) == classes[RECIPES[recipe[key]-1]], 'class mismatch')
    rooted = {v for w in classes.values() for z in (w, w[::-1]) for v in rotations(z)}
    check(len(rooted) == 5880, 'short period or symmetry')
    print('Ring directions    390 bobs   396 bobs')
    for dirs, result in totals.items():
        print('     '+''.join('FB'[v] for v in dirs), f"{result[390]:14} {result[396]:10}")
    print('84 labelled covers, four cyclic words up to reversal, 5,880 words from rounds.')
    return [answer[key] for key in RECIPES]


def print_choices(d, forward, low):
    position = {k: r for r, ring in RINGS.items() for k in ring}
    position.update({k: str(i) for i, k in enumerate(LARGE, 1)})
    lines = ['Front\tBack\tGroup\tForward or low\tBackward or high']
    for k, opts in sorted(d.items()):
        j = (forward | low).get(k, 0)
        first = {x[3:]: x for x in opts[j]}
        second = {x[3:]: x for x in opts[-1-j] if len(opts) == 2 and x not in opts[j]}
        for tail in sorted(first):
            lines.append('\t'.join([k, tail, position.get(k, '-'), first[tail], second.get(tail, '-')]))
    check(len(lines) == 841, 'wrong number of sixes')
    return '\n'.join(lines)+'\n'


def print_blocks(forced, edges):
    lines = ['Condition\tSix 1\tSix 2\tSix 3\tSix 4\tSix 5']
    for kind, x in [('Always', x) for x in forced] + [
            (f'{u} forward, {v} backward', r) for (u, v), r in edges.items()]:
        z = [x]
        for _ in range(4):
            z.append(NEXT[z[-1]][1])
        lines.append('\t'.join([kind]+z))
    return '\n'.join(lines)+'\n'


def callings(loops, forced):
    lines = ['Four 4410s of Erin Triples', '',
             'All four start at rounds. Read each line across.',
             'P means 3.1.3.1.3.7 and B means 3.1.3.1.3.5.',
             'Each group of ten letters gives 60 changes.',
             'The last column gives the next six start.',
             'The same 21 blocks of five bobs complete each to an extent in 22 blocks.']
    shared = set.intersection(*map(set, loops))
    root = min(shared)
    rename = str.maketrans(root, BELLS)
    check(len(shared) == 624 and root == '1235764', 'common start')
    short = sorted(x.translate(rename) for x in forced)
    rest = [x for r in short for x in run(r, 'BBBBB')]
    for i, (z, (directions, high)) in enumerate(zip(loops, RECIPES), 1):
        j = z.index(root)
        w = word(z[j:]+z[:j])
        rows = run(BELLS, w)
        check(tuple(sorted(rows+rest)) == NAMES, 'wrong complementary blocks')
        check(rows[::6] == [r.translate(rename) for r in z[j:]+z[:j]], 'different starts')
        dirs = ' '.join('FB'[x] for x in directions)
        marked = ' '.join(map(str, high))
        lines += ['', f'{i}.  {w.count("B")} bobs.  Rings {dirs}.  Mark {marked}.', '',
                  'Sixes      Calls in groups of ten                                               End row']
        for j in range(0, len(w), 60):
            t = min(j+60, len(w))
            text = ' '.join(w[l:l+10] for l in range(j, t, 10))
            lines.append(f'{j+1:3}-{t:3}    {text:65}    {rows[6*t % len(rows)]}')
    lines += ['', 'The 21 separate 30s', '',
              'From each row below ring BBBBB to return to that row.', '']
    for j in range(0, 21, 7):
        lines.append('   '.join(short[j:j+7]))
    lines += ['', f'For comparison with table 11, the original {root} has become rounds.',
              'F and B on the rings mean forward and backward along the printed list.']
    return '\n'.join(lines)+'\n'


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write', action='store_true', help='create new output files instead of checking them')
    args = cli.parse_args()
    geometry()
    d = domains()
    tests, requirements, low = joints(d)
    forced, edges, forward = bob_blocks(requirements)
    check_generators(d, forward, low)
    print('42 fixed groups and 28 binary choices, with a unique calling in every setting.')
    print('21 compulsory blocks of five bobs and 21 others on three rings of seven.')
    long = winners(d, tests, low, forced, forward)
    check(len(set(long[2])-set(long[3])) == 9, 'last change of setting')
    outputs = {'data/4410-starts.tsv': print_choices(d, forward, low),
               'data/4410-fives.tsv': print_blocks(forced, edges),
               'callings/four-4410s.txt': callings(long, forced)}
    for relative, s in outputs.items():
        dest = ROOT / relative
        if args.write:
            with dest.open('x', encoding='utf-8', newline='\n') as f:
                f.write(s)
        check(dest.read_bytes() == s.encode('utf-8'), ('different file', relative))
        print('Checked', relative)


if __name__ == '__main__':
    main()
