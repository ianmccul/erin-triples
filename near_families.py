"""Test round blocks of 5,002, 5,004 and 5,010 near each known family.

See near-families.md and near_families.cpp. No third-party modules.
"""
import argparse
from collections import Counter
from functools import cache
from itertools import permutations, product
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

import check_kinds as ck
from check_fields import forbidden
from check_parts import BELLS, EVEN
from near_extent import ends, omissions, reverse_short, short_cases

ROWS = sorted(EVEN)
JOINTS = sorted(ck.SRC)
SUFFIXES = sorted({r[3:] for r in ROWS})
RI = {r: i for i, r in enumerate(ROWS)}
SI = {t: i for i, t in enumerate(SUFFIXES)}
JI = {q: i for i, q in enumerate(JOINTS)}
SHORT = {r: ends(r, 2) for r in ROWS}
LIMIT = 24


def header(f):
    print(*(SI[r[3:]] for r in ROWS), file=f)
    for cases in [sorted(omissions(5, 0)), sorted(omissions(6, 0)), short_cases()]:
        print(len(cases), file=f)
        for s in cases:
            print(*(SI[t] for t in s), file=f)
    for r in ROWS:
        table = str.maketrans(BELLS, r)
        print(*(SI[t.translate(table)] for t in SUFFIXES), file=f)
    print(*(JI[r[:4]] for r in ROWS), file=f)
    print(*(JI[SHORT[r][0][:4]] for r in ROWS), file=f)
    for j in JOINTS:
        a = sorted(ck.SRC[j])
        b = [forbidden(r) for r in a]
        assert set(b) == ck.DST[j] and all(t not in ck.NEXT[r] for r, t in zip(a, b))
        print(*(RI[r] for r in a+b), file=f)
    # The short group's outgoing slot is that of this ordinary start.
    via = [r[2]+r[:2]+r[3:] for r in ROWS]
    assert all(SHORT[r] == ck.NEXT[t] for r, t in zip(ROWS, via))
    print(*(RI[t] for t in via), file=f)
    for holes in short_cases():
        print(int(holes < reverse_short(holes)), file=f)
    assert sum(x < reverse_short(x) for x in short_cases()) == 92


def normalize(v):
    result = Counter()
    for k in v:
        result[abs(k)] += 1 if k > 0 else -1
    assert all(abs(n) <= 1 for n in result.values())
    return sorted(k if n > 0 else -k for k, n in result.items() if n)


def subtract(a, b):
    return normalize(a+[-x for x in b])


def charges(starts, free, union):
    """Assign vector values to joints that make the two entries of
    any flexible suffix have the same increment. Coordinates start at 1.
    """
    labels = {t: [JI[t]+1] for t in JOINTS}
    used = set()
    for i, (old, new) in enumerate(free):
        assert len(ck.TOUCH[old]) == 8 and not ck.TOUCH[old] & used
        used |= ck.TOUCH[old]
        by_suffix = {r[3:]: r for r in new}
        pairs = set()
        for r in old:
            u, v = sorted((r, by_suffix[r[3:]]))
            pairs.add((u[:4], v[:4]))
            pairs.add((ck.NEXT[u][0][:4], ck.NEXT[v][0][:4]))
        assert len(pairs) == 4 and {x for p in pairs for x in p} == ck.TOUCH[old]
        for left, right in pairs:
            labels[left] = labels[right]+[841+i]

    def value(r):
        return subtract(labels[r[:4]], labels[ck.NEXT[r][0][:4]])

    usual = {r[3:]: value(r) for r in starts}
    assert all(value(r) == usual[r[3:]] for r in union)
    extra = {r: subtract(value(r), usual[r[3:]]) for r in ROWS if r not in union}
    assert all(0 < len(a) <= 7 for a in extra.values())
    return labels, usual, extra


def short_representatives(union, reduce):
    """Use even relabelling on the short start and, if possible,
    an odd relabelling with reversal on the normalized omissions.
    """
    if not reduce:
        return False, list(range(len(ROWS)))
    from start_bounds import symmetry
    _, owner = symmetry(union)
    reps = [RI[r] for r in ROWS if owner[r] == r]
    reverse = any(all(ck.BACK[r].translate(g) in union for r in union) for g in ck.TR)
    return reverse, reps


