"""Reproduce all six final rows of open Erin Triples allowing singles.

The input consists of four P/B words from erin-5039-callings.txt. Use
--pdf to check the printed 394 word as well (requires pdftotext).
Python 3.10+, standard library, no search results required.
"""
import argparse
from collections import Counter
from itertools import permutations
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parents[1]
R = '1234567'
ALL = {''.join(z) for z in permutations(R)}
PN = dict(P='7', B='5', S='567')
WEIGHTS = (3, 2, 4, 1, 0, 0, 0)
RESULTS = {'2143657': 'P', '2143576': 'B', '2143567': 'S',
           '2143765': '-', '2143675': '-', '2143756': '-'}
# Number all calling positions from one. The columns give the reversal point,
# the first block length in sixes, its closing call and the two cut
# positions for singles, both numbered in the original full word.
PLANS = {
    391: (59,  32, 'B',  3, 423),
    394: (532, 32, 'P', 10, 476),
    406: (349,420, 'B',100, 783),
    424: (164,420, 'B', 24, 665),
}


def apply(r, pn):
    a = list(r)
    i = 0
    while i < len(a):
        if str(i+1) in pn:
            i += 1
        else:
            assert i+1 < len(a) and str(i+2) not in pn
            a[i], a[i+1] = a[i+1], a[i]
            i += 2
    return ''.join(a)


def six(r):
    for pn in '31313':
        r = apply(r, pn)
        yield r


def check_local():
    for r in ALL:
        a, b, c, d, e, f, g = r
        v = list(six(r))
        assert all(set(x[:3]) == set(r[:3]) and set(x[3:5]) == {d, e} for x in v)
        for pn in PN.values():
            y = apply(v[-1], pn)
            assert y[:4] == c+a+e+b
            assert [WEIGHTS[y.index(k)]-WEIGHTS[i] for i, k in enumerate(r)] == [
                -1, -1, -1, -1, 4, 0, 0]
    print('All', 3*len(ALL), 'transitions checked.')


def ring(word, closed=False):
    assert set(word) <= set(PN) and len(word) == (840 if closed else 839)
    rows = [R]
    for c in word:
        rows.extend(six(rows[-1]))
        rows.append(apply(rows[-1], PN[c]))
    if closed:
        assert rows[-1] == R
    else:
        rows.extend(six(rows[-1]))
        final = rows[-1]
        assert final in RESULTS
        assert (word.count('S') % 2 == 1) == (final in {'2143567', '2143675', '2143756'})
        ok = ''.join(t for t, pn in PN.items() if apply(final, pn) == R)
        assert (ok or '-') == RESULTS[final]
        starts = rows[::6]
        assert all(Counter(r[j] for r in starts) == dict.fromkeys(R, 120) for j in (3, 4))
        assert all(sum(x in r[:4] for r in starts) == 480 for x in R)
    assert len(rows) == 5040+closed and set(rows[:5040]) == ALL
    return rows


def examples(n, w):
    assert w.count('B') == n and 'S' not in w
    j, cut, join, i, k = PLANS[n]
    original = ring(w)
    assert original[-1] == '2143765'
    start = w if n != 406 else w[::-1]
    a = ring(start)
    assert a[6*j-1:6*j+1] == ['1234765', '2143675'] and start[j-1] == 'P'
    t = start[:j-1]+'S'+start[j:][::-1]
    b = ring(t)
    assert b == a[:6*j]+a[6*j:][::-1]
    assert b[-1] == '2143675' and ring(t[::-1])[-1] == '2143756'

    # Close the two constituent blocks separately, then turn the second
    # one round, joining it to the first by two ordinary singles.
    assert apply(original[6*cut-1], PN[join]) == R
    assert apply(original[-1], PN[join]) == original[6*cut]
    assert w[i-1] == w[k-1] == 'P'
    for off in (-1, 0):
        assert apply(original[6*i+off], PN['S']) == original[6*k+off]
    q = (w[:i-1]+'S'+w[cut:k-1][::-1]+join+
         w[k:][::-1]+'S'+w[i:cut-1]+join)
    assert q.count('S') == 2
    closed = ring(q, closed=True)
    assert closed[:-1] == (original[:6*i]+original[6*cut:6*k][::-1]+
                           original[6*k:][::-1]+original[6*i:6*cut])
    if n == 394:
        assert q == w[:9]+'S'+w[32:475][::-1]+'P'+w[476:][::-1]+'S'+w[10:31]+'P'
        assert [j+1 for j, c in enumerate(q) if c == 'S'] == [10, 818]
    result = [w, t, t[::-1]]
    for c in 'PBS':
        h = q.index(c)
        u = q[h+1:]+q[:h]
        assert RESULTS[ring(u)[-1]] == c
        result.append(u)
    assert {ring(u)[-1] for u in result} == set(RESULTS)
    print(n, 'all six finishes. Complete 5,040 has', q.count('B'), 'bobs and two singles.')
    return result, q


def load():
    data = (HERE / 'callings' / 'erin-5039-callings.txt').read_text()
    words = {int(n): ''.join(w.split())[:-1] for n, w in
             re.findall(r'(?m)^(\d+) bobs[^\n]+\n\n([PB \n]+-)', data)}
    assert set(words) == set(PLANS)
    return words


def check_pdf(w):
    text = subprocess.check_output(['pdftotext', '-layout', str(HERE / 'pdf' / 'six-finishes.pdf'), '-'],
                                   encoding='utf8')
    letters = re.findall(r'(?m)^[ \t]*(\d+)[ \t]+([PB -]{65})[ \t]*$', text)
    assert len(letters) == 14 and [int(x) for x, _ in letters] == list(range(1, 840, 60))
    assert ''.join(''.join(v.split()) for _, v in letters) == w+'-'
    assert all(k in text for k in RESULTS)
    print('Printed 394 and all six final rows checked.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    p.add_argument('--pdf', action='store_true')
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError('Do not disable assertions.')
    check_local()
    input_words = load()
    if args.pdf:
        check_pdf(input_words[394])
    lines = ['Source bobs\tChanges\tLast row\tClosing change\tBobs\tSingles\tCalling']
    for n in sorted(input_words):
        words, q = examples(n, input_words[n])
        for w in words+[q]:
            t = ring(w, w == q)[-1]
            row = (n, 5040 if w == q else 5039, t, RESULTS.get(t, 'Closed'),
                   w.count('B'), w.count('S'), w)
            lines.append('\t'.join(map(str, row)))
    tab = '\n'.join(lines)+'\n'
    dest = HERE / 'data' / 'six-finishes.tsv'
    if args.write:
        dest.write_text(tab, encoding='ascii')
    if dest.is_file():
        assert dest.read_text(encoding='ascii') == tab


if __name__ == '__main__':
    main()
