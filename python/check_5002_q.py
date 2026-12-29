"""Compare fully bobbed Q-sets in the round 5,002s in the Weeks family.

Use only the 468, 393 and 462 in this folder and the fixed-count check.
The separate open extent calculation is in check_394.py.
"""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
from tempfile import TemporaryFile

from check_393 import read_table, weeks
from check_parts import BELLS, ring
from count_5002 import emit


def counts(name,w):
    assert len(w)==834 and w.count("B")==name
    rows=list(ring(BELLS,''.join(("7" if c=='P' else "5")+"31313" for c in w)[:-2]))
    assert rows[0]==rows[-1] and len(rows)==5003 and len(set(rows))==5002
    by=Counter(r[:4] for r,c in zip(rows[:-1:6],w,strict=True) if c=='B')
    print(name,'bobs, fully bobbed Q-sets',sum(t==3 for t in by.values()))
    return sum(t==3 for t in by.values()),Counter(r[:4] for r in rows[1::6]),set(rows)


def check():
    short=(Path(__file__).resolve().parents[1] / 'callings' / '5002-sources-462.txt').read_text()
    word=''.join(line.split()[2] for line in short.splitlines()[-60:])
    q,pattern,rows=counts(468,weeks()[0])
    assert q==17
    for n,w,k in [(393,read_table()[0],10),(462,word,19)]:
        assert counts(n,w)==(k,pattern,rows)


def recount(program,output):
    with TemporaryFile(mode='w+') as stream:
        emit(stream)
        stream.seek(0)
        p=subprocess.run([program.resolve(strict=True),'--qsets'],stdin=stream,
                         text=True,stdout=subprocess.PIPE,check=True)
    freq=Counter()
    for line in p.stdout.splitlines():
        b,q,n=map(int,line.split())
        assert (b,q) not in freq and n>0 and 10<=q<=20
        assert (b-3*q-363) in range(0,55,6)
        freq[b,q]=n
    bob_values=sorted({b for b,q in freq})
    qs=sorted({q for b,q in freq})
    assert bob_values==list(range(393,475,3)) and sum(freq.values())==2670882
    rows=[['Bobs','All']+[f'Q={q}' for q in qs]]
    for b in bob_values:
        values=[freq[b,q] for q in qs]
        rows.append([b,sum(values),*values])
    totals=list(map(sum,list(zip(*rows[1:]))[1:]))
    rows.append(['Total',*totals])
    print('Callings',totals[0],'by fully bobbed Q-sets',list(zip(qs,totals[1:])))
    bobs=sum(b*n for (b,q),n in freq.items())
    full=sum(3*q*n for (b,q),n in freq.items())
    print('Of',bobs,'bobs,',full,'in full Q-sets',f'{100*full/bobs:.6f}%')
    if output:
        output.write_text(''.join('\t'.join(map(str,row))+'\n' for row in rows))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solver',type=Path)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    check()
    if args.solver:
        recount(args.solver,args.output)
