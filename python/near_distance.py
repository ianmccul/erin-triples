"""Small changes in joint parities at 5,010, 5,004 and 5,002.

Use near_distance.cpp with assertions enabled. See near-distance.md.
No census file is needed for the comparisons with Weeks or the binary minima.
"""
import argparse
from collections import Counter
from operator import itemgetter
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

from boundary_space import basis, combine
from check_balances import FACES, ROW, balances
from check_kinds import NEXT, SWAP
from check_parity import ACTIVE, INDEX, JOINT, NEUTRAL, ONES, TRIPLES, binary
from check_parts import BELLS, EVEN
from mix_parities import BASIC, SLOTS, write_header
from near_count_check import read, verify
from near_extent import omissions, representatives, reverse_short, short_cases, triple
from near_parity import COL, FULL, SLOT, eliminate, solve, syndrome, weeks_data

WEEKS = 1   # Internal code for comparison with Weeks at 5,002.


def instances():
    for k in (5, 6):
        for m, _ in representatives(omissions(k, 0)):
            yield m, 5040-6*k, syndrome(m, None) ^ FULL
    for m in short_cases():
        if m < reverse_short(m):
            yield m, 5002, syndrome(m) ^ FULL
    original = syndrome(weeks_data()[0])
    for m in short_cases():
        yield m, WEEKS, syndrome(m) ^ original


def differences(word):
    return [binary(x) for x in balances([(word >> i) & 1 for i in range(24)])]


def local_check(tab):
    """Check the local description against the 770 equations themselves."""
    corners = [a for i, a in enumerate(BASIC) if i % 11 < 8]
    colours = [a for i, a in enumerate(BASIC) if i % 11 >= 8]
    rows = [[0]*6 for _ in TRIPLES]
    assert len(set(tab)) == len(tab) == 1024 and sorted(tab)[0] == 0
    assert min(x.bit_count() for x in tab if x) == 4
    for i, faces in enumerate(FACES):
        start = 24*i
        mask = ((1 << 24)-1) << start
        group = [row >> start for row in corners if row & mask]
        assert len(group) == 16 and all(x < (1 << 24) for x in group)
        assert len(basis(group)) == 24-10
        assert all((x & y).bit_count() % 2 == 0 for x in tab for y in group)
        for j in range(24):
            for t, value in zip(faces, differences(1 << j)):
                for k in range(6):
                    if (value >> k) & 1:
                        rows[TRIPLES.index(t)][k] ^= 1 << (start+j)
    assert sorted(sum(rows, [])) == sorted(colours)


def parameters(f, cases):
    tab = [0]+NEUTRAL+[x for words in ACTIVE.values() for x in words]
    local_check(tab)
    pivots, null = eliminate(ONES)
    assert len(null) == 231
    for faces in FACES:
        print(*(TRIPLES.index(t) for t in faces), file=f)
    for j in range(24):
        print(*differences(1 << j), file=f)
    for x in tab:
        print(x, file=f)
    print(len(cases), file=f)
    for k, (_, length, target) in enumerate(cases):
        v = solve(pivots, target)
        assert v is not None and combine(v, COL) == target
        chunks = [(v >> (24*i)) & 0xffffff for i in range(35)]
        offsets = [min(q ^ x for x in tab) for q in chunks]
        needed = [0]*35
        for faces, word in zip(FACES, chunks):
            for t, x in zip(faces, differences(word)):
                needed[TRIPLES.index(t)] ^= x
        print(k, length, *offsets, *needed, file=f)


def references(data):
    from parity_symmetry import labelled
    examples = labelled(data)
    ordinary = set(examples)
    swap = itemgetter(*(INDEX[q.translate(SWAP)] for q in JOINT))
    mirrors = {bytes(swap(y)) for y in ordinary}-ordinary
    assert (len(ordinary), len(mirrors)) == (8301, 7002)
    # The extra odd labellings need only satisfy the same parity equations.
    items = [bytes([1])*840]+sorted(ordinary)+sorted(mirrors)
    assert all(combine(binary(v), COL) == FULL for v in items)
    return items, [None]+[examples[y][0] for y in sorted(ordinary)]+[None]*len(mirrors)