def emit(f, key, job, reduce=True):
    starts, base, free, union, *_ = job
    labels, usual, extra = charges(starts, free, union)
    print(key, len(extra), file=f)
    for t in JOINTS:
        print(len(labels[t]), *labels[t], file=f)
    for t in SUFFIXES:
        print(len(usual[t]), *usual[t], file=f)
    for r, v in extra.items():
        print(RI[r], len(v), *v, file=f)
    original = {r[3:]: RI[r] for r in starts}
    print(*(original[t] for t in SUFFIXES), file=f)
    print(len(free), file=f)
    for _, other in free:
        print(*(RI[r] for r in sorted(other)), file=f)
    reverse, reps = short_representatives(union, reduce)
    print(int(reverse), len(reps), *reps, file=f)


def prepare(starts, base):
    free, union, changes = ck.switches(starts, base)
    index = {r[3:]: r for r in starts}
    groups = {j: i for i, (old, _) in enumerate(free) for j in ck.TOUCH[old]}
    full = {ck.NEXT[index[next(iter(c))]][0][:4]: i for i, c in enumerate(changes)
            if i >= len(free)}
    assert len(full) == len(changes)-len(free)
    return starts, base, free, union, changes, index, groups, full


def matchings(j, active, short):
    """Local matchings for actual entries, allowing a prescribed short group."""
    a = ck.SRC[j] & active
    b = ck.DST[j] & active
    if short:
        a.discard(short)
        if SHORT[short][0][:4] == j:
            a.add(short)
    if len(a) != len(b):
        return []
    v = sorted(a)
    return [{r[3:]: t[3:] for r, t in zip(v, y)}
            for y in permutations(b)
            if all(t in (SHORT[r] if r == short else ck.NEXT[r]) for r, t in zip(v, y))]


def reconstruct(job, short, missing, extras):
    """Rebuild every local choice on the changed groups. Unchanged
    exchanges and full Q-sets are already described by ck.switches.
    """
    starts, base, free, union, changes, idx, groups, full = job
    assert not set(extras) & union
    removed = list(missing)+([short[3:]] if short else [])+[r[3:] for r in extras]
    assert len(removed) == len(set(removed))
    rm = {idx[t] for t in removed}
    add = set(extras)
    if short:
        add.add(short)
    touched = {j for r in rm | add for j in (r[:4], ck.NEXT[r][0][:4])}
    if short:
        touched.add(SHORT[short][0][:4])
    flexible = {groups[j] for j in touched if j in groups}
    qsets = {full[j] for j in touched if j in full}
    active = (starts-rm) | add
    possible_starts = active.copy()
    lists = []
    for j in touched:
        if j not in groups:
            lists.append(matchings(j, active, short))
    for i, (old, new) in enumerate(free):
        if i not in flexible:
            possible_starts |= new
            continue
        alt = {r[3:]: r for r in new}
        rows = sorted(old-rm)
        options = []
        used = set()
        for values in product((0, 1), repeat=len(rows)):
            swap = {r for r, bit in zip(rows, values) if bit}
            updated = (active-swap) | {alt[r[3:]] for r in swap}
            trials = [matchings(j, updated, short) for j in ck.TOUCH[old]]
            for sequence in product(*trials):
                options.append({s: u for a in sequence for s, u in a.items()})
                used |= updated & (old | new)
        possible_starts -= old-rm
        possible_starts |= used
        lists.append(options)
    current = base.copy()
    for s in missing:
        del current[s]
    moves = [c for i, c in enumerate(changes) if i not in flexible | qsets]
    for options in lists:
        assert 1 <= len(options) <= 2, len(options)
        first = options[0]
        current.update(first)
        for other in options[1:]:
            assert first.keys() == other.keys() and set(first.values()) == set(other.values())
            moves.append({s: v for s, v in other.items() if first[s] != v})
    assert current.keys() == set(current.values())
    for move in moves:
        assert set(move.values()) == {current[s] for s in move}
    assert len(set().union(*(p.keys() for p in moves))) == sum(map(len, moves))
    return current, moves, possible_starts


def connected(base, moves):
    """Reachability in the union of all possible directed edges."""
    extra = {s: z for move in moves for s, z in move.items()}
    queue = [next(iter(base))]
    reached = set(queue)
    for s in queue:
        for t in (base[s], extra.get(s)):
            if t is not None and t not in reached:
                reached.add(t)
                queue.append(t)
    return len(reached) == len(base)


@cache
def weeks_family():
    from check_393 import read_table
    from weeks_5002 import weeks
    u = frozenset(weeks()[1][::-1][4:-1:6]+read_table()[1][::-1][4:-1:6])
    assert len(u) == 869 and u <= EVEN
    m = tuple(sorted(set(SUFFIXES)-{r[3:] for r in u}-{'4567'}))
    tr = str.maketrans(BELLS, '3215476')
    v = frozenset((a+c+b+e+d+g+f).translate(tr) for a, b, c, d, e, f, g in u)
    return {m: u, reverse_short(m): v}


