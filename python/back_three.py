"""Ten of Saddleton's groups and the Q-sets at 5,039 and 5,002.

Use Python 3.10 or later, with assertions. No external packages.
See back-three.md. The 394, 424, Weeks's 468 and the printed 393
are all read independently of the table of results.
"""
import argparse
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

from check_394 import (START, BELLS, CALLING, U, printed, all_sets,
                       ring, change, passages)
from check_393 import SHORT, domains, read_table, route, weeks, reduction, cycles

HERE = Path(__file__).resolve().parents[1]
RIM = '12634'
ORDERS = {''.join(p) for x in RIM for p in permutations('57'+x)}
PAIRS = {a+b for a,b in permutations('123456',2)}
assert len(ORDERS)==len(PAIRS)==30


def rotate(t):
    return [t[i:]+t[:i] for i in range(3)]


def label(t):
    """Write the cyclic order of the actual back three with 5 first."""
    return next(s for s in rotate(t) if s[0]=='5')


def marked(r):
    return r[4:] in ORDERS


def next_pre(r,c):
    """From one pre-call row to the next, with five internal changes."""
    a,b,x,d,e,f,g = r
    return b+d+a+(e+x+f+g if c=='B' else f+x+g+e)


def before(x,short):
    if short and x==SHORT:
        assert ring(x,'-')[-1]=='3124567'
        return BELLS
    a,b,c,d,e,f,g=x
    return a+c+b+e+d+g+f


def shape(q):
    """N and F mean near to and far from the missing corner."""
    x,=set(RIM)-set(q)
    j=RIM.index(x)
    near=RIM[j-1]+RIM[(j+1)%5]
    return ''.join('N' if y in near else 'F' for y in q)


def exits(heads):
    """The two exits when U P U P makes a separate 192."""
    by_group=defaultdict(list)
    runs=Counter()
    for x in sorted(heads):
        r=ring(x,(U+'P')*2)
        assert r[96]==x[2:4]+x[:2]+x[4:] and r[96] in heads
        assert r[192]==x and len(set(r[:-1]))==192
        assert r[95][4:]==r[191][4:] in ORDERS
        by_group[label(r[95][4:])].append(r[95][:4])
        for i in (1,10):
            assert U[i:i+4]=='BBBB'
            v=r[5+6*i:5+6*(i+4):6]
            assert len({z[5:] for z in v})==1
            runs[v[0][5:]]+=1
    assert runs==Counter({k:1+('5' in k) for k in PAIRS})
    assert len(by_group)==10 and all(len(y)==2 for y in by_group.values())
    return {g:sorted(t) for g,t in by_group.items()}


def check_rows(s,t,counts,groups,short):
    """Use only necessary rows and a superset of all possible rows."""
    p={before(x,short) for x in s}
    u={before(x,short) for x in t}
    assert p<=u
    z={r for r in u if marked(r)}
    assert z<=p and len(z)==120
    assert all(next_pre(r,'P') in p for r in z)
    assert all(next_pre(r,c)==ring(change(r,c),'-')[-1] for r in z for c in 'PB')
    # The whole list of destinations is fixed. Even a formal link at
    # the gap between two blocks must respect the given front.
    blocks=defaultdict(list)
    for v in z:
        blocks[v[:4]].append(v)
    assert Counter(map(len,blocks.values()))=={1:20,2:20,3:20}
    assert {q for q,x in blocks.items() if len(x)==3}=={
        q for pair in groups.values() for q in pair}
    assert {q[1]+q[0]+q[3]+q[2] for q,n in counts.items() if n==3}=={
        q for q,x in blocks.items() if len(x)==3}
    assert Counter(r[4:] for r in z)==Counter({t:4 for t in ORDERS})
    by_group=defaultdict(Counter)
    for q,v in blocks.items():
        g,={label(r[4:]) for r in v}
        by_group[g][len(v)]+=1
        if len(v)==3:
            assert q in groups[g]
        order=sorted(v)
        dest=[next_pre(x,'P') for x in order]
        assert len(set(dest))==len(order)
        words=set()
        for perm in permutations(dest):
            w=''
            for x,y in zip(order,perm):
                w+=('P' if next_pre(x,'P')==y else 'B' if next_pre(x,'B')==y else '-')
            if w.count('-')<=1 and not (short and '-' in w):
                words.add(''.join(sorted(w)))
        expect=[set(),{'P'},{'PP'},{'PPP','BBB'}][len(v)]
        if not short:
            expect|=[set(),set(),{'-B'},{'-BP'}][len(v)]
        assert words==expect
    assert set(by_group)==set(groups)
    assert all(v=={1:2,2:2,3:2} for v in by_group.values())
    for q in map(''.join,permutations(RIM,4)):
        assert len(blocks[q])=={'FNFN':3,'NFNF':2,'FNNF':1}.get(shape(q),0)

    # No three consecutive pre-call rows linked by two bobs have 7
    # at the back. The last calling position before the short finish is checked separately.
    if short:
        assert [(r,c) for r in u for c in 'PB' if next_pre(r,c)=='3124567'
                ]==[('2351746','P')]
    b={r for r in u if next_pre(r,'B') in u}
    assert {r[5:] for r in b if next_pre(r,'B') in b}==PAIRS
    print('5,002' if short else '5,039','common',len(p),'possible',len(u),
          'marked',len(z),'ordered pairs for BB',len(PAIRS))
    return z


