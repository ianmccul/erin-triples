"""Count true single circuits from an opening at Weeks's first-four counts.

This short enumeration does not read a database. The separate search in
course_prefix.py checks when both the counts and omissions are forced.
Only Python 3.10+ is needed here. See course-prefix.md.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product

from course_prefix import BELLS, HERE, WEEKS, by_ringing, examples, prefix, target


def tables(opening, reference):
    """One row per suffix, one matching per joint. Make all legal choices.

    Each choice specifies present rows, absent rows, and a set of edges.
    A step into 3124567 leads back to rounds. No other arrival with
    the suffix 4567 is permitted.
    """
    slots, edges, joints = by_ringing()
    fixed = dict(prefix(opening))
    counts = Counter(r[:4] for r, _ in prefix(reference)) if reference else None
    for s, rows in slots.items():
        if s not in WEEKS:
            yield [({r}, set(rows)-{r}, ()) for r in rows]
    for joint in joints:
        left = joint[:3]
        right = {target(r) for r in joint[3:]} - {None}
        ports = set(left) | right
        forced = set(left) & fixed.keys()
        sizes = [counts[left[0][:4]]] if counts else range(4)
        assert len({r[:4] for r in left}) == 1
        choices = []
        for sources in (q for k in sizes for q in combinations(left, k)):
            size = len(sources)
            if not forced.issubset(sources):
                continue
            for calls in product('PB', repeat=size):
                if any(fixed.get(r, b) != b for r, b in zip(sources, calls)):
                    continue
                path = tuple((r, b, target(edges[r, b])) for r, b in zip(sources, calls))
                dest = {t for r, b, t in path}
                if None in dest or len(dest) < size:
                    continue
                chosen = set(sources) | dest
                assert not set(left) & right
                choices.append((chosen, ports-chosen, path))
        yield choices


def assignments(opening, reference):
    """Determine every set of rows, postponing all free Q-set choices."""
    forbidden = {r for s, values in by_ringing()[0].items() if s in WEEKS for r in values}
    info = list(tables(opening, reference))
    incidence = defaultdict(list)
    for i, choices in enumerate(info):
        if not choices:
            return
        yes, no, _ = choices[0]
        assert all(y | n == yes | no and not y & n for y, n, _ in choices)
        for r in yes | no:
            incidence[r].append(i)

    def visit(options, must, out, todo):
        while todo:
            i = todo.pop()
            surviving = [p for p in options[i] if not p[0] & out and not p[1] & must]
            if not surviving:
                return
            options[i] = surviving
            for j, known in enumerate((must, out)):
                common = set.intersection(*(item[j] for item in surviving))
                for r in common - known:
                    known.add(r)
                    todo.update(incidence[r])
        # Only branch on the suffix choices. Fixed rows leave independent
        # matching decisions on their individual joints.
        for i, choices in enumerate(options[:834]):
            if len(choices) > 1:
                for choice in choices:
                    other = options.copy()
                    other[i] = [choice]
                    yield from visit(other, must.copy(), out.copy(), {i})
                return
        assert len(must) == 834 and len(must | out) == 2520
        yield [[item[2] for item in q] for q in options[834:]]

    must = {BELLS}
    if reference is None:
        from weeks_finish import alternatives
        live, must, _ = alternatives(opening)
        forbidden.update(r for rows in by_ringing()[0].values() for r in rows if r not in live)
    yield from visit(info, must, forbidden, set(range(len(info))))


def circuits(joints, stats):
    """Contract stretches with no choice, then try every Q-set setting."""
    fixed, switches = {}, []
    for choices in joints:
        if len(choices) == 1:
            for r, c, t in choices[0]:
                fixed[r] = c, t
        else:
            assert len(choices) == 2 and len(choices[0]) == 3
            assert all(len({c for r, c, t in q}) == 1 for q in choices)
            assert {r for r, c, t in choices[0]} == {r for r, c, t in choices[1]}
            assert {t for r, c, t in choices[0]} == {t for r, c, t in choices[1]}
            switches.append(choices)
    stats[len(switches)] += 1
    marks = [BELLS]+[r for q in switches for r, _, _ in q[0]]
    index = {r: i for i, r in enumerate(marks)}
    assert BELLS in fixed and len(index) == len(marks)
    assert len(fixed)+len(marks)-1 == 834
    covered = set(marks)

    def contract(c, t):
        while t not in index:
            covered.add(t)
            b, t = fixed[t]
            c += b
            assert len(c) <= 834
        return c, index[t]

    parts = [contract(*fixed[BELLS])]
    for q in switches:
        parts.extend(contract(c, t) for r, c, t in q[0])
    if len(covered) != 834:
        return  # An entirely fixed circuit is left outside.
    assert sum(len(s) for s, t in parts) == 834
    assert sorted(t for s, t in parts) == list(range(len(marks)))
    swaps = [[(index[r], contract(c, t)) for r, c, t in q[1]] for q in switches]
    # Consecutive settings in reflected binary (Gray) order differ at
    # exactly one switch. The loop visits each setting once.
    for i in range(1 << len(swaps)):
        if i:
            q = swaps[(i & -i).bit_length()-1]
            for j, (k, alt) in enumerate(q):
                q[j], parts[k] = (k, parts[k]), alt
        stop, n = parts[0][1], 1
        while stop:
            stop = parts[stop][1]
            n += 1
        if n == len(marks):
            path = [parts[0][0]]
            v = parts[0][1]
            while v:
                c, v = parts[v]
                path.append(c)
            yield ''.join(path)


def census(opening, reference):
    stats = Counter()
    words = set()
    for joints in assignments(opening, reference):
        for word in circuits(joints, stats):
            assert word not in words and word.startswith(opening) and len(word) == 834
            words.add(word)
    print('Free Q-sets to numbers of row sets', dict(sorted(stats.items())))
    print('Row sets', stats.total(), 'settings', sum(v << k for k, v in stats.items()))
    print('Single circuits', len(words))
    if words:
        hist = Counter(word.count('B') for word in words)
        print('Least bobs', min(hist), 'ways', hist[min(hist)])
        print('Most bobs', max(hist), 'ways', hist[max(hist)])
        print('SHA-256', sha256(''.join(w+'\n' for w in sorted(words)).encode()).hexdigest())
    return words


def check(words, reference, n):
    assert reference in words
    lines = (HERE / 'data' / 'weeks-by-bobs.tsv').read_text().splitlines()[1:]
    changes = {int(k): list(map(int, z)) for k, *z in map(str.split, lines)}
    for size in sorted({n} | {k for k in changes if k >= n}):
        subset = {w for w in words if w.startswith(reference[:size])}
        counts = Counter(w.count('B') for w in subset)
        table = changes[min(k for k in changes if k >= size)]
        assert counts == Counter(dict(zip(range(393, 475, 3), table)))
        if size < 834 and size in changes:
            assert any(w[size] != reference[size] for w in subset)
    for record in (HERE / 'data' / 'weeks-variants.tsv').read_text().splitlines()[1:]:
        w = record.split()[-1]
        if w.startswith(reference[:n]):
            assert w in words
    print('Checked every entry from', n, 'through 834')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name', default='468')
    p.add_argument('--length', type=int, default=98)
    p.add_argument('--free', action='store_true',
                   help="also deduce the omissions and allow all counts, Weeks's first 165 or more")
    a = p.parse_args()
    if not __debug__:
        p.error('Use assertions')
    refs = examples()
    if not 1 <= a.length <= 834 or a.name not in refs:
        p.error('Specify a name from 5002-openings.txt and a length between 1 and 834')
    own = refs[a.name]
    if a.free and (a.name != '468' or not 165 <= a.length < 834):
        p.error('For --free keep 165 to 833 calling positions of Weeks')
    words = census(own[:a.length], None if a.free else refs['468'])
    assert own in words
    if a.name == '468':
        check(words, own, a.length)


if __name__ == '__main__':
    main()