def parse(line):
    k, r, m, *v = map(int, line.split())
    missing = tuple(sorted(SUFFIXES[t] for t in v[:m]))
    extra = tuple(sorted(ROWS[t] for t in v[m+1:]))
    assert len(extra) == v[m] <= LIMIT
    short = ROWS[r] if r >= 0 else None
    if short:
        renaming = str.maketrans(short, BELLS)
        assert tuple(sorted(t.translate(renaming) for t in missing)) in omissions(6, 2)
    else:
        assert missing in omissions(m, 0)
    return k, (short, missing, extra)


def check_family(k, job, candidates):
    totals = Counter()
    for short, missing, extra in sorted(candidates, key=str):
        n = 5040-6*len(missing)-2*bool(short)
        totals[n, 'possible'] += 1
        totals[len(extra), 'extra'] += 1
        base, changes, starts = reconstruct(job, short, missing, extra)
        if not connected(base, changes):
            continue
        totals[n, 'connected'] += 1
        if ck.count(base) % 2 == 0 and all(
                ck.distance({u: base[u] for u in c}, c) % 2 == 0 for c in changes):
            continue
        totals[n, 'odd'] += 1
        fixed, red, kept = ck.reduce_switches(base, changes)
        if n == 5010 and k == 2 and not extra:
            assert fixed == 19
        if fixed + sum(1 for _ in ck.components(red, kept)) > 1:
            continue
        totals[n, 'unresolved'] += 1
        assert k == 6 and n == 5002 and not extra, (k, short, missing, extra)
        tr = str.maketrans(short, BELLS)
        holes = tuple(sorted(t.translate(tr) for t in missing))
        assert {r.translate(tr) for r in starts-{short}} == weeks_family()[holes]
        totals[holes, 'weeks'] += 1
    print('Checked family', k, len(candidates), 'matched lists,',
          sum(v for (n, t), v in totals.items() if t == 'unresolved'), 'remaining', flush=True)
    return totals


def run_all(jobs, solver, limit, reduce):
    total = Counter()
    with TemporaryFile(mode='w+') as stream:
        header(stream)
        for i, job in jobs.items():
            emit(stream, i, job, reduce)
        print(-1, file=stream)
        stream.seek(0)
        with Popen([solver, str(limit)], stdin=stream, stdout=PIPE, text=True) as p:
            for k, job in jobs.items():
                matches, hist = set(), Counter()
                for line in p.stdout:
                    if line.startswith('complete'):
                        key, nulls, first, nodes, trials, *emitted = map(int, line.split()[1:])
                        assert key == k and len(emitted) == limit+1
                        assert emitted == [hist[j] for j in range(limit+1)]
                        print(line.rstrip(), flush=True)
                        break
                    i, trial = parse(line)
                    assert i == k and len(trial[-1]) <= limit
                    matches.add(trial)
                    hist[len(trial[-1])] += 1
                else:
                    raise ValueError('Incomplete run')
                total.update(check_family(k, job, matches))
            assert not p.wait()
    return total


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('solver', type=Path)
    parser.add_argument('--first', type=int, default=1)
    parser.add_argument('--last', type=int, default=60)
    parser.add_argument('--limit', type=int, default=LIMIT)
    parser.add_argument('--unreduced', action='store_true',
                        help='include all images of the short group and bypass price bounds')
    args = parser.parse_args()
    assert 1 <= args.limit <= LIMIT and 1 <= args.first <= args.last <= 60
    if args.unreduced:
        entries = [(k, prepare(starts, base), 0, 0)
                   for (k, *_), starts, base in ck.read_kinds(args.data)]
    else:
        from start_bounds import certified
        entries = list(certified(args.data))
    assert [k for k, *_ in entries] == list(range(1, 61))
    jobs = {k: job for k, job, lower, _ in entries
            if args.first <= k <= args.last and lower <= args.limit}
    print('Direct tests', sorted(jobs), flush=True)
    result = run_all(jobs, args.solver.resolve(), args.limit, not args.unreduced)
    print('Totals', result)
    if 6 in jobs:
        if args.unreduced:
            assert result[5002, 'unresolved'] == 20
            assert all(result[x, 'weeks'] == 10 for x in weeks_family())
        else:
            assert result[5002, 'unresolved'] == 1
