"""Count all labelled lists passing the crossing parity test. See bell-gap.md."""
import argparse
from collections import Counter
from math import comb
from pathlib import Path
from subprocess import run

from bell_gap import project

TOTALS = [1, 0, 120, 0, 8460, 5760, 561480, 1411200, 38900670, 196373760,
          2972241672, 23013684480, 265484955180, 2543572652160, 27187275681720]


def enumerate_lists(profile, size):
    """Coefficients from averaging products of characters over the dual."""
    counts = []
    for k in range(size+1):
        v = sum(mult * sum((-1)**i * comb(w, i) * comb(size-w, k-i) * 3**(k-i)
                           for i in range(k+1)) for w, mult in profile.items())
        n, residue = divmod(v, 1 << 29)
        assert not residue and n >= 0
        counts.append(n)
    assert sum(counts) == 4**size >> 29
    return counts


def main():
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('solver', type=Path)
    p.add_argument('--all', action='store_true')
    args = p.parse_args()
    codes = [sum(a << j for j, a in enumerate(row)) for row in project(2)]
    assert len(codes) == 240 and all(codes)
    triples = Counter(tuple(sorted(codes[i:i+3])) for i in range(0, 240, 3))
    assert len(triples) == 40 and set(triples.values()) == {2}
    assert all(a ^ b == c for a, b, c in triples)
    result = run([args.solver.resolve()], input=' '.join(map(str, codes)),
                 text=True, capture_output=True, check=True)
    profile = dict(tuple(map(int, s.split())) for s in result.stdout.splitlines())
    assert profile[0] == 1 and sum(profile.values()) == 1 << 29
    assert all(0 <= k <= 80 and k % 2 == 0 for k in profile)
    full = enumerate_lists(profile, 80)
    paired = enumerate_lists({k//2: m for k, m in profile.items()}, 40)
    assert full[:len(TOTALS)] == TOTALS
    # Lifts of one pair of equal triples have enumerators
    # 1+3t^2 for zero, 2t+2t^2 for each nonzero sum.
    lifted = [0]*81
    for k, n in enumerate(paired):
        for j in range(41-k):
            for h in range(k+1):
                lifted[k+2*j+h] += n * comb(40-k, j) * 3**j * 2**k * comb(k, h)
    assert full == lifted
    print('Records   Labelled lists    Lists on the 40 pairs')
    for k in range(81 if args.all else len(TOTALS)):
        print(f'{k:>7} {full[k]:>17}', paired[k] if k <= 40 else '')


if __name__ == '__main__':
    main()
