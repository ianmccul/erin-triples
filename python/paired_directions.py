"""Check 2^30 paired decisions in Erin Triples. Python 3.10+, standard library."""
import argparse
import lzma
from collections import Counter
from hashlib import sha256
from pathlib import Path
from subprocess import run

from combined_marks import (BITS, COMMON, DATA, GROUP, OPTIONS, ORDER, OWNER,
                            RULES, positive, rows)

DIGEST = '2a4cd23d3986844784699fff4aa328c8663e6639d6ce2748f906578bdfe9398c'


def burnside():
    counts = Counter()
    for _, g in GROUP:
        todo = set(range(30))
        cycles = 0
        while todo:
            x = min(todo)
            while x in todo:
                todo.remove(x)
                x = g[x].bit_length()-1
            cycles += 1
        counts[cycles] += 1
    assert counts == {30: 1, 16: 15, 10: 20, 6: 24}
    assert sum(n*(1 << c) for c, n in counts.items()) == 60*17912448


def rule(t, good):
    return ' '.join(map(str, [len(t), sum(1 << m for m in good), *[OWNER[x] for x in t]]))


def filter_input():
    # Back fours first, then joints. The indices of the three possible
    # turns of a six are consecutive. Each decision has two back fours.
    for i, (t, good) in enumerate(RULES[:840]):
        assert [OWNER[x] for x in t] == list(range(3*i, 3*i+3)) and good == (1, 2, 4)
    text = [rule(t, good) for t, good in RULES]
    text.append(' '.join(map(str, sorted(OWNER[x] for x in COMMON))))
    for q in ORDER:
        assert len(OPTIONS[q]) == 2
        for no, yes, _ in OPTIONS[q]:
            text.append(f'{OWNER[no]} {OWNER[yes]}')
    assert len({x[3:] for x in COMMON} | {x[3:] for v in OPTIONS.values() for x, y, _ in v}) == 120
    return ('\n'.join(text)+'\n').encode()


def compress(raw):
    assert sha256(raw).hexdigest() == DIGEST
    candidates = set(map(int, raw.splitlines()))
    assert len(candidates) == raw.count(b'\n') == 1483928
    assert min(candidates) >= 0 and max(candidates) < 1 << 30
    # Precompute each relabelling on chunks of ten bits for speed.
    maps = []
    for _, g in GROUP:
        maps.append([[sum(g[j+i] for i in range(10) if m >> i & 1)
                      for m in range(1024)] for j in (0, 10, 20)])
    reps = {}
    for z in sorted(candidates):
        if z not in candidates:
            continue
        i, j, k = z & 1023, z >> 10 & 1023, z >> 20
        orbit = {a[i] | b[j] | c[k] for a, b, c in maps}
        assert min(orbit) == z and orbit <= candidates
        candidates.difference_update(orbit)
        reps[z] = len(orbit)
    assert not candidates
    return reps


def stored():
    with lzma.open(DATA/'paired-directions.tsv.xz', 'rt') as f:
        assert next(f).strip() == 'Mask\tImages'
        reps = {}
        for line in f:
            z, n = line.split()
            key = int(z, 16)
            assert key not in reps and 0 <= key < 1 << 30
            reps[key] = int(n)
    return reps


def search(exe, cases):
    # One task per representative. In the second program all 120
    # positive literals of that representative are given at once.
    # Its only other input consists of the 840 joint rules.
    text = ['840 840 0', '']
    text.extend(rule(t, good) for t, good in RULES[840:])
    for z in cases:
        task = sorted(OWNER[x] for x in rows(z))
        text.append('1 120 '+' '.join(map(str, task)))
    p = run([str(exe.resolve())], input=('\n'.join(text)+'\n').encode(),
            capture_output=True, check=True)
    nodes, solutions, subtasks = map(int, p.stderr.split())
    assert nodes >= len(cases) and solutions == subtasks == 0 and not p.stdout
    print(f'No further completions in {nodes:,} nodes for {len(cases):,} representatives.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--filter', type=Path, help='recreate the entire list of locally consistent masks')
    p.add_argument('--solver', type=Path, help='test all remaining representatives for completion')
    a = p.parse_args()
    if not __debug__:
        p.error('Use Python with assertions enabled')
    burnside()
    reps = stored()
    assert len(reps) == 25193 and sum(reps.values()) == 1483928
    assert Counter(reps.values()) == {1: 1, 5: 2, 6: 2, 10: 21, 15: 17, 20: 36, 30: 804, 60: 24310}
    if a.filter:
        r = run([str(a.filter.resolve())], input=filter_input(), capture_output=True, check=True)
        assert list(map(int, r.stderr.split())) == [1 << 30, 1483928]
        assert compress(r.stdout) == reps
        print('All 1,073,741,824 lists accounted for. The 1,483,928 survivors have 25,193 classes.')
    else:
        print('Using the saved representatives. Supply --filter to repeat the first stage.')
    valid = positive()
    known = set()
    for z in BITS:
        orbit = {sum(k for i, k in enumerate(g) if z >> i & 1) for _, g in GROUP}
        assert reps[min(orbit)] == len(orbit) and orbit <= set(BITS)
        assert frozenset(rows(z)) in valid
        known.add(min(orbit))
    assert len(known) == 2 and sum(reps[z] for z in known) == 11
    print('Complete blocks checked for eleven lists in two classes.')
    if a.solver:
        search(a.solver, sorted(set(reps) - known))
    else:
        print('Use --solver to test the other 25,191 classes. Their exclusion has not been repeated.')


if __name__ == '__main__':
    main()
