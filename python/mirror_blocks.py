"""Count blocks on starts fixed by (23)(45)(67) with reversal.

The five small examples suffice once the total number of possible starts
has been checked independently (class 92 in start-symmetry.md). No file
of previously classified families is needed. See mirror-blocks.md.
"""
import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path

from check_kinds import (BELLS, EVEN, NEXT, SRC, count, switches, summarize,
                         components, matchings)
from check_parts import ROWS, SLOW, ring

G = '1325476'
RELABEL = str.maketrans(BELLS,G)


def rev(r):
    return (r[0]+r[2]+r[1]+r[4]+r[3]+r[6]+r[5]).translate(RELABEL)


def joint(q):
    return (q[1]+q[0]+q[3]+q[2]).translate(RELABEL)


LABELS = sorted((r for r in EVEN if r[3:] <= rev(r)[3:]),key=lambda r:(r[3:],r))
BIT = {r:1<<i for i,r in enumerate(sorted(EVEN))}
NAMES = [str.maketrans(BELLS,g) for g in sorted(EVEN)
         if g.translate(RELABEL)==G.translate(str.maketrans(BELLS,g))]


def active(word):
    selected = {LABELS[3*j+int(c)] for j,c in enumerate(word)}
    starts = selected | set(map(rev,selected))
    assert len(starts)==len({r[3:] for r in starts})==840
    return starts


def route(starts):
    """Use one arbitrary matching at each joint, all bobs when both work."""
    assert len(starts)==len({r[3:] for r in starts})==840
    base = {}
    for q,v in SRC.items():
        options = matchings(starts,q)
        assert len(options) == 1+(v<=starts)
        if len(options)==2:
            bobs = {r[3:]:NEXT[r][1][3:] for r in v}
            assert bobs in options
            base.update(bobs)
        else:
            base.update(options[0])
    assert set(base)==set(base.values())
    return base


def fixed(starts,base):
    """Classify the axes using the fixed vertices and fixed directed edges."""
    index = {r[3:]:r for r in starts}
    h = {r:index[base[r[3:]]] for r in starts}
    assert set(h.values())==starts
    assert all(h[rev(v)]==rev(r) for r,v in h.items())
    here = {r for r in h if rev(r)==r}
    there = {r for r in h if h[r]==rev(r)}
    assert len(here)==24
    signed = Counter()
    for q,a in SRC.items():
        if joint(q)!=q:
            continue
        assert len(a & starts) < 3
        score = 0
        for r in a:
            if r in starts:
                score += 1 if rev(r) in NEXT[r] else -1
        assert score==len(a & there)
        signed[len(a & starts),score]+=1
    assert sum(signed.values())==24
    assert signed==({(0,0):24} if not there else {(0,0):8,(1,1):8,(2,2):8})
    return len(there)


def compulsory(starts,rows,free,base):
    """Test actual starts and calls common to an entire family at once."""
    present = starts-set().union(*(a for a,b in free))
    before = {(x,k):s for s in EVEN for k,x in enumerate(NEXT[s])}
    result = Counter()
    for length,r,word,_ in trace(starts,base):
        for c in word:
            k = int(c=='B')
            v = NEXT[r][k]
            if (r not in present or v not in present or
                    NEXT[r][1-k] in rows and before[v,1-k] in rows):
                break
            r = v
        else:
            normal = min(word[i:]+word[:i] for i in range(len(word)))
            result[normal]+=1
    return result


def mask(rows,tr):
    return sum(BIT[r.translate(tr)] for r in rows)


def add(pivots,n):
    while n:
        i = n.bit_length()
        if i not in pivots:
            pivots[i]=n
            return True
        n ^= pivots[i]
    return False


def distinct(families):
    """Two translates of binary spans meet iff their origins differ by a
    sum of the two sets of generators. Test every pair of families."""
    for a,u in families:
        p = {}
        assert all(add(p,i) for i in u)
    for (a,u),(b,v) in combinations(families,2):
        p = {}
        for x in u+v:
            add(p,x)
        assert add(p,a^b)
    return sum(1<<len(u) for a,u in families)


def copies(starts,rows,free,paired):
    seen = set()
    for tr in NAMES:
        key = mask(rows,tr)
        if key in seen:
            continue
        seen.add(key)
        images = [mask(a|b,tr) for a,b in free]
        yield mask(starts,tr),[images[i]^images[j] for i,j in paired]


