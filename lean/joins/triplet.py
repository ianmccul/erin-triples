"""Check the stronger order-three theorem on starts, using the same advice
as lean/three/jobs.py. This is an independent use of the search. For a
fresh check use 'run' in an empty directory. See README.md for details.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run

import check
from check import jobs

LIB = './libTriple.so'


def local_module(m, c=False, native=False):
    jobs.compile_lean(m, (check.HERE / (m+'.lean')).read_text(),
                      c=c, library=LIB if native else None, recheck=True)


def build():
    jobs.build_checker()
    jobs.bridge()
    for m in ['JoinSign','QSets','JoinData','JoinTree']:
        check.make_proof(m, c=True)
    check.make_proof('JoinProof')
    check.make_proof('Collection')
    local_module('TripleBoard', c=True)
    names = [m for m in jobs.BASE if m != 'ThreeRead']+jobs.OLD+jobs.TESTS
    names += ['JoinSign','QSets','JoinData','JoinTree','TripleBoard']
    run(['leanc', '-O3', '-shared', '-fPIC', '-DLEAN_EXPORTING',
         *(m+'.c' for m in names), '-o', LIB], check=True)
    local_module('TripleChecked', native=True)
    local_module('TripleProof')
    print(Path('TripleProof.log').read_text().strip())


def leaf(job):
    return 'Lift'+job.name[4:]


def prove(job):
    m = leaf(job)
    flag = Path(m+'.verified')
    if flag.exists() and Path(m+'.olean.private').exists():
        return
    if not job.trace().is_file():
        raise FileNotFoundError(job.trace())
    text = f"""module
public import TripleBoard
import ThreeRead
meta import TripleBoard

set_option maxHeartbeats 5000000
open Ringing.Triplet

public theorem passed{m} : Closed {job.seed} := by
  apply closeBy _ (readGuide "{job.trace()}")
  native_decide
"""
    sec = jobs.compile_lean(m, text, library=LIB, recheck=True)
    flag.write_text(str(sec)+'\n')


def term(tree, leaves):
    if not tree.children:
        leaves.append(leaf(tree))
        return 'passed'+leaf(tree)
    sons = '\n    '.join(term(c,leaves) for c in tree.children)
    return f'(Ringing.Triplet.join {tree.seed} {tree.split} (by decide)\n    {sons})'


def merge(tree):
    name = f'Branch{tree.top:02d}'
    leaves = []
    proof = term(tree, leaves)
    imports = '\n'.join('import '+m for m in leaves)
    text = f"""module
public import TripleBoard
{imports}

set_option maxHeartbeats 10000000
set_option maxRecDepth 4096
open Ringing.Triplet

public theorem passed{name} : Closed {tree.seed} :=
  {proof}
"""
    jobs.compile_lean(name, text, recheck=True)


def finish():
    imports = '\n'.join(f'import Branch{i:02d}' for i in range(len(jobs.ROOTS)))
    proof = 'close_nil'
    for i in reversed(range(len(jobs.ROOTS))):
        proof = f'(close_cons passedBranch{i:02d}\n    {proof})'
    text = f"""module
public import TripleBoard
meta import ThreeInput
{imports}

set_option maxHeartbeats 10000000
set_option maxRecDepth 4096
open Ringing.Triplet

public theorem tripleSeeds : ClosedList Ringing.Three.roots := by
  have same : Ringing.Three.roots = {jobs.ROOTS} := by native_decide
  rw [same]
  exact {proof}
"""
    jobs.compile_lean('TripleSeeds', text, recheck=True)
    local_module('TripleFinish')
    log = Path('TripleFinish.log').read_text()
    print('Named result', log.split(' depends on axioms')[0])
    print('Native computation axioms', log.count('native_decide.ax'))
    print('See TripleFinish.log for the full list.')


def cost(job):
    # Give the largest problems a head start when advice is available.
    f = job.trace().with_suffix('.stats')
    if not f.exists():
        return 0
    fail, _, terminals, _ = f.read_text().split()
    return int(fail)+int(terminals)*25000


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=['build','prove','merge','finish','run'])
    p.add_argument('-j','--workers',type=int,default=1)
    p.add_argument('--roots', default='all', help='comma-separated numbers, 0 to 75')
    p.add_argument('--resume',action='store_true',help='resume with unchanged sources')
    args = p.parse_args()
    if not __debug__ or args.workers <= 0:
        p.error('use assertions and give a positive number of workers')
    if Path.cwd() in (check.HERE, check.HERE.parent, jobs.SRC):
        p.error('use an empty directory outside the source directory')
    if args.stage == 'run' and not args.resume and any(Path.cwd().iterdir()):
        p.error('start in an empty directory or use --resume with unchanged sources')
    jobs.setup()
    leaves = jobs.select(jobs.LEAVES, args.roots)
    if args.stage in ('build','run'):
        build()
    if args.stage == 'run':
        jobs.build_guide()
        def test(job):
            jobs.guide(job)
            prove(job)
        jobs.batch(args.workers, leaves, test)
    elif args.stage == 'prove':
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(prove, sorted(leaves, key=cost, reverse=True)))
    if args.stage in ('merge','run'):
        jobs.batch(args.workers,jobs.select(jobs.TREES,args.roots),merge)
    if args.stage == 'finish' or args.stage == 'run' and args.roots == 'all':
        finish()


if __name__ == '__main__':
    main()
