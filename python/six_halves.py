"""Check every combination of the six-by-six example in row-partitions.md."""
from collections import Counter
from itertools import product
from pathlib import Path

from check_parts import BELLS, ROWS
from half_choices import routes
from near_blocks import ring

FIRST = BELLS
SECOND = '1536472'
RELABEL = str.maketrans(BELLS, '1354627')
KEYS = ['2513', '3265', '5216', '6532']


def text(words):
    lines = [
        '# Pick one word for each of the two 2,520s. All 36 combinations work.',
        '# First block from 1234567. Second block from 1536472, reading its',
        '# chosen letters from last to first. Both use ordinary Erin sixes.',
        '# Each P is 3.1.3.1.3.7 and each B is 3.1.3.1.3.5.',
        '# The four letters in each heading give choices at 2513 3265 5216 6532.',
    ]
    for key, word in sorted(words.items(), key=lambda t: (t[1].count('B'), t[0])):
        lines += ['', f'# {key}   {word.count("B")} bobs']
        lines.extend(' '.join(word[j:j+10] for j in range(i, i+60, 10))
                     for i in range(0, 420, 60))
    return '\n'.join(lines)+'\n'


def check():
    raw = (Path(__file__).resolve().parents[1] / 'callings' / 'six-halves.txt').read_text()
    words = {}
    for item in raw.strip().split('\n\n')[1:]:
        head, *lines = item.splitlines()
        words[head.split()[1]] = ''.join(''.join(lines).split())
    assert len(words) == 6 and text(words) == raw
    assert Counter(w.count('B') for w in words.values()) == {213: 2, 216: 2, 219: 2}
    left = []
    right = []
    for k, w in words.items():
        a, x = ring(FIRST, w)
        b, y = ring(SECOND, w[::-1])
        assert len(a) == len(b) == 2520
        assert b == {r.translate(RELABEL) for r in a}
        assert x[0].before.translate(RELABEL) == SECOND
        assert all({e.call for e in x if e.after[:4] == q} == {c} for q, c in zip(KEYS, k))
        left.append(a)
        right.append(b)
    for a, b in product(left, right):
        assert not a & b and a | b == ROWS
    n, callings, freedom = routes({e.start[3:] for e in x})
    assert freedom == (1, 4) and set(callings) == {(FIRST, w) for w in words.values()}
    assert sorted(k for k, v in n.items() if v == 3) == KEYS
    print('Verified all 36 pairs and the full list of six options per half')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    check()
