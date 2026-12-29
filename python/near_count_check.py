"""Check individual near-extents at fixed counts. See near-mixtures.md.

Each record consists of the length, omitted suffixes, and a witness of 70
integers (one ternary word per cube). Reconstruct a cover, then allow all
the starts to vary again, keeping only the counts and the omitted suffixes.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

import check_fields as cf
import check_kinds as ck
from check_parity import INDEX, JOINT, ROW
from check_parts import BELLS, EVEN
from mix_parities import SLOTS
from near_extent import omissions, reverse_short, short_cases
from near_parity import constraints, forced, weeks_data


def weeks_both_ways():
    m, n = weeks_data()
    tr = str.maketrans(BELLS, '3215476')
    opposite = bytes(n[INDEX[(b+a+d+c).translate(tr)]] for a, b, c, d in JOINT)
    return {(m, n), (reverse_short(m), opposite)}


def word(starts):
    """Ternary digits for a witness. Use a zero for an omitted edge."""
    w = [0]*70
    for r in starts:
        c, e = ROW[r]
        w[c] += (e % 3)*3**(e//3)
    return w


def selected(holes, code):
    assert len(code) == 70 and all(0 <= v < 3**12 for v in code)
    return {r for r, (c, e) in ROW.items() if r[3:] not in holes and
            code[c]//3**(e//3) % 3 == e % 3}


def verify(length, holes, code):
    starts = selected(holes, code)
    assert len(starts) == len({r[3:] for r in starts}) == 840-len(holes)
    short = length == 5002
    assert length == len(starts)*6-2*short and (not short or BELLS in starts)
    v = Counter(r[:4] for r in starts)
    n = bytes(v[q] for q in JOINT)
    _, tests = constraints(holes, n, short)
    for mask, entries in tests:
        assert any(chosen == starts & mask for chosen, _ in entries)
    return n


def sizes(holes, n, active, fixed):
    """Use a superset of all possible undirected arcs on the used sixes."""
    adj = defaultdict(set)
    for slots, options in constraints(holes, n)[1]:
        for chosen, match in options:
            if slots & fixed <= chosen <= active:
                for u, v in match.items():
                    a, b = u[3:], v[3:]
                    adj[a].add(b)
                    adj[b].add(a)
    rest = {r[3:] for r in active}
    assert len(rest) == 834
    parts = []
    while rest:
        todo = [rest.pop()]
        for u in todo:
            for v in adj[u] & rest:
                rest.remove(v)
                todo.append(v)
        parts.append(len(todo))
    return sorted(parts)


def cube_domains(holes, n):
    """This step concerns whole sixes only. A cube may lack one or more edges."""
    table = dict(zip(JOINT, n, strict=True))
    options = {}
    for slots in SLOTS:
        parts = []
        for j in range(0, 12, 3):
            names = slots[j:j+3]
            colours = [q[1]+q[3]+q[0] for q in names for _ in range(table[q])]
            suffixes = sorted({r[3:] for q in names for r in ck.SRC[q] if r[3:] not in holes})
            assert len(colours) == len(suffixes)
            parts.append([tuple(a+b for a, b in zip(p, suffixes))
                          for p in set(permutations(colours))])
        wanted = Counter({q: table[q] for q in slots[12:]})
        choices = [frozenset(sum(t, ())) for t in product(*parts)
                   if Counter(r[:4] for r in sum(t, ())) == wanted]
        key = cf.cube(next(iter(choices[0])))
        assert key not in options and all(y <= EVEN for y in choices)
        assert all(cf.cube(r) == key for y in choices for r in y)
        options[key] = sorted(choices, key=sorted)
    assert len(options) == 70
    domain = {u: set(range(len(v))) for u, v in options.items()}
    bad = cf.restrictions(table, options)
    cf.prune(domain, bad)
    return options, domain, bad


def starts_by_cube(holes, n):
    options, domain, bad = cube_domains(holes, n)
    # In these five cases pruning leaves independent binary choices.
    assert not bad and all(1 <= len(v) <= 2 for v in domain.values())
    starts = set()
    exchanges = []
    for name in sorted(options):
        choices = [options[name][i] for i in sorted(domain[name])]
        starts.update(choices[0])
        if len(choices) == 2:
            exchanges.append(choices[0] ^ choices[1])
    assert len(starts) == len({r[3:] for r in starts}) == 840-len(holes)
    assert cf.counts(starts) == Counter(dict(zip(JOINT, n, strict=True)))
    return starts, exchanges


def routings(holes, n):
    """Return independent switches on a single permutation of suffixes."""
    starts, exchanges = starts_by_cube(holes, n)
    changed = set()
    for delta in exchanges:
        assert cf.counts(starts ^ delta) == cf.counts(starts)
        affected = {q for r in delta for q in (r[:4], ck.NEXT[r][0][:4])}
        assert changed.isdisjoint(affected)
        changed.update(affected)
    choices = []
    base = {}
    for q in JOINT:
        matches = ck.matchings(starts, q)
        assert len(matches) == 1 + (n[INDEX[q]] == 3)
        base.update(matches[0])
        if len(matches) == 2:
            assert q not in changed
            choices.append(matches[1])
    assert len(base) == 840-len(holes) and base.keys() == set(base.values())
    switches = []
    for delta in exchanges:
        alt = {u: v for q in JOINT for u, v in ck.matchings(starts ^ delta, q)[0].items()}
        switches.append({u: v for u, v in alt.items() if v != base[u]})
    switches.extend(choices)
    assert sum(map(len, switches)) == len(set().union(*switches))
    for s in switches:
        assert ck.distance({u: base[u] for u in s}, s) % 2 == 0
    return base, switches


def whole_minimum(holes, n):
    base, switches = routings(holes, n)
    if n.count(3) == 19:
        assert len(switches) == 29 and ck.count(base) % 2 == 0
        # Exhibit two blocks. Sign already excludes a single one.
        for i, s in enumerate(switches):
            if 406923669 >> i & 1:
                base.update(s)
        assert ck.count(base) == 2
        return 2
    closed, reduced, kept = ck.reduce_switches(base, switches)
    parts = list(ck.components(reduced, kept))
    assert len(parts) == 10 and all(len(s) == 3 for _, s in parts)
    return closed + sum(ck.enumerate_minimum(p, s) for p, s in parts)


def read(path):
    lists = {5010: omissions(5, 0), 5004: omissions(6, 0), 5002: set(short_cases())}
    seen = set()
    for line in path.read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        length, *data = line.split()
        k = int(length)
        holes = tuple(data[:-70])
        assert holes in lists[k]
        n = verify(k, holes, list(map(int, data[-70:])))
        key = k, holes, n
        assert key not in seen
        seen.add(key)
    return seen


def classify(keys):
    weeks = weeks_both_ways()
    seen = set()
    summary = Counter()
    for k, holes, n in sorted(keys):
        active, fixed, arcs = forced(holes, n, k == 5002)
        if ck.summarize(arcs)[0]:
            assert len(arcs) < 840-len(holes) or ck.count(arcs) > 1
            summary[k, 'forced circuits'] += 1
        elif k != 5002:
            minimum = whole_minimum(holes, n)
            summary[k, f'minimum {minimum}'] += 1
        elif (holes, n) in weeks:
            seen.add((holes, n))
            summary[k, 'Weeks in either direction'] += 1
        else:
            assert sizes(holes, n, active, fixed) == [414, 420]
            summary[k, 'cut'] += 1
    for row, count in sorted(summary.items()):
        print(*row, count, flush=True)
    assert seen == weeks
    assert summary == {(5010, 'forced circuits'): 156, (5010, 'minimum 49'): 1,
                       (5004, 'forced circuits'): 44, (5004, 'minimum 48'): 2,
                       (5004, 'minimum 2'): 2, (5002, 'forced circuits'): 146,
                       (5002, 'cut'): 8, (5002, 'Weeks in either direction'): 2}


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('witnesses', type=Path, nargs='?',
                        default=(Path(__file__).resolve().parents[1] / 'data' / 'near-counts.txt'))
    classify(read(parser.parse_args().witnesses))
