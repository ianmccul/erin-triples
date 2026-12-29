"""Agreement of two full joint parities at lengths 5,010, 5,004 and 5,002.

Run with fresh scratch storage or resume the same run there. See near-mixtures.md.
Only the standard library, the local checkers and the pinned examples are used.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import cache, lru_cache
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from subprocess import run

from check_fields import forbidden
from check_kinds import SRC
from check_parity import EDGES, INDEX, JOINT, ROW, position
from check_parts import BELLS, EVEN
from mix_parities import BASIC, SLOTS, representatives, write_header
from near_count_check import read
from near_extent import omissions, rename, reverse_short, short_cases
from near_parity import SLOT
from parity_symmetry import GROUP, TO_PARITY, action
from start_symmetry import PERMITTED

EVENS = sorted(EVEN)
RANK = {r: i for i, r in enumerate(EVENS)}
SUFFIX = sorted(SLOT)
NUMBER = {s: i for i, s in enumerate(SUFFIX)}
WHOLE = sorted(omissions(5, 0)) + sorted(omissions(6, 0))
LIST_ID = {m: i for i, m in enumerate(WHOLE)}
SHORT = short_cases()
OPPOSITE = [SHORT.index(reverse_short(m)) for m in SHORT]
BASE = len(WHOLE)
TOTAL = BASE + len(EVENS)*len(SHORT)
assert (BASE, len(SHORT), TOTAL) == (4368, 184, 468048)


def write_geometry(f, pairs):
    write_header(f)
    for row in SLOTS:
        print(*(INDEX[q] for q in row), file=f)
    for s in SUFFIX:
        print(*SLOT[s], file=f)
    for r in EVENS:
        c, j = ROW[r]
        d, k = ROW[r[2]+r[:2]+r[3:]]
        assert c == d and j//3 == k//3 and j != k
        print(c, j//3, j%3, k%3, file=f)
    # Binary system. Each column occurs at two corners and two colours.
    cols = [[i for i, m in enumerate(BASIC) if (m >> q) & 1] for q in range(840)]
    for x in cols:
        assert len(x) == 4
        print(*x, file=f)
    corners = {}
    for r in EVENS:
        c, p, _ = position(r, True)
        d, q, _ = position(r, False)
        assert c == d and p%3 == q%3 and c*11+8+p%3 in cols[INDEX[r[:4]]]
        a = c*11+p//3, c*11+q//3
        assert corners.setdefault(r[3:], a) == a
    for s in SUFFIX:
        print(*corners[s], file=f)
    for r in EVENS:
        c, p, _ = position(r, True)
        d, q, _ = position(r[2]+r[:2]+r[3:], True)
        assert c == d and p//3 == q//3 and p%3 != q%3
        print(c*11+8+p%3, c*11+8+q%3, file=f)
    for m in WHOLE + SHORT:
        print(*(NUMBER[s] for s in m), file=f)
    for r in EVENS:
        g = str.maketrans(BELLS, r)
        print(*(NUMBER[s.translate(g)] for s in SUFFIX), file=f)
    assert len(pairs) == 9959
    assert sum(w*(1 + (i != j)) for i, j, w, a, b in pairs) == 8301**2
    print(len(pairs), file=f)
    for i, j, w, a, b in pairs:
        assert len(a) == len(b) == 840
        print(i, j, w, bytes((x%2)*2+y%2+48 for x, y in zip(a, b)).decode(), file=f)


@lru_cache(maxsize=16384)
def lookup(h):
    if h < BASE:
        return WHOLE[h], None
    j, k = divmod(h-BASE, len(SHORT))
    return rename(SHORT[k], EVENS[j]), EVENS[j]


def move(h, g):
    t = str.maketrans(BELLS, g)
    if h >= BASE:
        i, k = divmod(h-BASE, len(SHORT))
        r = EVENS[i]
        if g not in EVEN:
            a, b, c, d, e, f, x = r
            r = c+b+a+e+d+x+f
            k = OPPOSITE[k]
        return BASE + len(SHORT)*RANK[r.translate(t)] + k
    m = WHOLE[h]
    if g not in EVEN:
        m = [e+d+b+a for d, e, a, b in m]
    return LIST_ID[tuple(sorted(s.translate(t) for s in m))]


@cache
def actions():
    return [action(g) for g in GROUP]


def group(a, b):
    """Stabilizer of the restriction. No need to preserve either example."""
    x = bytes(u%2 if (u^v)%2 == 0 else 2 for u, v in zip(a, b))
    freq = Counter(x)
    transforms = actions()
    candidates = list(range(len(GROUP)))
    for j in sorted(range(840), key=lambda i: freq[x[i]]):
        candidates = [i for i in candidates if x[j] == x[transforms[i][j]]]
        if len(candidates) <= 40:
            return [GROUP[i] for i in candidates
                    if all(x[j] == x[t] for j, t in enumerate(transforms[i]))]
    return [GROUP[i] for i in candidates]


def reduce(hits, perms):
    rest = set(hits)
    out = []
    for h in hits:
        if h in rest:
            images = {move(h, g) for g in perms}
            assert h in images and images <= rest and len(perms) % len(images) == 0
            rest -= images
            out.append((h, len(images)))
    assert not rest
    return out


def split(a, b, hits):
    """An odd crossing count in each of three positions means 1,1,1."""
    candidates = [v for v in BELLS if all(u == w == 1 for q, u, w in zip(JOINT, a, b)
                                         if v in q[2:])]
    if not candidates:
        return '.'
    c, = candidates
    for h in hits:
        holes, r = lookup(h)
        assert all(c in s[2:] for s in holes)
        assert not r or c not in r[:3]
    return c


def tests(screen, pairs):
    large = []
    total = Counter()
    n = changes = 0
    with screen.open() as f:
        for z, (line, pair) in enumerate(zip(f, pairs, strict=True)):
            i, dim, *hits = map(int, line.split())
            assert z == i and hits == sorted(set(hits)) and (not hits or 0 <= hits[0] <= hits[-1] < TOTAL)
            n += bool(hits)
            changes += len(hits) << dim
            total.update(5010 if x < 2688 else 5004 if x < BASE else 5002 for x in hits)
            if not hits:
                continue
            if dim <= 12:
                yield z, dim, '.', [(h, 1) for h in hits]
            else:
                a, b = pair[-2:]
                reduced = reduce(hits, group(a, b))
                assert sum(w for _, w in reduced) == len(hits)
                large.append((z, dim, split(a, b, hits), reduced))
    assert n == 9741 and len(large) == 417 and total.total() == 7094643
    print('Feasible systems', n, dict(total), 'fields with multiplicity', changes, flush=True)
    yield from large


def direct_rules(pair, h, c):
    """Enumerate the integer counts on the whole problem or just 40 cubes."""
    a, b = pair[-2:]
    m, t = lookup(h)
    rows = sorted((r for r in EVENS if r[3:] not in m and c not in r[:3]),
                  key=lambda x: (x[3:], x))
    assert len(rows) == 3*(840-30*12*(c != '.')-len(m))
    pos = {r: i for i, r in enumerate(rows) if not t or r == t or t[3:] != r[3:]}
    out = pos.copy()
    fixed = []
    if t:
        fixed = [pos[t]]
        out[t[2]+t[:2]+t[3:]] = out.pop(t)
    clauses = []
    for i, q in enumerate(JOINT):
        if c in q[:2]:
            continue
        v = sorted(SRC[q])
        u = [out.get(r, -1) for r in v] + [pos.get(forbidden(r), -1) for r in v]
        ids = [j for j, r in enumerate(u) if r >= 0]
        opts = 0
        if c in q[2:]:
            assert a[i] == b[i] == 1 and 1 <= len(ids) <= 3
            opts = sum(1 << (1 << j) for j in range(len(ids)))
        else:
            for w in PERMITTED:
                if any(r == -1 and (w >> j) & 1 for j, r in enumerate(u)):
                    continue
                k = (w & 7).bit_count()
                if ((k ^ a[i]) & (k ^ b[i])) & 1:
                    continue
                opts |= 1 << sum(1 << j for j, k0 in enumerate(ids) if (w >> k0) & 1)
        clauses.append(f'{len(ids)} {opts} ' + ' '.join(str(u[j]) for j in ids))
    data = [f'{len(rows)//3} {len(clauses)} {len(fixed)}', ' '.join(map(str, fixed)),
            *clauses, '1 0']
    return ('\n'.join(data)+'\n').encode(), rows, pos, out


def direct(solver, pair, c, h):
    data, rows, pos, out = direct_rules(pair, h, c)
    p = run([solver, '--tables'], input=data, capture_output=True, check=True)
    nodes, count = map(int, p.stderr.split())
    lines = p.stdout.decode().splitlines()
    assert len(lines) == count
    values = set()
    for line in lines:
        table, w = line.split()
        assert len(w)*3 == len(rows) and set(w) <= set('012')
        starts = {3*i+int(code) for i, code in enumerate(w)}
        assert starts <= set(pos.values())
        if lookup(h)[1]:
            assert pos[lookup(h)[1]] in starts
        by_name = dict(zip((q for q in JOINT if c not in q[:2]), map(int, table), strict=True))
        for i, q in enumerate(JOINT):
            if q not in by_name:
                continue
            x = sorted(SRC[q])
            bits = [out.get(r) in starts for r in x]+[pos.get(forbidden(r)) in starts for r in x]
            if c in q[2:]:
                assert sum(bits) == by_name[q] == 1
            else:
                assert sum(v << j for j, v in enumerate(bits)) in PERMITTED
                assert sum(bits[:3]) == by_name[q]
            assert any((by_name[q] ^ p[i]) % 2 == 0 for p in pair[-2:])
        values.add(''.join(str(by_name.get(q, 0)%2) for q in JOINT))
    if c == '.':
        assert not values
    return sorted(values), nodes, count


@cache
def relabel():
    """All maps taking a representative list to the given list."""
    rel = defaultdict(list)
    for m in WHOLE:
        if m in rel:
            continue
        for g in EVENS:
            rel[rename(m, g)].append((m, g))
    assert set(rel) == set(WHOLE)
    return rel


@cache
def change(g):
    return itemgetter(*action(g))


def normalize(h, n):
    if h < BASE:
        m = WHOLE[h]
        return min((5040-6*len(m), a, bytes(change(g)(n))) for a, g in relabel()[m])
    i, j = divmod(h-BASE, len(SHORT))
    return 5002, SHORT[j], bytes(change(EVENS[i])(n))


# Recover integer counts quickly from the incoming colours in a solver
# witness. Missing edges have a zero digit as in near_domains.hpp.
INCOMING = [q for row in SLOTS for q in row[12:]]
ORDER = itemgetter(*(INCOMING.index(q) for q in JOINT))
OMITTED = {s: 12*c+3*EDGES[j][1] for s, (c, j) in SLOT.items()}


@cache
def counts(code):
    a = bytearray(12)
    for e, d in EDGES:
        a[3*d+code%3] += 1
        code //= 3
    assert not code
    return bytes(a)


def recover(h, word):
    assert len(word) == 70
    m, r = lookup(h)
    a = bytearray(b''.join(map(counts, word)))
    for s in m:
        c, j = SLOT[s]
        assert word[c]//3**j % 3 == 0
        a[OMITTED[s]] -= 1
    if r:
        c, e = ROW[r]
        assert word[c]//3**(e//3) % 3 == e % 3
    return bytes(ORDER(a))


def task_list(screen, pairs):
    """Limit the largest ordinary jobs to 2^24 fields each."""
    small = []
    for z, d, c, multi in tests(screen, pairs):
        ids = [h for h, w in multi]
        if d <= 12:
            small.append((z, d, c, ids))
        elif z == 4254:
            assert d == 24 and c == '.' and len(ids) == 33
            yield f'direct-{z}', [(z, d, c, ids)]
        elif c == '.':
            width = 1 << (24-d)
            for i in range(0, len(ids), width):
                yield f'whole-{z}-{i}', [(z, d, c, ids[i:i+width])]
        else:
            yield f'halves-{z}', [(z, d, c, ids)]
    for j, rows in groupby(small, key=lambda p: p[0]//80):
        yield f'small-{j}', list(rows)


def perform(task, folder, pairs, solver, start, geometry):
    name, cases = task
    target = folder/(name+'.ok')
    if target.exists():
        return
    tmp = target.with_suffix('.tmp')
    if name.startswith('direct'):
        z, d, c, ids = cases[0]
        checks = [direct(start, pairs[z], c, h) for h in ids]
        assert all(not v and not n for v, _, n in checks)
        nodes = sum(t for _, t, _ in checks)
        tmp.write_text(f'complete {z} {d} {len(ids)} 0 {nodes} 0 0\n')
    else:
        job = target.with_suffix('.in')
        with job.open('w') as f:
            print(len(cases), file=f)
            for z, d, c, ids in cases:
                mode = 2 if z in (7520, 4192) else int(c != '.')
                print(z, d, len(ids), mode, file=f)
                if mode:
                    order = sorted(range(70), key=lambda j: c not in SLOTS[j][0][:2]+SLOTS[j][0][3])
                    assert sum(c in row[0][:2]+row[0][3] for row in SLOTS) == 30
                    print(*order, file=f)
                for h in ids:
                    print(h, file=f)
                    if mode == 2:
                        words, _, _ = direct(start, pairs[z], c, h)
                        print(len(words), *words, file=f)
        with geometry.open('rb') as inp, tmp.open('wb') as out:
            run([solver, job], stdin=inp, stdout=out, check=True)
    tmp.replace(target)


def verify(tasks, folder, pairs, known, partial=False):
    """Check each job, reconstruct its answers, and check complete coverage."""
    totals, seen = Counter(), set()
    jobs = Counter()
    for name, cases in tasks:
        target = folder/(name+'.ok')
        if partial and not target.exists():
            continue
        with target.open() as f:
            for z, d, c, ids in cases:
                hits = 0
                allowed = set(ids)
                left, right = (int.from_bytes(x.translate(TO_PARITY), 'big') for x in pairs[z][-2:])
                for line in f:
                    flag, *data = line.split()
                    if flag == 'complete':
                        i, dim, m, fields, nodes, count, more = map(int, data[:7])
                        assert (i, dim, m, count, more) == (z, d, len(ids), hits, 0)
                        if c == '.' and z != 4254:
                            assert fields == len(ids) << d
                        if c != '.':
                            da, db, sa, tested, sb = map(int, data[7:12])
                            assert da+db == dim and fields == sa*sb
                            assert tested == (0 if z in (4192, 7520) else m << db)
                        break
                    assert flag == 'hit'
                    i, h, k, *word = map(int, data)
                    assert i == z and h in allowed and 0 <= k < 1 << d
                    n = recover(h, word)
                    x = int.from_bytes(n.translate(TO_PARITY), 'big')
                    assert not ((x^left) & (x^right))
                    key = normalize(h, n)
                    assert key in known, (name, h, key[:2])
                    seen.add(key)
                    hits += 1
                else:
                    raise ValueError(f'Missing completion record in {target} for case {z}')
                kind = name.split('-')[0]
                jobs[kind] += 1
                for col, size in zip(('systems', 'fields', 'nodes', 'hits'), (m, fields, nodes, hits)):
                    totals[kind, col] += size
            assert not f.read().strip()
    for kind in sorted(jobs):
        print(kind, jobs[kind], *(totals[kind, c] for c in ('systems', 'fields', 'nodes', 'hits')))
    print(len(seen), 'distinct combinations of counts and omissions', flush=True)
    if not partial:
        assert known == seen and len(seen) == 361


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    p.add_argument('solver', type=Path)
    p.add_argument('start', type=Path)
    p.add_argument('directory', type=Path)
    p.add_argument('--jobs', type=int, default=1)
    args = p.parse_args()
    folder = args.directory
    folder.mkdir(exist_ok=True, parents=True)
    pairs = list(representatives(args.data))
    geometry, screen = folder/'geometry.dat', folder/'systems.txt'
    tmp = geometry.with_suffix('.tmp')
    with tmp.open('w') as f:
        write_geometry(f, pairs)
    if geometry.exists():
        assert geometry.read_bytes() == tmp.read_bytes()
    tmp.replace(geometry)
    if not screen.exists():
        tmp = screen.with_suffix('.tmp')
        with geometry.open('rb') as inp, tmp.open('wb') as out:
            run([args.solver.resolve(), '--screen'], stdin=inp, stdout=out, check=True)
        tmp.replace(screen)
    tasks = list(task_list(screen, pairs))
    known = read((Path(__file__).resolve().parents[1] / 'data' / 'near-counts.txt'))

    def work(task):
        perform(task, folder, pairs, args.solver.resolve(), args.start.resolve(), geometry)

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for j, result in enumerate(pool.map(work, tasks), 1):
            if j % 20 == 0:
                print(j, 'of', len(tasks), flush=True)
    verify(tasks, folder, pairs, known)


if __name__ == '__main__':
    main()
