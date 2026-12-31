"""Can a symmetry of all the starts move a bell with at most twelve pairings?"""
import argparse
import csv
from collections import Counter
from fnmatch import fnmatchcase
from hashlib import sha256
from itertools import combinations
from pathlib import Path

from fewer_pairings import (ALL, DATA, MOVING, NAMES, PAIRINGS, STARTS, act,
                            all_pairs, geometry, normalizer, pairs, problem,
                            rename, repeat, ring)

FILE = DATA/'moving-twelve.tsv'
LABELS = ['Case','Image','Copies','Allowed','Sets','Input SHA256']


def cases():
    bounds = [a for a in combinations(PAIRINGS,12) if all_pairs(a)]
    assert len(bounds)==440
    for tag,g in MOVING.items():
        freq = Counter(min(rename(a,t) for t in normalizer(g)) for a in bounds)
        assert len(freq)=={'2':82,'3a':82,'3b':82,'4':122,'5':114,'7':150}[tag]
        assert sum(freq.values())==440
        for i,(a,m) in enumerate(sorted(freq.items())):
            yield f'{tag}-{i:03d}',g,a,m


def witness():
    starts,ends,extent = set(),set(),[]
    calls = Counter()
    with (DATA/'blocks-16.tsv').open() as f:
        blocks = list(csv.DictReader(f,delimiter='\t'))
    assert len(blocks)==16
    for row in blocks:
        x = row['Start']
        word = row['Word']*int(row['Copies'])
        assert len(word)*6==int(row['Changes']) and set(word)<={'P','B'}
        calls.update(word)
        for c in word:
            six,after = ring(x)
            extent.extend(six)
            starts.add(x)
            ends.add(six[-1])
            x = after[c=='B']
        assert x==row['Start']
    assert sorted(extent)==ALL
    assert calls=={'P':504,'B':336}
    group = {t for t in STARTS if all(act(x,t) in starts for x in sorted(starts))}
    assert len(group)==24 and '2143567' in group
    for rows,target in [(starts,[13]*4+[14]*3),(ends,[14]*4+[15]*3)]:
        freq = [len({pairs(x) for x in rows if x[5]==b}) for b in NAMES]
        assert freq==target
        print('Pairings',*freq)
    assert all(act(x,'2143567') in ends for x in ends)
    full = {pairs(x) for x in STARTS if x[5]=='1'}
    missing = [full-{pairs(x) for x in rows if x[5]=='1'} for rows in (starts,ends)]
    assert missing==[{'26 37 45','27 35 46'},{'25 36 47'}]
    assert sorted(p for s in missing for a in s for p in a.split())==[
        a+b for a in '234' for b in '567']
    print('With the treble in sixths, missing at the start and end',*[sorted(s) for s in missing])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solver',type=Path)
    p.add_argument('--only',nargs='+',help="restrict repetitions, e.g. '3a-*' or 2-015")
    args = p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    if args.only and not args.solver:
        p.error('--only requires --solver')
    geometry()
    witness()
    n = 0
    with FILE.open() as f:
        reader = csv.reader(f,delimiter='\t')
        assert next(reader)==LABELS
        tests = list(reader)
    assert len(tests)==632
    for (k,g,a,m),row in zip(cases(),tests,strict=True):
        data,owner = problem(g,a)
        assert row==[k,g,str(m),','.join(a),'0',sha256(data).hexdigest()]
        if args.solver and (not args.only or any(fnmatchcase(k,r) for r in args.only)):
            print('Repeating',k,flush=True)
            assert repeat(args.solver,g,a,data,owner)==(sha256(b'').hexdigest(),{})
            n+=1
    print('Checked the inputs of all 632 tests and repeated',n,'exclusions.')
    if args.solver:
        assert n,'No tests match --only'


if __name__=='__main__':
    main()
