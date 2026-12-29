"""Check the phase test and forced short blocks directly on the catalogue.

The input contains one trit for each of the 280 suffix orbits. This
short check does not rely on the search code. It verifies the contents
of the catalogue, not that the search was exhaustive.
"""
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
import lzma

BELLS = '1234567'
GEN = str.maketrans(BELLS, '2315647')
SHORT = 'BBBPPPBBBPBP'


def even(r):
    return sum(a > b for i, a in enumerate(r) for b in r[i+1:]) % 2 == 0


def orbit(r):
    return r, r.translate(GEN), r.translate(GEN).translate(GEN)


def step(r, c):
    for place in '31313'+('7' if c == 'P' else '5'):
        i = int(place)-1
        a = list(r)
        for j in range(0, 7, 2):
            if j < i:
                a[j], a[j+1] = r[j+1], r[j]
            elif j > i:
                a[j-1], a[j] = r[j], r[j-1]
        r = ''.join(a)
    return r


def phase(q):
    a, b, c = orbit(q)
    return (a, c, b).index(min(a, b, c))


def labels():
    rows = [''.join(p) for p in permutations(BELLS) if even(p)]
    reps = sorted((r for r in rows if r[3:] == min(orbit(r[3:]))),
                  key=lambda r: (r[3:], r))
    owner = {r: i for i, a in enumerate(reps) for r in orbit(a)}
    assert len(reps) == 840 and set(owner) == set(rows)
    assert all(len({a[3:] for a in reps[i:i+3]}) == 1 for i in range(0, 840, 3))
    return reps, owner


def numberings(reps, owner):
    images = set()
    for p in permutations(BELLS[:6]):
        s = ''.join(p)+'7'
        f = str.maketrans(BELLS, s)
        if orbit(BELLS)[1].translate(f) not in orbit(s)[1:]:
            continue
        rows = reps if even(s) else [''.join(a[j] for j in (0, 2, 1, 4, 3, 6, 5))
                                     for a in reps]
        images.add(tuple(owner[a.translate(f)] for a in rows))
    assert len(images) == 12
    return sorted(images)


def expand(maps):
    with lzma.open(Path(__file__).with_name('settings.xz')) as f:
        words = f.read().splitlines()
    assert len(words) == len(set(words)) == 15228
    seen = set()
    for w in words:
        assert len(w) == 280 and set(w) <= set(b'012')
        labels = [3*j+c-48 for j, c in enumerate(w)]
        for image in maps:
            v = bytearray(840)
            for i in labels:
                v[image[i]] = 1
            seen.add(bytes(v))
    assert len(seen) == 90816
    return seen


def rules():
    # In the order used here P takes source i to target i,
    # and B takes it to target i+1 modulo three.
    options = defaultdict(list)
    for calls in product('-PB', repeat=3):
        taken = [i for i in range(3) if calls[i] != '-']
        dest = [(i+(calls[i] == 'B')) % 3 for i in taken]
        if len(dest) != len(set(dest)):
            continue
        bits = sum(1 << i for i in taken)+sum(8 << i for i in dest)
        options[bits].append(calls)
    assert len(options) == 17
    return {b: rows[0] if len(rows) == 1 else ('?', '?', '?')
            for b, rows in options.items()}


def joints(reps, owner):
    go = [(owner[step(r, 'P')], owner[step(r, 'B')]) for r in reps]
    before = {a: i for i, (a, _) in enumerate(go)}
    assert len(before) == 840
    shift = []
    for r in reps:
        p, b = [step(r, c) for c in 'PB']
        assert p[:4] == b[:4]
        shift.append((phase(p[:4])-phase(r[:4])) % 3)
    tests = []
    for a, (x, y) in enumerate(go):
        b = before[y]
        z = go[b][1]
        c = before[z]
        assert go[c][1] == x and len({a,b,c,x,y,z}) == 6
        if a == min(a,b,c):
            tests.append((a,b,c,x,y,z))
    assert len(tests) == 280
    return tests, go, shift


def classify(v, tests, go, shift, opts):
    assert all(v[i]+v[i+1]+v[i+2] == 1 for i in range(0,840,3))
    word = ['-']*840
    phase_sum = 0
    for a,b,c,x,y,z in tests:
        bits = v[a]+2*v[b]+4*v[c]+8*v[x]+16*v[y]+32*v[z]
        word[a], word[b], word[c] = opts[bits]
        phase_sum += v[a]*shift[a]+v[b]*shift[b]+v[c]*shift[c]
    phase_sum %= 3
    if not phase_sum:
        return 0, 'zero'
    # The table records a question mark wherever both calls are possible.
    # We only follow steps whose calls are forced.
    for i, c in enumerate(word):
        if c == 'B':
            j = i
            for _ in range(5):
                if word[j] != 'B':
                    break
                j = go[j][1]
            else:
                assert j == i
                return phase_sum, '30'
    for i, c in enumerate(word):
        if c == 'B':
            j = i
            for letter in SHORT:
                if word[j] != letter:
                    break
                j = go[j][letter == 'B']
            else:
                if j == i:
                    return phase_sum, '216'
    raise AssertionError('An unexplained selection has survived')


def run_word(start, word):
    r = start
    rows = []
    for c in word:
        rows.append(r)
        r = step(r, c)
    return r, rows


def check_example(owner):
    """Line 8802, read without recourse to the compressed joint tables."""
    with lzma.open(Path(__file__).with_name('settings.xz')) as f:
        w = f.read().splitlines()[8801]

    def chosen(r):
        j, c = divmod(owner[r], 3)
        return w[j] == 48+c

    r = '1472356'
    for stop in ('3671245', '2573164', '1472356'):
        for i, call in enumerate(SHORT):
            assert chosen(r)
            other = step(r, 'B' if call == 'P' else 'P')
            # At the second start both destinations are present. One
            # is needed by another source with no alternative.
            if i == 1:
                k = orbit('7134256').index(r)
                compulsory = orbit('7136245')[k]
                assert chosen(other) and chosen(compulsory)
                assert not chosen(step(compulsory, 'P'))
                assert step(compulsory, 'B') == other
            else:
                assert not chosen(other)
            r = step(r, call)
        assert r == stop
    print('The forced 216 on line 8802 checks out.')


def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    reps, owner = labels()
    check_example(owner)
    settings = expand(numberings(reps, owner))
    tests, go, shift = joints(reps, owner)
    opts = rules()
    for w, n in [('BBBBB', 1), (SHORT, 3)]:
        r, rows = run_word(BELLS, w*n)
        assert r == BELLS and len(set(rows)) == len(w)*n
        assert all(run_word(BELLS, w*k)[0] != BELLS for k in range(1,n))
    tally = Counter(classify(v, tests, go, shift, opts) for v in settings)
    assert tally == {(0, 'zero'): 34140,
                     (1, '30'): 27570, (2, '30'): 27570,
                     (1, '216'): 768, (2, '216'): 768}
    print('Phase and test', sorted(tally.items()))
    summary = Counter()
    for (phi, reason), n in tally.items():
        summary[reason] += n
    assert summary == {'zero': 34140, '30': 55140, '216': 1536}
    print('All', sum(summary.values()), 'settings checked', dict(sorted(summary.items())))


if __name__ == '__main__':
    main()
