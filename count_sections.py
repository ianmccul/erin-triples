"""Symmetric joint counts with no requirement on the starts.

Use start_symmetry.cpp for a selection on just one front cube per orbit,
then count_sections.cpp to restore free choices on all seventy cubes.
See count-sections.md. Keep assertions enabled.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
from itertools import product
from pathlib import Path
from subprocess import PIPE, Popen, run
from tempfile import TemporaryFile

from check_fields import counts, cube, forbidden
from check_kinds import BELLS, DST, EVEN, NEXT, SRC
from check_parity import JOINT, decode, geometry
from parity_groups import GROUP
from parity_symmetry import labelled, normalizer
from start_symmetry import GENERATORS, Problem, group, legal, operation

# One representative from each orbit of oriented front triples.
SECTIONS = {
    73: '173 174 273 274 357 367 457 467 567 576',
    82: '124 142 143 145 164 174 243 245 264 274 364 374 456 457',
}


def selected_pattern(ids, core):
    """Require equal counts. Require legal singleton pairs in the section."""
    cols = sorted(set(ids))
    allowed = 0
    for z in range(1 << len(cols)):
        chosen = {j for i, j in enumerate(cols) if z >> i & 1}
        if len({x//3 for x in chosen}) != len(chosen):
            continue
        mask = sum(1 << i for i, j in enumerate(ids) if j in chosen)
        if (mask & 7).bit_count() != (mask >> 3).bit_count():
            continue
        if core and not legal(mask):
            continue
        allowed |= 1 << z
    assert allowed
    return ' '.join(map(str, [len(cols), allowed, *cols]))


class Section:
    def __init__(self, k):
        self.k = k
        cells = set(SECTIONS[k].split())
        gens = GENERATORS[k].split()
        h = sorted(group(gens))
        assert all(GROUP[i] in EVEN for i in h)
        ops = [operation(GROUP[i]) for i in h]
        sample = {cube(r): r for r in EVEN}
        images = [cube(f(sample[c])) for c in cells for f in ops]
        assert len(images) == len(set(images)) == 70 and set(images) == set(sample)
        p = Problem(k)
        self.n = p.n
        self.rows = p.rows
        owner = {r: i for i, rows in enumerate(p.rows) for r in rows}
        assert len(owner) == 2520 and all(sum(cube(r) in cells for r in rows) == 1
                                          for rows in p.rows)
        self.reps = [next(r for r in rows if cube(r) in cells) for rows in p.rows]

        orbits = {}
        self.names = []
        self.joints = []
        rules = []
        self.core = set()
        for q in sorted(SRC):
            if q in orbits:
                continue
            orbit = {f(min(DST[q]))[:4] for f in ops}
            assert len(orbit) == len(h) and orbit.isdisjoint(orbits)
            i = len(self.names)
            self.names.append(q)
            orbits.update({a: i for a in orbit})
            internal = [a for a in orbit if cube(min(SRC[a])) in cells
                        and cube(min(DST[a])) in cells]
            assert len(internal) <= 1
            if internal:
                self.core.add(q)
            src = sorted(SRC[q])
            ids = [owner[r] for r in src + list(map(forbidden, src))]
            self.joints.append([int(bool(internal)), *ids])
            rules.append(selected_pattern(ids, bool(internal)))
            # Recheck the orbit identifications including the forbidden pairs.
            for a in orbit:
                assert sorted((owner[r], owner[forbidden(r)]) for r in SRC[a]) == \
                    sorted(zip(ids[:3], ids[3:]))
        assert len(rules) == self.n and set(orbits) == set(JOINT)
        self.orbit = orbits
        self.data = ('\n'.join([f'{self.n} {self.n} 0', ''] + rules) + '\n').encode()
        stream = StringIO()
        links, names = geometry()
        for c in range(70):
            for j in range(24):
                print(*links[c, j], file=stream)
        print(self.n, len(self.joints), file=stream)
        for row in self.joints:
            print(*row, file=stream)
        for row in names:
            print(*(orbits[a] for a in row), file=stream)
        self.test = stream.getvalue().encode()

        # The subgroup of the normalizer preserving the chosen section.
        self.transforms = {}
        for g in normalizer(gens, len(h)):
            for t in ops:
                x = t(g)
                f = operation(x)
                if {cube(f(sample[c])) for c in cells} != cells:
                    continue
                m = tuple(owner[f(r)] for r in self.reps)
                assert sorted(m) == list(range(3*self.n))
                assert all(len({m[j]//3 for j in range(i, i+3)}) == 1
                           for i in range(0, 3*self.n, 3))
                self.transforms[x] = m
        assert len(self.transforms) == {73: 1, 82: 4}[k]
        assert self.transforms[BELLS] == tuple(range(3*self.n))
        assert len(set(self.transforms.values())) == len(self.transforms)
        self.seed(None)

    def seed(self, suffix):
        self.seeds = {(): [BELLS]}
        self.places = []
        if suffix is not None:
            assert suffix in {r[3:] for r in EVEN}
            j = next(i for i, rs in enumerate(self.rows) if any(r[3:] == suffix for r in rs))
            self.places = places = sorted({m[j]//3 for m in self.transforms.values()})
            self.seeds = {}
            seen = set()
            for choices in product(range(3), repeat=len(places)):
                z = tuple(3*a+b for a, b in zip(places, choices))
                if z in seen:
                    continue
                copies = {}
                for g, m in self.transforms.items():
                    y = tuple(sorted(m[i] for i in z))
                    assert [i//3 for i in y] == places
                    copies.setdefault(y, g)
                assert z == min(copies) and seen.isdisjoint(copies)
                seen.update(copies)
                self.seeds[z] = list(copies.values())
            assert len(seen) == 3**len(places)
        self.roots = ''.join(' '.join(map(str, [len(g), len(z), *z])) + '\n'
                             for z, g in self.seeds.items()).encode()

    def verify_solution(self, line):
        marker, numeric, word, *solution = line.split()
        assert marker == 'solution' and len(numeric) == len(word) == self.n
        assert set(word) <= set('012')
        ids = [3*i+int(x) for i, x in enumerate(word)]
        projected = {r for i in ids for r in self.rows[i]}
        assert len(projected) == len({r[3:] for r in projected}) == 840
        n = counts(projected)
        assert all(n[a] == int(numeric[i]) for a, i in self.orbit.items())
        for a in self.core:
            assert n[a] != 1 or any(set(NEXT[r]) & projected for r in SRC[a] & projected)
        starts = decode('witness ' + ' '.join(solution))
        assert counts(starts) == n
        key = tuple(ids[i] for i in self.places)
        for g in self.seeds[key]:
            f = operation(g)
            yield bytes_of(counts(set(map(f, starts))))


def bytes_of(n):
    return bytes(n[q] for q in JOINT)


def subtasks(section, solver, depth):
    r = run([solver, '--split', str(depth)], input=section.data+section.roots,
            stdout=PIPE, stderr=PIPE, check=True)
    nodes, leaves, size = map(int, r.stderr.split())
    tasks = r.stdout.splitlines(keepends=True)
    assert nodes >= size == len(set(tasks)) == len(tasks) and not leaves
    for line in tasks:
        w, n, *lst = map(int, line.split())
        assert n == len(lst) and w > 0
        assert n <= len(section.places) + depth
        assert len({i//3 for i in lst}) == n
        assert len(section.seeds[tuple(lst[:len(section.places)])]) == w
    print(section.k, 'suffixes', section.n, 'internal', len(section.core),
          'seeds', len(section.seeds), 'tasks', size, flush=True)
    return tasks


def calculate(section, solver, restore, line):
    with TemporaryFile() as out, Popen([restore], stdin=PIPE, stdout=out) as test:
        test.stdin.write(section.test)
        test.stdin.flush()
        r = run([solver], input=section.data+line, stdout=test.stdin, stderr=PIPE, check=True)
        test.stdin.close()
        if test.wait():
            raise RuntimeError('Failed to restore choices')
        out.seek(0)
        result = out.read()
    n, leaves, splits = map(int, r.stderr.split())
    z = result.splitlines()[-1].split()
    assert not splits and z[0] == b'summary' and int(z[2]) == leaves
    return b'task ' + str(n).encode() + b' ' + line + result


def check_files(section, tasks, folder, data):
    known = set()
    indices = [JOINT.index(section.names[section.orbit[a]]) for a in JOINT]
    for n, _ in labelled(data).values():
        if all(n[i] == n[j] for i, j in enumerate(indices)):
            known.add(n)
    print('Expected integer count vectors', len(known), flush=True)
    tally = Counter()
    found = set()
    for i, line in enumerate(tasks):
        header, *answers, total = (folder/f'{i}.txt').read_text().splitlines()
        key, n, rest = header.split(' ', 2)
        assert key == 'task' and rest.encode()+b'\n' == line
        weight, length, *fixed = map(int, rest.split())
        assert length == len(fixed)
        status, *nums = total.split()
        samples, projected, fields, hits, nodes = map(int, nums)
        assert status == 'summary' and weight*samples == projected
        assert len(answers) == hits <= fields <= samples <= int(n)
        assert hits <= nodes
        for answer in answers:
            word = answer.split()[2]
            assert all(int(word[a//3]) == a % 3 for a in fixed)
            found.update(section.verify_solution(answer))
        tally.update(dict(nodes=int(n), samples=samples, projected=projected,
                          local_tables=fields, successful=hits, full_nodes=nodes))
    print('Scope', tally)
    print('Actual integer count vectors', len(found))
    assert found == known, (len(found-known), len(known-found))
    print('Exactly the expected counts')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('k', type=int, choices=SECTIONS)
    p.add_argument('solver')
    p.add_argument('folder', type=Path)
    p.add_argument('--restore')
    p.add_argument('--verify', metavar='KINDS60')
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--slice', type=int, nargs=2, metavar=('I', 'N'), default=(0, 1))
    args = p.parse_args()
    assert __debug__ and args.workers > 0
    section = Section(args.k)
    if args.k == 82:
        section.seed('3456')
    tasks = subtasks(section, args.solver, 4 if args.k == 82 else 8)
    folder = args.folder
    if args.verify:
        check_files(section, tasks, folder, args.verify)
        return
    if not args.restore:
        return
    folder.mkdir(exist_ok=True)

    def one(i):
        path = folder/f'{i}.txt'
        if path.exists():
            return
        tmp = path.with_suffix('.tmp')
        result = calculate(section, args.solver, args.restore, tasks[i])
        tmp.write_bytes(result)
        tmp.replace(path)
        print(i, result.splitlines()[-1].decode(), flush=True)

    i, m = args.slice
    assert 0 <= i < m
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(one, range(i, len(tasks), m)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
