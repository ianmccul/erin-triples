"""Inputs for three_join.cpp, with a fresh check of every printed example."""
import argparse
from collections import Counter
from pathlib import Path
from course_prefix import BELLS, ID, examples, prefix
from count_finishes import assignments


def write(path):
    with path.open('w') as data:
        seen = set()
        for choices in assignments('', examples()['468']):
            fixed, switches = {}, []
            for q in choices:
                if len(q) == 1:
                    for r, c, t in q[0]:
                        fixed[r] = c, t
                else:
                    assert len(q) == 2
                    p, b = [{r: (c, t) for r, c, t in opt} for opt in q]
                    if p[min(p)][0] == 'B':
                        p, b = b, p
                    assert len(p) == 3 and set(p) == set(b)
                    for r in sorted(p):
                        assert p[r][0] == 'P' and b[r][0] == 'B'
                        switches.append((r, p[r][1], b[r][1]))
            assert len(fixed) == 774 and len(switches) == 60
            table = switches + [(r, t, t) for r, (_, t) in sorted(fixed.items())]
            number = {r: i for i, (r, _, _) in enumerate(table)}
            assert len(number) == 834 and BELLS in number
            seen.add(frozenset(number))
            print('?'*60+''.join(fixed[r][0] for r in sorted(fixed)), file=data)
            print(*(ID[r]-1 for r, _, _ in table), file=data)
            for j in (1, 2):
                print(*(number[row[j]] for row in table), file=data)
        assert len(seen) == 512



def splits(w, length):
    """Every join of two equal circular words of this length in this touch."""
    from course_prefix import step
    from three_blocks import closed
    rows = closed(BELLS, w, True)
    assert len(rows) == 5002
    t = list(prefix(w))
    assert [r for r, _ in t] == rows[::6]
    freq = Counter(r[:4] for r, _ in t)
    assert sum(z == 3 for z in freq.values()) == 20
    for q, n in freq.items():
        if n != 3:
            continue
        i, j, k = [v for v, (r, _) in enumerate(t) if r[:4] == q]
        if 6*(j-i) != length or 6*(k-j) != length:
            continue
        a, b, c = [t[h][0] for h in (i, j, k)]
        new = w[i]
        assert new == w[j] == w[k]
        old = 'P' if new == 'B' else 'B'
        if step(b, old) != step(a, new):
            continue
        assert step(c, old) == step(b, new) and step(a, old) == step(c, new)
        x, y, z = w[:i]+old+w[k+1:], old+w[i+1:j], old+w[j+1:k]
        same, rev = z in y+y, z[::-1] in y+y
        if not (same or rev):
            continue
        h, l, r = closed(BELLS, x, True), closed(b, y), closed(c, z)
        assert set(h+l+r) == set(rows) and len(h+l+r) == 5002
        assert l[::6] == [b]+rows[6*(i+1):6*j:6]
        kind = length, (y+y).index(y, 1), int(same), int(rev), int(new == 'B')
        yield kind, q, x, y, z, rows[6*(i+1):6*(j+1):6]


def canonical(w):
    return min(t[k:]+t[:k] for t in (w, w[::-1]) for k in range(len(w)))


def audit(path):
    from three_blocks import closed
    from back_calls import WEEKS, ALL, omitted
    expected = Counter(r[:4] for r, c in prefix(examples()['468']))
    totals, minima, groups = [], {}, {}
    for line in path.read_text().splitlines():
        tag, *v = line.split()
        if tag == 'checked':
            assert not totals
            totals = list(map(int, v))
            continue
        w = v.pop()
        assert len(w) == 834 and set(w) <= {'P', 'B'}
        actual = closed(BELLS, w, True)
        assert ALL-set(actual) == omitted(WEEKS)
        assert Counter(r[:4] for r in actual[::6]) == expected
        if tag == 'minimum':
            n, q = map(int, v)
            assert 0 <= q < 20 and n == 1080 and w.count('B') == 393
            parts, = splits(w, n)
            kind, name, x, y, z, _ = parts
            assert kind == (1080, 180, 1, 0, 0)
            assert w not in minima
            minima[w] = canonical(y)
        else:
            assert tag == 'join'
            n, p, same, rev, bob, count, best, m, index, code, q = map(int, v)
            assert 0 <= q < 20 and 0 <= index < 512 and 0 <= code < 2**20
            key = n, p, same, rev, bob
            assert key not in groups and count >= m > 0 and best == w.count('B')
            assert any(a == key for a, *_ in splits(w, n))
            groups[key] = count, best, m
    assert totals == [2670882, 37901690, 104716, 64612, 63313]
    assert len(groups) == 161 and sum(c for c, _, _ in groups.values()) == totals[3]
    refs = examples()
    assert len(minima) == 10 and len(set(minima.values())) == 1 and refs['393'] in minima
    for column in (2, 3):
        found = sum(c for key, (c, _, _) in groups.items() if key[column])
        assert found == (47502 if column == 2 else 17110)
    assert sum(m for c, b, m in groups.values() if b == 393) == len(minima)
    print('Joins by class', len(groups), 'total', totals)
    print('Ten distinct minimum callings with the same 1,080 up to rotation and reversal')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--audit', type=Path)
    args = parser.parse_args()
    if args.input:
        write(args.input)
    if args.audit:
        audit(args.audit)
    if not (args.input or args.audit):
        parser.error('Choose --input or --audit')
