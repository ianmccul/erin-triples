"""Symmetry wherever both ordinary sixes occur in a 5,002.

The short group is at rounds. Python 3.10+, C++20, no SAT library.
See short-symmetry.md. Keep assertions enabled.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations, groupby, permutations
from pathlib import Path
from subprocess import run

from both_ways import inc
from check_kinds import SRC, DST, NEXT
from course_prefix import BELLS, END, ID, LISTS, PURE, ROWS, examples, prefix
from near_completion import balanced
from near_extent import reverse_short
from start_symmetry import PERMITTED, operation


U = sorted(ROWS, key=lambda v: (v[3:], v))
INDEX = {r: i for i, r in enumerate(U)}
SLOTS = {s: list(xs) for s, xs in groupby(U, key=lambda r: r[3:])}
SUFFIX = {s: i for i, s in enumerate(SLOTS)}
JOINT = {q: i for i, q in enumerate(sorted(SRC))}
PAIRS = [LISTS.index(reverse_short(m)) for m in LISTS]
assert all(PAIRS[k] == j != k for j, k in enumerate(PAIRS))
assert len(JOINT) == len(SLOTS) == 840 and all(len(v) == 3 for v in SLOTS.values())


def inputs():
    yield f'{INDEX[BELLS]} {INDEX[END]}'
    for r in U:
        assert r in DST[r[:4]] and r in SRC[inc(r)]
        yield f'{r} {JOINT[r[:4]]} {JOINT[inc(r)]}'
    for j, m in enumerate(LISTS):
        yield ' '.join(map(str, [PAIRS[j], *(SUFFIX[s] for s in m)]))
    for perm in permutations(BELLS):
        g = ''.join(perm)
        yield f'{g} {int(g not in ID)}'


def order(g):
    t = str.maketrans(BELLS, g)
    k, v = 1, g
    while v != BELLS:
        k, v = k+1, v.translate(t)
    return k


def joint_image(g):
    t = str.maketrans(BELLS, g)
    if g in ID:
        return lambda v: v.translate(t)
    return lambda v: (v[1]+v[0]+v[3]+v[2]).translate(t)


def forbidden(r):
    a, b, c, d, e, f, g = r
    return c+a+e+b+f+g+d


def example_counts():
    words = examples()
    for name in ('468', '393', '417', '423'):
        by = {r[3:]: r for r, _ in prefix(words[name]) if r != BELLS}
        assert len(by) == 833
        hits = []
        for perm in permutations(BELLS):
            g = ''.join(perm)
            if g == BELLS:
                continue
            f = operation(g)
            for r in by.values():
                v = f(r)
                if v != by.get(v[3:], v):
                    break
            else:
                hits.append(g)
        print(name, 'direct', sum(g in ID for g in hits),
              'with reversal', sum(g not in ID for g in hits), *hits)


@cache
def addition(j):
    choices = list(balanced(LISTS[j], True))
    assert len(choices) <= 1
    return choices[0] if choices else frozenset()


@cache
def possible_bad(j):
    """A new forbidden singleton must be at one of these joints.

    In our representatives END is inserted and reproduces the old
    departure from the short group. Only the arrival at 1234 changes.
    Away from there a new singleton would have to be new on both sides.
    """
    a = addition(j)
    assert END in a and BELLS not in a
    return {BELLS[:4]} | {v[:4] for v in a for r in a if v == forbidden(r)}


def classify(j, g, fixed):
    f, q = operation(g), joint_image(g)
    h = set(LISTS[j]) | {PURE}
    listed = {r[3:]: r for r in fixed}
    assert len(listed) == len(fixed) and h.isdisjoint(listed)
    # Every path immediately after a hole has been specified.
    for s in h:
        t = f(SLOTS[s][0])[3:]
        if t not in h:
            assert t in listed
    for r in fixed:
        v = f(r)
        assert v[3:] in h or listed[v[3:]] == v
    a = addition(j)
    if not a:
        return 'no addition'
    assert {r[3:] for r in a} == h
    # The paths through the holes must close up with these seven rows.
    # The other cycles are already invariant by the hypothesis.
    augmented = set(fixed) | a
    assert {f(r) for r in augmented} == augmented
    # Every forbidden singleton in a balanced full table goes to another.
    risk = possible_bad(j)
    while True:
        smaller = {q(v) for v in risk if q(v) in risk}
        if smaller == risk:
            break
        risk = smaller
    return 'possible fault' if risk else 'legal addition'


def combinations_at_joints(j, symmetries):
    """Identify starts connected by any of the given partial symmetries.

    Each orbit is a single Boolean variable. It is false if it contains
    two starts at the same label. Always include the seven holes at the
    boundary, also when more than one action is imposed.
    """
    holes = set(LISTS[j]) | {PURE}
    forced = {r for _, part in symmetries for r in part}
    acts = [operation(g) for g, _ in symmetries]
    pending = {r for r in U if r[3:] not in holes}
    adj = defaultdict(set)
    for r in sorted(pending):
        for f in acts:
            v = f(r)
            if v in pending:
                adj[r].add(v)
                adj[v].add(r)
    owner, groups = {}, []
    for first in U:
        if first not in pending:
            continue
        pending.remove(first)
        z = [first]
        for r in z:
            for v in sorted(adj[r] & pending):
                pending.remove(v)
                z.append(v)
        places = {r[3:] for r in z}
        if len(places) == len(z):
            value = len(groups)
            groups.append(frozenset(places))
            owner.update((r, value) for r in z)
    if not forced <= owner.keys():
        return None
    fixed = {owner[r] for r in forced}
    # One trit per unforced orbit of labels. Index -1 means false,
    # -2 true. Singletons and forced choices are removed at this point.
    by = defaultdict(list)
    for i, places in enumerate(groups):
        by[places].append(i)
    if len(set().union(*by)) != 833:
        return None
    assert sum(len(z) for z in by) == 833
    new, n = {}, 0
    for values in by.values():
        chosen = fixed.intersection(values)
        if len(chosen) > 1:
            return None
        if chosen or len(values) == 1:
            v = next(iter(chosen)) if chosen else values[0]
            new[v] = -2
        else:
            assert len(values) == 3
            new.update((v, 3*n+t) for t, v in enumerate(values))
            n += 1
    literals = {r: new[i] for r, i in owner.items() if i in new}
    rules = {}
    for q in sorted(SRC):
        a = sorted(SRC[q])
        b = list(map(forbidden, a))
        assert set(b) == DST[q]
        x = [-2 if r == END else literals.get(r, -1) for r in a]
        x += [-2 if r == BELLS else literals.get(r, -1) for r in b]
        key = tuple(sorted(set(x)-{-2, -1}))
        options = set()
        for mask in PERMITTED:
            bits = {-1: 0, -2: 1}
            for k, name in enumerate(x):
                if bits.setdefault(name, (mask >> k) & 1) != ((mask >> k) & 1):
                    break
            else:
                options.add(sum(bits[v] << k for k, v in enumerate(key)))
        rules[key] = rules.get(key, options) & options
        if not rules[key]:
            return None
    return n, rules


def contradiction(problem):
    """Short checks with two involutions need no branching."""
    if problem is None:
        return True
    n, rules = problem
    entries = list(rules.items())
    entries += [(tuple(range(3*i, 3*i+3)), {1, 2, 4}) for i in range(n)]
    fixed = {}
    while True:
        prev = len(fixed)
        for key, options in entries:
            compatible = [v for v in options if all(
                x not in fixed or fixed[x] == (v >> t) & 1 for t, x in enumerate(key))]
            if not compatible:
                return True
            for t, x in enumerate(key):
                bits = {(v >> t) & 1 for v in compatible}
                if len(bits) == 1:
                    fixed[x], = bits
        if len(fixed) == prev:
            return False


def encode(problem):
    n, rules = problem
    assert n and len(rules) <= 840
    assert max(Counter(x for key in rules for x in key).values()) <= 2
    lines = [f'{n} {len(rules)} 0']
    for key, options in rules.items():
        allowed = sum(1 << v for v in options)
        lines.append(' '.join(map(str, [len(key), allowed, *key])))
    return ('\n'.join(lines)+'\n').encode()


def check(search, solver, export):
    data = ('\n'.join(inputs())+'\n').encode()
    ans = run([search], input=data, capture_output=True, check=True)
    print('Actions, cases after cycles, cases after balance', ans.stderr.decode().strip())
    print('Path records SHA-256', sha256(ans.stdout).hexdigest())
    assert list(map(int, ans.stderr.split())) == [5039, 360548, 14143]
    assert len(ans.stdout.splitlines()) == 14143
    groups, counts = defaultdict(list), Counter()
    seen = set()
    if export:
        export.mkdir(parents=True, exist_ok=True)
    for i, line in enumerate(ans.stdout.decode().splitlines()):
        k, g, *fields = line.split()
        j, o = int(k), order(g)
        assert j < PAIRS[j] and (j, g) not in seen
        seen.add((j, g))
        part = [U[int(z)] for z in fields]
        reason = classify(j, g, part)
        moved = sum(a != b for a, b in zip(g, BELLS))
        key = o if o > 2 else f'2x{moved//2}'
        counts[key, reason] += 1
        if reason == 'legal addition':
            continue
        if reason == 'possible fault':
            assert key == '2x3'
        if reason == 'no addition' and o == 2:
            assert key == '2x3'
            groups[j].append((g, part))
        if o == 2 and not export:
            continue
        problem = combinations_at_joints(j, [(g, part)])
        if problem is None:
            if export:
                (export/f'{i}.empty').write_text(f'{j} {g}\n')
            continue
        raw = encode(problem)
        if export:
            (export/f'{i}.in').write_bytes(raw)
        if o > 2:
            assert o == 5
            res = run([solver, '--tables'], input=raw, capture_output=True, check=True)
            print('Order 5', j, g, res.stderr.decode().strip())
            assert not res.stdout and int(res.stderr.split()[1]) == 0
    for (t, reason), count in sorted(counts.items(), key=str):
        print('Cases', t, reason, count)
    pairs = sum(1 for v in groups.values() for _ in combinations(v, 2))
    assert pairs == 36
    for j, choices in groups.items():
        for a, b in combinations(choices, 2):
            assert contradiction(combinations_at_joints(j, [a, b]))
    print('Pairs of exceptional reflections excluded', pairs)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('search', type=Path)
    parser.add_argument('solver', type=Path)
    parser.add_argument('--export', type=Path)
    ns = parser.parse_args()
    example_counts()
    check(ns.search.resolve(), ns.solver.resolve(), ns.export)