def contract(base,changes):
    """Trace every path with no remaining choice. Count already closed circuits."""
    free = set().union(*(a.keys() for a in changes))
    fixed,ends = summarize({u:v for u,v in base.items() if u not in free})

    def shrink(p):
        return {u:ends.get(v,v) for u,v in p.items() if u in free}

    return fixed, list(components(shrink(base),[shrink(c) for c in changes]))


def state(p):
    k,d = summarize(p)
    return k,tuple(sorted(d.items()))


def combine(left,right):
    """The first entry records multiplicity. The second keeps one witness."""
    out,cache = {},{}
    for (na,a),(x,t) in left.items():
        for (nb,b),(y,u) in right.items():
            if (a,b) not in cache:
                assert not dict(a).keys() & dict(b).keys()
                cache[a,b] = state(dict(a+b))
            n,h = cache[a,b]
            key = n+na+nb,h
            out[key] = out.get(key,(0,0))[0]+x*y,t|u
    return out


def distribution(base,changes):
    groups = []
    for i,c in enumerate(changes):
        a,b = state({u:base[u] for u in c}),state(c)
        groups.append({a:(2,0)} if a==b else {a:(1,0),b:(1,1<<i)})
    while len(groups)>1:
        def ends(region):
            r = dict(next(iter(region))[1])
            return r.keys(),set(r.values())
        edge = list(map(ends,groups))

        def priority(pair):
            i,j = pair
            a,b = edge[i]
            c,d = edge[j]
            shared = len(a & d)+len(b & c)
            return bool(shared),shared,-len(groups[i])*len(groups[j]),-len(a)-len(c)

        i,j = max(combinations(range(len(groups)),2),key=priority)
        groups.append(combine(groups.pop(j),groups.pop(i)))
    g, = groups
    assert all(not a for n,a in g)
    assert sum(t for t,m in g.values())==1<<len(changes)
    n,m = min((k,m) for (k,_),(t,m) in g.items())
    test = dict(base)
    selected = []
    for i,c in enumerate(changes):
        if m>>i & 1:
            test.update(c)
            selected.append(next(iter(c)))
    assert count(test)==n
    return {k:t for (k,_),(t,m) in g.items()},selected


def census(base,changes):
    fixed_count,pieces = contract(base,changes)
    histogram,chosen = Counter({fixed_count:1}),[]
    for p,choices in pieces:
        hist,sel = distribution(p,choices)
        chosen.extend(sel)
        updated = Counter()
        for k,v in histogram.items():
            for j,w in hist.items():
                updated[k+j]+=v*w
        histogram=updated
    assert sum(histogram.values())==1<<len(changes)
    selected = [i for i,c in enumerate(changes) if set(c).intersection(chosen)]
    assert len(selected)==len(chosen)
    changed = dict(base)
    for i in selected:
        changed.update(changes[i])
    assert count(changed)==min(histogram)
    return histogram,selected,changed


def trace(starts,base):
    """An independent ring-through of a minimizing choice with symmetric calls."""
    index = {r[3:]:r for r in starts}
    h = {r:index[base[r[3:]]] for r in starts}
    assert all(h[rev(t)]==rev(r) for r,t in h.items())
    words,rows,pending = [],set(),set(starts)
    while pending:
        r = a = min(pending)
        word,part = '',set()
        while r in pending:
            pending.remove(r)
            part.add(r)
            t=h[r]
            call='P' if NEXT[r][0]==t else 'B'
            word+=call
            *six,end=ring(r,SLOW+('7' if call=='P' else '5'))
            assert end==t and set(six).isdisjoint(rows)
            rows.update(six)
            r=t
        assert r==a
        self = rev(a) in part
        assert self==(part==set(map(rev,part)))
        marks = sum((rev(z)==z)+(rev(z)==h[z]) for z in part)
        assert marks==2*self
        words.append((len(word)*6,a,word,self))
    assert rows==ROWS and len(words)==count(base)
    return sorted(words,reverse=True)


