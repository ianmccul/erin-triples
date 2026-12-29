"""Run, audit and merge the ranges for five_sections.cpp. See five-cycle.md."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
from subprocess import run
from time import monotonic

SIZE = 1 << 30


def gray_index(y):
    x = 0
    while y:
        x ^= y
        y >>= 1
    return x


def read(path):
    lines = path.read_text().splitlines()
    tag,a,b,reps,raw,count,nodes,elapsed = lines.pop().split()
    a,b,reps,raw,count,nodes = map(int,(a,b,reps,raw,count,nodes))
    assert tag=='done' and 0<=a<b<=SIZE and 0<=count<=reps<=b-a
    assert reps<=raw<=4*reps and nodes>=reps and count==len(lines)
    keys=[]
    for line in lines:
        op,x=line.split()
        assert op=='ok'
        keys.append(int(x))
    assert all(0<=x<SIZE for x in keys)
    indices = [gray_index(x) for x in keys]
    assert all(a<=i<b for i in indices) and indices==sorted(set(indices))
    return a,b,reps,raw,nodes,keys,float(elapsed)


def collect(folder,output):
    d=sorted(read(p) for p in folder.glob('*.done'))
    end=reduced=total=nn=0
    hits=[]
    for a,b,n,r,c,k,t in d:
        assert a==end
        end=b
        reduced+=n
        total+=r
        nn+=c
        hits+=k
    assert end==total==SIZE
    print('Ranges',len(d),'representatives',reduced,'total',total,
          'nodes',nn,'passes',len(hits))
    output.write_text(''.join(f'{x}\n' for x in sorted(hits)))
    print('SHA256',sha256(output.read_bytes()).hexdigest())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('--solver',type=Path)
    p.add_argument('--merge',type=Path)
    p.add_argument('--power',type=int,default=18)
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--slice',nargs=2,type=int,default=[0,1])
    p.add_argument('--probes',type=int,default=4096)
    args=p.parse_args()
    if args.merge:
        collect(args.folder,args.merge)
        return
    solver=args.solver.resolve(strict=True)
    args.folder.mkdir(exist_ok=True)
    assert 0<=args.power<=30
    step=1<<args.power
    tasks=list(range(0,SIZE,step))
    Random(32224).shuffle(tasks)
    i,n=args.slice
    assert 0<=i<n

    def work(a):
        path=args.folder/f'{a}.done'
        b=a+step
        if path.exists():
            assert read(path)[:2]==(a,b)
            return
        print('begin',a,b,flush=True)
        temp=path.with_suffix('.part')
        with args.data.open('rb') as f, temp.open('wb') as dest:
            run([solver,str(a),str(b),str(args.probes)],stdin=f,stdout=dest,check=True)
        x,y,r,s,m,h,t=read(temp)
        assert (a,b)==(x,y)
        temp.rename(path)
        print('end',a,b,r,len(h),round(t,2),flush=True)
    start=monotonic()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(work,tasks[i::n]))
    print('complete',len(tasks[i::n]),round(monotonic()-start,2),flush=True)


if __name__=='__main__':
    main()
