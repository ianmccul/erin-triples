"""Generate the finite reflection problem and a size-432 checker.

The functions below use the same propagation algorithm as the
three-part check, with a larger grid. All tables and advice are
checked in Lean, including the coverage of the initial assignments.
"""
from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
THREE = HERE.parent/'three'
sys.path.insert(0, str(THREE))

from short_check import BELLS, even, step

MIRROR = '1325476'
MAP = str.maketrans(BELLS, MIRROR)


def reverse(r):
    return ''.join(r[i] for i in [0,2,1,4,3,6,5]).translate(MAP)


@cache
def problem():
    rows = sorted(''.join(p) for p in permutations(BELLS) if even(p))
    reps, owner, pin = [], {}, []
    for r in sorted(rows, key=lambda u: (u[3:],u)):
        t = reverse(r)
        if t[3:] < r[3:]:
            continue
        i = len(reps)
        reps.append(r)
        owner[r] = i
        if t[3:] != r[3:]:
            owner[t] = i
        if t == r:
            pin.append(i)
    assert set(owner) == set(rows) and len(reps) == 1296 and len(pin) == 24
    go = {r:(step(r,'P'),step(r,'B')) for r in rows}
    src = defaultdict(list)
    for r,(p,b) in go.items():
        assert p[:4] == b[:4]
        assert go[reverse(p)][0] == go[reverse(b)][1] == reverse(r)
        src[p[:4]].append(r)
    sites, tables, special = [], [], []
    for q,v in sorted(src.items()):
        other = (q[1]+q[0]+q[3]+q[2]).translate(MAP)
        if q > other:
            continue
        sites.append(v[0])
        dest = [go[r][0] for r in v]
        columns = sorted({owner[r] for r in v+dest})
        if q == other:
            special.extend(owner[r] for r in v)
        mask = 0
        for bits in range(1<<len(columns)):
            yes = {k for i,k in enumerate(columns) if bits>>i & 1}
            if len({k//3 for k in yes}) != len(yes):
                continue
            if any(all(3*j+t in columns and 3*j+t not in yes for t in range(3))
                   for j in {k//3 for k in columns}):
                continue
            a = [r for r in v if owner[r] in yes]
            b = [r for r in dest if owner[r] in yes]
            if len(a) == len(b) and any(all(t in go[r] for r,t in zip(a,w))
                                        for w in permutations(b)):
                mask |= 1<<bits
        tables.append([mask,*columns])
    assert len(tables) == 432 and len(set(special)) == len(special) == 72
    counts = Counter(i for _,*cols in tables for i in cols)
    assert max(counts.values()) <= 2
    return reps, owner, pin, sites, tables, special


def header():
    return '432 432 0\n\n'+''.join(
        ' '.join(map(str,[len(s)-1,*s]))+'\n' for s in problem()[4])


@cache
def stabilizer():
    out = []
    for g in permutations(BELLS):
        if not even(g):
            continue
        r = ''.join(g)
        if MIRROR.translate(str.maketrans(BELLS,r)) == r.translate(MAP):
            out.append(r)
    assert len(out) == 24
    return out


@cache
def splitting():
    reps, owner = problem()[:2]
    maps = [[owner[r.translate(str.maketrans(BELLS,g))] for r in reps]
            for g in stabilizer()]
    j = next(i for i,r in enumerate(reps) if r[3:] == '2467')
    slots = sorted({v[j]//3 for v in maps})
    assert len(slots) == 12
    # For each word, record the number of a seed and an even naming
    # carrying the seed's chosen starts into that word.
    seeds = []
    address = [-1]*3**len(slots)
    for v in product(range(3), repeat=len(slots)):
        n = 0
        for x in v:
            n = 3*n+x
        if address[n] >= 0:
            continue
        seed = [3*i+x for i,x in zip(slots,v)]
        for h,m in enumerate(maps):
            index = 0
            for i,w in zip(slots,sorted(m[j] for j in seed)):
                assert w//3 == i
                index = 3*index+w%3
            assert address[index] == -1 or address[index]//24 == len(seeds)
            address[index] = 24*len(seeds)+h
        seeds.append(seed)
    assert len(seeds)==22329 and min(address)>=0
    return slots, seeds, address


def sized(text):
    # Literal codes, vector lengths and guide opcodes. Replacement
    # is simultaneous. The two checks live in distinct namespaces.
    values = {280:432,560:864,839:1295,840:1296,1120:1728,1400:2160,1680:2592}
    text = re.sub(r'\b(?:'+'|'.join(map(str,values))+r')\b',
                  lambda m:str(values[int(m[0])]), text)
    if 'namespace Ringing.Three' in text:
        # Negative literals now run to 2591. Store each in twelve bits.
        text = re.sub(r'\b11\b','12',text).replace('2047','4095')
    text = text.replace('Ringing.Three','Ringing.Wide')
    for name in ['Search','Machine','Tables']:
        text = text.replace('Three'+name,'Wide'+name)
    return text


def make_guide():
    text = sized((THREE/'guide.cpp').read_text()).replace('D = 1024,','D = 2048,')
    text = text.replace('capacity = 16384','capacity = 32768')
    Path('advice').mkdir(exist_ok=True)
    Path('guide.cpp').write_text(text)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    r,owner,pin,sites,tables,special=problem()
    print(len(r),len(pin),Counter((len(t)-1,t[0].bit_count())for t in tables))
    print(Counter(i for i in Counter(j for _,*s in tables for j in s).values()))
    print(splitting()[0])
    make_guide()
    Path('header').write_text(header())
    with Path('roots').open('w')as o:
        for seed in splitting()[1]:
            print(len(seed)+len(pin),*pin,*seed,file=o)

# All sources for the checks are generated in the build directory.
# Each worker evaluates one consecutive batch. Split into 32 roots so
# no Lean module has to retain all the large certificates.
BATCH = 32


def lean_input():
    reps,owner,pin,sites,tables,special = problem()
    slots,seeds,address = splitting()
    def text(rows):
        return '"\n'+'\n'.join(' '.join(map(str,l))for l in rows)+'\n"'
    def grouped(a, n=10):
        return text([a[i:i+n] for i in range(0,len(a),n)])
    names = list(map(int, stabilizer()))
    return f"""module
public import JoinData
public import WideTables

@[expose] public section
/-! Generated by prepare.py. The checker tests this data on the rows. -/
set_option autoImplicit false
namespace Ringing.Wide
def labels := ((Three.lines {grouped(reps)}).flatten.map Three.decimal).toArray
def joints := ((Three.lines {grouped(sites)}).flatten.map Three.decimal).toArray
def tables := (Three.lines {text(tables)}).map fun l => (l.headD 0,l.drop 1)
def fixed : List Nat := {pin}
def suspects : List Nat := {special}
def slots : List Nat := {slots}
def anchorNames := ({names} : List Nat).map Three.decimal
def roots := (Three.lines {text(seeds)}).toArray
def batchSize : Nat := {BATCH}
end Ringing.Wide
"""


def addressing():
    data = splitting()[2]
    text = '\n'.join(' '.join(map(str,data[i:i+48]))for i in range(0,len(data),48))
    return f"""module
public import ThreeInput

@[expose] public section
namespace Ringing.Wide
def address := (Three.lines "
{text}
").flatten.toArray
end Ringing.Wide
"""


def build_inputs():
    for name in ['Search','Machine','Tables']:
        body = sized((THREE/('Three'+name+'.lean')).read_text())
        Path('Wide'+name+'.lean').write_text(body)
    Path('WideInput.lean').write_text(lean_input())
    Path('Address.lean').write_text(addressing())
