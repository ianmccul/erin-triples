"""Check the order-five and order-seven results in an empty directory.

Run with Python 3.10 or later. See README.md for toolchain requirements.
All the generated hypotheses and all of the search advice are checked.
"""
from pathlib import Path
from subprocess import PIPE, run
import sys

import tables

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'three'))
import jobs

JOIN = ['JoinSign', 'QSets', 'JoinData', 'JoinInstances', 'JoinTree']
LIB = './libJoin.so'


def make_proof(name, *, native=False, c=False):
    text = tables.generate() if name == 'JoinInstances' else (HERE/(name+'.lean')).read_text()
    jobs.compile_lean(name, text, c=c, library=LIB if native else None, recheck=True)


def build():
    jobs.build_checker()
    jobs.bridge()
    for m in JOIN:
        make_proof(m, c=True)
    names = [m for m in jobs.BASE if m != 'ThreeRead']+jobs.OLD+jobs.TESTS+JOIN
    run(['leanc', '-O3', '-shared', '-fPIC', '-DLEAN_EXPORTING',
         *(m+'.c' for m in names), '-o', LIB], check=True)
    make_proof('JoinChecked', native=True)
    make_proof('JoinProof')
    make_proof('Collection')


def search():
    jobs.build_guide()
    total = [0, 0, 0]
    for p, tag, seed in [(7,'Seven',[])] + [(5,'Five'+str(j),[276+j]) for j in range(3)]:
        trace = Path(tag.lower()+'.h')
        start = tables.extra(p)+seed
        text = tables.header(p)+' '.join(map(str,[len(start),*start]))+'\n'
        res = run(['./guide',trace], input=text, text=True, stdout=PIPE, check=True)
        print('guide', tag, res.stdout.strip(), flush=True)
        counts = list(map(int, res.stdout.split()[:3]))
        assert trace.stat().st_size == 2*sum(counts)
        total = [a+b for a,b in zip(total,counts)]
        make_proof('Pass'+tag, native=True)
    print('Failed choices, branches and complete assignments', total, flush=True)
    make_proof('JoinFinish')
    print(Path('JoinFinish.log').read_text().strip())


def main():
    if not __debug__:
        raise SystemExit('Use assertions')
    if any(Path.cwd().iterdir()):
        raise SystemExit('Please run this script in a new empty directory')
    jobs.setup()
    build()
    search()


if __name__ == '__main__':
    main()
