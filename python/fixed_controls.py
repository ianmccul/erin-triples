"""Test both branches of the fixed-bell search on the known tables."""
import argparse
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run

from boundary_space import combine
from check_parity import ONES, binary
from near_actions import WEEKS, BELLS, image, inverse, selected, site, verify, word
from paired_actions import coordinates, normalizer, one_bell, project_words
from paired_controls import samples, gray_index
from parity_symmetry import labelled
from run_fixed import section_log, lift_log


def controls(data,folder,k):
    short=defaultdict(set)
    for (_,i),targets in samples(k,folder).items():
        short[i^(i>>1)].update(targets)
    job=next(row for row in map(str.split,(folder/'jobs').read_text().splitlines())
             if int(row[2])==k)
    gens=job[4:]
    order=8 if k<73 else 6 if k<82 else 5
    words,encode,actions=coordinates(gens)
    low,visible,old,new=one_bell(k,words)
    maps={}
    for g in normalizer(gens,order):
        basis=project_words([combine(x,words) for x in old],g)
        maps[g]=[combine(encode(v),new) for v in basis]
    full={}
    for p,(z,label) in labelled(str(data)).items():
        if all(p[i]==p[j] for a in actions for i,j in enumerate(a)):
            x=combine(encode(binary(p)^ONES),new)
            if x==min(combine(x,a) for a in maps.values()):
                full[x]=z
    cases=sorted(set(full)|set(short))
    keys=set()
    for n in cases:
        for m in maps.values():
            t=combine(n,m)
            z=min(combine(t,b)>>low for g,b in maps.items() if g[0]=='1')
            keys.add(z)
        assert n>>low in keys
    print('Class',k,len(cases),'fields',len(full),'full',
          sum(map(len,short.values())),'short',len(keys),'projections',flush=True)
    return low,cases,keys,full,short


def exercise(args,k):
    low,tests,keys,expected,short=controls(args.data,args.folder,k)
    if not tests:
        return
    with TemporaryDirectory() as w:
        d=Path(w)
        probe=d/'probe'
        mat=args.matrices/f'{k}.dat'
        masks={}
        for t in sorted(keys):
            a=gray_index(t)
            with mat.open('rb') as f,probe.open('wb') as out:
                run([args.project.resolve(),str(a),str(a+1),'4096'],stdin=f,stdout=out,check=True)
            row=section_log(probe,k)
            assert row[0:2]==(a,a+1) and len(row[-1])==1
            ((v,m),)=row[-1]
            assert v==t
            masks[t]=m
        (d/'all').write_text(''.join(f'{t} {m}\n' for t,m in masks.items()))
        lines=[]
        for n in tests:
            x=n>>low
            i=n^(x<<low)
            lines.append(f'{x} {masks[x]} {i} {i+1}\n')
        (d/'cases').write_text(''.join(lines))
        with mat.open('rb') as f,(d/'hits').open('wb') as out:
            run([args.lift.resolve(),'batch',d/'all',d/'cases','256','512','0'],
                stdin=f,stdout=out,check=True)
        for n,(info,_,_,hits,records) in zip(tests,lift_log(d/'hits',k),strict=True):
            x,m,a,b=info
            assert m==masks[x] and (x<<low)+a==n and b==a+1
            if n in expected:
                assert len(records)==1
                assert verify(5040,(),list(map(int,records[0].split()[3:])))==expected[n]
            elif records:
                raise RuntimeError(('New full answer',records))
            seen=set()
            for s in hits:
                _,j,i,slot,*code=s.split()
                t=site(WEEKS)[int(slot)]
                starts=selected(WEEKS,list(map(int,code)))
                assert t in starts
                z=verify(5002,image(WEEKS,inverse(t)),word({r.translate(str.maketrans(t,BELLS))for r in starts}))
                seen.add((int(j),int(slot),z))
            assert len(seen)==len(hits) and short[n]<=seen
            if seen-short[n]:
                raise RuntimeError(('New short answer',hits))
    print('Checks passed',k,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('matrices',type=Path)
    p.add_argument('classes',type=int,nargs='+')
    p.add_argument('--project',type=Path,required=True)
    p.add_argument('--lift',type=Path,required=True)
    args=p.parse_args()
    for k in args.classes:
        exercise(args,k)


if __name__=='__main__':
    main()
