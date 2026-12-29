"""Combine the three-part calculation with the other renamings.

Run after triplet.py in the same build directory. The optional two
stages allow the order-five and order-seven checks to run while the
larger calculation is in progress.
"""
import argparse
from pathlib import Path
from subprocess import run
import check
from check import jobs


def build():
    if not Path('TripleProof.olean').is_file():
        raise SystemExit('First build the templates with triplet.py')
    check.make_proof('JoinInstances',c=True)
    extra = ['Collection','PairsSign','Exchange','NormalForms']
    for m in extra:
        check.make_proof(m,c=True)
    check.make_proof('Stable')
    names = [m for m in jobs.BASE if m!='ThreeRead']+jobs.OLD+jobs.TESTS+check.JOIN+extra
    run(['leanc','-O3','-shared','-fPIC','-DLEAN_EXPORTING',
         *(m+'.c' for m in names),'-o',check.LIB],check=True)
    check.make_proof('NormalChecked',native=True)
    check.make_proof('JoinChecked',native=True)
    check.search()
    for m in ['Exchange','Stable']:
        print(Path(m+'.log').read_text().strip())


def finish():
    if not Path('TripleFinish.olean').is_file():
        raise SystemExit('Finish triplet.py in the same directory first')
    check.make_proof('NoNames')
    log = Path('NoNames.log').read_text()
    print('Result',log.split(' depends on axioms')[0])
    print('Native computation axioms',log.count('native_decide.ax'))
    print('See NoNames.log for the full list.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',nargs='?',default='run',choices=['build','finish','run'])
    args=parser.parse_args()
    if not __debug__:
        parser.error('Use assertions')
    if Path.cwd() in (check.HERE,check.HERE.parent,jobs.SRC):
        parser.error('use the separate build directory from triplet.py')
    jobs.setup()
    if args.stage in ('build','run'):
        build()
    if args.stage in ('finish','run'):
        finish()
