"""The original five pairing marks. No catalogue and no symmetry assumption.

Use Python 3.10+ with assertions. Run with no options for the subdivision.
A SAT solver is needed only for the final subproblems.
"""
import argparse
from collections import defaultdict, deque
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

from two_thirties import (EVEN, FIVE, FIX, ID, NEXT, BACK, PRINTED, act, arc,
                           changes, circuit, selections)

RING = PRINTED[0]
EXCEPT = (RING[3],RING[4],'1245367')
STARTS = selections()['pair',FIVE[0]]
W = len(EVEN)
ACTIONS = sorted(h for h in EVEN if h[-1]=='7' and {act(x,h) for x in STARTS}==STARTS)


def formula():
    # 1..2520 are starts. The next three ranges are P, B and F.
    # F marks the link at the possible gap, as in two_thirties.py.
    def exactly_one(d):
        yield tuple(d)
        for a,b in combinations(d,2):
            yield (-a,-b)
    for x in sorted(STARTS):
        yield (ID[x],)
    for back in BACK.values():
        yield from exactly_one([ID[x] for x in back])
    pre = defaultdict(list)
    for x,options in changes():
        d = [-ID[x]]
        for i,y in enumerate(options):
            v = arc(x,i)
            pre[y].append(v)
            d.append(v)
        yield from exactly_one(d)
    for y in EVEN:
        yield from exactly_one([-ID[y]]+pre[y])
    # If F occurs here or earlier in the ordering, set the flag.
    # A flag already set prohibits another F.
    for x in EVEN:
        v = arc(x,2)
        flag = v+W
        yield (-v,flag)
        if x!=EVEN[0]:
            yield (-v,-(flag-1))
            yield (-(flag-1),flag)
    for x in EVEN:
        v = circuit(x)
        if x==min(v):
            yield tuple(-arc(z,1) for z in v)


def verify_split(cnf):
    # Demonstrate a conflict using only forced literals.
    units, watch = [], defaultdict(list)
    for row in cnf:
        if len(row)==1:
            units.append(row[0])
        for z in row:
            watch[-z].append(row)

    def contradiction(hypotheses):
        seen = set()
        queue = deque(units+hypotheses)
        while queue:
            x = queue.popleft()
            if x in seen:
                continue
            if -x in seen:
                return True
            seen.add(x)
            for row in watch[x]:
                if any(x in seen for x in row):
                    continue
                free = [x for x in row if -x not in seen]
                if not free:
                    return True
                if len(free)==1:
                    queue.append(free[0])
        return False
    forbidden = [-arc(x,2) for x in EXCEPT]
    for x in RING[:3]:
        for i in (0,2):
            assert contradiction(forbidden+[arc(x,i)])
    assert len(ACTIONS)==12 and set().union(*(set(circuit(act(RING[0],h))) for h in ACTIONS))==FIX
    assert len({act(x,h) for x in EXCEPT for h in ACTIONS})==36
    assert len({act(x,h) for x in RING[-2:] for h in ACTIONS})==24
    # The five lists in question differ only in the names.
    images = {frozenset(act(x,h) for x in STARTS) for h in EVEN if h[-1]=='7'}
    assert {selections()['pair',m] for m in FIVE}<=images


def plans():
    pairs = [tuple(act(x,h) for x in RING[-2:]) for h in ACTIONS]
    assert pairs[0]==RING[-2:]
    seen = set()
    for chosen in product(*pairs):
        ordered = tuple(sorted(chosen))
        if ordered in seen:
            continue
        images = {tuple(sorted(act(x,h) for x in ordered)) for h in ACTIONS}
        assert ordered in images and seen.isdisjoint(images)
        seen.update(images)
        name = 'P'+''.join(str(v.index(x)) for x,v in zip(chosen,pairs))
        yield name,len(images),[arc(x,0) for x in ordered]
    assert seen=={tuple(sorted(v)) for v in product(*pairs)}
    # If any exceptional marker occurs, send its ring to RING.
    # No other ring can then have one. These branches can overlap
    # the all-plain-choices branches, which is harmless for exclusion.
    for i,x in enumerate(EXCEPT):
        for chosen in product(*pairs[1:]):
            name = 'F'+str(i)+''.join(str(v.index(x)) for x,v in zip(chosen,pairs[1:]))
            yield name,1,[arc(x,2)]+[arc(y,0) for y in sorted(chosen)]


def details():
    cnf = list(formula())
    assert len(cnf)==46822 and max(abs(x) for c in cnf for x in c)==5*W
    verify_split(cnf)
    plan = list(plans())
    assert len({r for r,m,d in plan})==len(plan)==368+3*2048
    assert sum(m for r,m,d in plan if r[0]=='P')==4096
    return cnf,plan


