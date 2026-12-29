"""Put the missing sixes back without changing any ordinary starting row.

The artificial step F is used for the description, never counted as a call.
See near-completion.md. No example data are needed for the first test.
"""
import argparse
from collections import Counter
from itertools import permutations, product
from pathlib import Path

from check_fields import forbidden
from check_kinds import NEXT, SRC
from check_parity import INDEX, JOINT
from check_parts import BELLS, EVEN
from near_count_check import read
from near_extent import ends, omissions, representatives, reverse_short, short_cases
from parity_symmetry import labelled

FIVE = '1234 2534 5634 6734 7134'
SIX = '1234 2537 4723 5136 6413 7653'
ROWS = {
    FIVE: ('6751234', 'BBBBB'),
    SIX: ('5671234', 'PFPFPF'),
}
WORDS = {
    '1624 2746 3124 5324 6574 7245': ('PPBBFPF', 'PPBBFPP'),
    '1672 2467 3172 4257 5372 6574': ('BFBBPFF', 'BFBBPFP'),
    '1726 2467 3126 4265 5326 7546': ('BPBBFPB', 'BPBBFPF'),
    '1742 2674 3142 5342 6254 7546': ('FFBBPFB', 'FFBBPFF'),
}
STARTS = {s: sorted(r for r in EVEN if r[3:] == s) for s in {r[3:] for r in EVEN}}


def balanced(holes, short):
    """A difference of two balanced selections is balanced."""
    incoming = Counter()
    outgoing = Counter()
    if short:
        incoming[BELLS[:4]] = 1
        outgoing[ends(BELLS, 2)[0][:4]] = 1
    options = [STARTS[s] for s in holes]
    if short:
        options.append(STARTS[BELLS[3:]])
    # Cache differences to make checking all 3^7 combinations inexpensive.
    delta = {r: (r[:4], NEXT[r][0][:4]) for choices in options for r in choices}
    for rows in product(*options):
        if (sorted([delta[r][0] for r in rows] + list(outgoing)) ==
                sorted([delta[r][1] for r in rows] + list(incoming))):
            yield frozenset(rows)


def read_word(start, word, end, new):
    r = start
    visited = set()
    repairs = []
    for c in word:
        assert r not in visited
        visited.add(r)
        if c == 'F':
            r = forbidden(r)
            repairs.append(r[:4])
        else:
            r = NEXT[r]['PB'.index(c)]
    assert r == end and visited == new
    assert len(repairs) == len(set(repairs))
    return repairs


def local_test():
    """At a forbidden pair every old strand can be used for a swap."""
    a = sorted(SRC['1234'])
    for x in a:
        for m in (0, 1, 2):
            for src in permutations(set(a)-{x}, m):
                for dst in permutations({forbidden(y) for y in src} if m == 2 else
                                        {forbidden(y) for y in a if y != x}, m):
                    if not all(v in NEXT[u] for u, v in zip(src, dst)):
                        continue
                    for u, v in zip(src, dst):
                        assert v in NEXT[x] and forbidden(x) in NEXT[u]
                    assert (m > 0) == any(
                        all(v in NEXT[u] for u, v in zip((x,)+src, p))
                        for p in permutations((forbidden(x),)+dst))


def check():
    local_test()
    for k in (5, 6):
        for m, _ in representatives(omissions(k, 0)):
            key = ' '.join(m)
            solutions = list(balanced(m, False))
            assert len(solutions) == int(key in ROWS)
            if solutions:
                start, word = ROWS[key]
                qs = read_word(start, word, start, solutions[0])
                assert qs == ([] if k == 5 else ['2745', '1462', '5671'])
                print('Whole sixes', key, word, qs)
    chosen = {tuple(m.split()) for m in WORDS}
    other = {reverse_short(m) for m in chosen}
    assert len(other) == 4 and not other & chosen
    for m in short_cases():
        solutions = list(balanced(m, True))
        assert len(solutions) == int(m in chosen | other)
        if solutions:
            assert (BELLS if m in chosen else '3124567') in solutions[0]
        if m in chosen:
            for end, word in zip(ends(BELLS, 2), WORDS[' '.join(m)]):
                qs = read_word(BELLS, word, end, solutions[0])
                print('Short', *m, word, *qs)
    print('Four lists up to reversal, eight in both directions combined')


def additions(m):
    start, word = ROWS[' '.join(m)]
    choices, = balanced(m, False)
    return Counter(r[:4] for r in choices), read_word(start, word, start, choices)


def examples(data):
    # Independent of any claim of completeness for the supplied examples.
    known = {counts: k for counts, k in labelled(data).values()}
    by_type = Counter()
    for length, m, n in read((Path(__file__).resolve().parents[1] / 'data' / 'near-counts.txt')):
        if length == 5002:
            continue
        extra, repairs = additions(m)
        failures = sum(n[INDEX[q]] == 0 for q in repairs)
        completed = bytes(x+extra[q] for q, x in zip(JOINT, n))
        assert completed in known
        by_type[length, failures] += 1
        if length == 5004 and n.count(3) == 19:
            assert not failures and known[completed] == 6
    assert by_type == {(5010, 0): 157, (5004, 0): 42, (5004, 3): 6}
    print('Tables by length and unrepairable joints', dict(by_type))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', nargs='?', type=Path)
    args = p.parse_args()
    check()
    if args.data:
        examples(args.data)
