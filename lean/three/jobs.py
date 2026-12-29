"""Run the optional three-part Lean computation from an isolated build directory.

Each line in plan.txt is a ternary tree in preorder. A dash is a leaf.
Even if a branch seems impossible the script must give Lean a proof for it.
Nothing here decides which cases may be omitted.
"""
import argparse
import os
import random
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from subprocess import run, PIPE, STDOUT

SRC = Path(__file__).resolve().parent
SOURCE = (SRC / 'ThreeInput.lean').read_text(encoding='utf8')


def lines(name):
    s = SOURCE.split('def '+name+' := ', 1)[1].split('"')[1]
    return [list(map(int, l.split())) for l in s.strip().splitlines()]


ROOTS = lines('roots')
JOINTS = lines('jointData')
assert len(ROOTS) == 76 and len(JOINTS) == 280
HEADER = '280 280 0\n\n'+''.join(
    '6 '+' '.join(map(str, row))+'\n' for row in JOINTS)


@dataclass
class Node:
    name: str
    top: int
    seed: list
    split: int = -1
    children: tuple = ()

    def trace(self):
        return Path('advice') / (self.name+'.h')


def read_plan():
    roots, jobs = [], []
    rows = (SRC / 'plan.txt').read_text().splitlines()
    assert len(rows) == len(ROOTS)
    for i, (seed, tree) in enumerate(zip(ROOTS, rows)):
        tokens = iter(tree.split())

        def read(path, literals):
            node = Node(f'Tree{i:02d}q'+path, i, literals)
            word = next(tokens)
            if word == '-':
                jobs.append(node)
            else:
                node.split = int(word)
                assert 0 <= node.split < 280
                node.children = tuple(read(path+str(d), literals+[3*node.split+d])
                                      for d in range(3))
            return node
        roots.append(read('', seed))
        assert next(tokens, None) is None
    return roots, jobs


TREES, LEAVES = read_plan()
assert len(LEAVES) == len({j.name for j in LEAVES}) == 6120


def build_guide():
    # All scripts use the current directory for generated files.
    Path('advice').mkdir(exist_ok=True)
    run(['g++', '-std=c++20', '-march=native', '-O3', SRC / 'guide.cpp',
         '-o', 'guide'], check=True)


def guide(job):
    p = job.trace()
    info = p.with_suffix('.stats')
    if p.exists() and info.exists():
        return
    tmp = p.with_suffix('.part')
    d = HEADER+' '.join(map(str, [len(job.seed), *job.seed]))+'\n'
    result = run(['./guide', tmp], input=d, text=True, stdout=PIPE, check=True)
    failures, branches, terminals, sec = result.stdout.split()
    assert tmp.stat().st_size == 2*sum(map(int, [failures, branches, terminals]))
    info.write_text(result.stdout)
    tmp.replace(p)
    print('guide', job.name, result.stdout.strip(), flush=True)


def batch(thread_count, jobs, action):
    random.Random(189).shuffle(jobs)
    with ThreadPoolExecutor(max_workers=thread_count) as pool:
        list(pool.map(action, jobs))


def select(items, mask):
    """Allow a subset of whole roots on each machine."""
    if mask == 'all':
        return list(items)
    chosen = {int(z) for z in mask.split(',')}
    assert chosen and chosen <= set(range(len(ROOTS)))
    return [j for j in items if j.top in chosen]


BASE = ['Rows', 'ThreeSearch', 'ThreeMachine', 'ThreeTables', 'ThreeInput',
        'ThreeGraph', 'ThreeClose', 'ThreeRead']
LIB = './libReplay.so'
TOOLS = ['lean', 'leanc', 'leanchecker']


def module_source(name):
    if name.startswith('Three'):
        return (SRC / (name+'.lean')).read_text()
    # The original short proofs predate the module boundary used to hide
    # large private witnesses. Only the visibility of declarations changes.
    s = (SRC.parent / (name+'.lean')).read_text().splitlines()
    imports = ['public '+l for l in s if l.startswith('import ')]
    assert all(l.startswith('import ') for l in s[:len(imports)])
    return '\n'.join(['module', *imports, '', '@[expose] public section',
                      *s[len(imports):]])+'\n'


