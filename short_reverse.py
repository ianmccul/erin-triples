"""Reversed passages of whole sixes in a true 5,002. See short-reverse.md."""
import argparse
import hashlib
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path
from subprocess import run
from time import monotonic

from boundary import POS
from call_reflections import STR, kind, mul
from check_parts import BELLS, EVEN, ring
from long_repeat import play
from near_extent import rename, short_cases
from reverse_path import extract, exclude, group_fours, path_formula
from reverse_runs import flip, inverse, paired, suffix

LISTS = short_cases()


def length(t):
    assert (len(t[1])+len(t[2])) % 2 == 0
    return 417-(len(t[1])+len(t[2]))//2


def path(r, word):
    starts = [r]
    short = None
    for c in word:
        if c.islower():
            assert short is None
            short = r
        pn = ('313' if c.islower() else '31313')+('5' if c.upper() == 'B' else '7')
        r = list(ring(r, pn))[-1]
        starts.append(r)
    return starts, short


def ends(t):
    g, x, y, r, j = t
    assert g not in EVEN and r in EVEN
    assert len(x) >= 2 and x[0] != x[-1] and set(x) == {'P', 'B'}
    assert len(y) >= 1 and (len(y) == 1 or y[0] != y[-1]) and set(y) <= set('PBpb')
    assert 0 <= int(j) < len(LISTS)
    a, _ = path(BELLS, x)
    b, short = path(r, y)
    assert short and flip(g, BELLS) == a[-1] and flip(g, b[-1]) == r
    used = {v[3:] for v in a+b}
    used.update(rename(LISTS[int(j)], short))
    assert len(used) == len(x+y)+8 and paired(g, used)
    return b[-1], a[-1], used


def emit():
    assert len(LISTS) == 184
    return ''.join(' '.join(a)+'\n' for a in LISTS)


def enumerate_cases(exe, minimum):
    res = run([exe.resolve(), str(minimum)], input=emit(), capture_output=True,
              text=True, check=True)
    cases = [tuple(s.split()) for s in res.stdout.splitlines()]
    assert len(cases) == len(set(cases))
    counts = Counter(map(length, cases))
    stats = [list(map(int, s.split())) for s in res.stderr.splitlines()]
    assert [s[0] for s in stats] == list(range(415, minimum-1, -1))
    assert all(counts[k] == a <= b for k, b, a in stats)
    for t in cases:
        ends(t)
    return sorted(cases, key=lambda t: (-length(t), t))


def data(t, depth=1):
    z = ends(t)
    return path_formula(t, z, 834, depth), z[0]


def original(t, w):
    """Rotate to a calling starting with the short group at rounds."""
    _, x, y, _, j = t
    v = w+x+w[::-1]+y
    i, = [k for k, c in enumerate(v) if c.islower()]
    v = v[i:]+v[:i]
    a, short = path(BELLS, v)
    assert short == a[-1] == BELLS and len(a) == 835
    assert len({u[3:] for u in a[:-1]} | set(LISTS[int(j)])) == 840
    pn = ''.join(('313' if c.islower() else '31313')+('5' if c.upper() == 'B' else '7')
                 for c in v)
    rows = list(ring(BELLS, pn))
    assert rows[-1] == BELLS and len(rows) == 5003 and len(set(rows)) == 5002
    assert v.upper().count('B') % 3 == 0
    return v.upper()


def positive_check(cases=None):
    """The 417-bob example with two reversed strings of 406 ordinary calls."""
    from reverse_examples import words
    u = words()['U']
    w = u+'PPBPPBPBPPBBPB'+u
    t = tuple('1437265 BPBPBPPBPP pPPBPBPPBBPB 3752641 176'.split())
    assert length(t) == len(w) == 406
    if cases is not None:
        assert t in cases
    v = original(t, w)
    assert v == t[2].upper()+w+t[1]+w[::-1] and v.count('B') == 417
    (clauses, arcs, x), s = data(t)
    a, last = play(s, w)
    assert last == BELLS
    model = {1+POS[u] for u in a+[last]}
    model.update(2521+2*POS[u]+int(b == 'B') for u, b in zip(a, w))
    model.update(x[u[3:]] for u in a+[last] if x[u[3:]] > 0)
    model.add(7561)
    assert all(any((abs(y) in model) == (y > 0) for y in c) for c in clauses)
    assert extract(t, arcs, model, s, 834) == (w, [])
    print('Verified the 406-call example', flush=True)


@cache
def small_connectors(n):
    from itertools import product
    from collections import defaultdict
    result = defaultdict(list)
    for a in product('PB', repeat=n):
        for i in range(n):
            w = ''.join(a[:i])+a[i].lower()+''.join(a[i+1:])
            if n > 1 and w[0] == w[-1]:
                continue
            b, short = path(BELLS, w)
            if len({v[3:] for v in b}) == n+1:
                result[mul(b[-1], STR)].append((w, b, short))
    return result


