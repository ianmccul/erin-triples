"""Gaps between possible true cuts with front 123 at both ends.

See cut-spacing.md. Use --control with the C++ executable to check a
small instance, including the work split, against direct changes.
Use --audit with all the output files of a search.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path
from subprocess import check_output

from different_5002 import ordered, ring
from rotate_calls import PURE, TAU, rename


@cache
def following(r):
    """Ring both possibilities from this row, including the five fixed changes."""
    return [rename(ring(first+'31313')[-1], r) for first in '75']


@cache
def rotations(label):
    second = rename(label, TAU)
    return frozenset([label, second, rename(second, TAU)])


def independent(limit, part, parts):
    counts = 0
    words = set()

    def visit(r, w, seen, paid):
        nonlocal counts
        s = r[3:]
        if s in seen:
            return
        counts += 1
        if w and r.startswith('123') and seen == paid:
            if len(w) >= 8 or int(w.ljust(8, '0'), 2) % parts == part:
                words.add(w)
        charged = paid | rotations(s)
        if len(charged) <= limit:
            for j, t in enumerate(following(r)):
                ext = w+str(j)
                if len(ext) != 8 or int(ext, 2) % parts == part:
                    visit(t, ext, seen | {s}, charged)

    visit('1234567', '', set(), set())
    return counts, words


def audit(texts, direct=False):
    jobs, words = {}, set()
    setting = None
    for text in texts:
        path = []
        for line in text.splitlines():
            tag, *fields = line.split()
            if tag == 'path':
                n, r, w = fields
                assert w and len(w) == int(n) and set(w) <= set('PB')
                rows = ring(ordered(w)+'13')[::6]
                assert len(rows) == len(w)+1 and rows[-1] == r
                assert r[:3] == '123' and r[3:] != PURE
                labels = {x[3:] for x in rows[:-1]}
                assert len(labels) == len(w) and r[3:] not in labels
                assert all(rotations(s) <= labels for s in labels)
                path.append(w.replace('P', '0').replace('B', '1'))
            else:
                assert tag == 'done'
                limit, part, parts, count, hits = map(int, fields)
                if setting is None:
                    setting = limit, parts
                assert setting == (limit, parts)
                assert 1 <= limit <= 834 and 0 <= part < parts <= 256
                assert part not in jobs and count > 0
                assert len(path) == len(set(path)) == hits and words.isdisjoint(path)
                assert all(len(w) <= limit and int(w[:8].ljust(8, '0'), 2) % parts == part
                           for w in path)
                if direct:
                    assert (count, set(path)) == independent(limit, part, parts)
                words.update(path)
                jobs[part] = count, hits
                path = []
        assert not path
    limit, parts = setting
    assert set(jobs) == set(range(parts))
    digest = sha256()
    for part, (nodes, hits) in sorted(jobs.items()):
        digest.update(f'{limit} {part} {parts} {nodes} {hits}\n'.encode())
    for w in sorted(words):
        digest.update((w+'\n').encode())
    print('Through', limit, 'parts', parts, 'visits', sum(a for a, b in jobs.values()),
          'hits', len(words))
    print('Counts by length', dict(sorted(Counter(map(len, words)).items())))
    print('Ordered digest', digest.hexdigest())
    if not words and limit >= 117:
        # At most two gaps have a change in the front order. If two,
        # the shorter costs at least 36 and the longer at least 96.
        minima = [8*(limit+1), 7*(limit+1)+36, 6*(limit+1)+36+96]
        assert min(minima) > 834
        print('Eight true cuts would require at least', min(minima), 'letters.')
    return words


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--control', type=Path)
    p.add_argument('--audit', type=Path, nargs='+')
    a = p.parse_args()
    if not __debug__ or not (a.audit or a.control):
        p.error('Use assertions and specify --audit or --control')
    if a.control:
        for k in [1, 7]:
            assert not audit((check_output([a.control.resolve(), '38', str(i), str(k)], text=True)
                              for i in range(k)), True)
    if a.audit:
        audit(p.read_text() for p in a.audit)


if __name__ == '__main__':
    main()