def compile_lean(name, body, *, c=False, library=None, recheck=False):
    f = Path(name+'.lean')
    f.write_text(body)
    cmd = ['lean', '-j1', '-o', name+'.olean']
    if c:
        cmd.extend(['-c', name+'.c'])
    if library:
        cmd.append('--load-dynlib='+library)
    t = time.monotonic()
    log = Path(name+'.log')
    with log.open('w') as output:
        ok = run([*cmd, f], stdout=output, stderr=STDOUT)
        if not ok.returncode and recheck:
            ok = run(['leanchecker', '-v', name], stdout=output, stderr=STDOUT)
    msg = log.read_text()
    if (ok.returncode or "declaration uses 'sorry'" in msg or 'sorryAx' in msg
            or recheck and ('replaying '+name) not in msg.splitlines()):
        print(name, msg[:1800], file=sys.stderr, flush=True)
        raise RuntimeError(f'Lean did not verify {name} (see {log})')
    sec = time.monotonic()-t
    print('verified', name, round(sec, 3), flush=True)
    return sec


def build_checker():
    print(run(['lean', '--version'], check=True, text=True,
              stdout=PIPE).stdout.strip(), flush=True)
    for m in BASE:
        compile_lean(m, module_source(m), c=m != 'ThreeRead', recheck=True)
    run(['leanc', '-O3', '-shared', '-fPIC', '-DLEAN_EXPORTING',
         *(m+'.c' for m in BASE if m != 'ThreeRead'), '-o', LIB], check=True)


def prove(job, recheck):
    name = job.name
    flag = Path(name+'.verified')
    if (flag.exists() and Path(name+'.olean.private').exists()
            and (not recheck or 'replayed' in flag.read_text().split())):
        return
    if not job.trace().exists():
        raise FileNotFoundError(job.trace())
    src = f"""module
public import ThreeClose
import ThreeRead
meta import ThreeClose

set_option maxHeartbeats 5000000
open Ringing.Three

public theorem passed{name} : Closed {job.seed} := by
  apply closeBy _ (readGuide "{job.trace()}")
  native_decide
"""
    sec = compile_lean(name, src, library=LIB, recheck=recheck)
    flag.write_text(f'{sec:.3f}' + (' replayed' if recheck else '') + '\n')


def tree_term(node, leave):
    if not node.children:
        leave.append(node.name)
        return 'passed'+node.name
    sons = '\n    '.join(tree_term(c, leave) for c in node.children)
    return f'(Ringing.Three.join {node.seed} {node.split} (by decide)\n    {sons})'


def merge(tree):
    name = f'Root{tree.top:02d}'
    leaves = []
    term = tree_term(tree, leaves)
    imports = '\n'.join('import '+m for m in leaves)
    body = f"""module
public import ThreeClose
{imports}

set_option maxHeartbeats 10000000
set_option maxRecDepth 4096
open Ringing.Three

public theorem passed{name} : Closed {tree.seed} :=
  {term}
"""
    compile_lean(name, body, recheck=True)


def combine():
    imports = '\n'.join(f'import Root{i:02d}' for i in range(len(ROOTS)))
    proof = 'close_nil'
    for i in reversed(range(len(ROOTS))):
        proof = f'(close_cons passedRoot{i:02d}\n    {proof})'
    body = f"""module
public import ThreeClose
meta import ThreeInput
{imports}

set_option maxHeartbeats 10000000
set_option maxRecDepth 4096
open Ringing.Three

public theorem allSeeds : ClosedList roots := by
  have same : roots = {ROOTS} := by native_decide
  rw [same]
  exact {proof}
"""
    compile_lean('AllSeeds', body, recheck=True)


def setup():
    os.environ['LEAN_PATH'] = str(Path.cwd())
    os.environ['LEAN_NUM_THREADS'] = '1'
    if any(not shutil.which(t) for t in TOOLS):
        raise RuntimeError('Lean tools are missing. Check PATH.')


OLD = 'SixTotals OddParts PartEnds Repeated Pairs TwoParts Conclusion Single Remaining'.split()
TESTS = 'ThreeWalk ThreeFront ThreeJoints ThreeExtent ThreeTests'.split()
PROOF = 'ThreeLabels ThreeFits ThreeCircuit ThreeReduction'.split()


