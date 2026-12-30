"""Ring two three-block constructions from their letters alone.

Python 3.10+, no packages. Run with three-blocks.txt, two-sources.txt
and 5002-openings.txt in callings/. See notes/5002/three-join.md.
"""
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROUNDS = "1234567"
ALL = {''.join(p) for p in permutations(ROUNDS)}


def read(name):
    return (HERE / 'callings' / name).read_text().splitlines()


def change(r, place):
    v = list(r)
    for i in range(0, place-1, 2):
        v[i], v[i+1] = v[i+1], v[i]
    for i in range(place, 7, 2):
        v[i], v[i+1] = v[i+1], v[i]
    return ''.join(v)


def play(head, word, short=False):
    """Number rows from zero. Include the final row in the return value."""
    rows = [head]
    for i, letter in enumerate(word):
        rows.append(change(rows[-1], {'B': 5, 'P': 7}[letter]))
        internal = (3, 1, 3) if short and i == len(word)-1 else (3, 1, 3, 1, 3)
        for place in internal:
            rows.append(change(rows[-1], place))
    return rows


def closed(head, word, short=False):
    a = play(head, word, short)
    assert head == a[-1] and len(a)-1 == len(set(a)) == 6*len(word)-2*short
    return a[:-1]


def rotate(w, k):
    return w[k:]+w[:k]


def join(x, y, z, pos):
    """All positions in the instructions are one-based."""
    assert x[pos-1] == y[0] == z[0] == 'B'
    return x[:pos-1]+'P'+y[1:]+'P'+z[1:]+'P'+x[pos:]


def check_parts(blocks, joined, bobs):
    rows, heads = set(), {}
    for i, (r, w) in enumerate(blocks):
        a = closed(r, w, short=i == 0)
        assert rows.isdisjoint(a)
        rows.update(a)
        heads.update(zip(a[::6], w, strict=True))
        print('  from', r, len(a), 'changes', w.count('B'), 'bobs')
    actual = closed(ROUNDS, joined, True)
    assert len(actual) == 5002 and set(actual) == rows and len(ALL-rows) == 38
    assert len(heads) == 834 and joined.count('B') == bobs
    joint = []
    for i, (r, c) in enumerate(zip(actual[::6], joined, strict=True)):
        if c != heads[r]:
            assert (heads[r], c) == ('B', 'P')
            joint.append((i+1, r))
    assert len(joint) == 3 and len({r[:4] for _, r in joint}) == 1
    print('  three plains', joint)
    return rows, heads, joint


def build():
    words = dict(line.split() for line in read("three-blocks.txt"))
    x, y, u, v = [words[k] for k in "XYUV"]
    z = rotate(y, 164)
    a = [(ROUNDS, x), ('6321457', y), ('6321574', z)]
    w = join(x, y, z, 444)
    print("First construction")
    rows, starts, joint = check_parts(a, w, 393)
    assert [k for k, _ in joint] == [444, 624, 804]
    second = closed('6321574', z)
    other = closed('2163457', y)
    assert second[96:] + second[:96] == other
    renaming = str.maketrans(ROUNDS, '3614527')
    assert [r.translate(renaming) for r in closed('6321457', y)] == other
    references = dict(line.split() for line in read('5002-openings.txt'))
    assert w == references['393']
    weeks = closed(ROUNDS, references['468'], True)
    counts = Counter(r[:4] for r in weeks[::6])
    assert rows == set(weeks) and counts == Counter(r[:4] for r in starts)

    print("Second construction")
    l = rotate(v, 109)[::-1]
    b = [(ROUNDS, u), ('1243576', v*2), ('1243765', l*2)]
    w2 = join(u, v*2, l*2, 161)
    rows2, starts2, joint2 = check_parts(b, w2, 462)
    assert [k for k, _ in joint2] == [161, 443, 725]
    assert rows2 == rows and counts == Counter(r[:4] for r in starts2)
    print('Both agree with Weeks on the 38 omissions and all 840 counts')
    return a, w, b, w2, starts2


def parents():
    """Each line of two-sources.txt is a whole, cyclic round block."""
    seen, counts, contacts = defaultdict(set), Counter(), defaultdict(list)
    for line in read('two-sources.txt'):
        tag, start, word = line.split()
        label = tag[0]
        a = closed(start, word)
        assert seen[label].isdisjoint(a)
        seen[label].update(a)
        counts[label] += 1
        assert tag == f'{label}{counts[label]:02d}'
        for k, (r, c) in enumerate(zip(a[::6], word, strict=True)):
            contacts[r, c].append((tag, k+1))
    assert counts == {'A': 50, 'B': 28}
    assert seen['A'] == seen['B'] == ALL
    return contacts


def joinable(words, contacts):
    """Try the three plains at each full joint of the second example."""
    exposed = sorted((r, c) for r, c in words.items() if (r, c) not in contacts)
    assert exposed == [('2351746', 'P')]
    freq = Counter(r[:4] for r in words)
    assert sum(v == 3 for v in freq.values()) == 20
    ways = {}
    for q in sorted(freq):
        if freq[q] != 3:
            continue
        assert {c for r, c in words.items() if r[:4] == q} == {'B'}
        r, w = ROUNDS, ''
        while not w or r != ROUNDS:
            c = 'P' if r[:4] == q else words[r]
            w += c
            assert len(w) <= 834
            r = play(r, c, short=r == '2351746')[-1]
        if len(w) != 834:
            continue
        a = closed(ROUNDS, w, True)
        assert w.count('B') == 462 and len(a) == 5002
        assert set(a[::6]) == set(words)
        assert sum((r, c) not in contacts for r, c in zip(a[::6], w, strict=True)) == 3
        ways[q] = w
    assert len(ways) == len(set(ways.values())) == 13
    return ways


def verify():
    _, _, _, w, base = build()
    contacts = parents()
    ways = joinable(base, contacts)
    assert ways['1243'] == w
    print('Two full covers in 50 and 28 blocks. Possible joins', *ways)
    a = closed(ROUNDS, w, True)
    additions = [(i+1, r, c) for i, (r, c) in enumerate(zip(a[::6], w, strict=True))
                 if (r, c) not in contacts]
    assert [i for i, _, _ in additions] == [443, 725, 834]
    print('831 borrowed calling positions. New links', additions)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    verify()