def header(f, refs, cases):
    write_header(f)
    for row in SLOTS:
        print(*(INDEX[q] for q in row), file=f)
    print(len(refs), file=f)
    for v in refs:
        print(v.translate(bytes.maketrans(b'\0\1', b'01')).decode(), file=f)
    print(len(cases), file=f)
    c, j = ROW[BELLS]
    special = [c, j//3, j%3, ROW['3124567'][1] % 3]
    for k, (m, length, _) in enumerate(cases):
        omitted = [v for s in m for v in SLOT[s]]
        short = length in (WEEKS, 5002)
        print(k, length, len(m), *omitted, *(special if short else [-1]*4), file=f)
    print(''.join(str(a % 2) for a in weeks_data()[1]), file=f)


def attributes(m):
    arrows = {d: (e, f+g) for d, e, f, g in m}
    t, = set(BELLS)-set(arrows)
    tau = {d: fg.replace(t, '') for d, (e, fg) in arrows.items()}
    u = tau['2']
    v = tau[u]
    k = tau[v]
    pi = ''.join(arrows[d][0] for d in '13'+k).replace(u, 'u')
    sign = {d: fg[-1] == t for d, (e, fg) in arrows.items()}
    epsilon = ('123'+t+u+v+k in EVEN) == sign['2']
    return pi, ('same' if sign['1'] == sign['2'] else 'opposite'), '+' if epsilon else '-'


def repair(m):
    """Match the deficient corners with one name apiece, if possible."""
    assert len({triple(s[1:]) for s in m}) == len(m)
    delta = 0
    incoming, outgoing = {}, {}
    for s in m:
        d, e, f, g = s
        t, = (z for z in m if triple(z[1:]) == triple(d+f+g))
        if t[0] == e:
            return None
        r, = (x for x in EVEN if x[3:] == s and x[1] == t[0])
        q = NEXT[r][0][:4]
        a, = (x for x in EVEN if x[3:] == t and x[:4] == q)
        outgoing[s] = r[:3]
        incoming[t] = a[:3]
        delta ^= 1 << INDEX[q]
    assert delta.bit_count() == len(m)
    if combine(delta, COL) != syndrome(m) ^ FULL:
        return None
    assert [(incoming[s], outgoing[s]) for s in m if incoming[s] != outgoing[s]] == [('312', '123')]
    return delta


def report_minima(results, cases):
    expected = [(31, 12), (33, 3), (5, 1), (25, 2), (36, 8), (6, 1)]
    detail = Counter()
    for k, (m, length, _) in enumerate(cases[:98]):
        w = min(results[k])
        first = w, results[k][w]
        if length != 5002:
            print(length, *m, *first)
            assert first == expected[k]
        else:
            for name in m, reverse_short(m):
                a = attributes(name)
                cheap = a == ('u13', 'opposite', '-')
                assert (repair(name) is not None) == cheap == (first == (6, 1))
                if cheap:
                    assert sorted(results[k])[1] == 20
                detail[a, first] += 1
    for (attr, first), count in sorted(detail.items()):
        print(5002, *attr, *first, count)
    assert len(detail) == 8 and sum(detail.values()) == 184


def reverse(m, n):
    tr = str.maketrans(BELLS, '3215476')
    opposite = bytes(n[INDEX[(b+a+d+c).translate(tr)]] for a, b, c, d in JOINT)
    return 5002, reverse_short(m), opposite


def check_hit(case, weight, ref, code, refs, counts):
    m, length, target = case
    if length == WEEKS:
        assert ref == -1
        holes, n = weeks_data()
        assert verify(5002, m, code) == n and weight == 0 and m == holes
        return {(5002, m, n)}
    from near_mixtures import BASE, SHORT, WHOLE, normalize, recover
    h = BASE+SHORT.index(m) if length == 5002 else WHOLE.index(m)
    n = recover(h, code)
    assert 0 <= ref < len(refs)
    delta = binary(n) ^ binary(refs[ref])
    assert delta.bit_count() == weight and combine(delta, COL) == target
    if weight == len(m):
        full = counts[ref]
        assert full is not None and all(y <= x <= y+1 for x, y in zip(full, n))
    answers = {normalize(h, n)}
    if length == 5002:
        answers.add(reverse(m, n))
    return answers


def check(lines, cases, first, last, radius, refs, counts, test):
    found, totals, hits, hist = set(), Counter(), Counter(), {}
    i = first
    seen = set()
    for line in lines:
        label, key, *tail = line.split()
        assert int(key) == i and i <= last
        length = cases[i][1]
        if label == 'hit':
            w, j, *code = map(int, tail)
            assert test and w <= radius and (w, j, *code) not in seen
            seen.add((w, j, *code))
            hits[length, w] += 1
            found.update(check_hit(cases[i], w, j, code, refs, counts))
            continue
        assert label == 'complete' and int(tail[0]) == length
        total, filtered, nodes, raw, leaves = map(int, tail[4:9])
        assert raw == len(seen) and 0 <= filtered <= total
        dist = {int(s): int(n) for s, n in (entry.split(':') for entry in tail[9:])}
        hist[i] = dist
        assert all(w <= radius and w % 2 == (length == 5010) for w in dist)
        masks = sum(dist.values())
        assert total == masks * (len(refs) or 1) * test
        totals.update(masks=masks, tests=total, passed=filtered, nodes=nodes, hits=raw)
        print('case', i, 'masks', masks, 'tests', total, 'hits', raw, flush=True)
        i += 1
        seen.clear()
    assert i == last+1 and not seen
    print('Totals', dict(totals))
    if not test:
        if first == 0 and last == 97 and radius >= 38:
            report_minima(hist, cases)
        return
    print('Raw matches by length code and distance', dict(hits))
    if first == 98 and last == 281:
        assert len(found) == totals['hits'] == 1
        if radius == 46:
            assert totals['masks'] == 2063074
        if radius == 52:
            assert hits == {(1, 0): 1} and all(hist.values())
            assert totals['masks'] == 27708187
            assert sum(hist[274].values()) == 11876474 and hist[274][0] == 1
            assert [sum(row.get(w, 0) for row in hist.values()) for w in (48, 50, 52)] == [
                6216850, 5044253, 14384010]
    if first == 0 and last == 97 and radius >= 6:
        if radius == 36:
            assert totals['masks'] == 72375 and totals['tests'] == 1107627000
        assert hits == {(5010, 5): 757, (5004, 6): 70, (5002, 6): 78}
        known = read((Path(__file__).resolve().parents[1] / 'data' / 'near-counts.txt'))
        assert len(found) == 361 and found == known
        print('Confirmed', len(found), 'distinct combinations in near-counts.txt')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('solver')
    p.add_argument('mode', choices=['minima', 'weeks', 'full'])
    p.add_argument('--data', type=Path, help='kinds60.txt, for full mode')
    p.add_argument('--radius', type=int)
    p.add_argument('--range', nargs=2, metavar=('FIRST', 'LAST'), type=int)
    args = p.parse_args()
    cases = list(instances())
    assert Counter(l for _, l, _ in cases) == {5010: 4, 5004: 2, 5002: 92, WEEKS: 184}
    test = args.mode != 'minima'
    a, b = (98, 281) if args.mode == 'weeks' else (0, 97)
    first, last = args.range or (a, b)
    assert a <= first <= last <= b
    radius = args.radius
    if radius is None:
        radius = {'minima': 38, 'weeks': 52, 'full': 6}[args.mode]
    assert 0 <= radius <= 80
    if args.mode == 'full' and not args.data:
        p.error('full requires --data kinds60.txt')
    refs, counts = references(args.data) if args.mode == 'full' else ([], [])
    with TemporaryFile(mode='w+') as f:
        if test:
            header(f, refs, cases)
        parameters(f, cases)
        f.seek(0)
        args = [args.solver, str(radius), str(first), str(last), '--test' if test else '--counts']
        with Popen(args, stdin=f, stdout=PIPE, text=True) as proc:
            check(proc.stdout, cases, first, last, radius, refs, counts, test)
            assert proc.wait() == 0


if __name__ == '__main__':
    main()
