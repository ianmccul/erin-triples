"""Check bounds on the number of ordinary six starts outside a family.

See near-families.md. The text file is a certificate. There is no need
for a linear programming solver or any floating point calculations.
"""
import argparse
from collections import Counter
from pathlib import Path

from near_families import ROWS, SHORT, SUFFIXES, ck, prepare

HERE = Path(__file__).resolve().parents[1]


def components(job):
    """The connected components on suffixes using any of the original arcs."""
    _, base, _, _, moves, *_ = job
    extra = {x: y for move in moves for x, y in move.items()}
    seen = set()
    for v in base:
        if v in seen:
            continue
        queue = [v]
        seen.add(v)
        for s in queue:
            for y in (base[s], extra.get(s)):
                if y and y not in seen:
                    seen.add(y)
                    queue.append(y)
        if len(queue) < 840:
            assert len(queue) < 834
            yield frozenset(queue)
    assert len(seen) == 840


def symmetry(union):
    """Orbits of rows under the even relabellings that preserve the family."""
    group = [g for g in ck.TR if all(r.translate(g) in union for r in union)]
    owner = {}
    for r in ROWS:
        if r not in owner:
            orbit = {r.translate(g) for g in group}
            assert len(orbit) == len(group) and not owner.keys() & orbit
            owner.update({s: r for s in orbit})
    assert len(owner) == len(ROWS)
    return group, owner


def bound(job, whole, group, owner, weights):
    """Add prices along possible transitions, using integer arithmetic."""
    union = job[3]
    parts = list(components(job))
    which = {s: j for j, part in enumerate(parts) for s in part}
    scale, short_fee, *w = weights
    assert scale > 0 and short_fee >= 0
    reps = [r for r in ROWS if owner[r] == r]
    assert len(w) == len(reps)+2*len(parts)
    pot = dict(zip(reps, w[:len(reps)], strict=True))
    w = w[len(reps):]
    assert all(x >= 0 for x in w)
    fixed = 0
    for j, part in enumerate(parts):
        if whole or len(part) > 6:
            fixed += w[2*j]

    least = {}
    for r in ROWS:
        s = r[3:]
        for short in range(1 if whole else 2):
            for t in (SHORT if short else ck.NEXT)[r]:
                y = t[3:]
                a = short_fee if short else scale*int(r not in union)
                a += pot[owner[r]]-pot[owner[t]]
                if parts:
                    j = which[s]
                    n = len(parts[j])
                    leaves = which[y] != j
                    if whole or n > 6:
                        a -= w[2*j]*leaves
                    else:
                        a += w[2*j]*(1-n*leaves)
                    if r in union:
                        a += w[2*j+1]*(1-n*(leaves or t not in union))
                if s not in least or a < least[s]:
                    least[s] = a
    assert set(least) == set(SUFFIXES)
    prices = sorted(least.values())
    total = sum(prices)+fixed
    if not whole:
        total -= short_fee+sum(max(0, a) for a in prices[-6:])
    return max(0, -(-total//scale))


def certified(data, certificate=HERE / 'data' / 'start-weights.txt'):
    records = {}
    for line in Path(certificate).read_text().splitlines():
        if line.startswith('#') or not line:
            continue
        k, whole, *weights = map(int, line.split())
        assert 1 <= k <= 60 and whole in (0, 1) and (k, whole) not in records
        records[k, whole] = weights

    for (k, *_), s, base in ck.read_kinds(data):
        job = prepare(s, base)
        group, owner = symmetry(job[3])
        limits = []
        for whole in (0, 1):
            if (k, whole) in records:
                w = records.pop((k, whole))
                limits.append(bound(job, whole, group, owner, w))
            else:
                limits.append(0)
        yield k, job, limits[0], max(limits)
    assert not records


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error('Keep assertions enabled')
    totals = Counter()
    print('Family    5002 to 5040    5040 only')
    for k, _, near, full in certified(args.data):
        print(f'{k:6} {near:15} {full:12}')
        totals['families'] += 1
        totals['above 24, all lengths'] += near > 24
        totals['above 32 at 5040'] += full > 32
    assert totals['families'] == 60
    print('Totals', totals)
