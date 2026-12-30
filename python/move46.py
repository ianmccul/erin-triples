"""Two ways to miss 38 rows by moving 46 bobs. See move46.md.

A short verification, independent of the comparison of whole families.
Allow every missing list and every bob count when filling the middle.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

from back_calls import WEEKS, OTHER, candidates, omitted
from different_5002 import ALL, ROUNDS, TWO, ordered, ring, text_calling, tsv

HERE = Path(__file__).resolve().parents[1]
CHANGE = str.maketrans('1234567', '1352476')
MIDS = ('M1', 'M2', 'M3')


def sections():
    blocks = (HERE / 'callings' / '5002-46.txt').read_text().strip().split('\n\n')[2:]
    out = {}
    for section in blocks:
        info, *lines = section.splitlines()
        name, n, _, _, k, _ = info.rsplit(maxsplit=5)
        name = name.strip()
        w = ''.join(''.join(lines).split())
        assert set(w) == {'P', 'B'} and len(w) == int(n) and w.count('B') == int(k)
        assert name not in out
        out[name] = w
    assert list(out) == ['A start', 'B start', 'A finish', 'B finish', *MIDS]
    assert list(map(len, out.values())) == [173, 173, 290, 290, 371, 371, 371]
    return out


def pair(middle):
    data = sections()
    return tuple(data[s+' start']+data[middle]+data[s+' finish'] for s in 'AB')


def differences(x, y, letter):
    return [i for i, (a, b) in enumerate(zip(x, y, strict=True), 1) if a == letter != b]


def verify():
    moves = []
    six = set()
    for num, name in enumerate(MIDS):
        x, y = pair(name)
        assert x not in y+y and x[::-1] not in y+y
        rows = []
        for w, m in zip((x, y), (WEEKS, OTHER), strict=True):
            assert w[0] == w[-1] == 'P'
            assert w.count('B') == (420 if num == 0 else 423)
            seq = ring(ordered(w))
            assert seq[0] == seq[-1] == ROUNDS and len(seq) == 5003 and len(set(seq)) == 5002
            assert ALL-set(seq) == omitted(m)
            assert len({r[3:] for r in seq[:-1:6]}) == 834
            rows.append(seq)
            six.add(w)
        p, q = rows
        assert len(set(p) | set(q)) == 5038 and ALL-set(p)-set(q) == TWO
        assert sum(a == b == 'B' for a, b in zip(x, y)) == x.count('B')-46
        assert sum(a == b for a, b in zip(x, y)) == 742
        moves.append((differences(x, y, 'B'), differences(x, y, 'P')))
        assert all(len(t) == 46 for t in moves[-1])
        assert p[1038] == '1327645' and q[1038] == '1536724'
        assert p[3264] == '7231645' and q[3264] == '6351724'
        assert all(p[j].translate(CHANGE) == q[j] for j in range(1038, 3265))
        assert x[172] != y[172] and x[544] != y[544]
    assert len(six | {w[::-1] for w in six}) == 12
    assert moves[0] == moves[1] == moves[2]
    print('Verified all six callings and the common middle in each pair')
    print('Leave out', *moves[0][0])
    print('Add', *moves[0][1])
    return moves[0]


def step(r, call):
    """From one row before a call to the next, six changes."""
    a, b, c, d, e, f, g = r
    return b+d+a+(e+c+f+g if call == 'B' else f+c+g+e)


def reverse(r, call):
    a, b, c, d, e, f, g = r
    return c+a+e+b+(d+f+g if call == 'B' else g+d+f)


def ends(label):
    # Calculate both ends directly, leaving the whole middle blank.
    data = sections()
    a, b = data[label+' start'], data[label+' finish']
    front = [ROUNDS]
    for c in a:
        front.append(step(front[-1], c))
    assert b[-1] == 'P'
    back = [ring('3137')[-1]]
    for c in b[-2::-1]:
        back.append(reverse(back[-1], c))
    back.reverse()
    assert len(front) == 174 and len(back) == 290
    known = {u[3:] for u in front+back}
    assert len(known) == 464
    return front[-1], back[0], known


def reach(s, t, avoid, advance):
    """Reachable rows with the two endpoint labels reserved."""
    seen, todo = set(), [s]
    while todo:
        u = todo.pop()
        if u in seen:
            continue
        seen.add(u)
        if u != t:
            for c in 'PB':
                v = advance(u, c)
                if v == t or v[3:] not in avoid:
                    todo.append(v)
    return seen


def refine(s, t, possible, *, size=372, steps=359):
    """Use the required labels and the single predecessor and successor rules."""
    arcs = {(u, step(u, c)) for u in possible-{t} for c in 'PB' if step(u, c) in possible-{s}}
    while True:
        out, back = defaultdict(set), defaultdict(set)
        for u, v in arcs:
            out[u].add(v)
            back[v].add(u)
        live = (out.keys() & back.keys()) | {s, t}
        assert s in out and t in back
        grouped = defaultdict(set)
        for u in live:
            grouped[u[3:]].add(u)
        assert len(grouped) == size
        trimmed = {(u, v) for u, v in arcs if u in live and v in live}
        if trimmed != arcs:
            arcs = trimmed
            continue
        forced = {next(iter(g)) for g in grouped.values() if len(g) == 1}
        fixed = ({(u, next(iter(out[u]))) for u in forced-{t} if len(out[u]) == 1}
                 | {(next(iter(back[v])), v) for v in forced-{s} if len(back[v]) == 1})
        starts = {u for u, _ in fixed}
        ends_ = {v for _, v in fixed}
        rows = {u[3:]: u for u in starts | ends_}
        assert len(rows) == len(starts | ends_) and len(starts) == len(ends_) == len(fixed)
        keep = fixed | {(u, v) for u, v in arcs if u not in starts and v not in ends_
                        and rows.get(u[3:], u) == u and rows.get(v[3:], v) == v}
        if keep == arcs:
            break
        arcs = keep
    assert len(forced) == len(live) == size and len(fixed) == steps
    assert len(arcs) == 2*(size-1)-steps
    return out


def match(s, t, out, *, switches=4):
    """Group by the front four before a call, then take entire triples."""
    movable = {u for u in out if len(out[u]) == 2}
    groups = sorted({u[:4] for u in movable})
    assert len(movable) == 3*switches and len(groups) == switches
    for q in groups:
        g = sorted(u for u in movable if u.startswith(q))
        assert len(g) == 3
        targets = set.union(*(out[u] for u in g))
        assert len(targets) == 3
        legal = [''.join(b) for b in product('PB', repeat=3)
                 if {step(u, c) for u, c in zip(g, b)} == targets]
        assert legal == ['PPP', 'BBB']
    paths = {}
    for calls in product('PB', repeat=switches):
        use = dict(zip(groups, calls))
        successor = {u: (step(u, use[u[:4]]) if u in movable else next(iter(dest)))
                     for u, dest in out.items()}
        assert set(successor.values()) == (out.keys()-{s}) | {t}
        row, word = s, ''
        while row != t:
            dest = successor[row]
            word += 'P' if step(row, 'P') == dest else 'B'
            assert step(row, word[-1]) == dest and len(word) <= len(out)
            row = dest
        if len(word) == len(out):
            paths[word] = ''.join(calls)
    return groups, paths


def fill(label):
    s, t, known = ends(label)
    options = [q for q in candidates() if not set(q) & known]
    assert len(options) == (12 if label == 'A' else 6)
    result, rejected = [], []
    for lost in options:
        block = known | set(lost)
        allowed = reach(s, t, block, step) & reach(t, s, block, reverse)
        size = len({u[3:] for u in allowed})
        if size < 372:
            rejected.append(size)
        else:
            assert size == 372 and len(allowed) == 604
            result.append((lost, allowed))
    (lost, allowed), = result
    assert lost == (WEEKS if label == 'A' else OTHER)
    print(label, len(options), 'lists at first, rejected with', sorted(rejected), 'labels')
    out = refine(s, t, allowed)
    groups, words = match(s, t, out)
    data = sections()
    assert set(words) == {data[k] for k in MIDS}
    print(label, *groups, 'give', *[words[data[k]] for k in MIDS])
    return out


def check():
    verify()
    # Check both forms of the ordinary step against the actual changes.
    for r in ALL:
        for c, pn in [('P', '731313'), ('B', '531313')]:
            test = ''.join(r[int(x)-1] for x in ring(pn)[-1])
            assert step(r, c) == test and reverse(test, c) == r
    a, b = fill('A'), fill('B')
    assert {r.translate(CHANGE): {z.translate(CHANGE) for z in targets}
            for r, targets in a.items()} == b


def files():
    for key, w in zip('ab', pair('M1')):
        stem = f'5002-420-{key}'
        yield stem+'.txt', text_calling(w, ring(ordered(w))).replace('393 bobs', '420 bobs')
        yield stem+'.tsv', tsv(w)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--show', choices=MIDS)
    args = parser.parse_args()
    check()
    for name, body in files():
        if args.write:
            (HERE / ('callings' if name.endswith('.txt') else 'data') / name).write_text(body)
        else:
            assert (HERE / ('callings' if name.endswith('.txt') else 'data') / name).read_text() == body
    if args.show:
        for w in pair(args.show):
            print(w)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    main()
