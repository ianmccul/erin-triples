"""Recover the missing 38 rows of bobs-only Erin Triples from odd places.

Use --read to give 5,002 rows or four-bell readings. Alternatively
--marks accepts just the distinct orders occurring fewer than six times.
Use --example to get readings from each of the four 393-bob examples.
With no arguments, verify the hand construction and the error bounds.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from pathlib import Path

from back_calls import ALL, BELLS, CLASSES, TWO, WEEKS, candidates, omitted, suffix
from different_5002 import ordered, ring

HERE = Path(__file__).resolve().parents[1]
OTHER_TWO = {'2314567', '3215476'}
EARLY = str.maketrans('2135476', BELLS)
READINGS = frozenset(r[::2] for r in ALL)
EXAMPLES = ('printed', 'earlier', 'two-earlier', 'reverse')


def triangle(edges):
    return len(edges) == 3 and len({x for x, y in edges}) == 3 and (
        {x for x, y in edges} == {y for x, y in edges})


def reconstruct(marks):
    """Direct recovery, without generating or searching the 368 candidates.

    An input mark is present if that order falls short of six, regardless
    of whether it occurs four times or five times.
    """
    if not marks <= READINGS:
        raise ValueError("Bad four-bell order")
    groups = defaultdict(set)
    for a, c, e, g in marks:
        groups[e+g].add(a+c)
    extra = set()
    for rear in ('46', '57'):
        edges = groups[rear]
        if len(edges) in (1, 4):
            choices = {s for s in edges if len(edges) == 1 or triangle(edges-{s})}
            if len(choices) != 1:
                raise ValueError("No unique short row at "+rear)
            s = choices.pop()
            extra.add(s+rear)
            edges.remove(s)
        elif not triangle(edges):
            raise ValueError("Bad reading at "+rear)
    short = [u for u in (TWO, OTHER_TWO) if extra and extra <= {v[::2] for v in u}]
    if len(short) != 1:
        raise ValueError("Inconsistent short group")
    missing = set(short[0])
    groups = {k: g for k, g in groups.items() if g}
    if len(groups) != 12 or not all(triangle(g) for g in groups.values()):
        raise ValueError("Expected twelve triangles")
    t, n = Counter(v[1] for v in groups).most_common(1)[0]
    if n != 6 or any(v[0] == t for v in groups):
        raise ValueError("No common bell in the back pair")
    for (e, g), edges in groups.items():
        if g == t:
            continue
        front = {a for a, c in edges}
        remaining = set(BELLS)-front-{e, g, t}
        if len(remaining) != 1:
            raise ValueError("Bad triangle at "+e+g)
        d = remaining.pop()
        if d+t not in groups:
            raise ValueError("No partner at "+d+t)
        for a, c in edges:
            b, = front-{a, c}
            missing.add(a+b+c+d+e+t+g)
            missing.add(b+a+c+e+d+g+t)  # place notation 3
    if len(missing) != 38 or {r[::2] for r in missing} != marks:
        raise ValueError("The reconstruction does not reproduce the marks")
    return frozenset(missing)


@cache
def possibilities():
    values = {}
    for m in candidates():
        if '4567' in m:
            continue
        lost = omitted(m)
        assert len(lost) == 38
        for rows in (lost, {r.translate(EARLY) for r in lost}):
            key = frozenset(rows)
            assert key not in values
            values[key] = Counter(r[::2] for r in rows)
    assert len(values) == 368
    return values


def distance(left, right):
    return sum(abs(left[k]-right[k]) for k in left.keys() | right.keys())


def decode(seq):
    """Count from a possibly incomplete or imperfectly copied list."""
    freq = Counter(seq)
    if not freq.keys() <= READINGS:
        raise ValueError("Bad reading")
    # The deficit may be negative if there were copying errors.
    deficit = Counter({r: 6-freq[r] for r in READINGS if freq[r] != 6})
    if sum(abs(v) for v in deficit.values()) > 49:
        raise ValueError("Too many discrepancies for the correction guarantee")
    if len(seq) == 5002 and min(deficit.values(), default=0) > 0:
        try:
            direct = reconstruct(set(deficit))
        except ValueError:
            pass
        else:
            if possibilities().get(direct) == deficit:
                return direct, 0
    errors, lost = min(((distance(deficit, v), rows) for rows, v in possibilities().items()),
                       key=lambda x: x[0])
    if errors >= 12:
        raise ValueError("Outside the correction guarantee. Check the input readings")
    return lost, errors


def example(name):
    data = (HERE / 'callings' / '5002-393.txt').read_text().strip().split('\n\n')[-1]
    w = ''.join(data.split())
    assert len(w) == 834 and w.count('B') == 393
    pn = ordered(w)
    if name == 'reverse':
        pn = ordered(w[::-1])
    elif name != 'printed':
        n = EXAMPLES.index(name)
        pn = pn[-n:]+pn[:-n]
    rows = ring(pn)
    assert len(rows) == 5003 and rows[-1] == rows[0] and len(set(rows)) == 5002
    return rows[:-1]


def check_cases():
    full = Counter(r[::2] for r in ALL)
    assert len(full) == 840 and set(full.values()) == {6}
    z = possibilities()
    for rows, counts in z.items():
        assert reconstruct(set(counts)) == rows
        assert set(counts.values()) <= {1, 2}
        short = TWO if TWO <= rows else OTHER_TWO
        assert short <= rows
        labels = {suffix(r) for r in rows-short}
        assert len(labels) == 6 and set().union(*(CLASSES[s] for s in labels)) == rows-short
        pairs = {p for s in labels for p in (s[::2], s[1::2])}
        assert len(pairs) == 12
        t, n = Counter(p[1] for p in pairs).most_common(1)[0]
        assert n == 6 and all(t in s[2:] for s in labels)
        assert {p[0] for p in pairs} == set(BELLS)-{t}
    sizes = Counter(map(len, z.values()))
    assert sizes == {38: 336, 37: 32}
    print('Direct reconstruction of all', len(z), 'lists. Mark counts', sizes)
    hist = Counter(distance(a, b) for a, b in combinations(z.values(), 2))
    mark_hist = Counter(len(a.keys() ^ b.keys()) for a, b in combinations(z.values(), 2))
    assert min(hist) == min(mark_hist) == 24
    assert sum(hist.values()) == 67528 and hist[24] == 276
    print('Pairs', sum(hist.values()), 'minimum tally distance', min(hist),
          'minimum mark distance', min(mark_hist))
    # Compare all choices of places, with exact frequencies and no stroke.
    for n in (3, 4):
        data = {}
        for ix in combinations(range(7), n):
            sig = set()
            for rows in z:
                sig.add(tuple(sorted(''.join(r[j] for j in ix) for r in rows)))
            data[''.join(str(i+1) for i in ix)] = len(sig)
        if n == 3:
            assert max(data.values()) == 192
        else:
            good = {a for a, v in data.items() if v == 368}
            assert good == {a+b+c for a in ('12', '13', '23') for b in '45' for c in '67'}
        print(n, 'places, numbers of different results', sorted(Counter(data.values()).items()))
    for name in EXAMPLES:
        rows = example(name)
        missing = frozenset(ALL-set(rows))
        assert missing in z
        marks = {k for k, v in Counter(r[::2] for r in rows).items() if v < 6}
        assert reconstruct(marks) == missing
        assert decode([r[::2] for r in rows]) == (missing, 0)
        assert decode([r[::2] for r in rows[11:]]) == (missing, 11)
        altered = [r[::2] for r in rows]
        altered[:5] = ['7654']*5
        lost, score = decode(altered)
        assert lost == missing and score <= 10
        print(name, len(marks), 'marks,', len(omitted(WEEKS)-missing), 'of Weeks’s omissions recovered')


def read_orders(path, marks):
    result = []
    for no, raw in enumerate(path.read_text().splitlines(), 1):
        word = ''.join(raw.split())
        if not word:
            continue
        if not marks and word in ALL:
            word = word[::2]
        if word not in READINGS:
            raise ValueError(f"Invalid input at line {no}")
        result.append(word)
    return result


def table():
    samples = [Counter(r[::2] for r in example(n)) for n in EXAMPLES]
    print('Odd places', *EXAMPLES, sep='\t')
    for k in sorted(READINGS):
        print(k, *(t[k] for t in samples), sep='\t')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--read', type=Path, help='one row or odd-place order per line')
    mode.add_argument('--marks', type=Path, help='just the four-bell orders falling short of six')
    mode.add_argument('--example', choices=EXAMPLES)
    mode.add_argument('--table', action='store_true')
    a = p.parse_args()
    if not __debug__:
        p.error("Use Python without -O")
    if a.example:
        print(*(r[::2] for r in example(a.example)), sep='\n')
        return
    if a.table:
        table()
        return
    if not (a.read or a.marks):
        check_cases()
        return
    try:
        if a.read:
            lost, errors = decode(read_orders(a.read, False))
            print('Total absolute correction to the tallies', errors)
        else:
            lost = reconstruct(set(read_orders(a.marks, True)))
            if lost not in possibilities():
                raise ValueError("No candidate list has these marks")
    except ValueError as err:
        p.error(str(err))
    print('Missing rows')
    print(*sorted(lost), sep='\n')


if __name__ == '__main__':
    main()
