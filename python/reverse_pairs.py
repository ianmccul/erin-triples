"""Test pairs of opposite suffixes on a long reversed passage of a 5,002.

Use the ordered output of short_reverse.py --minimum 407 --save as the
input. The optional positive control is the 406 passage. See short-reverse.md.
"""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations, product
from pathlib import Path
from subprocess import run
from typing import NamedTuple

from boundary_space import SUFFIX
from check_kinds import DST, NEXT, SRC
from check_parts import BELLS, EVEN
from reverse_runs import flip, kind, mul, suffix
from short_reverse import ends, length, original

CONTROL = ('1437265', 'BPBPBPPBPP', 'pPPBPBPPBBPB', '3752641', '176')


class Option(NamedTuple):
    rows: tuple
    cost: int
    terms: tuple


def orbit(fn, g, u):
    a = [u]
    for _ in range(3):
        a.append(fn(g, a[-1]))
    assert len(set(a)) == 4 and fn(g, a[-1]) == u
    return a


def active(t):
    """All starts in the long path W and its image, including the four ends."""
    s, q, blocked = ends(t)
    heads, tails = {s, q}, {BELLS, t[3]}
    allowed = (set(SUFFIX) - blocked) | {r[3:] for r in heads | tails}
    assert len(allowed) == 2*(length(t) + 1)
    return s, heads, tails, allowed


def options(t):
    """Keep all exceptional choices. A normal pair cancels automatically."""
    s, _, _, allowed = active(t)
    g = t[0]
    h = mul(g, g)
    coord = sorted(q for q in SRC if q < mul(h, q))
    assert len(coord) == 420
    axis = {q: i+1 for i, q in enumerate(coord)}
    axis.update({mul(h, q): -i-1 for i, q in enumerate(coord)})
    assert axis.keys() == SRC.keys()

    def terms(rows):
        # Difference of flow at j and h(j), on W alone.
        d = Counter()
        for r in rows:
            if r != s:
                d[-axis[r[:4]]] += 1
            if r != BELLS:
                d[axis[NEXT[r][0][:4]]] += 1
        return tuple(sorted(c for c in d for _ in range(d[c]-d[-c])))

    def values(u):
        return {s[3:]: [s], BELLS[3:]: [BELLS]}.get(u, sorted(SUFFIX[u]))

    order, required, choices = [], set(), {}
    for v in sorted(SUFFIX):
        z = orbit(suffix, g, v)
        if v != min(z):
            continue
        i = len(order)
        order.append(v)
        live = set(z) & allowed
        need = live & {s[3:], BELLS[3:]}
        group = []
        if len(live) == 2:
            u, = (u for u in live if suffix(g, u) in live)
            assert need <= {u}
            required.add(i)
            for r in values(u):
                group.append(Option((r,), 0, terms((r,))))
        else:
            assert live == set(z)
            if need:
                required.add(i)
            for k in (0, 1):
                a, b = z[k], z[k+2]
                if need - {a, b}:
                    continue
                assert mul(h, a) == b
                for pair in product(values(a), values(b)):
                    d = int(mul(h, pair[0]) != pair[1])
                    if not d and not need:
                        assert not terms(pair)
                        continue
                    group.append(Option(pair, d, terms(pair)))
        assert len(group) in ((1, 3) if i in required else (12,))
        for j, obj in enumerate(group):
            assert len(obj.terms) <= 2 + 2*obj.cost
            choices[16*i+j] = obj
    assert len(order) == 210
    return order, required, choices


def flow_input(required, choices):
    out = ['210']
    for i in range(210):
        opts = [choices[k] for k in range(16*i, 16*i+12) if k in choices]
        out.append(f'{int(i in required)} {len(opts)}')
        for a in opts:
            out.append(' '.join(map(str, (a.cost, len(a.terms), *a.terms))))
    return '\n'.join(out)+'\n'


def patterns(exe, required, choices, limit):
    text = flow_input(required, choices)

    def search(mode):
        res = run([exe, mode, str(limit)], input=text, text=True,
                  capture_output=True, check=True)
        values = {}
        for line in res.stdout.splitlines():
            cost, *ids = map(int, line.split())
            key = tuple(sorted(ids))
            assert key not in values
            values[key] = cost
        totals = list(map(int, res.stderr.split()[1:]))
        assert len(totals) == limit+1
        assert Counter(values.values()) == Counter(dict(enumerate(totals)))
        return values

    base, extra = search('flow'), search('extra')
    # At most one supplementary zero sum fits. If this assertion fails
    # at a larger bound the combination step must be made recursive.
    assert all(2*c > limit for c in extra.values())
    result = dict(base)
    by_cost = defaultdict(list)
    for p, c in extra.items():
        by_cost[c].append((p, {k >> 4 for k in p}))
    for p, c in base.items():
        used = {k >> 4 for k in p}
        for d, others in by_cost.items():
            if c+d > limit:
                continue
            for r, more in others:
                if used.isdisjoint(more):
                    result[tuple(sorted(p+r))] = c+d
    return result