def repairs(rows,w):
    assert [(i+1,r,c) for i,(r,c) in enumerate(zip(rows,w)) if r[:4]=='3641']==[
        (32,'3641257','B'),(810,'3641572','P'),(840,'3641725','-')]
    for call,expect in [('P',[192,4848]),('B',[180,4860])]:
        g={r:next_pre(r,call if r[:4]=='3641' else c) for r,c in zip(rows,w)}
        assert g.keys()==set(g.values())
        lengths=sorted(6*len(t) for t in cycles(g))
        assert lengths==expect
        print('At 3641',call*3,'gives',*lengths)


def example(b,w,rows,z,groups):
    assert len(rows)==len(set(rows))==len(w)
    assert z=={r for r in rows if marked(r)}
    assert {r[5:] for j,r in enumerate(rows) if w[j:j+2]=='BB'}==PAIRS
    bob=Counter(r[:4] for r,c in zip(rows,w) if c=='B')
    full={q for q,n in bob.items() if n==3}
    assert full<={q for v in groups.values() for q in v}
    tally=Counter(r[4:] for r,c in zip(rows,w) if c=='B' and marked(r))
    q,extra=divmod(sum(tally.values()),3)
    assert len(full)==q and extra==int('-' in w and marked(rows[-1]))
    for g,v in groups.items():
        assert min(tally[t] for t in rotate(g))==len(full.intersection(v))
    assert (sum(tally.values()),q)=={391:(27,9),394:(28,9),424:(36,12),
                                     393:(30,10),468:(51,17)}[b]
    if b==393:
        assert tally==Counter(ORDERS)
    if b==394:
        assert tally==Counter(ORDERS-{'572','725'})
        assert [r for r,c in zip(rows,w) if c=='B' and marked(r)
                and r[:4] not in full]==['3641257']
        repairs(rows,w)
    print(b,'bobs,',sum(tally.values()),'with 5 and 7,',len(full),'fully bobbed Q-sets')
    return tally


def verify(write=False):
    counts,heads,sample=printed()
    sets=all_sets(counts)
    assert len(sets)==1024 and frozenset(sample) in sets
    inside=passages(heads,sets,counts)
    assert len(inside)==300
    groups=exits(heads)
    z=check_rows(frozenset.intersection(*sets),frozenset.union(*sets),
                 counts,groups,False)
    a,b=route(weeks()[1]),route(read_table()[1])
    _,pair=reduction(a,b)
    assert {frozenset(x[1]+x[0]+x[3]+x[2] for x in v) for v in pair}=={
        frozenset(v) for v in groups.values()}
    possible,fixed=domains(a)
    assert check_rows(fixed,possible,Counter(t[:4] for t in a),groups,True)==z
    table={}
    for b,start in [(394,START),(391,'5126374'),(424,'1325476')]:
        if b==394:
            w=''.join(CALLING.split())
        else:
            f=HERE / 'callings' / ('open-5039.txt' if b==424 else 'open-5039-391.txt')
            w=''.join(''.join(line.split()[-7:-1]) for line in f.read_text().splitlines()[-14:])
        v=ring(start,w)
        assert len(v)==len(set(v))==5040 and w.count('B')==b and w.endswith('-')
        table[b]=example(b,w,v[5::6],z,groups)
    for k,(w,v) in [(468,weeks()),(393,read_table())]:
        assert len(v)==5003 and len(set(v))==5002 and v[-1]==v[0]==BELLS
        table[k]=example(k,w,v[:-1:6],z,groups)
    columns=(394,424,468,393,391)
    data=['Back three\tFull Q-sets available\t'+'\t'.join(map(str,columns))]
    for g,v in sorted(groups.items()):
        turns=rotate(g)
        cols=[' '.join(str(table[b][v0]) for v0 in turns) for b in columns]
        data.append('\t'.join([' '.join(turns),' '.join(v),*cols]))
    text='\n'.join(data)+'\n'
    path=HERE / 'data' / 'back-three.tsv'
    if write:
        path.write_text(text)
    assert path.read_text()==text


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    verify(parser.parse_args().write)
