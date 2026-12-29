"""Turn the sixty supplied kinds of Erin Triples into 34 tables of counts.

Usage and data source in count-patterns.md. Python 3.10+ with assertions.
"""
import argparse
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path

from check_fields import canonical, counts
from check_kinds import SRC, read_kinds

HERE=Path(__file__).resolve().parents[1]
SHA='a02cb86b797d7d812ef5e8d071de24ef354ea8c2035bfa66b022da9b6a13f7bf'


def tables(file):
    assert sha256(file.read_bytes()).hexdigest()==SHA
    kinds=defaultdict(list)
    orders={}
    low={}
    raw={}
    points=sorted(SRC)
    for header,active,base in read_kinds(file):
        k=header[0]
        n=counts(active)
        # Relabel and, optionally, use the opposite end of every six.
        key,h=canonical(active)
        assert sum(key)==sum(n.values())==840 and h>0 and 5040%h==0
        assert len(key)==840 and max(key)<=3
        assert tuple(key.count(i) for i in range(4))==tuple(
            sum(n[p]==i for p in points) for i in range(4))
        raw[k]=n
        kinds[key].append(k)
        assert orders.setdefault(key,h)==h
        low[k]=header[1]
    assert sorted(raw)==list(range(1,61))
    assert len(kinds)==34
    assert {tuple(v) for v in kinds.values() if len(v)>1}=={
        (8,9,21,22),(11,12,*range(39,49)),(23,24),(33,*range(49,60))}
    print('Sizes of the groups',sorted(Counter(map(len,kinds.values())).items()))
    assert len({tuple(x.count(i) for i in range(4)) for x in kinds})==27
    hist=['First kind\tAll kinds sharing this pattern\tZeros\tOnes\tTwos\tThrees\tSymmetries of counts including reverse\tFewest blocks in listed examples']
    for key,v in kinds.items():
        hist.append('\t'.join(map(str,(v[0],' '.join(map(str,v)),
                   *(key.count(i) for i in range(4)),orders[key],min(low[k] for k in v)))))
    # Keep actual names in the first listed example. The 34 columns need
    # not use the same labelling as the callings beginning with rounds.
    cols=[v[0] for v in kinds.values()]
    grid=['First four\t'+'\t'.join(f'Kind {k}' for k in cols)]
    for p in points:
        grid.append(p+'\t'+'\t'.join(str(raw[k][p]) for k in cols))
    print('Number of different tables',len(cols),'different histograms',27)
    print('Kind 6',Counter(raw[6][p] for p in points))
    return {'count-patterns.tsv':hist,'first-four-counts.tsv':grid}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    for file,lines in tables(args.data).items():
        text='\n'.join(lines)+'\n'
        f=HERE / 'data' / file
        if args.write:
            f.write_text(text)
        if f.exists():
            assert f.read_text()==text
            print('Checked',file)


if __name__=='__main__':
    main()