def joint(g, u):
    return mul(g, u[1]+u[0]+u[3]+u[2])


def forbidden(r):
    a, b = NEXT[r]
    q, = DST[a[:4]] - {a, b}
    return q


def tables(t, order, choices):
    """A bit for each of six slots on each of four copies of each joint."""
    g = t[0]
    _, heads, tails, allowed = active(t)
    idx = {z: 3*i+j for i, v in enumerate(order)
           for j, a in enumerate(sorted(SUFFIX[v])) for z in orbit(flip, g, a)}
    assert idx.keys() == EVEN
    out, bits = [], defaultdict(list)
    for b in sorted(SRC):
        joints = orbit(joint, g, b)
        if min(joints) != b:
            continue
        src = sorted(SRC[b])
        rows = src + list(map(forbidden, src))
        out.append([idx[r] for r in rows])
        for j, a in enumerate(rows):
            for k, v in enumerate(orbit(flip, g, a)):
                if (j < 3) ^ (k % 2):
                    assert v in SRC[joints[k]]
                    if v in tails:
                        continue
                else:
                    assert v in DST[joints[k]]
                    if v in heads:
                        continue
                bits[v].append((len(out)-1)*24+j*4+k)
        # At all four joints slot j is forbidden to meet j+3.
        for k in range(4):
            present = [orbit(flip, g, a)[k] for a in rows]
            for x, y in zip(present[:3], present[3:]):
                a, v = (y, x) if k % 2 else (x, y)
                assert forbidden(a) == v
    assert len(out) == 210
    assert set(Counter(k for line in out for k in line).values()) == {2}
    assert all(len(bits[r]) == 2-int(r in heads)-int(r in tails) for r in EVEN)
    out.append([len(choices)])
    for key, a in choices.items():
        turns = set(a.rows) | {flip(g, r) for r in a.rows}
        assert all(z[3:] in allowed for z in turns)
        assert {idx[r]//3 for r in turns} == {key//16}
        take = sorted(e for z in turns for e in bits[z])
        assert len(set(take)) == len(take)
        out.append([key, len(take), *take])
    return idx, out


def matching_input(pre, required, choices, pats):
    out = [' '.join(map(str, x)) for x in pre]
    seq = sorted(pats, key=lambda p: (pats[p], p))
    for j, p in enumerate(seq, 1):
        groups = {k>>4 for k in p}
        assert required <= groups and len(groups) == len(p)
        assert sum(choices[k].cost for k in p) == pats[p]
        v = Counter(k for a in p for k in choices[a].terms)
        assert all(v[c] == v[-c] for c in v)
        out.append(' '.join(map(str, (j, len(p), *p))))
    return seq, '\n'.join(out)+'\n'


def incidence(t, selected):
    """Rebuild all locally usable edges without the fourfold tables."""
    s, heads, tails, allowed = active(t)
    assert len(selected) == len({z[3:] for z in selected}) == 2*(length(t)+1)
    assert heads | tails <= selected <= EVEN
    assert {r[3:] for r in selected} == allowed
    arcs = {}
    for j in SRC:
        sources = sorted((SRC[j] & selected)-tails)
        targets = sorted((DST[j] & selected)-heads)
        assert len(sources) == len(targets)
        match = [z for z in permutations(targets)
                 if all(v in NEXT[r] for r, v in zip(sources, z))]
        assert match
        for k, r in enumerate(sources):
            arcs[r] = tuple(sorted({m[k] for m in match}))
    assert len(arcs) == 2*length(t)
    seen, stack = set(), list(heads)
    while stack:
        z = stack.pop()
        if z not in seen:
            seen.add(z)
            stack.extend(arcs.get(z, ()))
    return arcs if len(seen) == len(selected) else None


def paths(t, selected, arcs, required, banned):
    """Walk W and its mirror at once, using each selected start just once."""
    g, n = t[0], length(t)
    s, _, _ = ends(t)
    mirror = {r: flip(g, r) for r in selected}
    left, word = set(selected), []

    def visit(u):
        v = mirror[u]
        if u not in left or v not in left or u in banned or v in required:
            return
        if u == BELLS:
            if len(word) == n:
                assert left == {u, v}
                yield original(t, ''.join(word))
            return
        if u not in arcs or len(word) >= n:
            return
        left.remove(u)
        left.remove(v)
        for z in arcs[u]:
            if v not in arcs.get(mirror[z], ()):
                continue
            word.append('PB'[NEXT[u].index(z)])
            yield from visit(z)
            word.pop()
        left.update((u, v))

    yield from visit(s)


def audit(t, idx, choices, pats, seq, answers):
    by_group = defaultdict(set)
    for r, i in idx.items():
        by_group[i].add(r)
    checked, labels = {}, Counter()
    found = set()
    for line in answers.splitlines():
        j, digits = line.split()
        assert len(digits) == 210 and set(digits) <= set('012') and 1 <= int(j) <= len(seq)
        p = seq[int(j)-1]
        fixed = {k>>4 for k in p}
        inside = {r for code in p for r in choices[code].rows}
        outside = {flip(t[0], r) for r in inside}
        assert not inside & outside
        selected = inside | outside
        for i, k in enumerate(digits):
            if i not in fixed:
                selected.update(by_group[3*i+int(k)])
            else:
                assert k == '0'
        key = frozenset(selected)
        if key not in checked:
            checked[key] = incidence(t, selected)
        if checked[key] is None:
            labels['unreachable'] += 1
        else:
            words = set(paths(t, selected, checked[key], inside, outside))
            labels['path' if words else 'no path'] += 1
            found.update(words)
    return labels, len(checked), sorted(found)


def solve(task):
    exe, i, t, limit = task
    order, required, choices = options(t)
    pats = patterns(exe, required, choices, limit)
    idx, pre = tables(t, order, choices)
    seq, raw = matching_input(pre, required, choices, pats)
    res = run([exe, 'match'], input=raw, text=True, capture_output=True, check=True)
    assert res.stderr.startswith(f'summary {len(seq)} ')
    labels, unique, found = audit(t, idx, choices, pats, seq, res.stdout)
    counts = Counter(pats[seq[int(x.split()[0])-1]] for x in res.stdout.splitlines())
    if i == -1:
        assert Counter(w.count('B') for w in found) == {417: 1, 423: 2, 429: 2, 435: 2}
    print('case', i, length(t), t[-1], len(seq), sum(counts.values()), len(found), flush=True)
    return dict(i=i, t=t, cost=limit, patterns=Counter(pats.values()), answers=counts,
                checks=labels, unique=unique, words=found,
                problem=hashlib.sha256(raw.encode()).hexdigest(),
                solutions=hashlib.sha256(res.stdout.encode()).hexdigest())


def summary(data):
    results = [r for r in data if r['i'] >= 0]
    print('Connectors', len(results))
    for field in ('patterns', 'answers', 'checks'):
        freq = Counter()
        for r in results:
            freq.update(r[field])
        print(field, sum(freq.values()), sorted(freq.items()))
    for r in results:
        if r['answers']:
            print('Survivor', r['i'], r['t'], r['unique'], r['checks'])
            for w in r['words']:
                print('TRUE', w)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('exe', type=Path)
    ap.add_argument('cases', type=Path)
    ap.add_argument('--limit', type=int, choices=range(8), default=7)
    ap.add_argument('--jobs', type=int, default=1)
    ap.add_argument('--select', type=int, nargs='+', help='case numbers, -1 for control')
    ap.add_argument('--save', type=Path, help='write a JSON file with results and digests')
    args = ap.parse_args()
    rows = [tuple(z.split()) for z in args.cases.read_text().splitlines()]
    assert len(rows) == len(set(rows)) == 2436 and args.jobs >= 1
    choices = {-1: CONTROL}
    choices.update({i: t for i, t in enumerate(rows) if kind(t[0]) == (4,)})
    assert len(choices) == 104
    jobs = [(args.exe.resolve(), i, choices[i], args.limit) for i in args.select or choices]
    with ProcessPoolExecutor(max_workers=args.jobs) as workers:
        answers = list(workers.map(solve, jobs))
    summary(answers)
    if args.save:
        args.save.write_text(json.dumps(answers, sort_keys=True, indent=1)+'\n')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main()
