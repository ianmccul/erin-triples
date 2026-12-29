"""Within six unit changes of fivefold or sevenfold symmetry at length 5,002.

A unit can be an increase or a decrease, even on the same joint as another
unit. The comparison vector can have any sum. This is the margin and
colour test. The remaining projected searches are separate.
"""
from collections import Counter
from functools import cache
from itertools import product

from check_kinds import BELLS, DST, EVEN
from check_parity import JOINT, bits
from five_section import MISSING, CORR, GROUP as FIVE_CYCLE
from local_sign import cyclic
from near_distance import repair
from near_extent import short_cases, triple
from near_parity import weeks_data
from parity_groups import GROUP
from rotate_calls import backwards, candidates, image, CUTS
from short_distance import inverse
from start_symmetry import group, GENERATORS


def translate(g):
    return str.maketrans(BELLS, g)


def patterns():
    """For the margin test the location of the short edge inside 123 is immaterial."""
    all_lists = set(candidates())
    assert len(all_lists) == 192 and set(short_cases()) == {m for m in all_lists if '4567' not in m}
    seen = set()
    for m in sorted(all_lists):
        if m not in seen:
            orbit = {image(m, '123'+t) for t in CUTS}
            assert len(orbit) == 12 and orbit.isdisjoint(seen) and orbit & set(short_cases())
            seen.update(orbit)
            yield m
    assert seen == all_lists


def subgroups(k):
    """All the subgroups of the given prime order. No choice of generator matters."""
    h = [GROUP[i] for i in group(GENERATORS[k].split())]
    seen = set()
    for x in GROUP:
        f = tuple(sorted(inverse(x).translate(translate(y)).translate(translate(x)) for y in h))
        if f not in seen:
            seen.add(f)
            yield f
    assert len(seen) == {82: 126, 73: 120}[k]


# An ordered joint is indexed by its rear cyclic triple, fourth, third.
Q = {(cyclic(min(DST[q])[4:]), q[3], q[2]): q for q in JOINT}
TRIPLES = sorted({t for t, a, b in Q})
assert len(Q) == 840 and len(TRIPLES) == 70
EDGES = [(i, j) for i in range(4) for j in range(4) if i != j]


def deficit(i, j):
    return tuple(-int(k == t) for t in (i, j) for k in range(4))


ZERO = deficit(-1, -1)
UNITS = [tuple(s*z for z in deficit(i, j)) for i, j in EDGES for s in (-1, 1)]


@cache
def diff(t, u):
    return tuple(a-b for a, b in zip(t, u))


@cache
def lower(v):
    return max(sum(map(abs, v[:4])), sum(map(abs, v[4:])))


@cache
def matrices(v, budget):
    """All signed differences with these margins and at most budget units."""
    if budget < lower(v):
        return ()
    if v == ZERO:
        # A nonzero difference with zero margins needs at least four entries.
        assert budget < 4
        return ((),)
    i = next(k for k, x in enumerate(v) if x)
    sign = 1 if v[i] > 0 else -1
    result = set()
    for a, b in EDGES:
        if i not in (a, b+4):
            continue
        u = list(v)
        u[a] -= sign
        u[b+4] -= sign
        for r in matrices(tuple(u), budget-1):
            if (a, b, -sign) not in r:
                result.add(tuple(sorted(r+((a, b, sign),))))
    return tuple(sorted(result))


@cache
def choices(block, extra):
    """One list of eight margins for each rear triple in this orbit."""
    k = len(block)
    m = k-block.count(ZERO)
    bound = min(m, k-m)+extra
    # With k >= 5 and budget <= 6, some member uses at most one unit.
    targets = set(block)
    for z in set(block):
        targets.update(diff(z, u) for u in UNITS)
    result = []
    for z in targets:
        differences = [diff(z, y) for y in block]
        cost = sum(map(lower, differences))
        if cost > bound:
            continue
        possible = [matrices(x, bound-cost+lower(x)) for x in differences]
        for ms in product(*possible):
            if sum(map(len, ms)) <= bound:
                result.append(ms)
    return result


def prepare(h):
    transports = {g: translate(g) for g in h}
    bases, pull = {}, {}
    for t in TRIPLES:
        base, g = min((cyclic(t.translate(p)), g) for g, p in transports.items())
        assert sum(cyclic(t.translate(p)) == base for p in transports.values()) == 1
        outside = ''.join(x for x in BELLS if x not in base)
        bases[t] = base, outside.translate(str.maketrans(g, BELLS))
        pull.setdefault(base, []).append(t)
    return bases, pull


