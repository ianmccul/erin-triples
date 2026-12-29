"""Recount all settings of starts for (23)(45)(67) with reversal.

Use in a separate working directory. The hints from work.py can be
reused unchanged. The independent checker here does not require Lean.
"""
import argparse
from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import PIPE,run

import prepare
import work
import jobs


@cache
def header():
    reps,owner,pin,sites,tables,special=prepare.problem()
    vals=[0]*len(reps)
    for r,i in owner.items():
        if prepare.step(r,'P')[:4]==prepare.reverse(r)[:4]:
            assert vals[i]==0
            vals[i]=1 if any(prepare.step(r,c)==prepare.reverse(r) for c in 'PB') else -1
    assert {i for i,v in enumerate(vals) if v}==set(special)
    assert Counter(vals)=={0:1224,1:48,-1:24}
    return ' '.join(map(str,vals))+'\n'+''.join(
        ' '.join(map(str,[len(s)-1,*s]))+'\n' for s in tables)


@cache
def weights():
    """Check the action on all 531,441 initial choices, retaining orbit sizes."""
    reps,owner,pin,sites,tables,special=prepare.problem()
    slots,seeds,_=prepare.splitting()
    assert len(set(slots))==len(slots)==12
    names=prepare.stabilizer()
    maps=[]
    for g in names:
        tr=str.maketrans(prepare.BELLS,g)
        trans=[owner[a.translate(tr)] for a in reps]
        assert sorted(trans)==list(range(len(reps)))
        assert {trans[i] for i in pin}==set(pin)
        assert {trans[i] for i in special}==set(special)
        for a,i in owner.items():
            b=a.translate(tr)
            assert owner[b]==trans[i]
            assert prepare.reverse(b)==prepare.reverse(a).translate(tr)
            assert all(prepare.step(b,c)==prepare.step(a,c).translate(tr) for c in 'PB')
        maps.append(trans)
    assert len(set(names))==24 and all(
        a.translate(str.maketrans(prepare.BELLS,b)) in names for a in names for b in names)
    sizes=[]
    seen=bytearray(3**len(slots))
    for s in seeds:
        assert [i//3 for i in s]==slots
        orbit={tuple(sorted(t[i] for i in s)) for t in maps}
        for q in orbit:
            assert [i//3 for i in q]==slots
            j=0
            for i in q:
                j=j*3+i%3
            assert not seen[j]
            seen[j]=1
        sizes.append(len(orbit))
    assert all(seen)
    print('Initial settings',sum(sizes),'seeds',len(sizes),'orbit sizes',sorted(Counter(sizes).items()))
    return sizes


def build():
    run(['g++','-O3','-march=native','-std=c++20',prepare.HERE/'recount.cpp',
         '-o','recount'],check=True)
    Path('axes').mkdir(exist_ok=True)


def answer(j):
    return Path('axes')/f'{j:03d}.txt'


def replay(j):
    pin=prepare.problem()[2]
    seeds=prepare.splitting()[1]
    lines=[]
    for i in work.block(j):
        t=work.trace(i)
        cmd=header()+' '.join(map(str,pin+seeds[i]))+'\n'
        res=run(['./recount',t],input=cmd,text=True,stdout=PIPE,check=True)
        empty,used=map(int,res.stdout.split())
        assert empty+used==int(t.with_suffix('.stats').read_text().split()[2])
        lines.append(f'{i} {empty} {used}\n')
    tmp=answer(j).with_suffix('.part')
    tmp.write_text(''.join(lines))
    tmp.replace(answer(j))
    print('Checked batch',j,flush=True)


def totals(groups):
    w=weights()
    raw=a=b=0
    for j in groups:
        it=iter(answer(j).read_text().splitlines())
        for i in work.block(j):
            k,x,y=map(int,next(it).split())
            assert i==k and min(x,y)>=0
            raw+=x+y
            a+=w[k]*x
            b+=w[k]*y
        assert next(it,None) is None
    print('Batches',len(groups),'representatives',raw,'total',a+b,'without fixed arrows',a,
          'with 24 fixed arrows',b)
    if sorted(groups)==work.selection('all'):
        assert (raw,a,b)==(1048705,1048704,6)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['inputs','build','run','replay','totals'])
    p.add_argument('--groups',default='all')
    p.add_argument('-j','--workers',type=int,default=1)
    p.add_argument('--ready-only',action='store_true')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--discard',action='store_true',help='remove guides generated in this run')
    a=p.parse_args()
    if not __debug__ or a.workers<1:
        p.error('use assertions and a positive worker count')
    if a.stage=='inputs':
        header()
        weights()
        raise SystemExit(0)
    if Path.cwd() in (prepare.HERE,prepare.HERE.parent,prepare.THREE):
        p.error('use a separate build directory')
    groups=work.selection(a.groups)
    if a.stage=='build':
        build()
        raise SystemExit(0)
    if a.stage=='run':
        if not a.resume and any(Path.cwd().iterdir()):
            p.error('start in an empty directory or use --resume with unchanged sources')
        work.build_guide()
        build()
    if a.stage=='replay' and a.ready_only:
        groups=[j for j in groups if work.ready(j) or (a.resume and answer(j).exists())]
    if a.stage in ['run','replay']:
        header()
        def one(j):
            if a.resume and answer(j).exists():
                return
            new=[work.trace(i) for i in work.block(j) if not work.trace(i).is_file()]
            if a.stage=='run':
                work.guide(j)
            replay(j)
            if a.discard:
                for t in new:
                    t.unlink()
        jobs.batch(a.workers,groups,one)
    totals(groups)
