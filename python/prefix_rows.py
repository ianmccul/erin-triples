"""Check exhaustive pre-call row searches with no prescribed counts.

Use --emit to prepare the input for prefix_rows.cpp. Supply one or
more output files to check all 184 lists and enumerate all finishes.
The program orders the 2,520 possible rows lexicographically and the
184 lists of omitted groups as in course_prefix.py. Python 3.10+.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path

from course_prefix import BELLS, LISTS, ROWS, WEEKS, by_ringing, examples, prefix, target
from count_finishes import check, circuits


def emit(opening):
    print(opening)
    for m in LISTS:
        print(*m)


def match(rows, required):
    """Independently recover all options by ringing the actual changes."""
    _, arrows, parts = by_ringing()
    assert required.keys() <= rows
    options = []
    for joint in parts:
        sources = sorted(rows.intersection(joint[:3]))
        ends = rows.intersection(map(target, joint[3:]))
        assert len(sources) == len(ends)
        allowed = []
        for pattern in product('PB', repeat=len(sources)):
            arcs = [(r, c, target(arrows[r, c])) for r, c in zip(sources, pattern)]
            if any(required.get(r, c) != c for r, c, t in arcs):
                continue
            if {t for r, c, t in arcs} == ends:
                allowed.append(arcs)
        assert allowed
        options.append(allowed)
    assert sum(len(q[0]) for q in options) == len(rows)
    return options


def read(paths, length):
    cases = {}
    records = defaultdict(list)
    for path in paths:
        for line in path.read_text().splitlines():
            tag, i, *rest = line.split()
            k = int(i)
            assert k not in cases and 0 <= k < len(LISTS)
            if tag == 'rows':
                bits, = rest
                assert len(bits) == len(ROWS) and bits.count('1') == 834 and set(bits) == set('01')
                selected = {r for r, v in zip(ROWS, bits) if v == '1'}
                used = {r[3:] for r in selected}
                assert len(used) == 834 and BELLS in selected and used.isdisjoint(LISTS[k])
                assert selected not in records[k]
                records[k].append(selected)
            else:
                assert tag == 'done'
                n, limit, nodes, tests, hits = map(int, rest)
                assert n == length and limit > 0 and tests >= 0 and nodes >= hits == len(records[k])
                cases[k] = (limit, nodes, tests)
    assert set(cases) == set(range(len(LISTS)))
    print('Lists', len(cases), 'with solutions', sum(bool(v) for v in records.values()))
    print('Nodes', sum(v[1] for v in cases.values()), 'trials', sum(v[2] for v in cases.values()))
    return records


def audit(paths, ref, n):
    records = read(paths, n)
    opening = ref[:n]
    required = dict(prefix(opening))
    expected = Counter(r[:4] for r, _ in prefix(ref))
    stats, words = Counter(), set()
    for k, assignments in sorted(records.items()):
        if not assignments:
            continue
        print('Rows for', k, *LISTS[k], len(assignments), 'sets')
        for rows in assignments:
            options = match(rows, required)
            assert LISTS[k] == WEEKS
            assert Counter(r[:4] for r in rows) == expected
            for w in circuits(options, stats):
                assert len(w) == 834 and w.startswith(opening) and w not in words
                words.add(w)
    assert ref in words
    print('Free Q-sets to numbers of row sets', dict(sorted(stats.items())))
    print('Row sets', stats.total(), 'settings', sum(v << k for k, v in stats.items()))
    print('Single circuits', len(words))
    hist = Counter(w.count('B') for w in words)
    print('Least bobs', min(hist), 'ways', hist[min(hist)])
    print('Most bobs', max(hist), 'ways', hist[max(hist)])
    print('SHA-256', sha256(''.join(w+'\n' for w in sorted(words)).encode()).hexdigest())
    if ref == examples()['468']:
        check(words, ref, n)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--emit', action='store_true')
    p.add_argument('--name', default='468')
    p.add_argument('--length', type=int, default=98)
    p.add_argument('files', nargs='*', type=Path)
    a = p.parse_args()
    if not __debug__:
        p.error('Use Python with assertions enabled')
    refs = examples()
    if a.name not in refs or not 1 <= a.length <= 834:
        p.error('Use an example from 5002-openings.txt and 1 to 834 calling positions')
    ref = refs[a.name]
    if a.emit:
        emit(ref[:a.length])
    elif a.files:
        audit(a.files, ref, a.length)
    else:
        p.error('Supply output files to check or give --emit')


if __name__ == '__main__':
    main()