def prefix(cnf):
    # Every case adds twelve unit clauses.
    head = f'p cnf {5*W} {len(cnf)+12}\n'
    return head.encode()+b''.join((' '.join(map(str,r))+' 0\n').encode() for r in cnf)


def content(base, given):
    assert len(given)==12
    return base+b''.join(f'{x} 0\n'.encode() for x in given)



def proof(data, solver, checker):
    # The derivation is streamed. A successful process exit on its own
    # is not enough. Require the check of the final empty clause.
    import re
    from subprocess import PIPE, Popen, run
    from tempfile import TemporaryDirectory, TemporaryFile
    with TemporaryDirectory() as d, TemporaryFile() as err:
        path = Path(d)/'trial.cnf'
        path.write_bytes(data)
        with path.open('rb') as source, Popen([solver],stdin=source,stdout=PIPE,stderr=err) as p:
            try:
                checked = run([checker,str(path)],stdin=p.stdout,capture_output=True)
            finally:
                p.stdout.close()
            status = p.wait()
        err.seek(0)
        log = err.read().decode()
        assert not status and not checked.returncode, (log,checked.stderr)
        result = re.fullmatch(
            r'Verified the empty clause from 46834 clauses on 12600 variables, '
            r'(\d+) additions and (\d+) hints\.\n',checked.stdout.decode())
        assert result, checked.stdout
        return tuple(map(int,result.groups()))



def audit(base,plan):
    import csv
    import lzma
    path = Path(__file__).resolve().parent.parent/'data'/'break-thirties.tsv.xz'
    totals = [0,0]
    with lzma.open(path,'rt') as f:
        rows = csv.reader(f,delimiter='\t')
        assert next(rows)==['Case','Copies','Input SHA256','Additions','Hints']
        for record,(key,m,units) in zip(rows,plan,strict=True):
            k,weight,digest,n,h = record
            assert k==key and int(weight)==m
            assert digest==sha256(content(base,units)).hexdigest()
            assert int(h)>=int(n)>0
            totals[0] += int(n)
            totals[1] += int(h)
    print('Reconstructed all',len(plan),'cases and checked their hashes.')
    print('Recorded proof sizes',totals[0],'additions and',totals[1],'hints.')


def repeat(cnf,plan,name):
    from pysat.solvers import Solver
    from itertools import groupby
    n = 0
    for _,cases in groupby(plan,lambda p:p[0][:2] if p[0][0]=='F' else 'P'):
        with Solver(name=name,bootstrap_with=cnf) as s:
            for key,m,d in cases:
                if s.solve(assumptions=d) is not False:
                    raise RuntimeError('No exclusion for '+key)
                n += 1
                if n%100==0:
                    print(n,'cases excluded',flush=True)
    print('Independently solved',n,'cases. No possible set of starts.')


def main():
    from fnmatch import fnmatchcase
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--pysat',metavar='SOLVER',help='repeat with a Python SAT solver, e.g. cadical195')
    modes.add_argument('--lrat',nargs=2,metavar=('SOLVER','CHECKER'),
                       help='regenerate and check LRAT derivations')
    modes.add_argument('--cnf',nargs=2,metavar=('CASE','PATH'),help='write one DIMACS problem')
    p.add_argument('--only',nargs='+',help="cases to repeat, e.g. 'F0*' or P000000000000")
    a = p.parse_args()
    if not __debug__:
        p.error('Enable Python assertions.')
    if a.only and not (a.pysat or a.lrat):
        p.error('--only needs --pysat or --lrat')
    cnf,cases = details()
    base = prefix(cnf)
    audit(base,cases)
    if a.cnf:
        tag,path = a.cnf
        unit = {k:d for k,_,d in cases}
        if tag not in unit:
            p.error('Unknown case '+tag)
        with Path(path).open('xb') as f:
            f.write(content(base,unit[tag]))
        print('Wrote',tag,'to',path)
        return
    if a.only:
        for pattern in a.only:
            if not any(fnmatchcase(k,pattern) for k,_,_ in cases):
                p.error('No case matches '+pattern)
        cases = [r for r in cases if any(fnmatchcase(r[0],q) for q in a.only)]
    if a.pysat:
        repeat(cnf,cases,a.pysat)
    elif a.lrat:
        solver,checker = [str(Path(v).resolve()) for v in a.lrat]
        for i,(key,m,d) in enumerate(cases,1):
            counts = proof(content(base,d),solver,checker)
            if i<4 or i%100==0 or i==len(cases):
                print('Verified',i,key,*counts,flush=True)
        print('Checked',len(cases),'derivations of the empty clause.')
    else:
        print('Checked the subdivision and records only. Use --pysat or --lrat to repeat exclusions.')


if __name__=='__main__':
    main()
