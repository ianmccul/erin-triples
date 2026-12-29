"""Complete projections for the groups of order six on 2+2+3 bells.

Use prepare, project, collect, lift and merge in that order. The project
and lift commands accept --slice and --workers. See orbit-sections.md.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from hashlib import sha256
from pathlib import Path
from random import Random
from subprocess import run

# dimension of the full field, kernel dimension and project batch exponent
DIMS={79:(37,10,17),80:(44,12,19)}
GEN={79:['2143675'],80:['1234675','2143576']}


@cache
def model(k):
    from boundary_space import basis, combine, kernel, reduce_by
    from check_parity import binary, INDEX
    from mix_parities import SLOTS
    from near_actions import move
    from parity_symmetry import coordinates, normalizer
    words,encode,_=coordinates(GEN[k])
    d,n,_=DIMS[k]
    assert d==len(words)
    visible=[j for j,row in enumerate(SLOTS) if len(set(row[0][:2]+row[0][3])&set('567'))>=2]
    assert len(visible)==26
    rows=[binary(w>>INDEX[q] for w in words) for j in visible for q in SLOTS[j]]
    pivots=sorted(basis(rows))
    hidden=kernel(rows,d)
    assert len(hidden)==n
    old=list(hidden)+[1<<j for j in pivots]
    assert len(basis(old))==d
    ext=basis((x<<d)|(1<<j)for j,x in enumerate(old))
    new=[reduce_by(1<<(d+i),ext) for i in range(d)]
    assert all(combine(x,old)==1<<i for i,x in enumerate(new))
    maps=[]
    for g in normalizer(GEN[k],6):
        x=[combine(encode(move(g,combine(i,words))),new) for i in old]
        assert max(x[:n])<1<<n
        maps.append([i>>n for i in x[n:]])
    unit=[1<<i for i in range(d-n)]
    assert len(maps)==8 and maps[0]==unit
    assert all(len(basis(v))==d-n for v in maps)
    fixed=sum(1<<(d-n-len(basis(a^b for a,b in zip(m,unit)))) for m in maps)
    assert fixed%8==0
    return (n,visible,old,new),maps,fixed//8


def prepare(folder,k):
    (n,visible,old,new),_,orbits=model(k)
    target=folder/f'orbin{k}'
    with target.open('w') as f:
        print(n,*visible,file=f)
        print(*old,file=f)
        print(*new,file=f)
    print('Basis',k,sha256(target.read_bytes()).hexdigest(),'orbits',orbits)


def validate_keys(k,keys):
    """Check representatives independently and give their orbit lengths."""
    matrices=model(k)[1]
    d,n,_=DIMS[k]
    fast=[]
    for m in matrices:
        cols=[]
        for j in range(0,32,8):
            lookup=[0]
            for x in m[j:j+8]:
                lookup+=[y^x for y in lookup]
            cols.append(lookup)
        fast.append(cols)
    last=-1
    for x in keys:
        assert last<x<1<<(d-n)
        r,s,t,u=x&255,(x>>8)&255,(x>>16)&255,x>>24
        ys={a[r]^b[s]^c[t]^e[u]for a,b,c,e in fast}
        assert x==min(ys) and 8%len(ys)==0
        yield len(ys)
        last=x


def section(path,k):
    d,n,_=DIMS[k]
    lines=path.read_text().splitlines()
    op,label,a,b,reps,raw,kept,checks,nodes,secs=lines.pop().split()
    a,b,reps,raw,kept,checks,nodes=map(int,(a,b,reps,raw,kept,checks,nodes))
    assert op=='end' and int(label)==k and 0<=a<b<=1<<(d-n)
    assert 0<=kept==len(lines)<=reps<=b-a and reps<=raw<=8*reps
    assert reps<=checks<=nodes and float(secs)>=0
    values=[]
    # Reconstruct the shuffled scan index to check membership of the batch.
    modulus=1<<(d-n)
    inverse=pow(1325007291,-1,modulus)
    last=a-1
    for line in lines:
        tag,x=line.split()
        x=int(x)
        i=(x-25833767)*inverse%modulus
        assert tag=='ok' and 0<=x<modulus and last<i<b
        values.append(x)
        last=i
    assert path.stem==f'{k}-{a}-{b}'
    return a,b,reps,raw,values,checks,nodes


def collect(folder,dest,k):
    d,n,_=DIMS[k]
    logs=sorted(section(path,k) for path in folder.glob(f'{k}-*.done'))
    end=total=orbits=tests=effort=0
    keys=[]
    for a,b,reps,raw,values,checks,nodes in logs:
        assert a==end
        end=b
        total+=raw
        orbits+=reps
        tests+=checks
        effort+=nodes
        keys.extend(values)
    assert end==total==1<<(d-n) and orbits==model(k)[2]
    keys.sort()
    extensions=sum(validate_keys(k,keys))<<n
    dest.mkdir(exist_ok=True)
    path=dest/f'{k}.keys'
    path.write_text(''.join(f'{x}\n' for x in keys))
    print('Sections',k,len(logs),orbits,'represent',total,'kept',len(keys),
          'extensions',extensions,'tests',tests,'nodes',effort)
    print('Keys',sha256(path.read_bytes()).hexdigest(),flush=True)


def detail(path,k):
    d,n,_=DIMS[k]
    lines=path.read_text().splitlines()
    end=lines.pop().split()
    assert end[0]=='done' and int(end[1])==k and float(end[-1])>=0
    a,b,total,holes,mid,reps,shared,full,trials,hits,probes,nodes=map(int,end[2:-1])
    assert path.stem==f'{k}-{a}-{b}' and 0<=a<b
    assert (b-a)<<n<=total<=8*((b-a)<<n)
    assert 0<=holes<=32*(b-a) and 0<=mid<=((b-a)<<(n-2))
    assert 0<=full<=shared<=reps<=mid*4
    assert trials<=105*8*shared and hits<=12*trials
    records=[]
    found=[]
    for s in lines:
        fields=s.split()
        if fields[0]=='full':
            assert len(fields)==73 and int(fields[1])==k
            found.append(s)
        else:
            assert fields[0]=='hit' and len(fields)==74
            records.append(s)
        assert 0<=int(fields[2])<1<<d
    assert len(records)==hits and len(found)<=full
    return a,b,total,probes+nodes,full,trials,records,found


def merge(inputs,datafile,src,folder,target,classes):
    from run_fixed import verify_full
    tasks=[s.split() for s in (inputs/'jobs').read_text().splitlines()]
    with target.open('w') as log:
        for k in classes:
            d,n,_=DIMS[k]
            keys=list(map(int,(src/f'{k}.keys').read_text().splitlines()))
            sizes=bytearray(validate_keys(k,keys))
            ids={int(i) for i,tag,key,dim,*g in tasks if int(key)==k and tag=='W'}
            assert len(ids)==105
            logs=sorted(detail(f,k) for f in folder.glob(f'{k}-*.done'))
            count=Counter()
            actual=nodes=full=trials=end=0
            found=[]
            for a,b,total,effort,exact,attempts,records,hits in logs:
                assert a==end and b<=len(sizes) and total==sum(sizes[a:b])<<n
                end=b
                actual+=total
                nodes+=effort
                trials+=attempts
                full+=exact
                found.extend(hits)
                for s in records:
                    i=int(s.split()[1])
                    assert i in ids
                    print(s,file=log)
                    count[i]+=1
            assert end==len(keys)
            print('Lifts',k,end,'represented',actual,'trials F',full,'W',trials,
                  'W hits',sum(count.values()),'nodes',nodes,flush=True)
            verify_full(datafile,inputs,k,found,False)
            for i in sorted(ids):
                print('complete',i,1<<d,0,0,count[i],nodes if i==min(ids) else 0,0,file=log)


def batches(args):
    solver=args.solver.resolve(strict=True)
    args.dest.mkdir(exist_ok=True)
    tasks=[]
    for k in args.classes:
        d,n,p=DIMS[k]
        if args.cmd=='project':
            step=1<<p
            count=1<<(d-n)
        else:
            step=args.batch
            count=len((args.keys/f'{k}.keys').read_text().splitlines())
        assert step>0
        tasks.extend((k,a,min(a+step,count))for a in range(0,count,step))
    Random(74385).shuffle(tasks)
    def work(task):
        k,a,b=task
        out=args.dest/f'{k}-{a}-{b}.done'
        tmp=out.with_suffix('.part')
        options=[solver,args.folder/f'orbin{k}']
        if args.cmd=='project':
            options.extend(map(str,[a,b,args.limit]))
            verify=section
        else:
            options.append(args.keys/f'{k}.keys')
            options.extend(map(str,[a,b,*args.budgets]))
            verify=detail
        if out.exists():
            assert verify(out,k)[:2]==(a,b)
            return
        print('begin',k,a,b,flush=True)
        with (args.folder/f'{k}.dat').open('rb') as src,tmp.open('wb') as dst:
            run(options,stdin=src,stdout=dst,check=True)
        assert verify(tmp,k)[:2]==(a,b)
        tmp.rename(out)
        print('end',k,a,b,flush=True)
    i,m=args.slice
    assert 0<=i<m and args.workers>0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(work,tasks[i::m]))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    for mode in ['prepare','project','collect','lift','merge']:
        t=sub.add_parser(mode)
        if mode in ('prepare','project','lift'):
            t.add_argument('folder',type=Path)
        if mode=='merge':
            t.add_argument('inputs',type=Path)
            t.add_argument('datafile',type=Path)
        if mode in ('project','collect'):
            t.add_argument('sections',type=Path)
        if mode in ('collect','lift','merge'):
            t.add_argument('keys',type=Path)
        if mode in ('lift','merge'):
            t.add_argument('lifts',type=Path)
        if mode=='merge':
            t.add_argument('target',type=Path)
        t.add_argument('classes',type=int,nargs='+',choices=tuple(DIMS))
        if mode in ('project','lift'):
            t.add_argument('--solver',type=Path,required=True)
            t.add_argument('--workers',type=int,default=1)
            t.add_argument('--slice',type=int,nargs=2,default=[0,1])
        if mode=='project':
            t.add_argument('--limit',type=int,default=4096)
        if mode=='lift':
            t.add_argument('--batch',type=int,default=256)
            t.add_argument('--budgets',type=int,nargs=3,default=[8192,64,512])
    opt=p.parse_args()
    if opt.cmd=='prepare':
        for k in opt.classes:
            prepare(opt.folder,k)
    elif opt.cmd=='collect':
        for k in opt.classes:
            collect(opt.sections,opt.keys,k)
    elif opt.cmd=='merge':
        merge(opt.inputs,opt.datafile,opt.keys,opt.lifts,opt.target,opt.classes)
    else:
        opt.dest=opt.sections if opt.cmd=='project' else opt.lifts
        batches(opt)


if __name__=='__main__':
    main()
