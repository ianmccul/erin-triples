"""Combine two 30-cube projections for a close five-cycle at 5,002.

See five-cycle.md and five_sections.cpp for the projection test. Use run_five.py to merge
the ranges, then five_join.cpp to try the extensions. The 'control'
command writes just the projections needed to recover the known sample.
"""
import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from pathlib import Path

from boundary_space import basis, combine, reduce_by
from check_parity import INDEX, ONES, binary, ROW
from near_actions import (BELLS, COL, EVEN, FIVE, WEEKS, SLOTS, affine,
                          backwards, change, close, image, inverse, kind, known,
                          move, patterns, project, repair, selected, site,
                          syndrome, translate, verify, word)
from paired_actions import one_bell, transports
from parity_symmetry import coordinates, normalizer
from rotate_calls import CUTS

GEN = '1245673'
SWAP = '2134567'
GEN_M = '3274615'
LABEL_M = '4213756'
C = sum(1 << INDEX[q] for q in ('3127','3162','3167'))
LOW = (1<<17)-1


def types():
    """Every possible close five-cycle is covered by one of W, M."""
    found = []
    for m in patterns():
        opts = [g for g in close(m) if kind(g)=='5']
        if not opts:
            continue
        found.append(m)
        for name,r in [('W',WEEKS),('M',FIVE)]:
            if any(image(m,'123'+s) in [r,backwards(r)] for s in CUTS):
                print('List',name,*m,len(opts))
                assert len(opts)==(504 if name=='W' else 4)
                break
        else:
            raise AssertionError(m)
    assert len(found)==4
    opts=close(FIVE)
    x=BELLS
    for _ in range(4):
        x=x.translate(translate(GEN_M))
        assert kind(x)=='5' and opts[x]==C^move(x,C)
    assert x.translate(translate(GEN_M))==BELLS
    assert {g for g in opts if kind(g)=='5'} == {
        g for g in opts if kind(g)=='5' and opts[g]==C^move(g,C)}


@cache
def model():
    words,encode,_=coordinates([GEN])
    h,visible,old,new=one_bell(82,words)
    assert h==17 and len(words)==47 and visible==list(range(30))
    maps={}
    for g in normalizer([GEN],5):
        maps[g]=[combine(encode(move(g,combine(x,words))),new) for x in old]
        if g[0]=='1':
            assert g[1]=='2' and all(x<=LOW for x in maps[g][:17])
        else:
            assert g[:2]=='21' and any(x>LOW for x in maps[g][:17])
    assert list(maps)[0]==BELLS and list(maps)[4]==SWAP and len(maps)==8
    assert all(combine(v,maps[SWAP])==1<<i for i,v in enumerate(maps[SWAP]))
    return words,encode,old,new,maps


def exceptional():
    """Represent the second affine space on exactly the same two sections."""
    words,encode,old,new,maps=model()
    g=LABEL_M
    assert g in EVEN and g[:2]=='42'
    assert g.translate(translate(GEN_M))==GEN.translate(translate(g))
    v,ws=affine(FIVE,close(FIVE),[GEN_M])
    assert len(ws)==47
    hs=[move(g,x) for x in words]
    assert len(basis(hs))==len(basis(hs+ws))==47
    # Relabel the corrected field to model coordinates. It belongs to
    # an affine translate of the 47-dimensional W model. Choose a
    # representative for the translate invisible in both sections.
    diff=move(inverse(g),v^C)^ONES
    assert move(GEN,diff)==diff
    seen=0
    cubes=[]
    for i,r in enumerate(SLOTS):
        if set(r[0][:2]+r[0][3]) & set('12'):
            cubes.append(i)
            for q in r:
                seen|=1<<INDEX[q]
    assert cubes==list(range(50))
    rows=basis(((x&seen)<<47)|(1<<i) for i,x in enumerate(words))
    shift=reduce_by((diff&seen)<<47,rows)
    assert shift<1<<47
    delta=diff^combine(shift,words)
    assert not delta&seen
    root=v^combine(shift,hs)
    assert move(inverse(g),root^C)==ONES^delta
    assert combine(root,COL)==syndrome(FIVE)
    assert root^move(GEN_M,root)==C^move(GEN_M,C)
    # The section above 4 is undamaged, the one above 2 loses the
    # single cube 123. The three toggles affect no other visible cube.
    affected={ROW[r][0] for r in EVEN if r[3:] in FIVE}
    affected.add(ROW[BELLS][0])
    for i,r in enumerate(SLOTS):
        abc=set(r[0][:2]+r[0][3])
        if abc&set('42') and abc!=set('123'):
            assert i not in affected and all(not(C>>INDEX[q]&1) for q in r)
        if abc==set('123') and i!=ROW[BELLS][0]:
            assert i not in affected and all(not(C>>INDEX[q]&1) for q in r)
    print('Exceptional shift',shift,'residual weight',delta.bit_count())
    return root,hs