def direct(k):
    """Independent check without hashes or representative placements."""
    from reverse_runs import connectors, conjugates
    slack = 834-2*k
    answers = set()
    for m in range(2, slack):
        n = slack-m
        for g, xs in connectors(m, 0).items():
            allowed = conjugates(g)
            for h, ys in small_connectors(n).items():
                for r in allowed.get(h, ()):
                    for y, b, start in ys:
                        second = {mul(r, z)[3:] for z in b}
                        short = mul(r, start)
                        for x, a in xs:
                            both = second | {z[3:] for z in a}
                            if len(both) != slack+2:
                                continue
                            for j, missing in enumerate(LISTS):
                                used = both | set(rename(missing, short))
                                if len(used) == slack+8 and paired(g, used):
                                    answers.add((g, x, y, r, str(j)))
    return answers


def solve_case(t, name, depth=1, record=None):
    start = monotonic()
    (q, arcs, _), s = data(t, depth)
    cut = []
    if record is not None:
        assert record[0] == list(t) and record[1:3] == [name, depth]
        assert record[7] == 'UNSAT' and len(record) == 8
        exclude(q, arcs, record[6])
        assert record[3] == len(q)
        assert record[4] == hashlib.sha256(repr(q).encode()).hexdigest()
        return record
    from pysat.solvers import Solver
    while True:
        with Solver(name=name, bootstrap_with=q) as sat:
            while True:
                res = sat.solve()
                if res is False:
                    digest = hashlib.sha256(repr(q).encode()).hexdigest()
                    return [list(t), name, depth, len(q), digest,
                            round(monotonic()-start, 3), cut, 'UNSAT']
                if res is not True:
                    raise RuntimeError(('Unresolved', t))
                w, cycles = extract(t, arcs, set(sat.get_model()), s, 834)
                if not cycles:
                    raise RuntimeError(('Connected', t, original(t, w)))
                exclude(q, arcs, cycles)
                cut.extend(cycles)
                if name.startswith('kissat'):
                    break
                sat.append_formula(q[-len(cycles):])


def check(task):
    t, name, depth, record = task
    solve_case(t, name, depth, record)
    return length(t)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('generator', type=Path)
    p.add_argument('--minimum', type=int, default=407)
    p.add_argument('--save', type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--solve', action='store_true')
    mode.add_argument('--audit', type=Path, help='Check saved inputs, without solving')
    p.add_argument('--except-four-cycles', action='store_true',
                   help='Skip pure four-cycles in the path step only')
    p.add_argument('--reversals', action='store_true', help='Identify equivalent four-cycle paths')
    p.add_argument('--solver', default='kissat404')
    p.add_argument('--jobs', type=int, default=1)
    p.add_argument('--depth', type=int, choices=(0, 1, 2), default=1)
    args = p.parse_args()
    assert 405 <= args.minimum <= 415 and args.jobs >= 1
    cases = enumerate_cases(args.generator, args.minimum)
    positive_check(cases if args.minimum <= 406 else None)
    print('Candidates', len(cases), sorted(Counter(map(length, cases)).items(), reverse=True),
          flush=True)
    if args.save:
        args.save.write_text(''.join(' '.join(t)+'\n' for t in cases))
    for k in range(415, max(args.minimum, 413)-1, -1):
        assert {t for t in cases if length(t) == k} == direct(k)
        print('Direct check', k, flush=True)
    if args.minimum >= 407:
        fours = {t for t in cases if kind(t[0]) == (4,)}
        tests = group_fours(fours, {}, ends, 834)
        assert {int(t[4]) for t in fours} <= {143, 146, 161, 176}
        expected = {409: (22, 14), 408: (36, 26), 407: (45, 39)}
        for k in range(415, args.minimum-1, -1):
            here = [t for t in fours if length(t) == k]
            sizes = len(here), sum(t in tests for t in here)
            assert sizes == expected.get(k, (0, 0))
            if here:
                print('Four-cycles', k, *sizes, 'omissions',
                      sorted(Counter(int(t[4]) for t in here).items()), flush=True)
    if not (args.solve or args.audit):
        return
    if args.except_four_cycles:
        # The omitted type is exactly the one still under investigation at 407-409.
        keep = [t for t in cases if kind(t[0]) != (4,)]
        print('Unexamined pure four-cycles', sorted(Counter(
            length(t) for t in cases if kind(t[0]) == (4,)).items(), reverse=True), flush=True)
        cases = keep
    records = {}
    if args.audit:
        for f in args.audit.glob('*.ok'):
            z = json.loads(f.read_text())
            key = tuple(z[0])
            if length(key) >= args.minimum:
                assert key not in records
                records[key] = z
    if args.reversals:
        subset = group_fours(set(cases), records, ends, 834)
        cases = [t for t in cases if t in subset]
    if args.audit:
        assert set(cases) <= records.keys()
    tasks = [(t, *(records[t][1:3] if t in records else (args.solver, args.depth)), records.get(t))
             for t in cases]
    if args.jobs > 1:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            result = Counter(pool.map(check, tasks))
    else:
        result = Counter(map(check, tasks))
    print('Inputs checked' if args.audit else 'Excluded', sorted(result.items(), reverse=True))
    if args.solve:
        print('At most', args.minimum-1, 'ordinary calls repeated backwards',
              'outside the pure four-cycle case' if args.except_four_cycles else '')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
