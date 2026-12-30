"""How long can we follow Weeks and still save bobs?

Use --database with the binary file from calling_pairs.py --generate.
With no arguments just check the successful callings and printed grids.
See course-prefix.md for which bounds are unconditional.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from sys import byteorder

from course_prefix import examples, prefix, WEEKS, omitted, ALL, BELLS
from different_5002 import ordered, ring, text_calling, tsv

HERE = Path(__file__).resolve().parents[1]
ORIGINAL = examples()['468']
TABLE = Counter(r[:4] for r, _ in prefix(ORIGINAL))
FILES = (414, 417, 423, 456)


def digits(w):
    return sum(1 << j for j, c in enumerate(w) if c == 'B')


def text(x):
    return ''.join('PB'[(x >> i) & 1] for i in range(834))


def courses(w):
    return len({w[i:i+14] for i in range(0, 834, 14)})


def common(a, b):
    return next((i for i in range(834) if a[i] != b[i]), 834)


def read(path):
    ref = digits(ORIGINAL)
    exact = defaultdict(Counter)
    keep = {}
    with path.open('rb') as f:
        while data := f.read(112):
            z = int.from_bytes(data, byteorder)
            assert len(data) == 112 and z < 1 << 834
            diff = z ^ ref
            same = (diff & -diff).bit_length()-1 if diff else 834
            bobs = z.bit_count()
            exact[same][bobs] += 1
            if same > keep.get(bobs, (-1,))[0]:
                keep[bobs] = same, [z]
            elif same == keep[bobs][0]:
                keep[bobs][1].append(z)
    assert sum(v.total() for v in exact.values()) == 2670882
    assert exact[834] == {468: 1}
    return exact, keep


def outputs(path):
    exact, keep = read(path)
    hist = Counter()
    table = ['From\tThrough\tCallings\tMinimum\tAt minimum\tMaximum\tAt maximum']
    best = ['Bobs\tCommon start\tAt minimum\tTypes\tDifferent calling positions\tCalling']
    costs = ['Common start\t'+'\t'.join(map(str, range(393, 475, 3)))]
    top = 500
    for same in sorted(exact, reverse=True):
        hist.update(exact[same])
        bobs = min(hist)
        start = 1+max((n for n in exact if n < same), default=-1)
        table.append('\t'.join(map(str, (start, same, hist.total(), bobs, hist[bobs],
                                         max(hist), hist[max(hist)]))))
        costs.append('\t'.join(map(str, [same]+[hist[b] for b in range(393, 475, 3)])))
        if bobs >= top:
            continue
        top = bobs
        length, choices = keep[bobs]
        assert length == same and len(choices) == hist[bobs]
        score = min((courses(text(z)), (z ^ digits(ORIGINAL)).bit_count(), text(z)) for z in choices)
        best.append('\t'.join(map(str, (bobs, same, len(choices), *score))))
    assert top == 393 and hist[393] == 40
    return {name+'.tsv': '\n'.join(lines)+'\n' for name, lines in (
        ('weeks-choices', table), ('weeks-by-bobs', costs), ('weeks-variants', best))}


def verify(data):
    schedules = {}
    records = data['weeks-choices.tsv'].splitlines()[1:]
    costs = data['weeks-by-bobs.tsv'].splitlines()[1:]
    rows = data['weeks-variants.tsv'].splitlines()[1:]
    previous, last, total = 835, 500, 0
    for line, detail in zip(records, costs, strict=True):
        start, end, n, lo, count, hi, top = map(int, line.split())
        z = list(map(int, detail.split()))
        assert end == previous-1 == z[0] and 0 <= start <= end
        assert len(z) == 29 and sum(z[1:]) == n and n > total
        freq = {b: v for b, v in zip(range(393, 475, 3), z[1:]) if v}
        assert min(freq) == lo and max(freq) == hi and freq[lo] == count and freq[hi] == top
        if lo < last:
            schedules[lo] = (end, count)
            last = lo
        previous, total = start, n
    assert previous == 0 and total == 2670882 and len(schedules) == len(rows) == 15
    printed = {}
    for line in rows:
        *meta, w = line.split()
        b, end, count, typ, diff = map(int, meta)
        assert schedules.pop(b) == (end, count)
        assert len(w) == 834 and w.count('B') == b and w[0] == w[-1] == 'P'
        assert common(w, ORIGINAL) == end and courses(w) == typ
        assert sum(a != z for a, z in zip(w, ORIGINAL)) == diff
        rows_rung = ring(ordered(w))
        assert len(rows_rung) == 5003 and rows_rung[-1] == BELLS
        assert ALL-set(rows_rung) == omitted(WEEKS)
        assert Counter(r[:4] for r, _ in prefix(w)) == TABLE
        if b in FILES:
            stem = '5002-weeks-'+str(b)
            note = f"Keep the first {end} calling positions of Richard Weeks's 468-bob calling."
            proof = text_calling(w, rows_rung).replace('393 bobs', f'{b} bobs')
            printed[stem+'.txt'] = proof.replace('Begin with a plain', note+'\nBegin with a plain')
            printed[stem+'.tsv'] = tsv(w)
            print(b, 'bobs, first', end, 'calling positions,', typ, 'course callings')
    assert not schedules
    return printed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--database', type=Path)
    p.add_argument('--write', action='store_true')
    a = p.parse_args()
    if not __debug__:
        p.error('Use assertions')
    if a.write and not a.database:
        p.error('Regeneration needs --database')
    data = outputs(a.database) if a.database else {
        name+'.tsv': (HERE / 'data' / (name+'.tsv')).read_text() for name in
        ('weeks-choices', 'weeks-by-bobs', 'weeks-variants')}
    data.update(verify(data))
    for name, body in data.items():
        if a.write:
            (HERE / ('callings' if name.endswith('.txt') else 'data') / name).write_text(body)
        assert (HERE / ('callings' if name.endswith('.txt') else 'data') / name).read_text() == body
    print('Verified', len(data), 'files')


if __name__ == '__main__':
    main()
