"""Which two true round 5,002s have the fewest different letters?

Compare all 2,670,882 callings at Weeks's counts to one another, both
forwards and backwards. The database and the output of calling_pairs.cpp
are temporary. Only the data in the current directory are needed to start.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from itertools import combinations_with_replacement
from pathlib import Path
from subprocess import run
from sys import byteorder
from tempfile import TemporaryFile
from typing import NamedTuple

from different_5002 import ALL, ROUNDS, SHORT, missing, ordered, ring, text_calling, tsv
from opening_calls import emit, plan, types

HERE = Path(__file__).resolve().parents[1]
N = 2670882
BOBS = range(393, 475, 3)
BOTH = list(combinations_with_replacement(BOBS, 2))


class Answer(NamedTuple):
    left: int
    right: int
    reverse: bool
    distance: int
    ties: int
    i: int
    j: int


def lengths():
    return [n*(n-1)//2 for n in (N, 2*N)]


def letters(bits):
    return ''.join('PB'[(bits >> i) & 1] for i in range(834))


def write_graph(exe, file):
    with TemporaryFile(mode='w+') as source, file.open('wb') as output:
        for word in plan()[-1]:
            print(word, file=source)
        emit(source)
        source.seek(0)
        run([exe.resolve()], stdin=source, stdout=output, check=True)
    assert file.stat().st_size == N*112


def db(file):
    with file.open('rb') as f:
        while data := f.read(112):
            assert len(data) == 112
            x = int.from_bytes(data, byteorder)
            assert x < 2**834
            yield x.bit_count(), x


def work(file, exe, jobs, limit):
    """Distribute the largest comparisons first. Only compare i<j in one bin."""
    counts = Counter(k for k, _ in db(file))
    assert set(counts) == set(BOBS) and sum(counts.values()) == N
    heap = [[] for i in range(jobs)]
    loads = [0]*jobs
    tasks = []
    for i, j in BOTH:
        a, b = min(counts[i], limit), min(counts[j], limit)
        tasks.append((a*b if i != j else a*(a-1)//2, i, j))
    for size, i, j in sorted(tasks, reverse=True):
        k = loads.index(min(loads))
        heap[k].append(f'{i} {j} {limit}\n')
        loads[k] += size
    print('Base pairs', sum(loads))

    def solve(args):
        return run([exe.resolve(), file], input=''.join(args), text=True,
                   capture_output=True, check=True).stdout

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        return ''.join(pool.map(solve, heap))


def results(log, limit):
    sizes, data = {}, {}
    for row in log.splitlines():
        a, b, m, n, *r = map(int, row.split())
        assert (a, b) in BOTH and (a, b) not in data
        assert sizes.setdefault(a, m) == m and sizes.setdefault(b, n) == n
        assert len(r) == (12 if a == b else 8)
        data[a, b] = []
        for k in range(len(r)//4):
            d, ways, i, j = r[4*k:4*k+4]
            assert 0 < ways <= (m if k == 2 else m*n)
            assert 0 <= i < m and 0 <= j < n
            assert a < b or (i < j if k < 2 else i == j)
            assert 0 < d <= 834 and d >= b-a and (d+b-a)%2 == 0
            data[a, b].append(Answer(a, b, bool(k), d, ways, i, j))
    assert sorted(data) == BOTH
    if limit == N:
        assert sum(sizes.values()) == N
        assert sum(sizes[a]*sizes[b] if a != b else sizes[a]*(sizes[a]-1)//2
                   for a, b in BOTH) == lengths()[0]
        assert lengths()[1] == 4*lengths()[0]+N
    return sizes, data


def restore(file, data, sizes, limit):
    """Recover witnesses by their rank among words with a given number of bobs."""
    keys = set()
    for records in data.values():
        for r in records:
            keys.add((r.left, r.i))
            keys.add((r.right, r.j))
    w, count = {}, Counter()
    for b, bits in db(file):
        if (b, count[b]) in keys:
            w[b, count[b]] = letters(bits)
        count[b] += 1
    assert w.keys() == keys
    assert sizes == {b: min(v, limit) for b, v in count.items()}
    return w


def pair(w, r):
    a, b = w[r.left, r.i], w[r.right, r.j]
    return a, b[::-1] if r.reverse else b


@cache
def verify(w, rev):
    seq = ring(ordered(w))
    assert len(w) == 834 and seq[0] == seq[-1] == ROUNDS
    assert len(seq) == 5003 and len(set(seq)) == 5002
    target = missing()
    if rev:
        p = str.maketrans(ROUNDS, SHORT)
        target = {s.translate(p) for s in target}
    assert ALL-set(seq) == target


def check(w, data):
    for records in data.values():
        for r in records:
            a, b = pair(w, r)
            assert a.count('B') == r.left and b.count('B') == r.right
            assert sum(x != y for x, y in zip(a, b, strict=True)) == r.distance
            verify(a, False)
            verify(b, r.reverse)
    print('Rang', verify.cache_info().currsize, 'distinct witness callings from rounds')


def best(records):
    d = min(r.distance for r in records)
    return [r for r in records if r.distance == d]


def describe(data, w, reverse, same):
    candidates = [r for (a, b), records in data.items() for r in records
                  if r.reverse == reverse and (a == b or not same)]
    least = best(candidates)
    # Swapping two different inputs and reversing both outputs gives a
    # second pair with the same distance. A word vs itself reversed gives one.
    pairs = sum(r.ties*(1 if r.left == r.right and r.i == r.j else 2) for r in least)
    print('Other omissions' if reverse else 'Same omissions',
          'same bobs' if same else 'any bobs', 'minimum', least[0].distance,
          'pairs', pairs, 'witnesses', len(least))
    for r in least:
        a, b = pair(w, r)
        print(r, 'course types', types(a), types(b), 'circularly different',
              b not in a+a and b[::-1] not in a+a)
    return least


def display(sizes, data):
    lines = ['Bobs\tWords\tSame rows\tDifferent rows\tOwn reverse\tOther reverse']
    for b in BOBS:
        f, r, t = data[b, b]
        lines.append('\t'.join(map(str, [b, sizes[b], f.distance, min(r.distance, t.distance),
                                         t.distance, r.distance])))
    return '\n'.join(lines)+'\n'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('binary', type=Path, help='temporary file of fixed-length words')
    p.add_argument('--generate', type=Path, help='opening_calls.cpp with ERIN_EMIT_WORDS')
    p.add_argument('--compare', type=Path, help='compiled calling_pairs.cpp')
    p.add_argument('--jobs', type=int, default=1)
    p.add_argument('--save', type=Path)
    p.add_argument('--read', type=Path, nargs='+', help='results from the C++ program')
    p.add_argument('--sample', type=int, default=N, help='limit the samples per bob count')
    p.add_argument('--table', action='store_true', help='also print the equal-cost summary')
    args = p.parse_args()
    assert args.jobs > 0 and 2 <= args.sample <= N and byteorder == 'little'
    if args.generate:
        write_graph(args.generate, args.binary)
    if args.compare:
        assert not args.read
        log = work(args.binary, args.compare, args.jobs, args.sample)
        if args.save:
            args.save.write_text(''.join(s+'\n' for s in sorted(log.splitlines())))
    elif args.read:
        log = ''.join(v.read_text() for v in args.read)
    else:
        assert args.generate
        return
    sizes, data = results(log, args.sample)
    words = restore(args.binary, data, sizes, args.sample)
    check(words, data)
    if args.sample != N:
        print('Partial run, at most', args.sample, 'per bob count')
    for rev in (False, True):
        for same in (False, True):
            describe(data, words, rev, same)
    if args.table:
        print(display(sizes, data), end='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
