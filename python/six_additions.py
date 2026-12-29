"""The 840 counts after adding six units to a true 5,002.

Use the same projections as count_sections.py. The first stage never tests
whether the restored table could be rung on all 5,040 rows.
"""
import argparse
import gzip
from collections import Counter
from functools import cache
from hashlib import sha256
from io import StringIO
from pathlib import Path

from check_fields import cube
from check_kinds import BELLS, EVEN, SRC, DST, NEXT
from check_parity import JOINT, ROW, INDEX, bits, geometry
from count_sections import SECTIONS, Section, subtasks
from near_count_check import selected, verify, word, weeks_both_ways
from near_distance import repair
from near_extent import short_cases, reverse_short
from near_parity import SLOT
from parity_groups import GROUP
from parity_symmetry import action, normalizer
from rotate_calls import CUTS, WEEKS, image
from short_distance import change, inverse
from short_mixtures import examples
from start_symmetry import GENERATORS, group, operation

# Transport the omissions to one fixed orientation and vary the short site.
SITES = ['123'+t for t in CUTS if t not in WEEKS]
ADD = tuple(bits(repair(WEEKS)))
HOLES = tuple(next(r for r in SRC[JOINT[i]] if r[3:] in WEEKS) for i in ADD)
SPECIAL = cube(BELLS)
assert len(SITES) == 11 and len(ADD) == 6
assert {r[3:] for r in HOLES} == set(WEEKS)
assert len(set(map(cube, HOLES))) == 6 and SPECIAL in set(map(cube, HOLES))


def normalized():
    """Prove the uniqueness of the correction and normalize the 22 lists."""
    good = {m for m in short_cases() if repair(m) is not None}
    a = {image(WEEKS, inverse(t)) for t in SITES}
    b = {reverse_short(m) for m in a}
    assert len(good) == 22 and a.isdisjoint(b) and a | b == good
    for t in SITES:
        m = image(WEEKS, inverse(t))
        assert image(m, t) == WEEKS
        assert set(ADD) == {action(t)[i] for i in bits(repair(m))}
    # At every hole outside the special cube the additional two counts
    # are supplied by one ordinary start. All changed joints have both
    # ends on the six listed cubes.
    for r in HOLES:
        q, = (JOINT[i] for i in ADD if any(x[3:] == r[3:] for x in DST[JOINT[i]]))
        entry, = (x for x in DST[q] if x[3:] == r[3:])
        assert (entry == r) == (cube(r) != SPECIAL)
        if entry != r:
            assert entry[:3] == '312' and r[:3] == '123'
    assert {INDEX[NEXT[r][0][:4]] for r in HOLES} == set(ADD)


@cache
def placements(k):
    """One representative per conjugate, followed by all seed symmetries."""
    sec = Section(k)
    generators = GENERATORS[k].split()
    h = sorted(group(generators))
    norm = {GROUP[i].translate(str.maketrans(BELLS, y))
            for i in h for y in normalizer(generators, len(h))}
    cells = set(SECTIONS[k].split())
    assert set(sec.transforms) <= norm
    seen = set()
    reps = []
    avoid = Counter()
    for t in GROUP:
        if t in seen:
            continue
        usable = []
        for y in sorted(norm):
            g = t.translate(str.maketrans(BELLS, y))
            assert g not in seen
            seen.add(g)
            f = operation(g)
            touched = {cube(f(r)) for r in HOLES}
            assert len(touched) == 6 and cube(f(BELLS)) in touched
            if cube(f(BELLS)) in cells:
                continue
            if len(touched & cells) > 1:
                continue
            # Check the two projections of all six added names directly.
            z = str.maketrans(BELLS, g)
            for i in ADD:
                a, b, c, d = JOINT[i]
                q = ((a+b+c+d) if g in EVEN else (b+a+d+c)).translate(z)
                pair = {cube(min(SRC[q])), cube(min(DST[q]))}
                assert len(pair) == 2 and pair <= touched and not pair <= cells
            usable.append((len(touched & cells), g))
        number, g = min(usable)
        avoid[number] += 1
        # If the projected assignment was moved to a seed representative
        # by x, its counts at x*g(q) equal the original counts at q.
        reps += [g.translate(str.maketrans(BELLS, x)) for x in sorted(sec.transforms)]
    assert seen == set(GROUP)
    assert len(set(reps)) == len(reps) == 5040//len(norm)*len(sec.transforms)
    print('Sections', k, 'conjugates by number of affected cubes', dict(avoid),
          'placements with seeds', len(reps))
    maps = [bytes(sec.orbit[JOINT[i]] for i in action(g)) for g in reps]
    return sec, maps


