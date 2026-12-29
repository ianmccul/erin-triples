"""Recognise a bobs-only open extent by its six starts with 6 in sixths.

See sixth-place.md. Python 3.10+, C++20, assertions on. No census needed.
"""
from collections import Counter
from math import comb
from pathlib import Path
import argparse
import subprocess

from check_kinds import DST, EVEN, NEXT, SRC
from check_parts import BELLS
from open_5039 import record
from twenty_open import RENAMES, family, ours
from twenty_rule import FRONTS, INDEX, ROWS6, tables, verify_tables

HERE = Path(__file__).resolve().parents[1]
# The coordinates of the construction in sixty-plains.md. We use them
# internally so that the 120 rows can be generated in two different ways.
TO_424 = '7124653'
TO_TABLE = '1256734'


def place(x, p):
    return ''.join(x[int(i)-1] for i in p)


def orbit():
    """The sixty sources, and the start reached from each by a bob."""
    todo = ['1246753']
    for x in todo:
        for p in ('4352167', '4253761'):
            y = place(x,p)
            if y not in todo:
                todo.append(y)
    s = set(todo)
    t = {NEXT[x][1] for x in s}
    assert len(s)==len(t)==60 and not s&t and s|t<=EVEN
    assert all(x[5]=='5' for x in s|t)
    return s|t


def names(rows, g):
    tr = str.maketrans(BELLS,g)
    return {x.translate(tr) for x in rows}


def check_list(write=False):
    original = orbit()
    goal = names(original, TO_424)
    w, starts = ours(424)
    rows = record(w)[::6]
    assert set(rows)==starts
    assert goal=={x for x in rows if x[5]=='6'} and len(goal)==120
    out = ['Six\tChange number\tStart']
    for i,x in enumerate(rows):
        if x in goal:
            out.append(f'{i+1}\t{6*i}\t{x}')
    f = HERE / 'data' / 'sixth-place.tsv'
    text = '\n'.join(out)+'\n'
    if write:
        f.write_text(text)
    assert text==f.read_text()
    # Other published examples can be compared using precisely the same
    # names that line up the twenty long passages.
    for b in (391,394,406,424):
        _, active = ours(b)
        p = RENAMES[b].translate(str.maketrans(RENAMES[424],BELLS))
        assert p in EVEN and goal<=names(active,p)
        print(b, 'rename to',p,'bell in sixths', p.index('6')+1)
    # This covers all 1,024 sets of starts, all choices of Q-sets, and
    # all joins. None of these starts is involved in an exchange.
    case = family(None)
    wanted = names(original, TO_TABLE)
    assert TO_TABLE in EVEN and wanted=={x for x in case.starts if x[5]=='7'}
    assert all(not (a|b)&wanted for a,b in case.free)
    assert TO_TABLE.translate(str.maketrans(BELLS,'6142357')) == (
        TO_424.translate(str.maketrans(BELLS,RENAMES[424])))
    return sorted(original)


def pairing_profiles(write=False):
    """In the common labels the particular bell is 7, in either direction."""
    from five_pairings import pairs, fits
    from pairing_check import profile, nextrow
    from twenty_open import target
    def ends(s):
        # The place order of 3.1.3.1.3, an involution.
        return {place(r,'1325476') for r in s}
    def check(s):
        assert profile(s)==(15,)*6+(5,)
        assert profile(ends(s))==(15,)*6+(5,)
        for end in (False, True):
            z=[pairs(x,end) for x in s if x[6 if end else 5]=='7']
            assert len(z)==120 and all(fits(p) for p in z)
            assert sorted(Counter(z).values())==[24]*5

    case=family(None)
    common=case.starts-set().union(*(a for a,b in case.free))
    whole=case.starts|set().union(*(b for a,b in case.free))
    assert (len(common),len(whole))==(800,880)
    for s in (common,whole):
        check(names(s,'6142357'))
    print('Intersection and union give the same seven pairing counts',*(15,)*6,5)
    comparison=names(orbit(),TO_424.translate(str.maketrans(BELLS,RENAMES[424])))
    assert comparison=={r for r in names(common,'6142357') if r[5]=='7'}
    passages={r for v in target().values() for r in v[::6]}
    assert len(passages)==320 and len(comparison & passages)==60
    # The 469 starts at 1234756 in the construction in sixty-plains.md.
    where={b:RENAMES[b] for b in (391,394,406,424)}
    where[469]='1234756'.translate(str.maketrans(BELLS,'6135742'))
    lookup={}
    for b,g in where.items():
        w,s=ours(b)
        assert set(record(w)[::6])==s
        h=names(s,g)
        check(h)
        assert comparison=={r for r in h if r[5]=='7'}
        print('Wren names',b,g,'watch bell',g.index('7')+1)
        order=record(w)[5::6]
        lookup[str(b)]={x.translate(str.maketrans(BELLS,g)):6*i+5 for i,x in enumerate(order)}
        assert set(lookup[str(b)])==ends(h)

    for n,w in [line.split() for line in (HERE / 'callings' / '5002-openings.txt').read_text().splitlines()]:
        if n not in ('393','468'):
            continue
        r=BELLS
        steps={}
        for i,c in enumerate(w):
            assert r not in steps
            steps[r]=6*i
            r=nextrow(r,c)
        assert r==BELLS and len(steps)==834
        lookup[n]=steps

    core=ends(names(common,'6142357'))
    rows={x for x in core if x[5]=='7'}
    last={x for x in core if x[6]=='7'}
    assert len(rows)==len(last)==120
    for n,s in lookup.items():
        assert rows=={x for x in s if x[5]=='7'}
        absent={'3152467'} if n in ('393','468') else set()
        assert last-absent=={x for x in s if x[6]=='7'}

    # Positions are changes already rung. The 5,039 includes the row
    # immediately before the missing last decision.
    columns=['393','468','391','394','406','424','469']
    sheet=['Row\tPairs\t'+'\t'.join(columns)]
    for x in sorted(rows,key=lambda r: lookup['393'][r]):
        assert fits(pairs(x))
        sheet.append('\t'.join([x,' '.join(pairs(x)),*(str(lookup[b][x]) for b in columns)]))
    path=HERE / 'data' / 'pairing-rows.tsv'
    text='\n'.join(sheet)+'\n'
    if write:
        path.write_text(text)
    assert path.read_text()==text
    print('Same 120 pre-call rows at all seven callings, and 119 in sevenths')


