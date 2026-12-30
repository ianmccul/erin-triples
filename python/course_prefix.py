"""Must a bobs-only 5,002 with this opening have the same omissions?

Start at rounds with a calling position at change 1. Use one of the openings
in 5002-openings.txt or the opening of Weeks (468). No optimisation
flags. Python 3.10+, plus python-sat for --solve and --controls.
See course-prefix.md.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from time import monotonic

from back_calls import ALL, BELLS, WEEKS, candidates, omitted
from different_5002 import ordered, ring

HERE = Path(__file__).resolve().parents[1]
END = '3124567'
PURE = '4567'
LISTS = sorted(m for m in candidates() if PURE not in m)
ROWS = sorted(r for r in ALL if sum(x > y for x, y in combinations(r, 2)) % 2 == 0)
ID = {r: i+1 for i, r in enumerate(ROWS)}
assert len(LISTS) == 184 and len(ROWS) == 2520
assert LISTS[176] == WEEKS


def examples():
    out = {}
    for line in (HERE / 'callings' / '5002-openings.txt').read_text().splitlines():
        name, w = line.split()
        assert name not in out and len(w) == 834 and set(w) == set('PB')
        assert w.count('B') == (393 if name.startswith('m') else int(name))
        rows = ring(ordered(w))
        assert rows[0] == rows[-1] == BELLS and len(rows) == 5003
        assert ALL - set(rows) == omitted(WEEKS)
        out[name] = w
    assert len({w[:98] for w in out.values()}) == len(out) == 7
    return out


def step(r, c):
    a, b, x, d, e, f, g = r
    return b+d+a+(e+x+f+g if c == 'B' else f+x+g+e)


@cache
def by_ringing():
    """Ring every step from every source and find the components directly."""
    slots, before = defaultdict(list), defaultdict(set)
    edges = {}
    for r in ROWS:
        slots[r[3:]].append(r)
        for c, place in zip('PB', '75'):
            v = r
            for a in place+'31313':
                i = int(a)-1
                v = ''.join(v[j if j == i else (j ^ 1 if j < i else ((j-1) ^ 1)+1)]
                            for j in range(7))
            assert v == step(r, c) and v in ID
            edges[r, c] = v
            before[v].add(r)
    assert len(before) == 2520 and all(len(g) == 2 for g in before.values())
    parts = {}
    for r in ROWS:
        if r in parts:
            continue
        left = {r}
        while True:
            right = {edges[t, c] for t in left for c in 'PB'}
            more = set().union(*(before[t] for t in right))
            if left == more:
                break
            left = more
        assert len(left) == len(right) == 3
        src = sorted(left)
        dst = []
        for t in src:
            u, = right - {edges[t, c] for c in 'PB'}
            dst.append(u)
        assert len(set(dst)) == 3
        for t in src:
            parts[t] = tuple(src+dst)
    joints = sorted(set(parts.values()))
    assert len(slots) == len(joints) == 840
    return slots, edges, joints


def prefix(w):
    r = BELLS
    for c in w:
        yield r, c
        r = step(r, c)


class Clauses(list):
    def one(self, values, if_selected=0):
        self.extend([[-a, -b] for a, b in combinations(values, 2)])
        if if_selected:
            self.extend([[-a, if_selected] for a in values])
        self.append(([-if_selected] if if_selected else [])+values)

    def dimacs(self):
        n = max(abs(v) for clause in self for v in clause)
        data = ''.join(' '.join(map(str, q+[0]))+'\n' for q in self)
        return (f'p cnf {n} {len(self)}\n'+data).encode()


def calls(w, ban):
    """Prescribe actual steps. Permit disconnected cycles except pure ones."""
    given = list(prefix(w))
    live = {r[3:] for r, c in given}
    assert len(live) == len(w)
    possible = [m for m in LISTS if not live.intersection(m) and m != ban]
    slots = defaultdict(list)
    before, after = defaultdict(list), defaultdict(list)
    edges, name, q = {}, {}, Clauses()
    for r in ROWS:
        slots[r[3:]].append(ID[r])
        if r[3:] == PURE and r != BELLS:
            continue
        for c in 'PB':
            v = step(r, c)
            if v[3:] == PURE:
                if v != END:
                    continue
                v = BELLS
            a = 2521+len(edges)
            edges[a] = r, c, v
            name[r, c] = a
            before[v].append(a)
            after[r].append(a)
    head = 2520+len(edges)
    cases = {head+1+i: m for i, m in enumerate(possible)}
    q.one(list(cases))
    head += len(cases)
    miss = {s: head+1+i for i, s in enumerate(sorted(slots))}
    markers = defaultdict(list)
    for j, m in cases.items():
        for s in m:
            q.append([-j, miss[s]])
            markers[s].append(j)
    for s, ids in slots.items():
        q.one(ids+[miss[s]])
        q.append([-miss[s]]+markers[s])
        for graph in (before, after):
            q.append([miss[s]]+[a for j in ids for a in graph[ROWS[j-1]]])
    for r in ROWS:
        q.one(after[r], ID[r])
        q.one(before[r], ID[r])
        for graph, j in ((after, 2), (before, 0)):
            q.append([-ID[r]]+[ID[edges[a][j]] for a in graph[r]])
            q.append([-ID[r]]+[-miss[edges[a][j][3:]] for a in graph[r]])
    for r in ROWS:
        for c, n in [('P', 7), ('B', 5)]:
            v, cycle = r, []
            for _ in range(n):
                a = name.get((v, c))
                if not a:
                    break
                cycle.append(-a)
                v = edges[a][2]
                if v < r:
                    break
            if v == r and len(cycle) == n:
                q.append(cycle)
    q.extend([[name[p]] for p in given])
    q.append([ID[BELLS]])
    return q, cases, edges


def different_counts(w, ban):
    """Fix Weeks's missing groups. Require a changed first-four tally.

    This uses only the rows still possible given the omissions. Since
    both tables have total 834, some entry must increase. Each marker
    is a choice of one more row than the corresponding entry of Weeks.
    """
    slots, before, after = (defaultdict(list) for _ in range(3))
    q, name, edges = Clauses(), {}, {}
    vertices = {r: ID[r] for r in ROWS if r[3:] not in WEEKS
                and (r[3:] != PURE or r == BELLS)}
    for r in vertices:
        slots[r[3:]].append(ID[r])
        for c in 'PB':
            t = target(step(r, c))
            if t not in vertices:
                continue
            a = 2521+len(edges)
            edges[a] = r, c, t
            name[r, c] = a
            before[t].append(a)
            after[r].append(a)
    assert len(slots) == 834
    for ids in slots.values():
        q.one(ids)
        for graph in before, after:
            q.append([a for j in ids for a in graph[ROWS[j-1]]])
    for r in vertices:
        q.one(before[r], ID[r])
        q.one(after[r], ID[r])
        for c, n in [('P', 7), ('B', 5)]:
            v, cycle = r, []
            for _ in range(n):
                if not (a := name.get((v, c))):
                    break
                cycle.append(-a)
                v = edges[a][2]
                if v < r:
                    break
            if v == r and len(cycle) == n:
                q.append(cycle)
        for graph, j in ((before, 0), (after, 2)):
            q.append([-ID[r]]+[ID[edges[a][j]] for a in graph[r]])
    q.extend([[name[p]] for p in prefix(w)])
    old = Counter(r[:4] for r, _ in prefix(examples()['468']))
    inputs = defaultdict(set)
    for r, c in name:
        inputs[r[:4]].add(r)
    top = max(abs(v) for clause in q for v in clause)
    tags = []
    for front, rows in sorted(inputs.items()):
        for choice in combinations(sorted(rows), old[front]+1):
            top += 1
            tags.append(top)
            q.extend([[-top, ID[r]] for r in choice])
    if ban:
        q.append(tags)
    return q, {}, edges


@cache
def partial_matches():
    """Forbid every minimal obstruction at a three-by-three joint."""
    good = []
    for mask in product((0, 1), repeat=6):
        a, b = [{j for j in range(3) if mask[3*k+j]} for k in (0, 1)]
        if len(a) == len(b) and (a != b or len(a) != 1):
            good.append(mask)
    assert len(good) == 17
    patterns = []
    for n in range(1, 7):
        for ix in combinations(range(6), n):
            for v in product((0, 1), repeat=n):
                z = frozenset(zip(ix, v))
                if any(e <= z for e in patterns):
                    continue
                if not any(all(q[i] == k for i, k in z) for q in good):
                    patterns.append(z)
    assert Counter(map(len, patterns)) == {3: 6, 4: 12}
    return list(map(sorted, patterns))


def target(t):
    """Complete the steps artificially to 5,004. Enter rounds at END."""
    return t if t[3:] != PURE else BELLS if t == END else None


def joints(w, ban):
    """Independent relaxation. No call variables. Even pure cycles allowed."""
    slots, edges, graph = by_ringing()
    fixed, r = {}, BELLS
    for c in w:
        fixed[r] = edges[r, c]
        r = fixed[r]
    arrived = set(fixed.values())
    used = set(fixed) | {target(t) for t in arrived}
    live = {r[3:] for r in used}
    assert len(live) == len(used)
    possible = [m for m in LISTS if m != ban and live.isdisjoint(m)]
    q = Clauses([[ID[r]] for r in sorted(used)])

    def choose(bits):
        q.append(bits)
        q.extend([[-a, -b] for a, b in combinations(bits, 2)])

    top = len(ID)
    cases = {top+i+1: m for i, m in enumerate(possible)}
    choose(list(cases))
    top += len(cases)
    markers = defaultdict(list)
    for j, m in cases.items():
        for s in m:
            markers[s].append(j)
    for s, values in sorted(slots.items()):
        bits = [ID[r] for r in values]
        if markers[s]:
            top += 1
            q.extend([[-i, top] for i in markers[s]])
            q.append([-top]+markers[s])
            bits.append(top)
        choose(bits)
    for part in graph:
        x = [0 if r in fixed else ID[r] for r in part[:3]]
        x += [0 if t in arrived or not target(t) else ID[target(t)] for t in part[3:]]
        for pattern in partial_matches():
            if not any(x[i] == 0 and v for i, v in pattern):
                q.append([-x[i] if v else x[i] for i, v in pattern if x[i]])
    return q, cases, {}


def run(w, encoding, control, solve, path):
    q, cases, arcs = encoding(w, None if control else WEEKS)
    data = q.dimacs()
    print(encoding.__name__, len(w), 'alternative lists', len(cases), 'clauses', len(q),
          sha256(data).hexdigest(), flush=True)
    if path:
        path.write_bytes(data)
    if not solve:
        return
    from pysat.solvers import Solver
    start = monotonic()
    with Solver(name=solve, bootstrap_with=q) as solver:
        answer = solver.solve()
        assert answer is not None
        print('SAT' if answer else 'UNSAT', 'seconds', round(monotonic()-start, 2), flush=True)
        if not answer:
            assert not control
            return
        model = set(solver.get_model())
    selected = {r for r in ROWS if ID[r] in model}
    if encoding == different_counts:
        m = WEEKS
        usual = Counter(r[:4] for r, _ in prefix(examples()['468']))
        assert (Counter(r[:4] for r in selected) == usual) == control
    else:
        m, = (m for v, m in cases.items() if v in model)
    assert len(selected) == len({r[3:] for r in selected}) == 834
    assert set(by_ringing()[0]) - {r[3:] for r in selected} == set(m)
    print('Missing groups', *m)
    if control:
        assert set(r for r, _ in prefix(w)) == selected and m == WEEKS
    if arcs:
        chosen = {r: (c, t) for k, (r, c, t) in arcs.items() if k in model}
        assert set(chosen) == {t for _, t in chosen.values()} == selected
        r, word = BELLS, ''
        while True:
            c, r = chosen.pop(r)
            word += c
            if r == BELLS:
                break
        assert word.startswith(w)
        if not chosen:
            rows = ring(ordered(word))
            assert rows[-1] == BELLS and set(rows) == ALL-omitted(m)
            print('Round 5,002', word)
        else:
            print('Separate cycles still use', len(chosen), 'groups')
    if not control:
        print('A solution to the necessary conditions requires checking for one block')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', default='468')
    p.add_argument('--length', type=int, default=98, help='number of calling positions to fix')
    p.add_argument('--encoding', choices=('calls', 'joints', 'counts', 'both', 'all'), default='calls')
    p.add_argument('--solve', help='PySAT solver, for example kissat404')
    p.add_argument('--dimacs', type=Path)
    p.add_argument('--controls', action='store_true', help='include the original list and prescribe the full word')
    p.add_argument('--all', action='store_true', help='verify the 43 reference openings from their sources')
    a = p.parse_args()
    if not __debug__:
        p.error('Use Python without -O')
    words = examples()
    if a.all:
        from two_lines import references
        group = {}
        for name, word in references().items():
            group.setdefault(word[:98], []).append(name)
            rows = ring(ordered(word))
            assert rows[-1] == BELLS and ALL - set(rows) == omitted(WEEKS)
            if name in words:
                assert word == words[name]
        assert set(group) == {w[:98] for w in words.values()}
        for name, w in words.items():
            print(name, 'also covers', *group[w[:98]])
    if a.name not in (*words, 'all') or not 1 <= a.length <= 834:
        p.error('Choose one of '+', '.join(words)+', all and a length between 1 and 834')
    if a.dimacs and (a.name == 'all' or a.encoding in ('both', 'all')):
        p.error('Choose one example and one encoding for --dimacs')
    for name, w in words.items():
        if a.name not in (name, 'all'):
            continue
        n = 834 if a.controls else a.length
        print('Reference', name, 'bobs in opening', w[:n].count('B'),
              'end row', ring(ordered(w[:n])+('' if n == 834 else '13'))[-1])
        for label, encoding in (('calls', calls), ('joints', joints), ('counts', different_counts)):
            if a.encoding in (label, 'all') or (a.encoding == 'both' and label != 'counts'):
                run(w[:n], encoding, a.controls, a.solve or ('cadical195' if a.controls else None), a.dimacs)


if __name__ == '__main__':
    main()
