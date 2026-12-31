"""Generate the 27,292 different cyclic 251-bob words, identifying reversals.

Instead of contracting sets, try the switches on the actual blocks.
Each line gives the first word in alphabetical order across all cuts in
both directions. Use --output with a new filename to retain all the words.
"""
import argparse
import csv
import lzma
from hashlib import sha256
from pathlib import Path

from other_ten_blocks import (BOBBED, NEXT, RIM, WORDS, base, build, change,
                              chosen, circuits, extra_thirties, word)


def words():
    yes,_,_,_,bits = build(7)
    initial,triples = base(chosen(yes,bits,RIM))
    extra = extra_thirties(initial,triples)['1264573']
    assert extra=={'2415','4526'} and extra<=set(BOBBED)
    current = change(initial,triples,extra)
    blocks = circuits(current)
    assert len(blocks)==46
    remaining = sorted(set(triples)-extra)
    exits = {x for q in remaining for x in triples[q]}
    separate = [b for b in blocks if exits.isdisjoint(b)]
    assert len(separate)==25
    rows = {x for b in blocks if not exits.isdisjoint(b) for x in b}
    assert len(rows)==615 and '1234756' in rows
    work = {x:current[x] for x in rows}

    def visit(options,n):
        cc = circuits(work)
        assert len(cc)==21-2*n and sum(map(len,cc))==615
        if len(cc)==1:
            w = word(cc[0],work)
            assert len(w)==615 and w.count('B')==251
            yield w
            return
        owner = {a:i for i,b in enumerate(cc) for a in b}
        good = [q for q in options if len({owner[a] for a in triples[q]})==3]
        # Any successful choice has to use a Q-set touching the
        # shortest block. Branch according to the first one it uses.
        j = min(range(len(cc)),key=lambda i:len(cc[i]))
        for q in good.copy():
            src = triples[q]
            if not any(owner[x]==j for x in src):
                continue
            good.remove(q)
            for x in src:
                work[x] = NEXT[x][1]
            yield from visit(good,n+1)
            for x in src:
                work[x] = NEXT[x][0]

    yield from visit(remaining,0)


def rotation(w):
    # Only rotations beginning with a longest run of bobs can be first.
    doubled = w+w
    a = 1
    while 'B'*(a+1) in doubled:
        a += 1
    pattern = 'B'*a
    matches = []
    i = doubled.find(pattern)
    while 0<=i<len(w):
        matches.append(doubled[i:i+len(w)])
        i = doubled.find(pattern,i+1)
    return min(matches)


def ring_all(lines):
    # A six contains precisely the same six rows for any turn of its
    # start, and different ordered back fours give disjoint sets of six.
    tails = sorted({x[3:] for x in NEXT})
    label = {x:i for i,x in enumerate(sorted(NEXT))}
    assert label['1234567']==0
    suffix = [tails.index(x[3:]) for x in sorted(NEXT)]
    move = [tuple(label[y] for y in NEXT[x]) for x in sorted(NEXT)]
    for line in lines:
        seen = bytearray(840)
        x = 0
        for c in line:
            i = suffix[x]
            assert not seen[i]
            seen[i] = 1
            x = move[x][c=='B']
        assert x==0 and seen.count(1)==615


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,help='a new text file to write')
    args = p.parse_args()
    if not __debug__:
        p.error('Enable assertions')
    seen = set()
    for w in words():
        assert (w+w).find(w,1)==len(w)
        a,b = rotation(w),rotation(w[::-1])
        assert a!=b
        s = min(a,b)
        assert s not in seen
        seen.add(s)
    assert len(seen)==27292
    with WORDS.open() as f:
        sample = next(csv.DictReader(f,delimiter='\t'))['Calls']
    assert min(rotation(sample),rotation(sample[::-1])) in seen
    raw = ''.join(w+'\n' for w in sorted(seen)).encode('ascii')
    assert raw==lzma.decompress((WORDS.parent/'3690-251.txt.xz').read_bytes())
    ring_all(seen)
    print(len(seen),'cyclic words, identifying reversals, SHA256',sha256(raw).hexdigest())
    if args.output:
        with args.output.open('xb') as f:
            f.write(raw)


if __name__=='__main__':
    main()