def m_input(src,folder,target):
    """Create a separate input for the M exact tests using the same basis."""
    root,hs=exceptional()
    head=(folder/'W.geom').read_text()
    r=src.read_text()
    assert r.startswith(head)
    lines=r[len(head):].splitlines()
    k,d,jobs,images,edges=map(int,lines[0].split())
    assert (k,d,jobs,images,edges)==(82,47,126,8,1008)
    end=2+d+edges
    with target.open('w') as f:
        f.write((folder/'M.geom').read_text())
        print(k,d,1,images,edges,file=f)
        for s in lines[1:end]:
            print(s,file=f)
        for i in range(images):
            print(lines[end+2*i],file=f)
            print(0,file=f)
        print(126,file=f)
        for v in [root]+hs:
            print(*project(v),file=f)
        end+=2*images+jobs*(2+d)
        assert len(lines)==end+3
        for s in lines[end:]:
            print(s,file=f)
    print('Input M',sha256(target.read_bytes()).hexdigest())


def canonical(x,maps):
    return min(combine(x<<17,v)>>17 for g,v in maps.items() if g[0]=='1')


def known_full(data):
    from parity_symmetry import action, labelled
    words,encode,old,new,maps=model()
    names=action(GEN)
    result={}
    for y,(v,k) in labelled(str(data)).items():
        if all(y[j]==y[i] for i,j in enumerate(names)):
            z=encode(binary(y)^ONES)
            assert z not in result
            result[z]=(v,k)
    print('Known full vectors',len(result),sorted(Counter(k for v,k in result.values()).items()))
    return result


def control(target,data=None):
    words,encode,old,new,maps=model()
    fields=set()
    counts=Counter()
    for (m,n),sym in known().items():
        xs=[(i,t) for i,(gs,t) in enumerate(transports([GEN])) if gs[0] in sym]
        if not xs:
            continue
        s,=[u for u in site(WEEKS) if image(m,u)==WEEKS]
        v=binary(change(n,s))^repair(WEEKS)^ONES
        for i,t in xs:
            x=combine(encode(move(inverse(t),v)),new)
            for a in (x,combine(x,maps[SWAP])):
                fields.add(canonical(a>>17,maps))
            counts[i]+=1
    if data:
        for u in known_full(data):
            x=combine(u,new)
            for a in (x,combine(x,maps[SWAP])):
                fields.add(canonical(a>>17,maps))
    target.write_text(''.join(f'{v}\n' for v in sorted(fields)))
    print('Control',len(counts),'placements',sum(counts.values()),'hits',
          len(fields),'projections')


def joins(src):
    """Count every pair and all its 16 extensions independently of C++."""
    words,encode,old,new,maps=model()
    keys=list(map(int,src.read_text().split()))
    assert keys==sorted(set(keys)) and all(0<=v<1<<30 for v in keys)
    all_keys=set()
    for k in keys:
        orbit={combine(k<<17,m)>>17 for g,m in maps.items() if g[0]=='1'}
        assert k==min(orbit) and all_keys.isdisjoint(orbit)
        all_keys.update(orbit)
    rows=basis(x>>17 for x in maps[SWAP][:17])
    assert len(rows)==13
    left=Counter(reduce_by(combine(v<<17,maps[SWAP])>>17,rows) for v in all_keys)
    right=Counter(reduce_by(v,rows) for v in all_keys)
    pairs=sum(n*right[k] for k,n in left.items())
    print('Survivors',len(keys),'expanded',len(all_keys),'joint keys',len(right),
          'largest group',max(right.values(),default=0),'pairs',pairs,
          'extensions',pairs*16)
    return len(keys),pairs*16


def verify_m(hits):
    if not hits:
        return
    root,ws=exceptional()
    found=set()
    for rec in hits:
        op,job,index,ix,*code=rec.split()
        assert op=='hit' and job=='126' and len(code)==70
        assert 0<=int(index)<1<<47
        t=site(FIVE)[int(ix)]
        starts=selected(FIVE,list(map(int,code)))
        assert t in starts and len(starts)==834
        m=image(FIVE,inverse(t))
        w=word({r.translate(str.maketrans(t,BELLS)) for r in starts})
        n=verify(5002,m,w)
        assert binary(change(n,t))==root^combine(int(index),ws)
        assert (m,n) not in found
        found.add((m,n))
        print('M table',*m,*w)
    print('M different',len(found))


def verify_f(hits,data):
    words,encode,old,new,maps=model()
    expected=known_full(data)
    found=set()
    for rec in hits:
        op,job,index,ix,*code=rec.split()
        assert op=='hit' and job=='127' and ix=='0' and len(code)==70
        field=int(index)
        assert 0<=field<1<<47
        n=verify(5040,(),list(map(int,code)))
        assert binary(n)==ONES^combine(field,words)
        x=combine(field,new)
        orbit={combine(combine(x,m),old) for m in maps.values()}
        assert x==min(combine(v,new) for v in orbit)
        assert not found.intersection(orbit)
        if field not in expected or expected[field][0]!=n:
            print('New full table',field,*code)
        found.update(orbit)
    assert set(expected)<=found
    print('Full tables',len(found),'outside known',len(found-expected.keys()))


