"""Check the longest aligned strings of calls. See move46.md.

The basic check needs only Python 3.10+. Use --fill with python-sat to
find all possible substitutions between each given pair of ends.
"""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from subprocess import run

from back_calls import candidates, WEEKS, OTHER, omitted
from different_5002 import ALL, ROUNDS, TWO, ring, ordered
from move46 import step, reverse, reach

HERE = Path(__file__).resolve().parents[1]


def examples():
    parts = (HERE / 'callings' / '5002-passages.txt').read_text().strip().split('\n\n')[2:]
    assert len(parts) == 12
    for i, (n, a, b) in enumerate(((621, 120, 741), (614, 72, 686))):
        fields = {}
        for section in parts[6*i+1:6*i+6]:
            row, *lines = section.splitlines()
            name, size, _, _, bobs, _ = row.rsplit(maxsplit=5)
            w = ''.join(''.join(lines).split())
            assert (len(w), w.count('B')) == (int(size), int(bobs))
            fields[name.strip()] = w
        u, v = [fields[z+' start']+fields['Middle']+fields[z+' finish'] for z in 'AB']
        assert len(fields['Middle']) == n == b-a and u[a:b] == v[a:b]
        assert len(u) == len(v) == 834 and u[a-1] != v[a-1] and u[b] != v[b]
        assert [u.count('B'), v.count('B')] == ([423, 429] if i == 0 else [414, 414])
        yield u, v, a, b


def check(u, v, a, b):
    x, y = [ring(ordered(word)) for word in (u, v)]
    for r, m in zip([x, y], [WEEKS, OTHER]):
        assert r[0] == r[-1] == ROUNDS and len(r) == 5003 and len(set(r)) == 5002
        assert ALL-set(r) == omitted(m)
    assert ALL-set(x)-set(y) == TWO
    h = str.maketrans(x[6*a], y[6*a])
    image = ROUNDS.translate(h)
    # Include the five internal places just before the first common call.
    assert all(x[j].translate(h) == y[j] for j in range(6*a-5, 6*b+1))
    assert x[6*a-6].translate(h) != y[6*a-6] and x[6*b+1].translate(h) != y[6*b+1]
    print('Positions', a+1, 'through', b, 'length', b-a,
          'changes', (b-a)*6+5, 'renaming', image)


def ends(word, a, b):
    """Reserve the known labels outside the interval and at both ends."""
    rows = ring(ordered(word))[:-1:6]
    known = rows[:a+1]+rows[b:]
    keep = {u[3:] for u in known}
    assert len(known) == len(keep) == 835-(b-a)
    return rows[a], rows[b], keep


def fill(s, t, allowed):
    """Choose a start at each label and match incoming and outgoing steps."""
    from pysat.solvers import Solver
    rows = {v: i for i, v in enumerate(sorted(allowed), 1)}
    suffix, outgoing, incoming = (defaultdict(list) for _ in range(3))
    arcs, clauses = {}, []

    def exact(lits, active=None):
        clauses.extend([-p, -q] for p, q in combinations(lits, 2))
        if active is None:
            clauses.append(lits)
        else:
            clauses.append([-active, *lits])
            clauses.extend([-p, active] for p in lits)

    for v in rows:
        suffix[v[3:]].append(rows[v])
        if v == t:
            continue
        for c in 'PB':
            w = step(v, c)
            if w in rows and w != s:
                i = len(rows)+len(arcs)+1
                arcs[i] = v, w, c
                outgoing[v].append(i)
                incoming[w].append(i)
    for d in suffix:
        exact(suffix[d])
    for v in rows:
        if v != s:
            exact(incoming[v], rows[v])
        if v != t:
            exact(outgoing[v], rows[v])
    answers = set()
    with Solver(name='cadical195', bootstrap_with=clauses) as solver:
        while solver.solve():
            used = [i for i in solver.get_model() if i in arcs]
            follow = {arcs[i][0]: (arcs[i][1], arcs[i][2], i) for i in used}
            assert len(follow) == len(suffix)-1
            u, word = s, ''
            while u != t:
                u, c, _ = follow.pop(u)
                word += c
            if not follow:
                assert word not in answers
                answers.add(word)
                solver.add_clause([-i for i in used])
            while follow:
                v = u = next(iter(follow))
                exclude = []
                while True:
                    u, _, i = follow.pop(u)
                    exclude.append(-i)
                    if u == v:
                        break
                solver.add_clause(exclude)
    return answers


def unrestricted(word, a, b, expected):
    s, t, known = ends(word, a, b)
    answers = set()
    tested = eligible = 0
    for m in candidates():
        if known.intersection(m):
            continue
        eligible += 1
        avoid = known | set(m)
        live = reach(s, t, avoid, step) & reach(t, s, avoid, reverse)
        if len({v[3:] for v in live}) != b-a+1:
            continue
        tested += 1
        for z in fill(s, t, live):
            w = word[:a]+z+word[b:]
            rows = ring(ordered(w))
            assert len(z) == b-a and m == expected
            assert rows[-1] == ROUNDS and len(rows) == 5003 and len(set(rows)) == 5002
            assert ALL-set(rows) == omitted(m)
            answers.add(z)
    print('Ends', s, t, 'lists', eligible, 'path problems', tested, 'solutions', len(answers))
    assert word[a:b] in answers
    return answers


def completions(u, v, a, b):
    x, y = unrestricted(u, a, b, WEEKS), unrestricted(v, a, b, OTHER)
    costs = Counter(w.count('B') for w in x)
    assert x == y
    if b-a == 621:
        assert costs == {333: 2, 339: 1, 342: 1}
    else:
        assert costs == {304: 2, 307: 2, 310: 1, 313: 5, 316: 5, 319: 1}
    print('Middle costs', sorted(costs.items()))


def check_census(binary, exe):
    """Rerun the aligned-window census and check its witnesses independently."""
    result = run([exe.resolve(), binary], capture_output=True, text=True, check=True)
    assert result.stdout == (HERE / 'data' / 'equal-passages.txt').read_text()
    with binary.open('rb') as src:
        def read(i):
            src.seek(112*i)
            bits = int.from_bytes(src.read(112), 'little')
            return ''.join('PB'[(bits>>k)&1] for k in range(834))

        for line in result.stdout.splitlines():
            tag, *data = line.split()
            if tag == 'window':
                continue
            n, count, left, right, b1, b2, d, i, j = map(int, data)
            u, v = read(i), read(j)[::-1]
            assert right-left+1 == n and count > 0
            assert (b1, b2) == (u.count('B'), v.count('B'))
            assert sum(x != y for x, y in zip(u, v, strict=True)) == d
            assert u[left-1:right] == v[left-1:right]
            check(u, v, left-1, right)
            if tag != 'at':
                index = 0 if tag == 'longest' else 1
                assert (n, count) == [(621, 8), (614, 32)][index]
                assert (u, v) in [(p, q) for x, y, *_ in examples()
                                  for p, q in ((x, y), (y[::-1], x[::-1]))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fill', action='store_true')
    parser.add_argument('--compare', nargs=2, type=Path, metavar=('BINARY', 'EXE'))
    args = parser.parse_args()
    for u, v, a, b in examples():
        check(u, v, a, b)
        if args.fill:
            completions(u, v, a, b)
    if args.compare:
        check_census(*args.compare)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
