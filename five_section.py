"""One projected cube per orbit for the exceptional affine fivefold test.

A retained cube can lose one edge. No symmetry is required of the choices
on the edges. The artificial count vector being tested has total 835.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import argparse
from io import StringIO
from pathlib import Path
from subprocess import run, PIPE, Popen
from tempfile import TemporaryFile
import gzip
import time

from check_fields import cube
from check_kinds import BELLS, EVEN, NEXT, SRC, DST
from check_parity import JOINT, ROW, INDEX, geometry
from count_sections import Section, SECTIONS, subtasks
from near_count_check import selected, verify, word
from near_parity import SLOT
from rotate_calls import CUTS, image
from short_distance import change, inverse
from start_symmetry import GENERATORS, operation, legal
from short_mixtures import examples

GROUP = '3274615'
MISSING = tuple('1324 2547 3724 5246 6124 7654'.split())
CORR = {'3127': 1, '3162': 1, '3167': -1}
FIVE = tuple('1324 3724 5624 6124 7524'.split())
SITES = ['123'+s for s in CUTS if s not in MISSING]
TO = '3152467'


def permitted(labels, check):
    cols = sorted(set(labels) - {-1})
    mask = 0
    for bits in range(1 << len(cols)):
        chosen = {x for i, x in enumerate(cols) if bits >> i & 1}
        if len({x//3 for x in chosen}) != len(chosen):
            continue
        actual = sum(1 << j for j, x in enumerate(labels) if x in chosen)
        if (actual & 7).bit_count() != (actual >> 3).bit_count():
            continue
        if check and not legal(actual):
            continue
        mask |= 1 << bits
    assert mask
    return ' '.join(map(str, [len(cols), mask, *cols]))


class Project:
    k = 82
    seeds = {(): [BELLS]}
    places = []
    roots = b'1 0\n'

    def __init__(self, to=TO, five=FIVE, chosen=True):
        whole = Section(82)
        self.core = whole.core
        assert to in EVEN
        tr = str.maketrans(BELLS, to)
        t = GENERATORS[82]
        if chosen:
            assert all(whole.orbit[q.translate(tr)] ==
                       whole.orbit[q.translate(str.maketrans(BELLS, GROUP)).translate(tr)]
                       for q in JOINT)
        five = set(image(five, to))
        assert len(five) == 5 and {s.translate(str.maketrans(BELLS, t)) for s in five} == five
        keep = set(SECTIONS[82].split())
        if chosen:
            # All altered counts have both their ends outside the section.
            for q in CORR:
                assert all(cube(min(d[q.translate(tr)])) not in keep for d in (SRC, DST))
            assert cube(BELLS.translate(tr)) not in keep
            for r in whole.reps:
                s = r.translate(str.maketrans(to, BELLS))[3:]
                assert (r[3:] in five) == (s in MISSING)
        self.orbit = [whole.orbit[q.translate(tr)] for q in JOINT]
        drop, = {j//3 for j, r in enumerate(whole.reps) if r[3:] in five}
        assert all(all((r[3:] in five) == (i//3 == drop) for r in rs)
                   for i, rs in enumerate(whole.rows))

        def small(i):
            return -1 if i//3 == drop else i - 3*(i//3 > drop)

        self.n = whole.n-1
        self.rules = [(check, *map(small, ids)) for check, *ids in whole.joints]
        rules = [permitted(ids, check) for check, *ids in self.rules]
        assert len(rules) == 168 and self.n == 167
        self.data = ('\n'.join(['167 168 0', '']+rules)+'\n').encode()
        out = StringIO()
        links, names = geometry()
        for c in range(70):
            for i in range(24):
                print(*links[c, i], file=out)
        print(self.n, len(self.rules), file=out)
        for line in self.rules:
            print(*line, file=out)
        for row in names:
            print(*(whole.orbit[q] for q in row), file=out)
        self.test = out.getvalue().encode()


def prepare(project, base, solver, depth):
    base.mkdir(exist_ok=True)
    jobs = subtasks(project, solver, depth)
    for key, data in [('data', project.data), ('test', project.test), ('jobs', b''.join(jobs))]:
        (base/key).write_bytes(data)
    return jobs


def batch(base, solver, collect, workers, ids):
    data = (base/'data').read_bytes()
    test = (base/'test').read_bytes()
    jobs = (base/'jobs').read_bytes().splitlines(keepends=True)
    if not ids:
        ids = list(range(len(jobs)))

    def solve(i):
        p = base/f'{i}.gz'
        if p.exists():
            return
        start = time.monotonic()
        print('start', i, flush=True)
        with TemporaryFile() as f, Popen([collect, '--project'], stdin=PIPE, stdout=f) as child:
            child.stdin.write(test)
            child.stdin.flush()
            c = run([solver], input=data+jobs[i], stdout=child.stdin, stderr=PIPE, check=True)
            child.stdin.close()
            assert child.wait() == 0
            f.seek(0)
            logged = f.read()
        n, labels, splits = map(int, c.stderr.split())
        last = logged.splitlines()[-1].split()
        assert not splits and last[0] == b'summary' and int(last[2]) == labels
        tmp = p.with_suffix('.tmp')
        with gzip.open(tmp, 'wb', compresslevel=2) as f:
            f.write(f'task {n} '.encode()+jobs[i]+logged)
        tmp.rename(p)
        print('end', i, n, round(time.monotonic()-start, 2), labels, int(last[3]), flush=True)
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(solve, ids))


def collect(project, base, solver, depth, partial):
    from hashlib import sha256
    jobs = subtasks(project, solver, depth)
    for key, data in [('data', project.data), ('test', project.test), ('jobs', b''.join(jobs))]:
        assert (base/key).read_bytes() == data
    fields, tot = set(), Counter()
    for i, job in enumerate(jobs):
        src = base/f'{i}.gz'
        if partial and not src.exists():
            continue
        with gzip.open(src, 'rb') as f:
            mark, count, args = f.readline().split(maxsplit=2)
            assert mark == b'task' and args == job
            tot['nodes'] += int(count)
            here = set()
            for row in f:
                if row.startswith(b'project '):
                    v = row.split()[1]
                    assert len(v) == 168 and not set(v) - set(b'0123') and v not in here
                    here.add(v)
                else:
                    assert row.startswith(b'summary ') and not f.read()
                    _, a, b, n, x, y = row.split()
                    assert a == b and int(n) == len(here) and x == y == b'0'
                    tot.update(tasks=1, samples=int(a), local=int(n))
                    fields.update(here)
                    break
            else:
                raise ValueError(src)
    if not partial:
        assert len(jobs) == tot['tasks']
    print('Five-cycle', dict(tot), 'distinct', len(fields))
    with (base/'all.txt').open('wb') as f:
        digest = sha256()
        for v in sorted(fields):
            f.write(v+b'\n')
            digest.update(v+b'\n')
        print('SHA256', digest.hexdigest())


def header(out, missing, sites, correction, maps):
    links, names = geometry()
    for c in range(70):
        for i in range(24):
            print(*links[c, i], file=out)
    for row in names:
        print(*(INDEX[q] for q in row), file=out)
    assert sum(correction.values()) == 1 and len(correction) == 3
    for q, d in correction.items():
        print(INDEX[q], d, file=out)
    assert len({SLOT[s][0] for s in missing}) == 6
    for s in missing:
        c, e = SLOT[s]
        print(c, 3*e, file=out)
    assert len(sites) == 11
    for t in sites:
        c, j = ROW[t]
        d, u = ROW['312'+t[3:]]
        assert c == d and j//3 == u//3 and j % 3 != u % 3
        print(c, j//3, j % 3, u % 3, file=out)
    print(max(maps)+1, 1, file=out)
    print(*maps, file=out)


def control(path):
    """Use identity orbits and add three signed units to real short counts."""
    from rotate_calls import WEEKS
    with path.open('w') as out:
        # The first two seats are low counts in a subset of these examples.
        sites = ['123'+s for s in CUTS if s not in WEEKS]
        changes = {'3152': 1, '3127': 1, '5341': -1}
        header(out, WEEKS, sites, changes, list(range(840)))
        choices = set()
        for m, n in examples():
            for t in sites:
                if image(m, t) != WEEKS:
                    continue
                data = [v+changes.get(q, 0) for v, q in zip(change(n, t), JOINT)]
                if min(data) >= 0 and max(data) <= 3:
                    choices.add(''.join(map(str, data)))
        assert choices
        for v in sorted(choices):
            print(v, file=out)
        print('Control tables', len(choices))


def audit(path, test):
    if test:
        from rotate_calls import WEEKS
        missing = WEEKS
        sites = ['123'+s for s in CUTS if s not in WEEKS]
        correction = {'3152': 1, '3127': 1, '5341': -1}
        maps = list(range(840))
    else:
        missing, sites, correction = MISSING, SITES, CORR
        maps = Project().orbit
    hits, total = set(), Counter()
    for line in path.read_text().splitlines():
        mark, *args = line.split()
        if mark == 'summary':
            assert len(args) == 7
            total.update(dict(enumerate(map(int, args))))
            continue
        assert mark == 'hit' and args[0] == '0'
        t = sites[int(args[1])]
        v = bytes(map(int, args[2]))
        n = bytes(v[i]-correction.get(q, 0) for i, q in zip(maps, JOINT))
        assert sum(n) == 834
        s = selected(missing, list(map(int, args[3:])))
        assert t in s
        m = image(missing, inverse(t))
        perm = str.maketrans(t, BELLS)
        w = word({r.translate(perm) for r in s})
        b = verify(5002, m, w)
        assert change(b, t) == n
        hits.add((m, b))
        if (m, b) not in examples():
            print('NEW', 5002, *m, *w)
    print('Totals', [total[i] for i in range(7)], 'distinct', len(hits))
    if test:
        wanted = set()
        for m, b in examples():
            for t in sites:
                if image(m, t) == missing and all(0 <= x+correction.get(q, 0) <= 3
                                                  for x, q in zip(change(b, t), JOINT)):
                    wanted.add((m, b))
        assert hits == wanted and wanted
    return hits


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode', choices=['make', 'batch', 'collect', 'some', 'header', 'audit',
                                    'control', 'check'])
    p.add_argument('path', type=Path)
    p.add_argument('--solver')
    p.add_argument('--collector')
    p.add_argument('--depth', type=int, default=7)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--slice', nargs=2, type=int, metavar=('INDEX', 'STEP'))
    a = p.parse_args()
    if a.mode == 'make':
        prepare(Project(), a.path, a.solver, a.depth)
    elif a.mode == 'batch':
        ids = []
        if a.slice:
            i, n = a.slice
            assert 0 <= i < n
            ids = list(range(i, len((a.path/'jobs').read_bytes().splitlines()), n))
            assert ids
        batch(a.path, a.solver, a.collector, a.workers, ids)
    elif a.mode in ('collect', 'some'):
        collect(Project(), a.path, a.solver, a.depth, a.mode == 'some')
    elif a.mode == 'header':
        with a.path.open('w') as f:
            header(f, MISSING, SITES, CORR, Project().orbit)
    elif a.mode == 'control':
        control(a.path)
    else:
        audit(a.path, a.mode == 'check')


if __name__ == '__main__':
    main()