def read_result(path):
    lines=path.read_text().splitlines()
    op,name,a,b,pairs,reps,fields,tried,hits,pre,exact,secs=lines.pop().split()
    assert op=='done' and name in ['W','M','F']
    a,b,pairs,reps,fields,tried,hits,pre,exact=map(int,(a,b,pairs,reps,fields,tried,hits,pre,exact))
    assert 0<=a<b and 0<=reps<=16*pairs and reps<=fields<=8*reps
    assert len(lines)==hits and hits<=12*tried
    assert (name=='M' and tried==fields) or (name=='W' and tried<=126*fields) or (name=='F' and tried==reps)
    for line in lines:
        op,task,idx,site,*sel=line.split()
        assert op=='hit' and 0<=int(idx)<1<<47 and len(sel)==70
        assert (0<=int(task)<126 if name=='W' else int(task)==(126 if name=='M' else 127))
    return name,a,b,fields,tried,pre+exact,lines


def collect(src,paths,out,datafile=None):
    n,expected=joins(src)
    data=sorted(read_result(p) for p in paths)
    assert {x[0] for x in data}==set('WMF' if datafile else 'WM')
    for letter in ('WMF' if datafile else 'WM'):
        end=total=tested=nodes=0
        hits=[]
        for name,a,b,fields,tried,effort,rows in data:
            if name!=letter:
                continue
            assert a==end
            end=b
            total+=fields
            tested+=tried
            nodes+=effort
            hits+=rows
        assert end==n and total==expected
        print('Join',letter,'counted',total,'exact trials',tested,
              'hits',len(hits),'nodes',nodes)
        if letter=='F':
            verify_f(hits,datafile)
            continue
        if letter=='M':
            verify_m(hits)
            continue
        # The denominator includes the projections excluded in the
        # first stage. For control files only the hits are meaningful.
        with out.open('w') as f:
            counts=Counter(int(s.split()[1]) for s in hits)
            for s in hits:
                print(s,file=f)
            for i in range(126):
                print('complete',i,1<<47,0,0,counts[i],nodes if i==0 else 0,0,file=f)


def split(src,folder,dest,solver,batch,workers,slice_,probes,full=False):
    from concurrent.futures import ThreadPoolExecutor
    from random import Random
    from subprocess import run
    n=len(src.read_text().split())
    todo=[(t,a,min(a+batch,n)) for a in range(0,n,batch) for t in ('WMF' if full else 'WM')]
    Random(76542).shuffle(todo)
    dest.mkdir(exist_ok=True)
    def process(item):
        t,a,b=item
        f=dest/f'{t}-{a}-{b}.done'
        if f.exists():
            assert read_result(f)[:3]==item
            return
        print('begin',t,a,b,flush=True)
        tmp=f.with_suffix('.part')
        mat=folder/('m.dat' if t=='M' else '82.dat')
        with mat.open('rb') as data,tmp.open('wb') as out:
            cmd=[solver,src,str(probes),str(a),str(b)]
            if t=='F':
                cmd.append('--full')
            run(cmd,check=True,stdin=data,stdout=out)
        assert read_result(tmp)[:3]==item
        tmp.rename(f)
        print('end',tmp.stem,f.read_text().splitlines()[-1],flush=True)
    i,m=slice_
    assert 0<=i<m
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(process,todo[i::m]))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest='cmd',required=True)
    t=s.add_parser('prepare')
    t.add_argument('inputs',type=Path)
    t.add_argument('matrices',type=Path)
    t=s.add_parser('control')
    t.add_argument('--data',type=Path)
    t.add_argument('list',type=Path)
    t=s.add_parser('count')
    t.add_argument('list',type=Path)
    t=s.add_parser('run')
    t.add_argument('--full',action='store_true')
    t.add_argument('list',type=Path)
    t.add_argument('matrices',type=Path)
    t.add_argument('dest',type=Path)
    t.add_argument('--solver',required=True,type=Path)
    t.add_argument('--batch',type=int,default=128)
    t.add_argument('--probes',type=int,default=1024)
    t.add_argument('--workers',type=int,default=1)
    t.add_argument('--slice',type=int,nargs=2,default=[0,1])
    t=s.add_parser('merge')
    t.add_argument('--data',type=Path)
    t.add_argument('list',type=Path)
    t.add_argument('out',type=Path)
    t.add_argument('logs',nargs='+',type=Path)
    args=p.parse_args()
    if args.cmd=='prepare':
        types()
        m_input(args.matrices/'82.dat',args.inputs,args.matrices/'m.dat')
    if args.cmd=='control':
        control(args.list,args.data)
        joins(args.list)
    if args.cmd=='count':
        joins(args.list)
    if args.cmd=='run':
        split(args.list,args.matrices,args.dest,args.solver.resolve(strict=True),
              args.batch,args.workers,args.slice,args.probes,args.full)
    if args.cmd=='merge':
        collect(args.list,args.logs,args.out,args.data)


if __name__=='__main__':
    main()
