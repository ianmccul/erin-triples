"""Low-weight differences from either of two samples at 5,002.

Write the geometry for near_distance.cpp --dump and short_distance.cpp,
or check a partition of their output. See short-distance.md.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path

from check_balances import ROW
from check_parity import JOINT, INDEX, binary
from check_parts import BELLS
from mix_parities import SLOTS, write_header
from near_count_check import selected, verify, word
from near_distance import parameters
from near_parity import COL, SLOT, combine, syndrome
from rotate_calls import CUTS, PURE, WEEKS, candidates, image, rename
from short_mixtures import LISTS, examples, mirror

TARGET = sorted(candidates())
assert len(TARGET) == 192 and [m for m in TARGET if PURE not in m] == LISTS


def inverse(h):
    return ''.join(BELLS[h.index(x)] for x in BELLS)


def change(n, h):
    t = str.maketrans(BELLS, inverse(h))
    return bytes(n[INDEX[q.translate(t)]] for q in JOINT)


@cache
def extra_examples():
    from other_designs import OMIT, read, ring
    rows = []
    for k,words in read().items():
        n = ring(k, words)
        item = tuple(OMIT[k]), bytes(n[q] for q in JOINT)
        rows.extend([item, mirror(item)])
    assert len(set(rows)) == 4
    return rows


@cache
def sources(extra=False):
    """One direction of each pair can be renamed to Weeks's omissions."""
    src = []
    pool = extra_examples() if extra else examples()
    for m, n in pool:
        orders = ['123'+s for s in CUTS if image(m, '123'+s) == WEEKS]
        if orders:
            h, = orders
            assert h[3:] not in WEEKS
            assert combine(binary(change(n, h)), COL) == syndrome(WEEKS)
            assert change(change(n, h), inverse(h)) == n
            src.append((m, n, h))
    assert (len(src),len({h for _, _, h in src})) == ((2,2) if extra else (78,11))
    assert {u for m, n, h in src for u in [(m, n), mirror((m, n))]} == set(pool)
    for h in sorted({h for _, _, h in src}):
        assert sorted(image(m, h) for m in LISTS) == [t for t in TARGET if h[3:] not in t]
    return src


def eligible(m,extra=False):
    return [i for i, (_, _, h) in enumerate(sources(extra)) if h[3:] not in m]


def make_inputs(d,extra=False):
    src = sources(extra)
    d.mkdir(exist_ok=True)
    with (d/'changes.in').open('w') as f:
        parameters(f, [(m, 5002, syndrome(m) ^ syndrome(WEEKS)) for m in TARGET])
    with (d/'starts.in').open('w') as f:
        write_header(f)
        for line in SLOTS:
            print(*(INDEX[q] for q in line), file=f)
        for m, n, h in src:
            c, j = ROW[h]
            z, k = ROW['312'+h[3:]]
            assert c == z and j//3 == k//3
            print(c, j//3, j%3, k%3, f'{binary(change(n, h)):0840b}'[::-1], file=f)
        for m in TARGET:
            for s in m:
                print(*SLOT[s], file=f)
    print('Sources', len(src), 'lists including possible renamings', len(TARGET))
    print('Valid pairs', sum(len(eligible(m,extra)) for m in TARGET))


def read_hit(m, w, j, code,extra=False):
    """Check the witness after restoring the ordinary names."""
    original, n, h = sources(extra)[j]
    assert h[3:] not in m
    inv = inverse(h)
    holes = image(m, inv)
    assert holes in LISTS and image(original, h) == WEEKS
    rows = selected(m, code)
    assert len(rows) == 834 and h in rows
    new_code = word({rename(r, inv) for r in rows})
    y = verify(5002, holes, new_code)
    assert (binary(y) ^ binary(n)).bit_count() == w
    return (original, n), (holes, y)


def inspect(files, radius,extra=False):
    jobs = {}
    tot, hist, expected, found = Counter(), Counter(), Counter(), Counter()
    expected_set = list(examples())+(extra_examples() if extra else [])
    for a, b, h in sources(extra):
        for m, n in expected_set:
            v = (binary(b) ^ binary(n)).bit_count()
            if v <= radius:
                expected[(a, b), (m, n), v] += 1
    for path in files:
        hits, answers = Counter(), []
        with path.open() as f:
            for line in f:
                tag, *data = line.split()
                k = int(data.pop(0))
                m = TARGET[k]
                if tag == 'match':
                    w, j, *code = map(int, data)
                    assert j in eligible(m,extra) and 0 <= w <= radius
                    source, result = read_hit(m, w, j, code,extra)
                    key = source, result, w
                    if key not in expected:
                        print('New', *result[0], 'weight', w, 'counts', ''.join(map(str, result[1])))
                    assert not found[key]
                    found[key] += 1
                    hits[k] += 1
                    answers.append((k, w, j))
                else:
                    assert tag == 'finished' and k not in jobs
                    r, nf, tests, nodes, count, *tail = data
                    assert int(r) == radius and int(nf) == len(eligible(m,extra))
                    freq = {int(w): int(n) for w, n in (s.split(':') for s in tail)}
                    assert all(0 <= w <= radius and w % 2 == 0 for w in freq)
                    assert int(tests) == int(nf)*sum(freq.values())
                    assert int(count) == hits[k] == len(answers) <= int(nodes)
                    assert all(i == k and w in freq for i, w, j in answers)
                    jobs[k] = sorted(freq.items()), sorted(answers)
                    answers = []
                    for w, n in freq.items():
                        hist[w] += n*int(nf)
                    tot.update(differences=sum(freq.values()), tests=int(tests),
                               nodes=int(nodes), matches=int(count))
        assert not answers
    assert len(jobs) == len(TARGET)
    assert not (expected-found)
    digest = sha256()
    for k, v in sorted(jobs.items()):
        digest.update(f'{k} {v}\n'.encode())
    print('Radius', radius, 'targets', len(jobs), dict(tot))
    print('Tests by weight', sorted(hist.items()))
    print('Matches by weight', sorted(Counter(w for a, b, w in found).items()))
    print('Outside the',len(expected_set), sum((found-expected).values()))
    print('Ordered summary SHA-256', digest.hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--inputs', type=Path, help='output directory, created if needed')
    g.add_argument('--audit', type=Path, nargs='+', help='logs including every target once')
    p.add_argument('--radius', type=int)
    p.add_argument('--extra',action='store_true',help='only the four tables from other-designs.txt')
    a = p.parse_args()
    if a.inputs:
        make_inputs(a.inputs,a.extra)
    else:
        assert a.radius is not None
        inspect(a.audit, a.radius,a.extra)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