def margins(m):
    incoming = {triple(s[1:]): s[0] for s in m}
    outgoing = {triple(s[0]+s[2:]): s[1] for s in m}
    assert len(incoming) == 6 and incoming.keys() == outgoing.keys()
    return {t: (x, outgoing[t]) for t, x in incoming.items()}


def invariant(f, g):
    t = translate(g)
    return all(f[x] == f[x.translate(t)] for x in f)


def cases(m, h, prepared):
    bases, pull = prepared
    sides = margins(m)
    multiplicity = Counter(bases[t][0] for t in sides)
    least = sum(min(x, len(h)-x) for x in multiplicity.values())
    # This leaves too little to change any untouched orbit, even at zero net cost.
    assert least >= 3 and len(h) > 6-least
    options = []
    for a in multiplicity:
        block, items = [], []
        for t in pull[a]:
            s = bases[t][1]
            i, j = map(s.index, sides[t]) if t in sides else (-1, -1)
            block.append(deficit(i, j))
            items.append((t, s))

        def unfold(ml):
            return tuple((Q[t, s[i], s[j]], sign)
                         for (t, s), ms in zip(items, ml) for i, j, sign in ms)
        possible = [unfold(x) for x in choices(tuple(block), 6-least)]
        if not possible:
            return
        options.append(possible)
    for parts in product(*options):
        if sum(map(len, parts)) > 6:
            continue
        corrections = sum(parts, ())
        colour = Counter({'123': 1, '312': -1})
        for (a, b, c, d), sign in corrections:
            colour[a+b+c] += sign
            colour[b+d+a] -= sign
        if invariant(colour, h[1]):
            yield tuple(sorted(corrections)), bool(any(colour.values()))


def equivalent(records):
    """For a fixed list and group, subtract invariant vectors freely."""
    products = {}
    for m, h, correction in records:
        assert len(dict(correction)) == len(correction)
        products.setdefault((m, h[1]), []).append(Counter(dict(correction)))
    special = []
    for (m, g), options in products.items():
        mask = repair(m)
        alt = min(options, key=len)
        if mask is not None:
            chosen = Counter(JOINT[i] for i in bits(mask))
            assert chosen in options
        else:
            assert len(alt) == 3 and set(alt.values()) == {-1, 1}
            chosen = alt
            special.append((m, g, chosen))
        for z in options:
            delta = z.copy()
            delta.subtract(chosen)
            assert invariant(delta, g)
    print('Groups of equivalent tests', len(products), 'exceptions', len(special))
    if not special:
        return
    # Reverse and then relabel the four outside bells to align the other exception.
    assert len(special) == 2
    r, s = sorted(special)
    assert r == (MISSING, FIVE_CYCLE, CORR)
    m, g, u = s
    renaming, = (v for v in CUTS if image(backwards(MISSING), '123'+v) == m)
    t = '3215476'.translate(translate('123'+renaming))
    assert t not in EVEN
    transform = translate(t)
    assert {(b+a+d+c).translate(transform) for a, b, c, d in MISSING} == set(m)
    assert {(b+a+d+c).translate(transform): v for (a, b, c, d), v in CORR.items()} == u
    h = next(z for z in subgroups(82) if z[1] == g)
    assert inverse(t).translate(translate(FIVE_CYCLE)).translate(transform) in h
    print('Remaining case', *MISSING, FIVE_CYCLE, CORR, 'reverse transport', t)


def distance(n, group):
    """Nearest integer invariant vector, without prescribing the total."""
    count = dict(zip(JOINT, n))
    translates = [translate(y) for y in group]
    changed = {}
    for q in JOINT:
        values = sorted(count[q.translate(t)] for t in translates)
        median = values[len(group)//2]
        if median != count[q]:
            changed[q] = median-count[q]
    return sum(map(abs, changed.values())), changed


def main():
    lists = list(patterns())
    assert len(lists) == 16
    for k in (73, 82):
        totals = Counter()
        records = []
        dd = Counter()
        n = weeks_data()[1]
        for h in subgroups(k):
            prepared = prepare(h)
            d, z = distance(n, h)
            dd[d] += 1
            if d <= 6:
                print('Weeks', *h, d, z)
            for m in lists:
                for corrections, bad in cases(m, h, prepared):
                    totals[len(corrections), sum(x for q, x in corrections), bad] += 1
                    records.append((m, h, corrections))
        print(k, totals, 'Weeks nearest', sorted(dd.items())[:2])
        equivalent(records)


if __name__ == '__main__':
    main()