def bridge():
    # Uses the .c and .olean files from build-checker.
    for m in OLD+TESTS:
        compile_lean(m, module_source(m), c=True, recheck=True)
    modules = [m for m in BASE if m != 'ThreeRead']+OLD+TESTS
    run(['leanc', '-O3', '-shared', '-fPIC', '-DLEAN_EXPORTING',
         *(m+'.c' for m in modules), '-o', 'libChecks.so'], check=True)
    compile_lean('ThreeChecked', module_source('ThreeChecked'),
                 library='./libChecks.so', recheck=True)
    for m in PROOF:
        compile_lean(m, module_source(m), recheck=True)
    print(Path('ThreeReduction.log').read_text().strip())
    print(Path('ThreeChecked.log').read_text().strip())


def finish():
    compile_lean('ThreeComplete', module_source('ThreeComplete'), recheck=True)
    log = Path('ThreeComplete.log').read_text()
    print('Named result', log.split(' depends on axioms')[0])
    print('Native computation axioms', log.count('native_decide.ax'))
    print('See ThreeComplete.log for the full list.')


def stats(jobs):
    done = [j for j in jobs if j.trace().with_suffix('.stats').is_file()]
    a = [j.trace().with_suffix('.stats').read_text().split() for j in done]
    size = [2*sum(map(int, b[:3])) for b in a]
    for j, count in zip(done, size):
        if j.trace().is_file():
            assert j.trace().stat().st_size == count
    times = [float(f.read_text().split()[0]) for j in jobs
             if (f := Path(j.name+'.verified')).is_file()]
    print('Proofs', len(times), '/', len(jobs),
          'summed elapsed hours', round(sum(times)/3600, 2))
    print('Guides', len(done), '/', len(jobs),
          'failed trials, branches, terminals',
          [sum(int(b[i]) for b in a) for i in range(3)],
          'CPU hours', round(sum(float(b[3]) for b in a)/3600, 2),
          'MiB', sum(size)//1048576, 'Max MiB', max(size, default=0)//1048576)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=[
        'build-guide', 'guide', 'stats', 'build-checker', 'prove', 'merge',
        'combine', 'bridge', 'finish', 'run'])
    p.add_argument('-j', '--workers', type=int, default=1)
    p.add_argument('--roots', default='all', help='comma-separated root numbers, 0 to 75')
    p.add_argument('--recheck', action='store_true', help='also run leanchecker on each leaf')
    p.add_argument('--ready-only', action='store_true', help='prove only jobs whose guides exist')
    p.add_argument('--resume', action='store_true', help='continue an interrupted run with unchanged sources')
    args = p.parse_args()
    if not __debug__:
        p.error('run Python without -O')
    if args.workers < 1:
        p.error('give a positive number of workers')
    if Path.cwd() in (SRC, SRC.parent):
        p.error('use an empty directory outside the source directory')
    if args.stage == 'run' and not args.resume and any(Path.cwd().iterdir()):
        p.error('start in an empty build directory or use --resume for an unchanged computation')
    jobs = select(LEAVES, args.roots)
    if args.stage in ['build-checker', 'prove', 'merge', 'combine', 'bridge', 'finish', 'run']:
        setup()
    if args.stage == 'run':
        build_guide()
        build_checker()
        bridge()
        def test(j):
            guide(j)
            prove(j, args.recheck)
        batch(args.workers, jobs, test)
        batch(args.workers, select(TREES, args.roots), merge)
        if args.roots == 'all':
            combine()
            finish()
    elif args.stage == 'bridge':
        bridge()
    elif args.stage == 'finish':
        finish()
    elif args.stage == 'build-checker':
        build_checker()
    elif args.stage == 'prove':
        if args.ready_only:
            jobs = [j for j in jobs if j.trace().exists()]
        batch(args.workers, jobs, lambda j: prove(j, args.recheck))
    elif args.stage == 'merge':
        batch(args.workers, select(TREES, args.roots), merge)
    elif args.stage == 'combine':
        combine()
    elif args.stage == 'build-guide':
        build_guide()
    elif args.stage == 'guide':
        batch(args.workers, jobs, guide)
    elif args.stage == 'stats':
        stats(jobs)


if __name__ == '__main__':
    main()
