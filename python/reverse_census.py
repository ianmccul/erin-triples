"""Recheck the reflection and interval scan in reverse-runs.md."""
import argparse
from collections import Counter, defaultdict
from io import StringIO
from pathlib import Path
from subprocess import run

from repeat_distance import emit, verify
from reverse_examples import mismatch

# Minimum score, number of words, fewest bobs among them, best at minimum bobs.
EXPECTED = {(839, 0): (3, 240, 412, 53), (839, 1): (27, 2, 415, 142),
            (834, 0): (5, 21, 417, 72), (834, 1): (68, 1, 438, 191)}


def scores(w):
    """Compare both words as integers. A gap contributes no mismatch."""
    gap = len(w) == 839
    v = w+'P' if gap else w
    n = len(v)
    to_binary = str.maketrans('PB', '01')
    x = int(v.translate(to_binary), 2)
    y = int(v[::-1].translate(to_binary), 2)
    mask = (1 << n)-1
    result = []
    for k in range(n):
        z = ((x << k) | (x >> (n-k))) & mask
        d = (y ^ z).bit_count()//2
        result.append(d-int(gap and v[k] == 'B'))
    a = min(result)
    b = result[-1] if gap else result[0]
    assert a == len(mismatch(w, result.index(a))) and b == sum(x != y for x, y in zip(w, w[::-1]))//2
    return a, b


def longest(w):
    """Direct comparison of disjoint intervals, using the text only."""
    s = w[int(len(w) == 834):]
    n = len(s)
    t = s[::-1]
    for length in range(n//2, 0, -1):
        for i in range(n-2*length+1):
            j = t.find(s[i:i+length], 0, n-i-length)
            if j >= 0:
                assert i+j+2*length <= n
                return length


def palindrome(w, parity):
    s = w[int(len(w) == 834):]
    k = parity
    while any(s[i:i+k+2] == s[i:i+k+2][::-1] for i in range(len(s)-k-1)):
        k += 2
    return k


def check(text):
    completed = []
    counts = defaultdict(Counter)
    examples = defaultdict(dict)
    intervals = defaultdict(Counter)
    reverse = {}
    pal = {}
    costs = defaultdict(Counter)
    for line in text.splitlines():
        tag, *a = line.split()
        n = int(a[0])
        if tag == 'complete':
            completed.append(tuple(map(int, a)))
        elif tag in ('short', 'bobs'):
            assert n == (0 if tag == 'short' else 839)
            costs[n or 834][int(a[1])] += int(a[2])
        elif tag in ('score', 'interval'):
            p, d, count = map(int, a[1:])
            assert count > 0 and count % (10 if n == 839 else 20) == 0
            table = counts if tag == 'score' else intervals
            assert d not in table[n, p]
            table[n, p][d] = count//(10 if n == 839 else 20)
        elif tag == 'best':
            p, b, d = map(int, a[1:4])
            w = a[4]
            assert len(w) == n and w.count('B') == b and scores(w)[p] == d
            assert b not in examples[n, p]
            examples[n, p][b] = d, w
        elif tag == 'same':
            p, d = map(int, a[1:3])
            w = a[3]
            assert len(w) == n and palindrome(w, p) == d and (n, p) not in pal
            pal[n, p] = d
            verify(w, n)
        else:
            assert tag == 'reverse'
            length, b = map(int, a[1:3])
            w = a[3]
            assert len(w) == n and w.count('B') == b and longest(w) == length
            assert (n, b) not in reverse
            verify(w, n)
            reverse[n, b] = length
    assert completed == [(37655176, 973745480, 68206688, 53417640)]
    assert counts.keys() == examples.keys() == EXPECTED.keys()
    assert pal == {(834, 0): 18, (834, 1): 39, (839, 0): 20, (839, 1): 39}
    for (n, p), target in EXPECTED.items():
        freq = counts[n, p]
        total = 97374548 if n == 839 else 2670882
        assert sum(freq.values()) == total and sum(costs[n].values()) == total*(10 if n == 839 else 20)
        by_cost = examples[n, p]
        assert by_cost.keys() == costs[n].keys()
        d, b, w = min((d, b, w) for b, (d, w) in by_cost.items())
        assert min(freq) == d
        assert (d, freq[d], b, by_cost[min(by_cost)][0]) == target
        verify(w, n)
        print(n, 'fixed cut' if p else 'circle', *target)
    assert intervals == {(839, 413): {415: 4, 421: 8, 427: 4, 433: 4, 439: 8, 457: 2},
                         (834, 406): {417: 1, 423: 4, 429: 4, 435: 7, 447: 2, 453: 1, 459: 2}}
    assert reverse == {(n, b): length for (n, length), cost in intervals.items() for b in cost}
    for (n, k), count in sorted(intervals.items()):
        print(n, 'reversed passage', k, 'words', sum(count.values()), 'fewest bobs', min(count))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path, nargs='?')
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--solver', type=Path)
    mode.add_argument('--verify', type=Path)
    p.add_argument('--save', type=Path)
    args = p.parse_args()
    if args.solver:
        if not args.data:
            p.error('Supply the file of 60 kinds')
        f = StringIO()
        emit(args.data, f)
        result = run([args.solver.resolve(), '--reflections'], input=f.getvalue(),
                     text=True, capture_output=True, check=True)
        report = result.stdout
        if args.save:
            args.save.write_text(report)
    else:
        report = args.verify.read_text()
    check(report)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
