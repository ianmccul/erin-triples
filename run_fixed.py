"""Range and audit driver for fixed_sections.cpp and fixed_lift.cpp."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random
from subprocess import run

# Total dimension and dimension invisible at bell 1.
DIMS = {66:(34,15), 67:(31,12), 68:(32,13), 69:(36,16), 70:(36,17),
        71:(33,13), 72:(36,14), 74:(41,18), 75:(40,16), 76:(38,13),
        77:(38,13), 78:(46,23), 81:(41,15), 82:(47,17)}
# Least permitted exponent for splitting completions of one projection.
STEP = {66:7,67:6,68:8,69:11,70:12,71:13,72:14,
        74:18,75:16,76:13,77:13,78:19,81:15,82:17}


def gray_index(y):
    x=0
    while y:
        x^=y
        y>>=1
    return x


def section_log(f,k):
    lines=f.read_text().splitlines()
    tag,key,a,b,s,h,reps,raw,early,n,nfull,nodes,secs=lines.pop().split()
    a,b,s,h,reps,raw,early,n,nfull,nodes=map(int,(a,b,s,h,reps,raw,early,n,nfull,nodes))
    assert tag=='end' and int(key)==k and 0<a+1<=b
    assert n==len(lines) and 0<=nfull<=n<=early<=reps<=b-a
    assert reps<=raw<=reps*s and nodes>=reps
    vals=[]
    for line in lines:
        op,j,x,m=line.split()
        x,m=int(x),int(m)
        assert op=='keep' and int(j)==k and a<=gray_index(x)<b
        assert 1<=m<2<<h and m&((1<<h)-1)
        vals.append((x,m))
    assert len(dict(vals))==n and nfull==sum(m>>h for x,m in vals)
    return a,b,s,h,reps,raw,early,nfull,nodes,vals


def sections(folder,k,target):
    d,n=DIMS[k]
    logs=sorted(section_log(f,k) for f in folder.glob(f'{k}-*.done'))
    seen=set()
    end=reduced=total=short=plain=nodes=0
    data={}
    for a,b,s,h,reps,raw,early,nfull,nn,vals in logs:
        assert end==a
        end=b
        seen.add((s,h))
        reduced+=reps
        total+=raw
        short+=early
        plain+=nfull
        nodes+=nn
        for x,m in vals:
            assert x not in data
            data[x]=m
    assert end==total==1<<(d-n) and len(seen)==1
    target.write_text(''.join(f'{x} {data[x]}\n' for x in sorted(data)))
    print('First stage',k,'orbits',reduced,'projections',total,
          'passed first test',short,'extended',len(data),'full',plain,
          'remaining before symmetry',len(data)<<n,'nodes',nodes,flush=True)
    print('SHA256',sha256(target.read_bytes()).hexdigest())


def keys(path):
    rows=[tuple(map(int,line.split())) for line in path.read_text().splitlines()]
    assert len(dict(rows))==len(rows)
    return dict(rows)


def batches(folder,k,bits,batch):
    width=DIMS[k][1]
    step=1<<min(width,max(bits,STEP[k]))
    todo=[]
    for x,m in keys(folder/f'{k}.keys').items():
        for a in range(0,1<<width,step):
            todo.append((x,m,a,a+step))
    Random(9785).shuffle(todo)
    for i in range(0,len(todo),batch):
        yield f'{k}-{bits}-{batch}-{i}',todo[i:i+batch]


def lift_log(f,k):
    d,w=DIMS[k]
    log=[]
    short=[]
    full=[]
    for line in f.read_text().splitlines():
        op,*v=line.split()
        if op=='hit':
            assert len(v)==73 and 0<=int(v[1])<1<<d and 0<=int(v[2])<11
            short.append(line)
        elif op=='full':
            assert int(v[0])==k and len(v)==72 and 0<=int(v[1])<1<<d
            full.append(line)
        else:
            assert op=='result'
            key,x,m,a,b,leaves,reps,expanded,passed,tried,ns,nf,n1,n2,skip=map(int,v[:-1])
            assert key==k and 0<=a<b<=1<<w and m>0 and 0<=x<1<<(d-w)
            assert 0<=passed<=reps-skip<=leaves<=b-a and expanded>=reps
            assert ns==len(short) and nf==len(full) and ns<=tried*11 and nf<=passed
            log.append(((x,m,a,b),tried,n1+n2,short,full))
            short=[]
            full=[]
    assert not short and not full and log
    return log


def execute(args):
    def work(item):
        key,name,task=item
        out=args.dest/(name+'.done')
        tmp=out.with_suffix('.part')
        cmd=[args.solver.resolve(strict=True)]
        data=args.matrices/f'{key}.dat'
        if args.cmd=='project':
            a,b=task
            cmd.extend([str(a),str(b),'4096'])
            batchfile=None
        else:
            batchfile=out.with_suffix('.in')
            cmd.extend(['batch',args.keys/f'{key}.keys',batchfile,str(args.coarse),str(args.probes),'0'])
        def check(path):
            if args.cmd=='project':
                assert section_log(path,key)[:2]==task
            else:
                assert [p[0] for p in lift_log(path,key)]==task
        if out.exists():
            check(out)
            return
        print('begin',name,flush=True)
        if batchfile:
            batchfile.write_text(''.join('%d %d %d %d\n'%z for z in task))
        with data.open('rb') as src,tmp.open('wb') as dst:
            run(cmd,stdin=src,stdout=dst,check=True)
        check(tmp)
        tmp.rename(out)
        if batchfile:
            batchfile.unlink()
        print('end',name,out.read_text().splitlines()[-1],flush=True)
    tasks=[]
    args.dest.mkdir(exist_ok=True)
    for k in args.classes:
        if args.cmd=='project':
            d,n=DIMS[k]
            step=1<<min(args.bits,d-n)
            tasks.extend((k,f'{k}-{a}',(a,a+step)) for a in range(0,1<<(d-n),step))
        else:
            tasks.extend((k,name,task) for name,task in batches(args.keys,k,args.bits,args.batch))
    Random(9417).shuffle(tasks)
    i,n=args.slice
    assert 0<=i<n
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(work,tasks[i::n]))
    print('Finished',len(tasks[i::n]),flush=True)


def verify_full(data,folder,k,records,partial):
    from boundary_space import combine
    from check_parity import binary, ONES
    from near_actions import move
    from near_count_check import verify
    from parity_symmetry import labelled, coordinates, normalizer
    fields=[s.split() for s in (folder/'jobs').read_text().splitlines()]
    gens=next(v[4:] for v in fields if int(v[2])==k)
    order=8 if k<73 else 6 if k<82 else 5
    words,encode,actions=coordinates(gens)
    norm=normalizer(gens,order)
    expected={}
    for p,(counts,kind) in labelled(str(data)).items():
        if all(p[i]==p[j] for act in actions for i,j in enumerate(act)):
            expected[encode(binary(p)^ONES)]=(counts,kind)
    answers=set()
    for s in records:
        op,key,code,*raw=s.split()
        assert op=='full' and int(key)==k
        n=verify(5040,(),list(map(int,raw)))
        u=int(code)
        assert binary(n)^ONES==combine(u,words)
        orbit={encode(move(g,binary(n)^ONES))for g in norm}
        assert not orbit&answers
        answers.update(orbit)
        if u not in expected or expected[u][0]!=n:
            print('New full table',s)
    if not partial:
        assert set(expected)<=answers
    print('Full',k,'different',len(answers),'new',len(answers-expected.keys()),
          'expected',len(expected),'kinds',sorted({v[1] for v in expected.values()}))


def merge(args):
    jobs=[s.split() for s in (args.inputs/'jobs').read_text().splitlines()]
    with args.out.open('w') as dst:
        for k in args.classes:
            d,n=DIMS[k]
            ids={int(i)for i,tag,key,dim,*g in jobs if int(key)==k and tag=='W'}
            assert ids
            data=keys(args.keys/f'{k}.keys')
            spans=defaultdict(list)
            tests=nodes=0
            hits=Counter()
            full=[]
            for f in args.dest.glob(f'{k}-*.done'):
                for (x,m,a,b),tried,nn,words,raw in lift_log(f,k):
                    assert data[x]==m
                    spans[x].append((a,b))
                    tests+=tried
                    nodes+=nn
                    full+=raw
                    for line in words:
                        i=int(line.split()[1])
                        assert i in ids
                        hits[i]+=1
                        print(line,file=dst)
            if not args.partial:
                assert spans.keys()==data.keys()
            for x,intervals in spans.items():
                end=0
                for a,b in sorted(intervals):
                    assert end<=a and (args.partial or end==a)
                    end=b
                assert args.partial or end==1<<n
            print('Lifts',k,len(spans),'exact trials',tests,
                  'hits',sum(hits.values()),'nodes',nodes)
            verify_full(args.data,args.inputs,k,full,args.partial)
            for i in sorted(ids):
                print('complete',i,1<<d,0,0,hits[i],nodes if i==min(ids)else 0,0,file=dst)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest='cmd',required=True)
    for cmd in ['project','lift','collect','merge']:
        t=s.add_parser(cmd)
        if cmd in ['project','lift']:
            t.add_argument('matrices',type=Path)
            t.add_argument('--workers',type=int,default=1)
            t.add_argument('--slice',nargs=2,type=int,default=[0,1])
            t.add_argument('--solver',type=Path,required=True)
            t.add_argument('--bits',type=int,default=18 if cmd=='project' else 19)
            t.add_argument('--batch',type=int,default=1)
            t.add_argument('--coarse',type=int,default=256)
            t.add_argument('--probes',type=int,default=512)
        if cmd=='merge':
            t.add_argument('inputs',type=Path)
            t.add_argument('data',type=Path)
            t.add_argument('out',type=Path)
            t.add_argument('--partial',action='store_true')
        if cmd!='project':
            t.add_argument('keys',type=Path)
        t.add_argument('dest',type=Path)
        t.add_argument('classes',type=int,nargs='+')
    args=p.parse_args()
    if args.cmd=='collect':
        args.keys.mkdir(exist_ok=True)
        for k in args.classes:
            sections(args.dest,k,args.keys/f'{k}.keys')
    elif args.cmd=='merge':
        merge(args)
    else:
        execute(args)


if __name__=='__main__':
    main()
