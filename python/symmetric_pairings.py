"""Five or the other ten when the 840 starts have an even symmetry.

Use Python 3.10+ without -O. Supply --solver for a new search. None
of the three complementary tens needs to be searched for this result.
"""
import argparse
import csv
from fnmatch import fnmatchcase
from hashlib import sha256
from pathlib import Path

from fewer_pairings import (DATA, PAIRINGS, all_pairs, expected, fixed_cases,
                            geometry, moving, problem, repeat)
from low_counts import solutions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cap', type=int, choices=[9,10], default=10)
    p.add_argument('--solver', type=Path, help='compiled start_symmetry.cpp')
    p.add_argument('--only', nargs='+', help="search labels to repeat, e.g. 'M2-*' or 9-2-04")
    a = p.parse_args()
    if not __debug__:
        p.error('Use Python with assertions enabled')
    if a.only and not a.solver:
        p.error('--only needs --solver')
    def asked(key):
        return a.solver and (not a.only or any(fnmatchcase(key, v) for v in a.only))
    geometry()
    confirmed = solutions(9)
    seen, ran = set(), set()
    with (DATA/'symmetric-pairings.tsv').open() as f:
        table = list(csv.DictReader(f, delimiter='\t'))
    byname = {row['Case']:row for row in table}
    assert len(byname) == len(table)
    complements = []
    for key,g,allowed,m in fixed_cases(a.cap):
        if len(allowed)==10 and all_pairs(set(PAIRINGS)-set(allowed)):
            complements.append(key)
            continue
        data,owner = problem(g,allowed)
        problem_hash = sha256(data).hexdigest()
        row = byname[key]
        assert row['Image'] == g and int(row['Copies']) == m
        assert row['Allowed'] == ','.join(allowed)
        assert row['Input SHA256'] == problem_hash
        digest,names = expected(confirmed,g,allowed)
        assert all(len(label.split(','))==5 for label in names)
        assert int(row['Sets']) == sum(names.values()) and int(row['Lists']) == len(names)
        assert row['Output SHA256'] == digest
        if asked(key) and problem_hash not in ran:
            print('Repeating', key, flush=True)
            assert repeat(a.solver, g, allowed, data, owner) == (digest,names)
            ran.add(problem_hash)
        seen.add(problem_hash)
    print('Fixed bell, distinct tests', len(seen))
    assert len(seen) == (32 if a.cap == 10 else 18)
    assert complements == (['10-2-08','10-3-02','10-5-01'] if a.cap==10 else [])
    with (DATA/'moving-bell.tsv').open() as f:
        records = list(csv.DictReader(f, delimiter='\t'))
    assert len(records) == 2838
    checked = 0
    for (key,g,allowed,m), row in zip(moving(), records, strict=True):
        data,owner = problem(g,allowed)
        assert row['Case'] == key and row['Image'] == g and int(row['Copies']) == m
        assert row['Allowed'] == ','.join(allowed)
        problem_hash = sha256(data).hexdigest()
        assert row['Input SHA256'] == problem_hash and row['Sets'] == '0'
        if asked(key):
            if key.endswith('-000'):
                print('Repeating from',key,flush=True)
            assert repeat(a.solver,g,allowed,data,owner) == (sha256(b'').hexdigest(),{})
            ran.add(problem_hash)
        checked += 1
    print('Moving bell, tests', checked)
    if a.solver:
        assert ran, 'No matching tests for --only'
        print('Repeated', len(ran), 'distinct inputs')
    else:
        print('Checked the five-pairing examples and search records. Supply --solver to repeat the exclusions.')
    print('All checks passed')


if __name__ == '__main__':
    main()