def part(word):
    starts=active(word)
    base=route(starts)
    free,rows,changes=switches(starts,base)
    qs=sorted(q for q in SRC if SRC[q]<=starts)
    assert len(changes)==len(free)+len(qs)
    owner={a:i for i,(a,b) in enumerate(free)}
    pairs=[]
    for i,(a,b) in enumerate(free):
        j=owner[frozenset(map(rev,a))]
        assert j!=i and free[j][1]==set(map(rev,b))
        if i<j:
            pairs.append((i,j))
    assert len(pairs)*2==len(free)
    grouped=[changes[i]|changes[j] for i,j in pairs]
    calls=changes[len(free):]
    for c,q in zip(calls,qs,strict=True):
        assert c=={r[3:]:NEXT[r][0][3:] for r in SRC[q]}
    fixed_edges=fixed(starts,base)
    forced=compulsory(starts,rows,free,base)
    assert forced['BBBBB']>=24 or forced['BBBPPBBBPP']>=12
    if len(free)==32:
        from mirror_example import SHORT
        present=starts-set().union(*(a for a,b in free))
        for head in SHORT:
            r=head
            for c in 'PBBBP'*2:
                assert r in present and NEXT[r][c=='P'] not in rows
                r=NEXT[r][c=='B']
            assert r==head
    # The union includes both choices at every exchange. The fixed
    # joints have identical sources whichever option is selected.
    for q,v in SRC.items():
        if q==joint(q):
            assert v & rows == v & starts
            assert all(not (a & v) for a,b in free)
    fixed_calls=[c|calls[qs.index(joint(q))] for c,q in zip(calls,qs) if q<joint(q)]
    assert len(fixed_calls)*2==len(calls)
    families=list(copies(starts,rows,free,pairs))
    loose,_,_=census(base,grouped+calls)
    strict,sel,chosen=census(base,grouped+fixed_calls)
    actual=set(starts)
    for k,(i,j) in enumerate(pairs):
        if k in sel:
            for t in (i,j):
                a,b=free[t]
                actual.difference_update(a)
                actual.update(b)
    witness=trace(actual,chosen)
    assert len(witness)==min(strict)
    assert sum(w[3] for w in witness)==(24+fixed_edges)//2
    return families,loose,strict,witness,forced


def main():
    if not __debug__:
        raise SystemExit('Use assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--show',action='store_true')
    parser.add_argument('--histogram',action='store_true')
    args=parser.parse_args()
    assert len(NAMES)==24 and len(LABELS)==1296
    for r in EVEN:
        p,b=NEXT[r]
        assert rev(rev(r))==r and rev(r) in EVEN
        assert NEXT[rev(p)][0]==NEXT[rev(b)][1]==rev(r)
        assert joint(p[:4])==rev(r)[:4]
    words=(Path(__file__).resolve().parents[1] / 'data' / 'mirror-five.txt').read_text().splitlines()
    assert len(words)==5 and all(len(s)==432 and set(s)<=set('012') for s in words)
    families,A,B=[],Counter(),Counter()
    for j,word in enumerate(words,1):
        family,a,b,example,forced=part(word)
        if j in (1,3):
            assert all(k%4==0 for k in b)
        f=len(family)
        families+=family
        print('Compulsory throughout',j,dict(forced))
        print(j,'labels',f,'starts',f<<len(family[0][1]),'any calls',f*sum(a.values()),
              'symmetric',f*sum(b.values()),'minima',min(a),min(b),'at minimum',
              f*a[min(a)],f*b[min(b)],'fixed blocks',sum(w[3] for w in example))
        for k,v in a.items():
            A[k]+=f*v
        for k,v in b.items():
            B[k]+=f*v
        if args.show and len(example)==20:
            for length,r,w,self in example:
                print(length,r,w,'self' if self else 'paired')
    total=distinct(families)
    print('Totals',total,sum(A.values()),sum(B.values()))
    print('At 20 blocks',A[20],B[20])
    assert total==1048710 and sum(B.values())==1275068550
    assert min(A)==min(B)==20 and A[20]==B[20]==3072
    assert all(B[k]<=A[k] for k in B)
    assert all(k%2==0 for k in A)
    assert min(k for k in B if k%4)==38
    assert sum(A.values())==4_449_586_118_790
    if args.histogram:
        for k in sorted(A):
            print(k,A[k],B[k])


if __name__=='__main__':
    main()
