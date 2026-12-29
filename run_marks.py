"""Parallel driver and coverage check for three_marks.cpp."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from math import comb
from pathlib import Path
from subprocess import run
import argparse
import random
import struct


def tally(lines):
    *lines,end = lines
    flag,*words = end.split()
    assert flag=='summary' and len(words)==12
    rows,weight,skipped,rejected,positions,hits,full,trials,small,nodes,whole=map(int,words[:-1])
    assert skipped+rejected<=rows and full<=rows-skipped-rejected
    assert sum(s.startswith('hit ') for s in lines)==hits
    assert sum(s.startswith('full ') for s in lines)==full
    assert len(lines)==hits+full
    return rows,weight,skipped,positions,hits,full,float(words[-1])


def interval(job):
    args,a,b = job
    name = args.out/f'{a}-{b}.done'
    if name.is_file():
        assert tally(name.read_text().splitlines())[0]==b-a
        return
    print(f'begin {a} {b}',flush=True)
    tmp = name.with_suffix('.part')
    with (args.inputs/'input').open('rb') as f,tmp.open('wb') as out:
        run([args.solver,'test',args.inputs/'tuples',str(a),str(b)],stdin=f,stdout=out,check=True)
    rows,w,s,p,h,t,sec=tally(tmp.read_text().splitlines())
    assert rows==b-a
    tmp.rename(name)
    print(f'end {a} {b} {s} {p} {h} {t} {sec:.2f}',flush=True)


def audit(args,n):
    spans=[]
    for name in args.out.glob('*.done'):
        a,b=map(int,name.stem.split('-'))
        spans.append((a,b,name))
    rows=weight=skipped=positions=hits=full=0
    sec=0
    with (args.inputs/'tuples').open('rb') as f, args.merge.open('w') as stream:
        for a,b,name in sorted(spans):
            assert a==rows and b>a
            lines=name.read_text().splitlines()
            r,w,s,p,h,t,v=tally(lines)
            assert r==b-a
            assert sum(z for i,j,k,z in struct.iter_unpack('<4H',f.read(8*r)))==w
            rows+=r
            weight+=w
            skipped+=s
            positions+=p
            hits+=h
            full+=t
            sec+=v
            for line in lines[:-1]:
                print(line,file=stream)
        assert rows==n and f.read(1)==b''
    with (args.inputs/'sample').open() as f:
        labels=int(f.readline())
    assert weight==comb(labels,3)
    print('Finished',n,weight,skipped,positions,hits,full,round(sec,2))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--solver',type=Path)
    p.add_argument('--merge',type=Path)
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--batch',type=int,default=10000)
    p.add_argument('--slice',type=int,nargs=2,default=(0,1))
    args=p.parse_args()
    n,z=divmod((args.inputs/'tuples').stat().st_size,8)
    assert z==0 and n>0
    if args.merge:
        audit(args,n)
        return
    args.solver=args.solver.resolve(strict=True)
    args.out.mkdir(exist_ok=True)
    a,b=args.slice
    batch=args.batch
    steps=list(range(0,n,batch))
    random.Random(201563).shuffle(steps)
    jobs=[(args,x,min(n,x+batch)) for x in steps[a::b]]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(interval,jobs))
    print('finished',len(jobs),flush=True)


if __name__=='__main__':
    main()
