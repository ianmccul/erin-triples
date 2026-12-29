"""Census of integer count vectors invariant under a group of order six.

Requires only the standard library and the executable from six_sections.cpp.
Keep assertions enabled. See count-sections.md.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from io import StringIO
from pathlib import Path
from subprocess import run
from time import monotonic

from check_fields import counts, cube, forbidden
from check_kinds import DST, EVEN, SRC
from check_parity import JOINT, decode, geometry
from parity_groups import GROUP, classes
from parity_symmetry import action, labelled
from start_symmetry import group, operation

# Class numbers from parity_groups.py and one cube per orbit of size six.
EXAMPLES = {
    74: ('1345672',         '167 172 173 175 267 347 367 467 475 567'),
    75: ('1235476 1462537', '153 154 163 165 253 345 346 365 375 465'),
    76: ('1243675',         '172 173 174 176 273 274 276 457 467'),
    77: ('1234675 1243576', '147 173 176 247 273 276 347 475 476'),
    78: ('1325476 1462735', '173 174 273 274 357 367 457 467'),
    79: ('2143675',         '172 174 237 247 257 267 274 374 457 467'),
    80: ('1234675 2143576', '174 245 273 274 275 276 457 467'),
    81: ('1234576 1234657', '172 173 174 273 274 347'),
}
SAMPLE = {cube(r): r for r in EVEN}
ENDS = {q: (cube(min(SRC[q])), cube(min(DST[q]))) for q in JOINT}
ALL = (1 << 3**12)-1


def coverage():
    cases = {i: g for i, (n, _, g) in enumerate(classes()) if n == 6}
    assert cases == {i: s.split() for i, (s, _) in EXAMPLES.items()}
    print('All eight conjugacy classes of order six')


def order(r):
    return r[3:], r


def orbits(gens):
    elements = [GROUP[i] for i in sorted(group(gens))]
    assert len(elements) == 6
    ops = [operation(g) for g in elements]
    cubes = sorted({frozenset(cube(f(r)) for f in ops) for r in SAMPLE.values()}, key=min)
    assert sum(map(len, cubes)) == 70
    assert set().union(*cubes) == set(SAMPLE)
    joints = sorted({frozenset(JOINT[x] for x in image)
                     for image in zip(*(action(g) for g in elements))}, key=min)
    assert sum(map(len, joints)) == 840 and set().union(*joints) == set(JOINT)
    # Check explicitly the action on the two ends and the forbidden pairs.
    for g, f in zip(elements, ops):
        image = {}
        for r in EVEN:
            assert image.setdefault(cube(r), cube(f(r))) == cube(f(r))
        for q, j in zip(JOINT, action(g)):
            t = JOINT[j]
            pairs = {(f(r), f(forbidden(r))) for r in SRC[q]}
            if g not in EVEN:
                pairs = {(y, x) for x, y in pairs}
            assert pairs == {(r, forbidden(r)) for r in SRC[t]}
    return ops, cubes, joints


@cache
def column(i):
    """Bit j is set if the ith start is selected in colouring j."""
    p = 3**(i//3)
    # The first p bits repeat once in every group of 3p.
    block = (1 << p)-1
    step = (1 << (3*p))-1
    return (block * (ALL//step)) << (p*(i % 3))


def fill(c, orbit):
    """All count patterns on this small orbit and the starts realising each."""
    rows = sorted((r for r in EVEN if cube(r) == c), key=order)
    idx = {r: i for i, r in enumerate(rows)}
    assert len(rows) == 36 and all(len({idx[r]//3 for r in rows if r[3:] == s}) == 1
                                    for s in {r[3:] for r in rows})
    faces = defaultdict(list)
    for q, (u, v) in ENDS.items():
        if c in (u, v):
            assert u != v
            faces[orbit[q]].append(sorted(SRC[q] if c == u else DST[q]))
    assert sum(map(len, faces.values())) == 24
    possible = ALL
    for ends in faces.values():
        a = b = None
        for t in ends:
            x, y, z = (column(idx[r]) for r in t)
            lo, hi = x ^ y ^ z, (x & y) | ((x | y) & z)
            if a is not None:
                possible &= ~((lo ^ a) | (hi ^ b))
            a, b = lo, hi
    patterns = defaultdict(list)
    while possible:
        j = possible.bit_length()-1
        possible ^= 1 << j
        chosen = {rows[3*s + j//(3**s) % 3] for s in range(12)}
        key = {}
        for i, sides in faces.items():
            for t in sides:
                n = len(chosen.intersection(t))
                assert key.setdefault(i, n) == n
        patterns[tuple(sorted(key.items()))].append(chosen)
    return dict(sorted(patterns.items()))


class Section:
    def __init__(self, k):
        self.k = k
        gens, selected = EXAMPLES[k]
        cells = set(selected.split())
        ops, groups, orbs = orbits(gens.split())
        assert all(len(o & cells) == int(len(o) == 6) for o in groups)
        owner = {c: j for j, o in enumerate(groups) for c in o}
        self.orbit = orbit = {q: j for j, o in enumerate(orbs) for q in o}
        self.names = [min(o) for o in orbs]
        self.rows = sorted((r for r in EVEN if cube(r) in cells), key=order)
        labels = {r: i for i, r in enumerate(self.rows)}
        self.n = n = len(cells)*12
        assert len(labels) == 3*n and len({r[3:] for r in labels}) == n
        small = {i: fill(min(group), orbit) for i, group in enumerate(groups) if len(group) < 6}
        index = {i: j for j, i in enumerate(small)}
        rules = []
        seen = Counter()

        def digits(e, i):
            return ''.join(str(dict(w)[i]) for w in small[e])

        for i, orb in enumerate(orbs):
            a = min(orb)
            e, f = map(owner.get, ENDS[a])
            incidence = []
            for q in sorted(orb):
                u, v = ENDS[q]
                assert sorted((e, f)) == sorted((owner[u], owner[v]))
                src = sorted(SRC[q])
                if u in cells:
                    incidence.append((q, [labels[r] for r in src]))
                if v in cells:
                    incidence.append((q, [labels[forbidden(r)] for r in src]))
            for _, t in incidence:
                seen.update(t)
            if e not in small and f not in small:
                # An orbit with only one chosen end has no comparison.
                assert 1 <= len(incidence) <= 2
                x, r = incidence[0]
                y, t = incidence[-1]
                rule = 0 if len(incidence) == 1 else (2 if x == y else 1)
                rules.append((rule, *r, *t))
            elif e in small and f in small:
                assert not incidence
                rules.append((3, index[e], index[f], digits(e, i), digits(f, i)))
            else:
                assert len(incidence) == 1
                q, t = incidence[0]
                u, v = ENDS[q]
                c = u if owner[u] in small else v
                d = owner[c]
                move = next(h for h in ops if cube(h(SAMPLE[c])) == min(groups[d]))
                ends = sorted(SRC[q])
                if c == v:
                    ends = list(map(forbidden, ends))
                ends = list(map(move, ends))
                assert all(cube(r) == min(groups[d]) for r in ends)
                codes = []
                for word, choices in small[d].items():
                    num = dict(word)[i]
                    assert all(len(s.intersection(ends)) == num for s in choices)
                    code = num
                    if num == 1:
                        # A forced singleton excludes its forbidden partner.
                        for j, r in enumerate(ends):
                            if all(r in s for s in choices):
                                code = 4+j
                    codes.append(str(code))
                rules.append((4, *t, index[d], ''.join(codes)))
        assert len(seen) == len(labels) and set(seen.values()) == {2}
        self.rules = rules
        self.sizes = [len(p) for p in small.values()]
        out = StringIO()
        print(k, n, len(orbs), len(small), file=out)
        print(*self.sizes, file=out)
        for line in rules:
            print(*line, file=out)
        self.data = out.getvalue().encode()
        out = StringIO()
        links, names = geometry()
        for c in range(70):
            for j in range(24):
                print(*links[c, j], file=out)
        for row in names:
            print(*(orbit[q] for q in row), file=out)
        self.restore = out.getvalue().encode()

    def tasks(self, solver, depth):
        out = run([solver, '--split', str(depth)], input=self.data, check=True, capture_output=True)
        tasks = out.stdout.splitlines(keepends=True)
        assert len(set(tasks)) == len(tasks) > 0
        for t in tasks:
            h, *path = map(int, t.split())
            assert h == len(path) <= depth
        print('Class', self.k, 'free suffixes', self.n, 'joints', len(self.names),
              'smaller tables', self.sizes, 'tasks', len(tasks), flush=True)
        return tasks

    def verify(self, line):
        tag, digits, *witness = line.split()
        assert tag == 'solution' and len(digits) == len(self.names)
        starts = decode('witness ' + ' '.join(witness))
        n = counts(starts)
        assert all(n[q] == int(digits[i]) for q, i in self.orbit.items())
        return bytes(n[q] for q in JOINT)


def summary(section, tasks, folder, data):
    pairs = [JOINT.index(section.names[section.orbit[q]]) for q in JOINT]
    wanted = {n for n, _ in labelled(data).values()
              if all(n[i] == n[z] for i, z in enumerate(pairs))}
    found = set()
    totals = Counter()
    for i, path in enumerate(tasks):
        head, *hits, status = (folder/f'{i}.txt').read_bytes().splitlines()
        assert head+b'\n' == path
        tag, *values = status.split()
        assert tag == b'summary' and len(values) == 5
        n, m, checks, yes, effort = map(int, values)
        assert len(hits) == yes <= checks <= m <= n and yes <= effort
        totals.update(dict(nodes=n, leaves=m, vectors=checks, successes=yes, full_nodes=effort))
        for hit in hits:
            found.add(section.verify(hit.decode()))
    print(section.k, totals)
    print('Distinct count vectors', len(found), 'expected', len(wanted))
    assert found == wanted, (len(found-wanted), len(wanted-found))
    print('All tasks present and exactly the known count vectors')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('k', type=int, choices=EXAMPLES)
    p.add_argument('solver', type=Path)
    p.add_argument('folder', type=Path)
    p.add_argument('--coverage', action='store_true')
    p.add_argument('--depth', type=int, default=5)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--slice', nargs=2, type=int, default=(0, 1), metavar=('INDEX', 'MOD'))
    p.add_argument('--verify', type=Path, help='Compare with the pinned kinds60.txt')
    p.add_argument('--prepare', action='store_true', help='Write inputs for a distributed run')
    args = p.parse_args()
    assert args.workers >= 1 and 0 <= args.depth <= 15
    start, step = args.slice
    assert 0 <= start < step
    if args.coverage:
        coverage()
    solver = args.solver.resolve()
    case = Section(args.k)
    tasks = case.tasks(solver, args.depth)
    folder = args.folder
    if args.verify:
        summary(case, tasks, folder, args.verify)
        return
    folder.mkdir(exist_ok=True, parents=True)
    prefix = case.data + case.restore
    if args.prepare:
        (folder/'prefix').write_bytes(prefix)
        (folder/'paths').write_bytes(b''.join(tasks))
        return

    def solve(i):
        path = folder/f'{i}.txt'
        if path.exists():
            assert path.read_bytes().startswith(tasks[i])
            return
        t = monotonic()
        out = run([solver], input=prefix+tasks[i], check=True, stdout=-1)
        records = out.stdout.splitlines()
        assert records[-1].startswith(b'summary ')
        for hit in records[:-1]:
            case.verify(hit.decode())
        tmp = path.with_suffix('.tmp')
        tmp.write_bytes(tasks[i]+out.stdout)
        tmp.replace(path)
        print(i, records[-1].decode(), round(monotonic()-t, 3), flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(solve, range(start, len(tasks), step)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
