"""Rearrange the printed 391 on exactly the same six starts.

Use Python 3.10+ with assertions. No catalogue or third-party packages.
"""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from open_5039 import ROUNDS, change, record


def choices(rows):
    """List all ways of following the given sixes, with or without a gap."""
    starts, ends = rows[::6], rows[5::6]
    idx = {r: i for i, r in enumerate(starts)}
    assert len(idx) == 840 and idx[ROUNDS] == 0
    targets, sources = defaultdict(list), defaultdict(list)
    links = []
    for i, (x, y) in enumerate(zip(starts, ends)):
        targets[x[:4]].append(i)
        p, b = change(y, '7'), change(y, '5')
        assert p[:4] == b[:4]
        sources[p[:4]].append(i)
        links.append((idx.get(p), idx.get(b)))
    assert targets.keys() == sources.keys()

    forced, triples = {}, []
    for prefix, src in sources.items():
        dst = targets[prefix]
        assert len(src) == len(dst)
        legal = [opts for opts in product(range(2), repeat=len(src))
                 if {links[x][c] for x, c in zip(src, opts)} == set(dst)]
        if len(src) == 3:
            assert legal == [(0, 0, 0), (1, 1, 1)]
            triples.extend(src)
        else:
            calls, = legal
            for x, c in zip(src, calls):
                forced[x] = links[x][c]
    assert len(triples) == 60 and len(forced) == 780
    # The only two ends leading to 1234 are at 191 and 5,039.
    # Both must be bobbed in any set of round blocks.
    assert sources['1234'] == [31, 839] and targets['1234'] == [0, 32]
    assert links[31] == (32, 0) and links[839] == (None, 32)
    assert forced[31] == 0 and forced[839] == 32
    # To open the path from rounds, interchange these two destinations.
    # The final arrow to rounds just marks the gap.
    forced[31], forced[839] = 32, 0
    assert all(y == (x+1) % 840 for x, y in forced.items())
    return triples, forced, links


def callings(triples, forced, links):
    """Shorten each run of forced calls, then try all 20 Q-sets."""
    point = {x: i for i, x in enumerate(triples)}

    def next_choice(x):
        while x not in point:
            x = forced[x]
        return point[x]

    route = [tuple(map(next_choice, links[x])) for x in triples]
    bits = [1 << (i//3) for i in range(60)]
    for mask in range(1 << 20):
        i, count = 0, 0
        while True:
            i = route[i][bool(mask & bits[i])]
            count += 1
            if i == 0:
                break
        if count != 60:
            continue
        # Trace all 840 sixes in the original numbering.
        order = []
        x = 0
        for _ in range(840):
            order.append(x)
            if x in point:
                x = links[x][bool(mask & bits[point[x]])]
            else:
                x = forced[x]
        assert len(set(order)) == 840 and order[-1] == 839 and x == 0
        yield ''.join('PB'[links[x].index(y)] for x, y in zip(order, order[1:]))


def main():
    path = Path(__file__).resolve().parents[1] / 'callings' / 'open-5039-391.txt'
    lines = path.read_text(encoding='utf8').splitlines()[5:]
    printed = ''.join(''.join(row.split()[-7:-1]) for row in lines)
    assert printed.endswith('-')
    rows = record(printed[:-1])
    assert rows[191] == '2143576' and rows[3352] == '1234675'
    starts = set(rows[::6])
    words = list(callings(*choices(rows)))
    assert len(words) == len(set(words)) and printed[:-1] in words
    # Ring every answer, including all five internal changes in each six.
    for word in words:
        check = [ROUNDS]
        for c in word + '-':
            for p in '31313' + {'P': '7', 'B': '5', '-': ''}[c]:
                check.append(change(check[-1], p))
        assert set(check[::6]) == starts and len(set(check)) == 5040
        assert check[-1] == '2143765'
    by_bobs = Counter(word.count('B') for word in words)
    assert by_bobs == {391: 40, 394: 92, 397: 50}
    print(len(words), 'different 5,039s from rounds on the same 840 six starts')
    for b, n in sorted(by_bobs.items()):
        print(f'{b} bobs: {n}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