def tables(k, target):
    normalized()
    sec, maps = placements(k)
    out = StringIO()
    links, names = geometry()
    for c in range(70):
        for i in range(24):
            print(*links[c, i], file=out)
    for row in names:
        print(*(INDEX[q] for q in row), file=out)
    print(*ADD, file=out)
    for r in HOLES:
        print(*ROW[r], file=out)
    for t in SITES:
        c, j = ROW[t]
        d, u = ROW['312'+t[3:]]
        assert c == d and j//3 == u//3 and j % 3 != u % 3
        print(c, j//3, j % 3, u % 3, file=out)
    print(sec.n, len(maps), file=out)
    for m in maps:
        print(*m, file=out)
    target.write_text(out.getvalue())


def restored(m, n):
    a = bytearray(n)
    for i in bits(repair(m)):
        a[i] += 1
    assert sum(a) == 840 and max(a) <= 3
    return bytes(a)


def projected(k, pairs):
    """All known examples in the set under test. Used only in checking."""
    sec, maps = placements(k)
    positions = [sorted(range(840), key=idx.__getitem__)[::840//sec.n] for idx in maps]
    start = {m: t for t in SITES for m in [image(WEEKS, inverse(t))]}
    hits = set()
    control = set()
    for m, n in pairs:
        if m not in start:
            continue
        a = change(restored(m, n), start[m])
        for idx, pos in zip(maps, positions):
            v = bytes(a[i] for i in pos)
            if all(v[i] == r for i, r in zip(idx, a)):
                hits.add((m, n))
                control.add(v)
    return hits, control


def tests(k, path):
    hits, control = projected(k, examples())
    print('Known', len(hits), 'including Weeks', len(hits & weeks_both_ways()),
          'controls', len(control))
    with path.open('w') as f:
        for v in sorted(control):
            print(''.join(map(str, v)), file=f)


def audit(k, path, expected=True):
    sec, maps = placements(k)
    found = set()
    totals = Counter()
    with path.open() as f:
        for line in f:
            mark, *args = line.split()
            if mark == 'summary':
                assert len(args) == 7
                totals.update(dict(enumerate(map(int, args))))
                continue
            assert mark == 'hit'
            place, site = map(int, args[:2])
            v = bytes(map(int, args[2]))
            assert len(v) == sec.n and max(v) <= 3
            n = bytearray(v[i] for i in maps[place])
            assert sum(n) == 840
            for i in ADD:
                n[i] -= 1
            t = SITES[site]
            s = selected(WEEKS, list(map(int, args[3:])))
            assert t in s
            m = image(WEEKS, inverse(t))
            perm = str.maketrans(t, BELLS)
            src = {r.translate(perm) for r in s}
            w = word(src)
            b = verify(5002, m, w)
            assert change(b, t) == n and change(restored(m, b), t) == bytes(v[i] for i in maps[place])
            found.add((m, b))
            if (m, b) not in examples():
                print('NEW', 5002, *m, *w)
    known, _ = projected(k, examples())
    print('Totals', [totals[i] for i in range(7)], 'distinct', len(found),
          'known', len(known), 'new', len(found-known),
          'Weeks', len(weeks_both_ways() & found))
    if expected:
        assert known <= found
    return found


def split(k, solver, target):
    sec = Section(k)
    if k == 82:
        sec.seed('3456')
    tasks = subtasks(sec, solver, 4 if k == 82 else 8)
    target.mkdir(exist_ok=True)
    for name, data in [('data', sec.data), ('jobs', b''.join(tasks)), ('test', sec.test)]:
        (target/f's{k}.{name}').write_bytes(data)


def collect(k, solver, target, partial=False):
    """Check coverage against all task roots before testing the projections."""
    sec = Section(k)
    if k == 82:
        sec.seed('3456')
    tasks = subtasks(sec, solver, 4 if k == 82 else 8)
    tot, fields = Counter(), set()
    for i, line in enumerate(tasks):
        p = target/f'{i}.gz'
        if partial and not p.exists():
            continue
        with gzip.open(p, 'rb') as f:
            header = f.readline()
            assert header.startswith(b'task ') and header.split(maxsplit=2)[2] == line
            tot['nodes'] += int(header.split()[1])
            sub = set()
            for row in f:
                if row.startswith(b'project '):
                    v = row.split()[1]
                    assert len(v) == sec.n and not set(v)-set(b'0123')
                    assert v not in sub
                    sub.add(v)
                elif row.startswith(b'solution '):
                    assert row.split()[1] in sub
                else:
                    assert row.startswith(b'summary ') and not f.read()
                    _, a, b, c, _, _ = row.split()
                    assert int(c) == len(sub)
                    tot.update(tasks=1, samples=int(a), labelled=int(b), local=int(c))
                    fields.update(sub)
                    break
            else:
                raise ValueError(p)
    print('Cache', k, dict(tot), len(fields))
    if not partial:
        assert tot['tasks'] == len(tasks)
        a, b, c, n = {73: (15504346, 15504346, 163088, 137866811),
                      82: (29396069, 80094104, 1938384, 3873183111)}[k]
        assert (tot['samples'], tot['labelled'], tot['local'], tot['nodes']) == (a, b, c, n)
    data = b''.join(v+b'\n' for v in sorted(fields))
    print('SHA256', sha256(data).hexdigest())
    (target/'all.txt').write_bytes(data)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('k', type=int, choices=[73, 82])
    p.add_argument('mode', choices=['input', 'audit', 'part', 'control', 'split', 'collect', 'some'])
    p.add_argument('path', type=Path)
    p.add_argument('solver', nargs='?')
    a = p.parse_args()
    if a.mode == 'input':
        tables(a.k, a.path)
    elif a.mode == 'control':
        tests(a.k, a.path)
    elif a.mode in ('audit', 'part'):
        audit(a.k, a.path, a.mode == 'audit')
    elif a.mode == 'split':
        split(a.k, a.solver, a.path)
    else:
        collect(a.k, a.solver, a.path, a.mode == 'some')


if __name__ == '__main__':
    main()