def group(rows):
    idx = {r:k for k,r in enumerate(rows)}
    g = {}
    for p in sorted(EVEN):
        rename = str.maketrans(BELLS,p)
        xs = [x.translate(rename) for x in rows]
        if all(v in idx for v in xs):
            g[p] = tuple(idx[x] for x in xs)
    assert len(g)==len(set(g.values()))==60 and BELLS in g
    maps = set(g.values())
    assert all(tuple(h[j] for j in k) in maps
               for h in g.values() for k in g.values())
    return g


def inputs(rows):
    # Transform the two tables by every renaming fixing this set of 120.
    # They give seven possibilities, one of type 4 and six of type 6.
    g = group(rows)
    six, four = tables()
    refs = []
    for n, size in ((four,1),(six,6)):
        t = str.maketrans(BELLS,TO_TABLE)
        lab = {q:n[q.translate(t)] for q in FRONTS}
        choices = set()
        for p in g:
            rename = str.maketrans(BELLS,p)
            choices.add(tuple(lab[q.translate(rename)] for q in FRONTS))
        assert len(choices)==size
        refs.extend(sorted(choices))
    assert len(set(refs))==7
    for j,q in enumerate(FRONTS):
        src = sorted(SRC[q])
        dst = []
        for x in src:
            y, = DST[q]-set(NEXT[x])
            dst.append(y)
        assert set(dst)==DST[q] and len(dst)==3
        yield ' '.join(map(str,[*(INDEX[r] for r in src+dst),*(n[j] for n in refs)]))
    suffix = {}
    for x in ROWS6:
        suffix.setdefault(x[3:],[]).append(INDEX[x])
    assert len(suffix)==840
    for a in suffix.values():
        assert len(a)==3
        yield ' '.join(map(str,a))
    yield ' '.join(str(INDEX[x]) for x in rows)
    yield str(len(g))
    for im in g.values():
        yield ' '.join(map(str,im))


def audit(lines,k):
    counts = {}
    workers = set()
    for line in lines:
        op,*fields=line.split()
        assert op=='radius' and len(fields)==8, line
        r,i,n,reps,w,nodes,probes,depth = map(int,fields)
        assert 0<=r<=k and 0<=i<n and (r,i) not in counts
        assert min(reps,w,nodes,probes,depth)>=0 and reps<=w<=60*reps
        workers.add(n)
        counts[r,i] = reps,w,nodes,probes,depth
    n, = workers
    assert len(counts)==n*(k+1)
    for r in range(k+1):
        cases,weight,nodes,trials,depth = zip(*(counts[r,i] for i in range(n)))
        assert sum(weight)==comb(120,r)
        print(r,'missing',sum(cases),'cases',sum(weight),'subsets',
              sum(nodes),'nodes',sum(trials),'probes, depth',max(depth))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('misses',type=int,nargs='?',default=0,choices=range(10))
    p.add_argument('--write',action='store_true')
    p.add_argument('--profiles',action='store_true',help='also check the five callings in the common naming')
    p.add_argument('--input',type=Path)
    p.add_argument('--solver',type=Path)
    p.add_argument('--verify',nargs='+',type=Path)
    args=p.parse_args()
    rows=check_list(args.write)
    if args.profiles:
        pairing_profiles(args.write)
    data='\n'.join(inputs(rows))+'\n'
    if args.input:
        args.input.write_text(data)
    verify_tables()
    if args.solver:
        v=subprocess.run([args.solver.resolve(strict=True),str(args.misses)],
                         check=True, input=data, text=True,stdout=subprocess.PIPE)
        audit(v.stdout.splitlines(),args.misses)
    if args.verify:
        audit((s for f in args.verify for s in f.read_text().splitlines()),args.misses)


if __name__=='__main__':
    main()
