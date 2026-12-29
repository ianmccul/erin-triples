"""Keep one whole block's set of ordinary starts.
Use --input for held_starts.cpp. With logs, verify coverage of the search
and recheck every returned set. See three-join.md.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from both_ways import joint_table
from course_prefix import BELLS, HERE, LISTS, ROWS, examples, prefix, step, target
from near_count_check import selected
from three_join import canonical, splits


def sample(length):
    path = HERE / 'data' / 'three-join.results'
    for line in path.read_text().splitlines():
        tag, *v = line.split()
        if tag == 'checked' or int(v[0]) != length:
            continue
        if length == 1080:
            if tag != 'minimum':
                continue
        elif tag != 'join' or int(v[1])*6 >= length:
            continue
        parts, = splits(v[-1], length)
        _, q, x, y, z, rows = parts
        if length not in (828, 1260):
            w = (examples()['393'] if length == 1080 else
                 dict(s.split() for s in (HERE / 'callings' / 'source-joins.txt').read_text().splitlines())['1243'])
            other, = splits(w, length)
            assert canonical(other[3]) == canonical(y)
        assert len(rows) == len({r[3:] for r in rows}) == length//6
        return rows
    raise ValueError(length)


def emit(path, rows):
    with path.open('w') as f:
        print(len(rows), *rows, file=f)
        for m in LISTS:
            print(*m, file=f)


def reference():
    ans = {}
    for i, line in enumerate((HERE / 'data' / 'near-counts.txt').read_text().splitlines(), 1):
        if line.startswith('5002 '):
            _, *v = line.split()
            m = tuple(v[:6])
            starts = selected(m, list(map(int, v[6:])))
            key = LISTS.index(m), tuple(sorted(joint_table(starts).items()))
            assert key not in ans
            ans[key] = i
    assert len(ans) == 156
    for d, num in ((1, 336), (-1, 248)):
        w = examples()['393'][::d]
        s = set(dict(prefix(w)))
        m = tuple(sorted({r[3:] for r in ROWS}-{r[3:] for r in s}))
        assert ans[LISTS.index(m), tuple(sorted(joint_table(s).items()))] == num
    return ans


def audit(length, rows, paths, fixed_names=False):
    limit = 1 if fixed_names else 2520
    catalogue = reference()
    names = sorted({r[3:] for r in ROWS})
    bit = {s: 1 << k for k, s in enumerate(names)}
    omit = [sum(bit[s] for s in m)+bit['4567'] for m in LISTS]
    images = []
    for g in ROWS:
        tr = str.maketrans(BELLS, g)
        images.append(sum(bit[r[3:].translate(tr)] for r in rows))

    counts = Counter()
    answers = defaultdict(set)
    per_table = defaultdict(set)
    checked = {}
    totals = [0]*4
    for p in paths:
        in_file = Counter()
        for line in p.read_text().splitlines():
            if line.startswith('rows '):
                _, v, word = line.split()
                j, k = divmod(int(v), 2520)
                assert len(word) == 2520 and set(word) <= set('01')
                assert word not in answers[j, k]
                answers[j, k].add(word)
                starts = {r for r, b in zip(ROWS, word, strict=True) if b == '1'}
                tr = str.maketrans(BELLS, ROWS[k])
                assert all(r.translate(tr) in starts for r in rows)
                assert len(starts) == len({r[3:] for r in starts}) == 834 and BELLS in starts
                assert {r[3:] for r in starts}.isdisjoint(LISTS[j])
                table = joint_table(starts)
                for r in starts:
                    if table[r[:4]] == 1:
                        assert any(target(step(r, c)) in starts for c in 'PB')
                item = catalogue[j, tuple(sorted(table.items()))]
                counts[j, item] += 1
                per_table[item].add(word)
                in_file[j, k] += 1
            else:
                tag, *fields = line.split()
                assert tag == 'tested'
                j, a, b, good, nodes, probes, hits = map(int, fields)
                assert 0 <= a < b <= limit and 0 <= j < 184
                assert (j, a) not in checked and nodes >= hits >= 0 and probes >= 0
                assert sum(not (images[k] & omit[j]) for k in range(a, b)) == good
                assert sum(in_file.pop((j, k), 0) for k in range(a, b)) == hits
                checked[j, a] = b, line
                totals = [x+y for x, y in zip(totals, (good, nodes, probes, hits))]
        assert not in_file

    digest = sha256()
    for j in range(184):
        k = 0
        while k < limit:
            k, line = checked.pop((j, k))
            digest.update((line+'\n').encode())
    assert not checked
    for j, k in sorted(answers):
        for word in sorted(answers[j, k]):
            digest.update(f'{j} {k} {word}\n'.encode())
    print('Length, placements, total hits, valid tests, nodes, probes, hits')
    print(length, len(answers), sum(counts.values()), *totals)
    print('By omission and table', sorted(counts.items()))
    print('Distinct by table', sorted((k, len(v)) for k, v in per_table.items()))
    print('Ordered digest', digest.hexdigest())
    assert sum(counts.values()) == totals[3]
    if fixed_names:
        assert 336 in per_table
        if length == 828:
            assert counts == {(176, 336): 128}
    else:
        assert {248, 336} <= per_table.keys()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('length', type=int, choices=(828, 1080, 1260, 1692))
    parser.add_argument('--input', type=Path)
    parser.add_argument('--fixed-names', action='store_true', help='audit just renaming 0 (the identity)')
    parser.add_argument('logs', type=Path, nargs='*')
    args = parser.parse_args()
    keep = sample(args.length)
    if args.input:
        emit(args.input, keep)
    if args.logs:
        audit(args.length, keep, args.logs, args.fixed_names)
    if not args.input and not args.logs:
        parser.error('Give --input or one or more logs')
