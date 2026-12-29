"""Check the projection tables for count symmetries of order six.

Enumerate the small cubes directly with a SAT solver, including cubes
away from the chosen representatives. Do not transport colourings.
See count-sections.md. Requires python-sat.
"""
from collections import Counter, defaultdict
from itertools import combinations
from pysat.solvers import Solver

from check_kinds import DST, NEXT, SRC
from check_parts import BELLS, EVEN
from six_sections import EXAMPLES, Section


def triple(row):
    a, b, c = row[:3]
    return min(a+b+c, b+c+a, c+a+b)


def group(generators):
    # Multiply generators until every product is accounted for.
    out = [BELLS]
    for x in out:
        for g in generators.split():
            y = x.translate(str.maketrans(BELLS, g))
            if y not in out:
                out.append(y)
    assert len(out) == 6
    return out


def image(name, perm):
    if perm not in EVEN:
        name = name[1]+name[0]+name[3]+name[2] if len(name) == 4 else name[::-1]
    z = name.translate(str.maketrans(BELLS, perm))
    return z if len(z) == 4 else triple(z)


def select(c, slots):
    # Each rotation gets a bit. If two faces have the same label, the
    # sum of the three bits here and the three negated bits there is 3.
    rows = sorted(r for r in EVEN if triple(r) == c)
    assert len(rows) == 36 and len(slots) == 24
    bit = {r: i+1 for i, r in enumerate(rows)}
    by_suffix = defaultdict(list)
    for r in rows:
        by_suffix[r[3:]].append(bit[r])
    table = defaultdict(list)
    with Solver(name='cadical195') as s:
        for a in by_suffix.values():
            assert len(a) == 3
            s.add_clause(a)
            for x, y in combinations(a, 2):
                s.add_clause([-x, -y])
        prior = {}
        for i, face in slots:
            now = [bit[r] for r in face]
            old = prior.setdefault(i, now)
            if old is now:
                continue
            for v in combinations(now + [-x for x in old], 4):
                s.add_clause(list(v))
                s.add_clause([-x for x in v])
        while True:
            status = s.solve()
            if status is False:
                break
            assert status is True
            model = [x for x in s.get_model() if x > 0]
            assert len(model) == 12
            chosen = {rows[x-1] for x in model}
            data = {}
            for i, face in slots:
                v = len(chosen & face)
                assert data.setdefault(i, v) == v
            table[tuple(sorted(data.items()))].append(chosen)
            s.add_clause([-x for x in model])
    return dict(sorted(table.items()))


def check(k):
    sect = Section(k)
    gens, free = EXAMPLES[k]
    g = group(gens)
    names = sorted(SRC)
    orbs = sorted({frozenset(image(q, p) for p in g) for q in names}, key=min)
    assert sum(map(len, orbs)) == 840
    assert sect.orbit == {q: i for i, o in enumerate(orbs) for q in o}
    cubes = {triple(r) for r in EVEN}
    small = sorted({frozenset(image(c, p) for p in g) for c in cubes
                    if len({image(c, p) for p in g}) < 6}, key=min)
    which = {c: i for i, o in enumerate(small) for c in o}
    actual = set(free.split())
    assert set(which).isdisjoint(actual)
    assert len(which) + 6*len(actual) == len(cubes) == 70
    assert all(len(actual & {image(c, p) for p in g}) == 1 for c in cubes - set(which))
    rows = sorted((r for r in EVEN if triple(r) in actual), key=lambda r: (r[3:], r))
    assert len({r[3:] for r in rows}) == len(rows)//3
    slots = defaultdict(list)
    for i, o in enumerate(orbs):
        for q in o:
            for face in [SRC[q], DST[q]]:
                c, = {triple(r) for r in face}
                slots[c].append((i, face))
    tables = {c: select(c, slots[c]) for c in which}
    for o in small:
        assert all(list(tables[c]) == list(tables[min(o)]) for c in o)

    lines = iter(sect.data.decode().splitlines())
    assert list(map(int, next(lines).split())) == [k, len(rows)//3, len(orbs), len(small)]
    assert list(map(int, next(lines).split())) == [len(tables[min(o)]) for o in small]

    def digits(c, i):
        return ''.join(str(dict(w)[i]) for w in tables[c])

    methods = Counter()
    for i, o in enumerate(orbs):
        tag, *values = next(lines).split()
        kind = int(tag)
        methods[kind] += 1
        local = []
        for q in o:
            for a, b in [(SRC[q], DST[q]), (DST[q], SRC[q])]:
                if triple(min(a)) in actual:
                    local.append((q, a, b))
        if not local:
            assert kind == 3
            q = min(o)
            ends = [triple(min(side)) for side in (SRC[q], DST[q])]
            assert values == [*(str(which[c]) for c in ends), *(digits(c, i) for c in ends)]
            continue
        x = [rows[int(j)] for j in values[:3]]
        q, a, b = next(t for t in local if set(x) == t[1])
        assert len(set(x)) == 3
        if len(local) == 2:
            local.remove((q, a, b))
            p, other, _ = local[0]
            y = [rows[int(j)] for j in values[3:]]
            assert len(y) == 3 and set(y) == other
            assert kind == (2 if p == q else 1)
            if kind == 2:
                assert all((v in NEXT[u] or u in NEXT[v]) == (i != j)
                           for i, u in enumerate(x) for j, v in enumerate(y))
            continue
        assert len(local) == 1
        c = triple(min(b))
        if c not in which:
            assert kind == 0
            continue
        assert kind == 4 and int(values[3]) == which[c]
        codes = values[4]
        for code, (key, choices) in zip(codes, tables[c].items(), strict=True):
            n = dict(key)[i]
            if n != 1:
                assert int(code) == n
                continue
            possible = {v for s in choices for v in s & b}
            assert possible
            # Check each candidate by ringing the two possible calls.
            for j, r in enumerate(x):
                can = any(r in NEXT[v] for v in possible) if r in DST[q] else (
                    any(v in NEXT[r] for v in possible))
                assert can == (int(code) != j+4)
    assert next(lines, None) is None
    print(k, len(tables), 'cubes checked,', sum(len(s) for t in tables.values() for s in t.values()),
          'colourings, rules', *(methods[i] for i in range(5)), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    for number in EXAMPLES:
        check(number)
