"""Distribute, resume and check ranges for paired_actions.cpp.

Batch labels are intervals of *Gray-code indices*. The second count
reported by each job covers the whole orbit under the normalizer, so
its sum across a class must be exactly the number of binary fields.
"""
import argparse
import random
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,defaultdict
from pathlib import Path
from subprocess import run
from time import monotonic


def grouped(folder):
    groups = defaultdict(list)
    for line in (folder/'jobs').read_text().splitlines():
        j,name,k,d,*gens = line.split()
        if name in ('W','M'):
            groups[int(k)].append((int(j),int(d)))
    return groups


def intervals(groups,classes,limit):
    for k in classes:
        ids = groups[k]
        d, = {v for _,v in ids}
        step = min(1<<d,1<<limit)
        for x in range(0,1<<d,step):
            yield k,x,x+step


def check(path,k,x,y,ids):
    records = path.read_text().splitlines()
    flag,*values = records.pop().split()
    assert flag=='done'
    g,a,b,reps,raw,fields,kept,n,first,second,attempts,instant = map(int,values[:-1])
    assert (g,a,b)==(k,x,y)
    assert 0<=instant<=reps<=y-x and reps<=raw and fields==len(ids)*raw
    assert len(records)==n and n<=12*kept and kept<=fields
    for row in records:
        name,task,field,site,*sel = row.split()
        assert name=='hit' and len(sel)==70 and 0<=int(field)<1<<ids[int(task)]
        assert 0<=int(site)<11
    return (x,y,raw,fields,kept,n,first,second,float(values[-1]),records)


def run_batch(info):
    task,folder,destination,solver,probes,jobs = info
    k,x,y = task
    path = destination/f'{k}-{x}-{y}.done'
    if path.exists():
        check(path,k,x,y,dict(jobs))
        return
    print(f'begin {k} {x} {y}',flush=True)
    work = path.with_suffix('.part')
    with (folder/f'{k}.dat').open('rb') as f, work.open('wb') as out:
        run([solver,str(x),str(y),str(probes)],check=True,stdin=f,stdout=out)
    _,_,_,fields,kept,n,_,_,secs,_ = check(work,k,x,y,dict(jobs))
    work.rename(path)
    print(f'end {k} {x} {y} {fields} {kept} {n} {secs:.2f}',flush=True)


def merge(folder,destination,classes,out):
    """Convert completed ranges to ordinary near_actions audit records."""
    groups=grouped(folder)
    with out.open('w') as stream:
        for k in classes:
            ids = dict(groups[k])
            d, = set(ids.values())
            data=[]
            for path in destination.glob(f'{k}-*.done'):
                g,x,y = map(int,path.stem.split('-'))
                assert g==k
                data.append(check(path,g,x,y,ids))
            progress=raw_count=fields=kept=first=second=0
            records=Counter()
            elapsed=0
            for x,y,r,s,t,n,u,v,secs,hits in sorted(data):
                assert x==progress and y>x
                progress=y
                raw_count+=r
                fields+=s
                kept+=t
                first+=u
                second+=v
                elapsed+=secs
                for line in hits:
                    print(line,file=stream)
                    records[int(line.split()[1])]+=1
            assert progress==raw_count==1<<d and fields==len(ids)*raw_count
            for i in sorted(ids):
                print('complete',i,1<<d,0,0,records[i],(first+second if i==min(ids) else 0),0,
                      file=stream)
            print('Class',k,raw_count,fields,kept,sum(records.values()),first,second,round(elapsed,2))


def reuse(source,target,logs,classes,out):
    """The same class can occur at several thresholds with different IDs."""
    getlist=lambda f: [row.split()[1:] for row in (f/'jobs').read_text().splitlines()]
    old = getlist(source)
    new = getlist(target)
    assert (source/'W.geom').read_bytes()==(target/'W.geom').read_bytes()
    names={}
    for j,t in enumerate(new):
        if int(t[1]) not in classes:
            continue
        i=old.index(t)
        assert (source/(t[0]+'.geom')).read_bytes()==(target/(t[0]+'.geom')).read_bytes()
        read=lambda p,k:(p/f'{k}.in').read_text().split(None,1)[1]
        assert read(source,i)==read(target,j)
        names[i]=j
    assert {int(old[i][1])for i in names}==set(classes)
    done=set()
    with out.open('w') as dest:
        for f in logs:
            for line in f.read_text().splitlines():
                what,n,*rest=line.split()
                i=int(n)
                if i not in names:
                    continue
                assert what in ('complete','hit') and i not in done
                if what=='complete':
                    done.add(i)
                print(what,names[i],*rest,file=dest)
    assert done==set(names)
    print('Reused',len(done),'identical inputs')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('inputs',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('classes',nargs='+',type=int)
    p.add_argument('--solver',type=Path)
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--limit',type=int,default=18)
    p.add_argument('--probes',type=int,default=512)
    p.add_argument('--slice',nargs=2,type=int,default=(0,1))
    p.add_argument('--merge',type=Path)
    p.add_argument('--reuse',type=Path,nargs='+')
    args=p.parse_args()
    if args.reuse:
        reuse(args.inputs,args.folder,args.reuse,args.classes,args.output)
        return
    if args.merge:
        merge(args.folder,args.output,args.classes,args.merge)
        return
    groups=grouped(args.folder)
    args.output.mkdir(parents=True,exist_ok=True)
    solver=args.solver.resolve(strict=True)
    a,b = args.slice
    queue=list(intervals(groups,args.classes,args.limit))
    random.Random(81639).shuffle(queue)
    tasks=[(t,args.inputs,args.output,solver,args.probes,groups[t[0]]) for t in queue[a::b]]
    start=monotonic()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(run_batch,tasks))
    print('complete',len(tasks),round(monotonic()-start,2),flush=True)


if __name__=='__main__':
    main()
