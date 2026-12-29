"""Generate and check the proofs for the triple reflection."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from subprocess import PIPE, run

import prepare
import jobs
sys.path.insert(0, str(prepare.HERE.parent / 'joins'))
import check

LIB = './libMirror.so'
VECTOR = ['WideSearch', 'WideMachine', 'WideTables', 'WideInput', 'Address']
COMMON = check.JOIN + ['Collection','PairsSign','Exchange','NormalForms','Stable']
MIRROR = ['Mirrored','Reversed','Axes']


def module(name, c=False, native=False):
    path = Path() if name in VECTOR else prepare.HERE
    jobs.compile_lean(name,(path/(name+'.lean')).read_text(),
                      c=c,library=LIB if native else None,recheck=True)


def build():
    jobs.build_checker()
    jobs.bridge()
    for m in COMMON:
        check.make_proof(m,c=True)
    prepare.build_inputs()
    for m in MIRROR+VECTOR+['WideData']:
        module(m,c=True)
    names = [m for m in jobs.BASE if m!='ThreeRead']+jobs.OLD+jobs.TESTS
    names += COMMON+MIRROR+VECTOR+['WideData']
    run(['leanc','-O3','-shared','-fPIC','-DLEAN_EXPORTING',
         *(m+'.c' for m in names),'-o',LIB],check=True)
    module('WideChecked',native=True)
    module('WideFits')


def build_guide():
    prepare.make_guide()
    run(['g++','-std=c++20','-march=native','-O3','guide.cpp','-o','guide'],check=True)


def block(j):
    size = prepare.BATCH
    return range(j*size, min((j+1)*size,len(prepare.splitting()[1])))


def trace(i):
    return Path('advice') / f'W{i:05d}.h'


def selection(numbers):
    n = (len(prepare.splitting()[1])+prepare.BATCH-1)//prepare.BATCH
    if numbers == 'all':
        return list(range(n))
    groups = [int(i) for i in numbers.split(',')]
    assert all(0 <= i < n for i in groups) and len(groups) == len(set(groups))
    return groups


def guide(j):
    seed = prepare.splitting()[1]
    pin = prepare.problem()[2]
    header = prepare.header()
    for i in block(j):
        target = trace(i)
        info = target.with_suffix('.stats')
        if target.is_file() and info.is_file():
            continue
        src = pin + seed[i]
        text = header+' '.join(map(str,[len(src),*src]))+'\n'
        tmp = target.with_suffix('.part')
        t = run(['./guide',tmp],input=text,text=True,stdout=PIPE,check=True)
        assert tmp.stat().st_size==2*sum(int(x) for x in t.stdout.split()[:3])
        info.write_text(t.stdout)
        tmp.replace(target)
        print('guide',i,t.stdout.strip(),flush=True)


def stats(groups):
    paths = [trace(i).with_suffix('.stats')for j in groups for i in block(j)]
    data = [p.read_text().split()for p in paths if p.is_file()]
    n = [sum(int(s[i])for s in data)for i in range(3)]
    hours = sum(float(s[3])for s in data)/3600
    print('Guides', len(data), '/',len(paths), n, 'hours',round(hours,3))
    print('Blocks',sum(Path(f'Batch{j:03d}.verified').is_file()for j in groups),'/',len(groups))


def coverage():
    module('WideCoverage',c=True)
    module('ReflectionTypes',c=True)
    run(['leanc','-O3','-shared','-fPIC','-DLEAN_EXPORTING',
         'WideCoverage.c','ReflectionTypes.c','-o','libNames.so','-L.','-lMirror',
         '-Wl,-rpath,$ORIGIN'],check=True)
    jobs.compile_lean('WideCertified',(prepare.HERE/'WideCertified.lean').read_text(),
                      library='./libNames.so',recheck=True)
    jobs.compile_lean('ReflectionChecked',(prepare.HERE/'ReflectionChecked.lean').read_text(),
                      library='./libNames.so',recheck=True)
    print(Path('WideCoverage.log').read_text().strip())
    print(Path('ReflectionTypes.log').read_text().strip())
    print(Path('ReflectionChecked.log').read_text().strip())
    print(Path('WideCertified.log').read_text().strip())


def ready(j):
    return all(trace(i).is_file() for i in block(j))


def size(j):
    return sum(trace(i).stat().st_size for i in block(j))


def prove(j):
    m = f'Batch{j:03d}'
    flag = Path(m+'.verified')
    if flag.is_file() and Path(m+'.olean.private').is_file():
        return
    answers = ',\n    '.join(f'readGuide "{trace(i)}"' for i in block(j))
    text = f"""module
public import WideData
meta import WideData
import ThreeRead

open Ringing.Wide
set_option maxHeartbeats 5000000

public theorem batch{j:03d} : Solved (group {j}) := by
  apply solve _ [
    {answers}]
  native_decide
"""
    sec = jobs.compile_lean(m,text,library=LIB,recheck=True)
    flag.write_text(str(sec)+'\n')


def merge():
    numbers = selection('all')
    imports = '\n'.join(f'import Batch{j:03d}' for j in numbers)
    expr = 'start'
    for j in reversed(numbers):
        expr = f'(add batch{j:03d} \n    {expr})'
    text = f"""module
public import WideData
meta import WideData
{imports}

open Ringing.Wide
set_option maxHeartbeats 30000000
set_option maxRecDepth 12000

public theorem allRoots : Solved seeds := by
  apply assembled
  have same : List.range numBatches = {numbers} := by native_decide
  rw [same]
  exact {expr}
"""
    jobs.compile_lean('WideSeeds',text,recheck=True)


def finish():
    module('NoMirrors')
    log = Path('NoMirrors.log').read_text()
    print('Result',log.split(' depends on axioms')[0])
    print('Native computation axioms',log.count('native_decide.ax'))
    print('See NoMirrors.log for the full list.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['build-guide','build','guide','prove','stats',
                                   'coverage','merge','finish','run'])
    p.add_argument('--groups',default='all')
    p.add_argument('-j','--workers',type=int,default=1)
    p.add_argument('--ready-only',action='store_true')
    p.add_argument('--resume',action='store_true',help='resume with unchanged sources')
    a = p.parse_args()
    if not __debug__ or a.workers<1:
        p.error('use assertions and positive worker count')
    if Path.cwd() in (prepare.HERE,prepare.HERE.parent,prepare.THREE,check.HERE):
        p.error('use a separate build directory')
    if a.stage=='run' and not a.resume and any(Path.cwd().iterdir()):
        p.error('start in an empty directory or use --resume with unchanged sources')
    groups = selection(a.groups)
    if a.stage not in ['stats','build-guide','guide']:
        jobs.setup()
    if a.stage in ['build-guide','run']:
        build_guide()
    if a.stage in ['build','run']:
        build()
    if a.stage in ['coverage','run']:
        coverage()
    if a.stage=='run':
        def test(j):
            guide(j)
            prove(j)
        jobs.batch(a.workers,groups,test)
    elif a.stage=='guide':
        jobs.batch(a.workers,groups,guide)
    elif a.stage=='prove':
        if a.ready_only:
            groups = [j for j in groups if ready(j)]
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            list(pool.map(prove,sorted(groups,key=size,reverse=True)))
    if a.stage in ['stats','run']:
        stats(groups)
    if a.stage=='merge' or a.stage=='run' and a.groups=='all':
        merge()
    if a.stage=='finish' or a.stage=='run' and a.groups=='all':
        finish()


if __name__=='__main__':
    main()
