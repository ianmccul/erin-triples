"""Erin5002. Generate the 393-bob calling from Richard Weeks's 5,002.

Python 3.10+ with assertions enabled. For a standalone run supply the
public JSON definition from https://api.complib.org/composition/124721.
With no input file, use the local transcription in weeks_5002.py.
The reduced calling and the 40 answers are not inputs to the search.

    python3 -B erin5002.py weeks.json > calling.tsv
    python3 -B erin5002.py --all > letters.txt
    python3 -B erin5002.py weeks.json --check-393 175562.json 175562rows.json > calling.tsv

See weeks-5002.md for the fixed-count proof. No global claim is made.
"""

import argparse
import json
import sys
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product
from pathlib import Path

ROUNDS = '1234567'


def grid(word):
    """The Complib Calling tab, with the course lengths in the last cells."""
    assert len(word) == 834 and set(word) == set('PB')
    rows = ['\t'.join(map(str, range(1, 15)))]
    for i in range(0, len(word), 14):
        course = word[i:i+14]
        row = ['-' if x == 'B' else '' for x in course]
        row[-1] += ':'
        rows.append('\t'.join(row + ['']*(14-len(row))))
    return '\n'.join(rows) + '\n'


def read_grid(text):
    """Reconstruct the public API's list of calls and the 834 letters."""
    top, *body = text.splitlines()
    assert top.split('\t') == list(map(str, range(1, 15))) and len(body) == 60
    tokens, word = [], []
    for i, line in enumerate(body):
        cols = line.split('\t')
        assert len(cols) == 14 and line.count(':') == 1
        n = 14 if i < 59 else 8
        for j, cell in enumerate(cols, 1):
            assert cell in ('', '-', ':', '-:') and cell.endswith(':') == (j == n)
            if j > n:
                assert not cell
                continue
            if cell.startswith('-'):
                tokens.append(f'–{j}')
                word.append('B')
            else:
                word.append('P')
            if j == n:
                tokens.append(f':{j}')
    return ''.join(word), ' '.join(tokens)


def original(data):
    """Read Weeks's public calling without relying on the local transcription."""
    assert data['id'] == 124721 and data['length'] == 5002 and data['stage'] == 7
    assert data['startRowIndex'] == 0 and data['callDefaultSpecifier'] == 'far'
    assert not data['partheads'] and not data['callDefinitions']
    method, = data['methodDefinitions']
    assert method['title'] == 'Erin Triples' and method['placeNotation'] == '7,3.1.3'
    assert method['placeNotationLength'] == 6
    assert method['leadPositions'] == [{'name': 'LE', 'position': 1}]
    parts = []
    hits = set()
    for token in data['calling'].split():
        i = int(token[1:])
        if token[0] == ':':
            assert i == (14 if len(parts) < 59 else 8)
            parts.append(''.join('B' if j in hits else 'P' for j in range(1, i+1)))
            hits = set()
        else:
            assert token[0] in '–-' and i not in hits
            hits.add(i)
    word = ''.join(parts)
    assert not hits and len(parts) == 60 and word.count('B') == 468
    assert read_grid(grid(word)) == (word, data['calling'].replace('-', '–'))
    return word


def change(r, place):
    s = list(r)
    for i in (*range(0, place-1, 2), *range(place, 7, 2)):
        s[i], s[i+1] = s[i+1], s[i]
    return ''.join(s)


def ring(word):
    assert len(word) == 834 and word[0] == 'P'
    rows = [ROUNDS]
    for c in word:
        for place in [5 if c == 'B' else 7, 3, 1, 3, 1, 3]:
            rows.append(change(rows[-1], place))
    assert rows[-3:] == [ROUNDS, '1325476', '3124567']
    assert len(rows) == 5005 and len(set(rows[:5002])) == 5002
    # Each call is at the first change of a Complib division.
    # The following starts use the six beginning *after* the call.
    starts = rows[1:5000:6]
    assert len(starts) == len({r[3:] for r in starts}) == 834
    return rows[:5003], starts


