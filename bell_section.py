"""Check a specified bell in positions 3 and 4 of joint names.

Generate the full list of tables on the 30 front cubes, then solve
the remaining problem, including all choices on those 30 cubes.
See bell-section.md for the derivation and reproduction commands.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import cache, reduce
from itertools import product
from math import prod
from operator import itemgetter, or_
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

import check_fields as cf
from check_balances import ROW
from check_kinds import DST, NEXT, SRC
from check_parity import INDEX, JOINT, ONES, pack
from check_parts import BELLS, EVEN, ROWS
from mix_parities import SLOTS, coordinates, labelled, write_header
from start_symmetry import PERMITTED

FRONT = [q for row in SLOTS[:30] for q in row[:12]]
BACK = [q for q in JOINT if '1' not in q]
assert len(FRONT) == len(set(FRONT)) == len(BACK) == 360
assert set(FRONT) == {q for q in JOINT if '1' in q[:2] + q[3]}
assert {r for r in EVEN if ROW[r][0] < 30} == {r for r in EVEN if '1' in r[:3]}


def front_tables(solver):
    mask = sum(1 << j for q, j in INDEX.items() if '1' in q[:2])
    words, _ = coordinates(mask)
    assert len(words) == 15
    with TemporaryFile(mode='w+') as f:
        write_header(f)
        print(0, 30, 15, file=f)
        print(*pack(ONES, SLOTS), file=f)
        for x in words:
            print(*pack(x, SLOTS, delta=True), file=f)
        print(0, 32768, file=f)
        f.seek(0)
        out = run([solver, '--front'], stdin=f, check=True, text=True, capture_output=True)
    tables = {}
    for line in out.stdout.splitlines():
        tag, *data = line.split()
        if tag == 'pattern':
            values, *codes = data
            n = bytes(map(int, values))
            c = list(map(int, codes))
            assert len(n) == 360 and len(c) == 30 and n not in tables
            s = {r for r, (i, k) in ROW.items() if i < 30 and c[i]//(3**(k//3)) % 3 == k%3}
            assert len(s) == len({r[3:] for r in s}) == 360
            source = Counter(NEXT[r][0][:4] for r in s)
            target = Counter(r[:4] for r in s)
            assert bytes(source[q] for q in FRONT) == n
            for q in JOINT:
                if '1' in q[:2]:
                    assert source[q] == target[q]
                    if source[q] == 1:
                        u, = SRC[q] & s
                        assert cf.forbidden(u) not in s
                elif q[2] == '1':
                    assert target[q] == 1
                elif q[3] == '1':
                    assert source[q] == 1
            tables[n] = s
        elif tag == 'complete':
            assert data[:3] == ['0', '32768', '317']
        else:
            assert tag == 'survive'
    assert len(tables) == 403 and out.stdout.splitlines()[-1].startswith('complete ')
    return tables


@cache
def permutations():
    get = {}
    for g in sorted(ROWS):
        if g[0] != '1':
            continue
        tr = str.maketrans(BELLS, g)
        def name(q):
            # Both types of crossing have count one. Keep the stored
            # outgoing entries fixed when changing direction.
            if '1' not in q[:2]:
                return q
            return (q if g in EVEN else q[1]+q[0]+q[3]+q[2]).translate(tr)
        get[g] = itemgetter(*(FRONT.index(name(q)) for q in FRONT))
    assert len(get) == 720
    return get


def orbits(tables):
    while tables:
        n = min(tables)
        g = permutations()
        orbit = {bytes(f(n)) for f in g.values()}
        stabilizer = [h for h, f in g.items() if bytes(f(n)) == n]
        assert orbit <= tables.keys() and len(orbit)*len(stabilizer) == 720
        yield n, tables[n], len(orbit), stabilizer
        for v in orbit:
            del tables[v]


def cross_options():
    # A crossing joins a start with 1 in the front three to one
    # with 1 in fourths or fifths. Pair the forbidden partners.
    pair = {}
    for q in JOINT:
        if '1' in q[2:]:
            for r in SRC[q]:
                a, b = r, cf.forbidden(r)
                if q[2] == '1':
                    a, b = b, a
                assert '1' in a[:3] and '1' in b[3:5]
                assert b not in pair
                pair[b] = a
    assert len(pair) == 720
    by = defaultdict(lambda: defaultdict(list))
    for w in pair:
        by[cf.cube(w), w[3] == '1'][w[3:]].append(w)
    assert len(by) == 80
    # For each corner choose a permutation of the three colours.
    options = []
    for key, rows in sorted(by.items()):
        assert len(rows) == 3 and all(len(v) == 3 for v in rows.values())
        opts = [p for p in product(*(sorted(v) for _, v in sorted(rows.items())))
                if len({r[:3] for r in p}) == 3]
        assert len(opts) == 6
        options.append(opts)
    return options, pair


def setup(n, sample):
    # Reconstruct ALL fillings, so the witness is no restriction.
    c = sorted(set(map(cf.cube, sample)))
    opts = {x: cf.fillings([r for r in sample if cf.cube(r) == x]) for x in c}
    values = dict(zip(FRONT, n, strict=True))
    domains = {x: set(range(len(v))) for x, v in opts.items()}
    bad = cf.restrictions({q: a for q, a in values.items() if '1' in q[:2]}, opts)
    cf.prune(domains, bad)
    first = [[opts[x][k] for k in sorted(domains[x])] for x in c]
    assert len(first) == 30
    cross, pair = cross_options()
    by = defaultdict(list)
    for r in sorted(EVEN):
        if '1' in r[5:]:
            by[r[3:]].append((r,))
    last = [by[x] for x in sorted(by)]
    assert len(last) == 240 and all(len(y) == 3 for y in last)
    joints = []
    for q in BACK:
        a = sorted(SRC[q])
        w = a + [cf.forbidden(r) for r in a]
        assert set(w[3:]) == DST[q] and len(set(w)) == 6
        joints.append([tuple(r for i, r in enumerate(w) if z >> i & 1) for z in PERMITTED])
    choices = first + cross + last + joints
    assert len(choices) == 710 and max(map(len, choices)) <= 24
    cell = {}
    for i, options in enumerate(choices[:350]):
        for rows in options:
            for r in rows:
                assert cell.setdefault(r,i) == i

    def mask(i,r):
        return sum(1 << j for j, v in enumerate(choices[i]) if r in v)

    cuts = set()
    def rule(i, a, j, b):
        if not a or not b:
            return
        assert i != j
        cuts.add((i,a,j,b) if i < j else (j,b,i,a))

    def exclude(r,t):
        if r in cell and t in cell:
            i, j = cell[r], cell[t]
            rule(i,mask(i,r),j,mask(j,t))

    for q, size in values.items():
        if '1' in q[:2] and size == 1:
            for r in SRC[q]:
                exclude(r,cf.forbidden(r))
    for r, t in pair.items():
        exclude(r,t)
    # The two directions of equality for all six bits in each of
    # the remaining 360 joints.
    for j, q in enumerate(BACK, 350):
        for r in SRC[q] | DST[q]:
            i = cell[r]
            a, b = mask(i,r), mask(j,r)
            rule(i,a,j,b ^ ((1 << len(choices[j]))-1))
            rule(i,a ^ ((1 << len(choices[i]))-1),j,b)
    return choices, sorted(cuts, key=lambda t: (t[3],t))


def actions(choices, group, count):
    lookup = {frozenset(a): (j, k) for j, v in enumerate(choices[:count])
              for k, a in enumerate(v)}
    assert len(lookup) == sum(map(len, choices[:count]))
    for g in group:
        tr = str.maketrans(BELLS, g)
        def move(r):
            a,b,c,d,e,f,h = r
            return (r if g in EVEN else a+c+b+e+d+h+f).translate(tr)
        perm = []
        for v in choices[:count]:
            image = [lookup[frozenset(map(move,a))] for a in v]
            assert len({j for j, k in image}) == 1
            perm.append((image[0][0], tuple(k for j,k in image)))
        assert sorted(j for j, v in perm) == list(range(count))
        yield perm


def encode(roots):
    return ''.join(' '.join(map(str, [len(row)] + [x for t in row for x in t])) + '\n'
                   for row in roots).encode()


class Section:
    def __init__(self, case, orbit, known):
        self.case = case
        n, sample, size, self.group = orbit
        self.choices, self.cuts = setup(n,sample)
        ref = {q: 1 for q in JOINT if '1' in q[2:]}
        ref.update(zip(FRONT,n))
        self.refs = sorted(''.join(str(counts[INDEX[q]]) for q in BACK)
                           for counts in known if all(counts[INDEX[q]] == a for q,a in ref.items()))
        assert len(self.refs) == [54, 1, 0, 0, 0, 0, 20, 0, 0, 135][case]
        print('Table', case, 'orbit', size, 'even internal entries', sum(x%2 == 0 for x in n),
              'known completions', len(self.refs), flush=True)

    def header(self, extra=()):
        # The first line only sets the search heuristic.
        params = {0: '40 0.00024 55 100 100 100', 3: '35 0.00015 100 100 100 100',
                  6: '35 0.00013 40 150 150 80'}.get(self.case, '45 0.0001 100 100 100 100')
        data = [params, ' '.join(str(len(v)) for v in self.choices),
                str(len(self.cuts)+len(extra))]
        data.extend(' '.join(map(str,t)) for t in self.cuts)
        data.extend(' '.join(map(str,t)) for t in extra)
        data.append(' '.join(str((z&7).bit_count()) for z in PERMITTED))
        data.append(str(len(self.refs)))
        return ('\n'.join(data + self.refs)+'\n').encode()

    def binary_orbit(self, solver, masks):
        """In the large part of case 6 use an orbit of 16 crossing cells."""
        group = list(actions(self.choices, self.group, 110))
        assert len(group) == 48
        allowed = defaultdict(set)
        for perm in group:
            for u in range(30):
                dest, move = perm[u]
                assert sum(1 << move[k] for k in range(len(move)) if (masks[u] >> k) & 1) == masks[dest]
            j, order = perm[109]
            allowed[j].update([order[1], order[5]])
        cells = sorted(allowed)
        assert len(cells) == 16 and all(len(v) == 2 for v in allowed.values())
        root = list(enumerate(masks))
        # Check separately that every assignment violating any one
        # of the proposed two-option domains fails on propagation.
        excluded = [root+[(j, 63 ^ sum(1 << k for k in allowed[j]))] for j in cells]
        pre = run([solver, '--split', '0'], input=self.header()+encode(excluded),
                  check=True, capture_output=True)
        assert not pre.stdout and list(map(int, pre.stderr.split())) == [0]*4
        maps = [[(cells.index(perm[j][0]), perm[j][1]) for j in cells] for perm in group]
        seen, roots = set(), []
        for a in product(*(sorted(allowed[j]) for j in cells)):
            if a in seen:
                continue
            images = set()
            for transform in maps:
                y = [-1]*16
                for (j, move), k in zip(transform, a):
                    y[j] = move[k]
                assert all(k in allowed[j] for j, k in zip(cells, y))
                images.add(tuple(y))
            assert min(images) == a and not images & seen
            seen.update(images)
            roots.append(root+[(j, 1 << k) for j, k in zip(cells, a)])
        assert len(seen) == 65536 and len(roots) == 1516
        print('  Crossing assignments', len(seen), 'orbits', len(roots), flush=True)
        return roots

    def projected(self, solver):
        selected = [j for j,v in enumerate(self.choices[:30]) if self.case != 6 or len(v) == 12]
        assert len(selected) == (6 if self.case == 6 else 30)
        get = itemgetter(*selected)
        mask = sum(1 << j for j in selected)
        out = run([solver, '--project', str(mask)], input=self.header(), check=True,
                  capture_output=True)
        rows, boundary = {}, {}
        for rec in out.stdout.splitlines():
            v = list(map(int,rec.split()))
            assert len(v) == 110 and all(v) and all(v[j].bit_count()==1 for j in selected)
            w = tuple(y.bit_length()-1 for y in get(v))
            assert w not in rows
            rows[w] = tuple(v[:30])
            if self.case == 9:
                boundary[w] = bytes(v[30:])
        assert list(map(int,out.stderr.split())) == [0,0,0,len(rows)]
        assert len(rows) == {5:552, 6:4384, 7:4100, 9:61440}[self.case]
        reps = []
        if self.case == 6:
            large = {w for w,v in rows.items() if prod(x.bit_count() for x in v) == 2**24}
            assert len(large) == 4096
            masks = [reduce(or_,a) for a in zip(*(rows[w] for w in large))]
            assert prod(x.bit_count() for x in masks) == 2**36
            # Keeping the union can only enlarge the search.
            yield self.header(), self.binary_orbit(solver, masks)
            for w in large:
                del rows[w]
        group = list(actions(self.choices,self.group,30))
        for w in sorted(rows):
            if w not in rows:
                continue
            orbit = set()
            for perm in group:
                t = [-1]*30
                for j, a in zip(selected,w):
                    k, v = perm[j]
                    t[k] = v[a]
                h = get(t)
                assert min(h) >= 0
                orbit.add(h)
            assert w in orbit and orbit <= rows.keys()
            complexity = (prod(x.bit_count() for x in rows[w]),w)
            for z in orbit:
                del rows[z]
            reps.append((complexity, [(j,1 << b) for j,b in zip(selected,w)]))
        assert not rows and len(reps) == {5:17,6:16,7:221,9:114}[self.case]
        print('  Assigned',len(selected),'front cells, projected assignments',out.stderr.split()[-1].decode(),
              'remaining orbits',len(reps),flush=True)
        # With all front cells fixed, the only impact on the back
        # of the search is via the 80 crossing cells. The last group
        # of 114 representatives induces just two lists in this labelling.
        header = self.header()
        seen = set()
        for (_,w), row in sorted(reps):
            if boundary:
                if boundary[w] in seen:
                    continue
                seen.add(boundary[w])
            yield header, [row]
        if boundary:
            assert len(seen) == 2

    def pairs(self):
        # The cells numbered 31 and 40 are two crossing corners. At the
        # first take more constraining options first to help later cases.
        p, q = 31,40
        group = list(actions(self.choices,self.group,110))
        assert len(group) == 120
        cost = Counter()
        for i, a, j, b in self.cuts:
            if i < 30 and j in (p,q):
                for x in range(6):
                    if b >> x & 1:
                        cost[j,x] += 1
        def order(pair):
            x, y = pair
            return -(cost[p,x]+cost[q,y]), -cost[p,x], x, y
        excluded = set()
        for x,y in sorted(product(range(6), repeat=2), key=order):
            if (p,x,q,y) in excluded:
                continue
            # Forbid every earlier pair in every image. For efficiency
            # combine equal rows of the binary relation into rectangles.
            rows = defaultdict(lambda:[0]*6)
            for a,u,b,v in excluded:
                if a < b:
                    rows[a,b][u] |= 1 << v
            extra = [(a,sum(1 << j for j,v in enumerate(t) if v == w),b,w)
                     for (a,b),t in rows.items() for w in set(t)-{0}]
            yield self.header(sorted(extra)), [[(p,1 << x),(q,1 << y)]]
            for g in group:
                i, s = g[p]
                j, t = g[q]
                excluded.add((i,s[x],j,t[y]))
                excluded.add((j,t[y],i,s[x]))
        assert all((p,x,q,y) in excluded for x,y in product(range(6), repeat=2))

    def batches(self, solver):
        if self.case == 3:
            yield from self.pairs()
        elif self.case in {5,6,7,9}:
            yield from self.projected(solver)
        else:
            yield self.header(), [[]]


def tasks(section, solver, depth):
    for k,(header,roots) in enumerate(section.batches(solver)):
        if not depth:
            yield k, header, encode(roots)
            continue
        pre = known = n = 0
        chunks = []
        for root in roots:
            out = run([solver, '--split', str(depth)], input=header+encode([root]),
                      check=True, capture_output=True)
            visits, matches, hits, nodes = map(int, out.stderr.split())
            assert not hits
            pre += visits
            known += matches
            n += nodes
            parts = []
            for line in out.stdout.splitlines():
                tag, length, *entries = line.split()
                assert tag == b'branch' and len(entries) == 2*int(length)
                parts.append(root+list(zip(map(int, entries[::2]),map(int, entries[1::2]))))
            assert len(parts) == nodes
            chunks.append(encode(parts))
        print('  Batch',k,'initial nodes',pre,'recognized',known,'subproblems',n,flush=True)
        yield k, header, b''.join(chunks)


def search(section, solver, jobs, directory):
    case = section.case
    depth, step = {0:(8,12), 3:(9,5), 6:(6,12)}.get(case,(0,1))
    def check(args):
        h, data = args
        r = run([solver], input=h+data, capture_output=True, check=True)
        count, known, hits, branches = map(int,r.stderr.split())
        if hits or r.stdout:
            raise ValueError(r.stdout.decode())
        assert branches == 0
        return count, known
    total = matched = 0
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for i, h, data in tasks(section,solver,depth):
            if directory:
                directory.mkdir(exist_ok=True,parents=True)
                path = directory / f'{case}-{i:02}'
                path.with_suffix('.header').write_bytes(h)
                path.with_suffix('.parts').write_bytes(data)
                continue
            lines = data.splitlines(keepends=True)
            items = ((h, b''.join(lines[j:j+step])) for j in range(0,len(lines),step))
            for count, known in pool.map(check,items):
                total += count
                matched += known
            if depth:
                print('  Finished batch',i,'cumulative nodes',total,'recognized',matched,flush=True)
    if not directory:
        print('Finished table',case,'nodes after splitting',total,'recognized',matched,flush=True)


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data', type=Path)
    ap.add_argument('parity_solver', type=Path)
    ap.add_argument('solver', type=Path)
    ap.add_argument('--cases', type=int, nargs='+', choices=range(10), default=range(10))
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--emit', type=Path, help='Write split inputs instead of searching them')
    args = ap.parse_args()
    types = list(orbits(front_tables(args.parity_solver.resolve())))
    assert [x[2] for x in types] == [6,60,120,6,120,15,15,30,30,1]
    known = {v:k for v,k in labelled(args.data).values()
             if all(v[i] == 1 for i,q in enumerate(JOINT) if '1' in q[2:])}
    assert len(known) == 819
    print('Labelled reference completions',len(known),'by kind',dict(sorted(Counter(known.values()).items())))
    for i in args.cases:
        search(Section(i,types[i],known),args.solver.resolve(),args.jobs,args.emit)


if __name__ == '__main__':
    main()