def generate(word):
    rows, starts = ring(word)
    short = starts[-1]
    assert short == '3215476'
    n = Counter(r[:4] for r in starts)

    @cache
    def successors(r):
        s = r
        for x in ([3, 1, 3] if r == short else [3, 1, 3, 1, 3]):
            s = change(s, x)
        return change(s, 7), change(s, 5)

    def outgoing(r):
        return successors(r)[0][:4]

    # Propagate the possibilities for each suffix and each joint.
    suffix, source, target = (defaultdict(set) for _ in range(3))
    for t in starts:
        for r in ([t] if t == short else [t, t[1:3]+t[0]+t[3:], t[2]+t[:2]+t[3:]]):
            suffix[r[3:]].add(r)
            source[outgoing(r)].add(r)
            target[r[:4]].add(r)
    active = set().union(*suffix.values())
    forced = set()
    tests = [(s, [{r} for r in s]) for s in suffix.values()]
    for j in source.keys() | target.keys():
        s = source[j] | target[j]
        states = {frozenset(x+y) for x in permutations(source[j], n[j])
                  for y in permutations(target[j], n[j])
                  if all(b in successors(a) for a, b in zip(x, y))}
        tests.append((s, states))
    while True:
        before = len(active), len(forced)
        for s, states in tests:
            valid = [v for v in states if v <= active and forced & s <= v]
            assert valid
            active.difference_update(s - set().union(*valid))
            forced.update(valid[0].intersection(*valid[1:]))
        if (len(active), len(forced)) == before:
            break
    assert before == (870, 798) and forced <= set(starts) <= active

    def match(chosen):
        """Minimise cost at each joint without imposing connectedness."""
        g = {}
        for j, m in n.items():
            src = sorted(source[j] & chosen)
            dst = sorted(target[j] & chosen)
            if len(src) != m or len(dst) != m:
                return None
            if m == 3:
                assert {successors(r)[0] for r in src} == set(dst)
                g.update((r, successors(r)[0]) for r in src)
            else:
                legal = [z for z in permutations(dst)
                         if all(y in successors(x) for x, y in zip(src, z))]
                if not legal:
                    return None
                z, = legal
                g.update(zip(src, z))
        if set(g) != chosen or set(g.values()) != chosen:
            return None
        return g, sum(y == successors(x)[1] for x, y in g.items())

    # The ambiguous starts form nine independent groups.
    groups = defaultdict(list)
    for s in suffix.values():
        v = sorted(s & active)
        if len(v) == 2:
            groups[tuple(r[:3] for r in v)].append(v)
        else:
            assert len(v) == 1 and v[0] in forced
    assert len(groups) == 9
    touched, chosen = set(), set(starts)
    fixed_starts = chosen.copy()
    flips = []
    for group in groups.values():
        assert len(group) == 4
        local = {x for v in group for r in v for x in (r[:4], outgoing(r))}
        assert len(local) == 8 and local.isdisjoint(touched)
        assert all(n[j] < 3 for j in local)
        touched.update(local)
        other = chosen - set().union(*map(set, group))
        fixed_starts.intersection_update(other)
        possible = []
        for trial in product(*group):
            s = other | set(trial)
            if Counter(r[:4] for r in s) == n and Counter(map(outgoing, s)) == n:
                value = match(s)
                if value:
                    possible.append((value[1], s))
        (low, chosen), (high, other_choice) = sorted(possible, key=lambda it: it[0])
        flips.append(chosen ^ other_choice)
        assert high == low + 6
    assert fixed_starts == forced
    g, cost = match(chosen)
    assert cost == 363
    changed = set()
    for flip in flips:
        alternate, other_cost = match(chosen ^ flip)
        assert other_cost == cost + 6
        changed.update(r for r in g if g[r] != alternate.get(r))

    # These ten circuits are untouched by any group, so one of each pair
    # of disjoint Q-sets must take bobs. At equality it is exactly one.
    todo = set(chosen)
    pairs = []
    while todo:
        first = r = min(todo)
        cycle = []
        while r in todo:
            todo.remove(r)
            cycle.append(r)
            r = g[r]
        assert r == first
        if len(cycle) == 32:
            assert set(cycle) <= forced and changed.isdisjoint(cycle)
            pair = sorted(outgoing(x) for x in cycle if n[outgoing(x)] == 3)
            assert len(pair) == 2
            pairs.append(pair)
    assert len(pairs) == 10
    assert sorted(x for p in pairs for x in p) == sorted(q for q in n if n[q] == 3)
    paths = []
    for switches in product(*pairs):
        at = short
        letters = []
        while True:
            y = successors(at)[1] if outgoing(at) in switches else g[at]
            letters.append('PB'[successors(at).index(y)])
            at = y
            if at == short:
                break
            assert len(letters) < 834
        if len(letters) == 834:
            result = ''.join(letters)
            assert result.count('B') == cost + 3*len(pairs) == 393
            new_rows, new_starts = ring(result)
            assert set(rows) == set(new_rows) and set(new_starts) == chosen
            paths.append(result)
    assert len(paths) == len(set(paths)) == 40

    def courses(w):
        return len({w[i:i+14] for i in range(0, len(w), 14)})

    assert min(map(courses, paths)) == 31
    return sorted(paths, key=lambda w: (courses(w), w))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('definition', type=Path, nargs='?')
    parser.add_argument('--rows', type=Path, help='Optional published rows of composition 124721')
    parser.add_argument('--check-393', nargs=2, type=Path, metavar=('DEFINITION','ROWS'),
                        help='Compare the result with both files from Complib 175562')
    parser.add_argument('--all', action='store_true', help='Print all 40 words instead of a grid')
    args = parser.parse_args()
    if args.definition:
        w = original(json.loads(args.definition.read_text(encoding='utf-8')))
    else:
        from weeks_5002 import weeks
        w, _ = weeks()
    if args.rows:
        info = json.loads(args.rows.read_text(encoding='utf-8'))
        assert info['id'] == 124721 and info['methodid'] == 27984
        assert [r[0] for r in info['rows'][1:]] == ring(w)[0]
    paths = generate(w)
    t = grid(paths[0])
    assert read_grid(t)[0] == paths[0]
    if args.check_393:
        definition, actual = (json.loads(f.read_text(encoding='utf-8'))
                              for f in args.check_393)
        assert definition['id'] == actual['id'] == 175562
        assert actual['methodid'] == 27984
        assert definition['length'] == 5002 and definition['callDefaultSpecifier'] == 'far'
        assert read_grid(t)[1] == definition['calling'].replace('-', '–')
        assert [r[0] for r in actual['rows'][1:]] == ring(paths[0])[0]
        print('Complib 175562 matches all 834 calling positions and every row.', file=sys.stderr)
    print('40 callings with 393 bobs. All 5,002 rows checked for each.', file=sys.stderr)
    sys.stdout.write('\n'.join(paths)+'\n' if args.all else t)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
