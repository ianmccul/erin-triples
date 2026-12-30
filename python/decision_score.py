"""How many actual calls of a 5,002 can be kept in each known 5,039?

We count one match for a row immediately before a calling position and the
letter made from it, after ONE common renaming. Order is free.
See decision-sets.md and decision_score.cpp.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

from decision_sets import (BELLS, FULL, ID, ROWS, SHORT, arrangement, bank, calling,
                           compress, end, long_rows, rename, reverse, short_rows)

HERE=Path(__file__).resolve().parents[1]


def assign(s,rev):
    """Fixed letters and free triples in the bit order of the forward
    5,002. A reversed call starts at its old arrival row."""
    qs,edges,fixed,_=arrangement(s,SHORT)
    tr=str.maketrans(BELLS,'3215476')
    def flip(x):
        return BELLS if x==BELLS else end(x).translate(tr)
    give={flip(y) if rev else x:'PB'[edges[x].index(y)] for x,y in fixed.items()}
    if rev:
        for j,u in enumerate(qs):
            a,b=({flip(edges[r][t]) for r in u} for t in range(2))
            assert a==b
            qs[j]=sorted(a)
    assert len(give)==774 and (set(give)|set().union(*qs))==(reverse(s) if rev else s)
    return give,qs


def mask(letters):
    return sum(1<<(2*ID[r]+int(c=='B')) for r,c in letters.items())


@cache
def _moves():
    return tuple(generate_moves())


def moves():
    return iter(_moves())


def generate_moves():
    """A renaming outside these 20 moves loses at least 170 rows."""
    core,total,pairs,choices,small=bank()
    for rev in (False,True):
        common=frozenset.intersection(*(reverse(s) if rev else s for s in small))
        lost={g:len(rename(common,g)-total) for g in ROWS}
        found=sorted(g for g,k in lost.items() if k==int(rev))
        assert len(found)==10 and min(k for k in lost.values() if k!=int(rev))>=170
        for g in found:
            yield rev,g


def templates():
    """In every short setting the 20 free triples go to exactly the
    same 20 triples, possibly in a different order."""
    core,total,pairs,choices,small=bank()
    reference=next(iter(choices))
    qs=arrangement(reference,FULL)[0]
    qid={frozenset(q):j for j,q in enumerate(qs)}
    assert len(qid)==20
    active=list(moves())
    tr=[str.maketrans(BELLS,g) for _,g in active]
    perms={}
    jobs=[]
    for s,i in small.items():
        for rev in (False,True):
            fixed,v=assign(s,rev)
            for h,(t,g) in enumerate(active):
                if t!=rev:
                    continue
                ids=tuple(qid[rename(q,g)] for q in v)
                assert sorted(ids)==list(range(20)) and perms.setdefault(h,ids)==ids
                actual={r.translate(tr[h]):c for r,c in fixed.items()}
                bits=mask(actual)
                assert bits.bit_count()==774
                jobs.append((bits,i,h))
    assert len(jobs)==10240 and len(perms)==20
    return qs,perms,jobs


def representatives():
    core,total,pairs,choices,small=bank()
    group=[g for rev,g in moves() if not rev]
    assert all(rename(total,g)==total for g in group)
    seen=set()
    for s,i in choices.items():
        if i in seen:
            continue
        orbit={choices[rename(s,g)] for g in group}
        assert i in orbit and not orbit&seen and 10%len(orbit)==0
        seen.update(orbit)
        yield s,i,len(orbit)
    assert len(seen)==1024


def full_case(s):
    qs,edges,fixed,all_cuts=arrangement(s,FULL)
    letters={x:'PB'[edges[x].index(y)] for x,y in fixed.items()}
    cost,dest,cuts=compress(s,FULL)
    src={ID[x]:(x,y) for x,y,_,_ in all_cuts}
    assert len(src)==len(all_cuts)
    fixed_cut=[]
    for a,b,k,u,t in cuts:
        x,y=src[u]
        if t>=0:
            assert x in qs[t] and y in qs[t] and k==1
            fixed_cut.append((0,0,0))
        else:
            e='BP'[letters[y]=='B']
            fixed_cut.append((mask({x:letters[x]}),mask({y:letters[y]}),mask({y:e})))
            assert int(e=='B')-int(letters[x]=='B')-int(letters[y]=='B')==k
    return qs,mask(letters),cost,dest,cuts,fixed_cut


def emit(path,limit):
    qs,perms,jobs=templates()
    reps=list(representatives())
    sizes=Counter()
    with path.open('w') as f:
        print(limit,len(reps),file=f)
        for h in range(20):
            print(*perms[h],file=f)
        ops=list(moves())
        ignored=[3<<(2*ID[g]) for _,g in ops]
        internal=['2314567'.translate(str.maketrans(BELLS,g)) for _,g in ops]
        for s,j,weight in reps:
            full,bits,cost,dest,cuts,edit=full_case(s)
            assert full==qs and bits.bit_count()==780
            print(j,weight,cost,len(cuts),file=f)
            for v in dest:
                print(*v,file=f)
            for v in cuts:
                print(*v,file=f)
            keep=[]
            rows=sum(3<<(2*ID[r]) for r in s)
            for m,i,h in jobs:
                loss=774-(m&bits).bit_count()
                # A gap at a double changes just two letters. Deleting
                # one cannot add a match. Flipping one can add at most one.
                if loss>limit+1:
                    continue
                prices=[loss+int(bool(m&x))+int(bool(m&y))-int(bool(m&z))
                        for x,y,z in edit]
                assert min(prices)>=0
                if min(prices)<=limit:
                    # In an ordinary six one internal step is lost
                    # when its pre-call row changes. The short one
                    # can lose only the step from its second row.
                    active=m&~ignored[h]
                    assert active.bit_count()==773
                    extra=773-(active&rows).bit_count()+int(internal[h] in s)
                    keep.append((min(prices),i,h,extra,prices))
            sizes[len(keep)]+=1
            print(len(keep),file=f)
            for v,i,h,extra,prices in sorted(keep):
                print(v,i,h,extra,*prices,file=f)
    print('Representatives',len(reps),'total',sum(z for _,_,z in reps),'templates',sizes)


def output(name,text,write):
    path=HERE / ('callings' if name.endswith('.txt') else 'data') / name
    if write:
        path.write_text(text)
    assert path.read_text()==text,name


def witness(write):
    from weeks_5002 import replay
    from different_5002 import text_calling, tsv
    small=bank()[-1]
    src,=[v for v,i in small.items() if i==991]
    w=calling(src,816484)[::-1]
    assert w.count('B')==393
    output('5002-match-393.txt',text_calling(w,replay(w)),write)
    output('5002-match-393.tsv',tsv(w),write)
    name='3645271'
    head=short_rows(w,name)
    a,b=long_rows(391),long_rows(394)
    assert (a[0],b[0])==('5126374','6314527')
    def record(order,word):
        return {r:(str(i),c) for i,(r,c) in enumerate(zip(order,word,strict=True),1)}
    rec=[record(head,w),record(a[2],a[1]+'-'),record(b[2],b[1]+'-')]
    assert rec[1].keys()==rec[2].keys() and rec[0].keys()-rec[1].keys()=={name}
    assert dec_diff(rec[1],rec[2])=={
        '3641257':('P','B'),'1562347':('P','B'),'3641725':('P','-'),'1562473':('-','B')}
    lines=['Row\t5,002 position\t393\t5,039 position\t391\t5,039 position\t394']
    for r in head+sorted(rec[1].keys()-rec[0].keys()):
        lines.append('\t'.join([r]+[y for d in rec for y in d.get(r,('',''))]))
    output('decision-rows.tsv','\n'.join(lines)+'\n',write)
    for d,n in zip(rec[1:],[821,824]):
        assert sum(d.get(r,('',''))[1]==c for r,(_,c) in rec[0].items())==n
        print('Same row and letter',n,'differences on actual shared rows',
              sorted(r for r,(a,b) in dec_diff(rec[0],d).items() if b!='-'))
    return w


def dec_diff(a,b):
    return {r:(a[r][1],b[r][1]) for r in a.keys()&b.keys() if a[r][1]!=b[r][1]}


def patterns(path,counts):
    out={}
    for line in path.read_text().splitlines():
        i,*vals=map(int,line.split())
        assert i not in out and i in counts and len(set(vals))==len(vals)==counts[i]
        assert 0<=min(vals)<=max(vals)<1<<20
        out[i]=vals
    assert out.keys()==counts.keys()
    return out


def sums(d):
    v=[0]
    for x in d:
        v+=[j+x for j in v]
    return v


def best_example(b,floor,pats):
    """Independent calculation using all collections of 834 rows,
    and comparing each eligible short pattern individually."""
    name,word,long=long_rows(b)
    opts=[]
    best=floor
    data=[(rev,g,dict(zip([r.translate(str.maketrans(g,BELLS)) for r in long],word)))
          for rev,g in moves()]
    for s,i in bank()[-1].items():
        for rev in (False,True):
            a=reverse(s) if rev else s
            fixed=None
            for turn,g,d in data:
                if turn!=rev or 834-len(a-d.keys())<best:
                    continue
                if fixed is None:
                    fixed,qs=assign(s,rev)
                good=sum(d.get(r)==c for r,c in fixed.items())
                p=[sum(d.get(r)=='P' for r in q) for q in qs]
                bob=[sum(d.get(r)=='B' for r in q) for q in qs]
                base=good+sum(p)
                delta=[z-y for y,z in zip(p,bob)]
                if base+sum(max(0,v) for v in delta)<best:
                    continue
                lo,hi=sums(delta[:10]),sums(delta[10:])
                for v in pats[i]:
                    sc=base+lo[v&1023]+hi[v>>10]
                    if sc>best:
                        best=sc
                        opts.clear()
                    if sc==best:
                        opts.append((rev,g,i,v))
    assert opts and best>=820
    idx={i:s for s,i in bank()[-1].items()}
    words=[]
    for rev,g,i,v in opts:
        w=calling(idx[i],v)[::-1 if rev else 1]
        assert best==len(set(zip(short_rows(w,g),w))&set(zip(long,word)))
        words.append(w)
    print('Best',b,best,'attained',len(words),'times',sorted(w.count('B') for w in words))
    return best,opts,words


def compare(pats,word):
    for b,n,k in [(391,821,2),(394,824,1),(406,830,2),(424,830,2),(469,831,1)]:
        best,opts,words=best_example(b,n,pats)
        assert (best,len(opts))==(n,k)
        if b in (391,394):
            assert (True,'3645271',991,816484) in opts and word in words


def restore(s,t,cut):
    """Recover the 839-letter open path from a parent and a cut."""
    from saddleton_pair import ring,notation
    qs,edges,fixed,edits=arrangement(s,FULL)
    moves={**fixed}
    for i,q in enumerate(qs):
        for r in q:
            moves[r]=edges[r][t>>i&1]
    selected=compress(s,FULL)[2][cut]
    gap=ROWS[selected[3]]
    assert selected[4]<0 or not (t>>selected[4]&1)
    y,=[b for a,b,_,_ in edits if a==gap]
    r=moves[y]
    moves[y]=moves.pop(gap)
    assert moves[y] in edges[y]
    name=end(r)
    rows=[]
    w=''
    for _ in range(839):
        rows.append(r)
        w+='PB'[edges[r].index(moves[r])]
        r=moves[r]
    rows.append(r)
    assert r==gap and set(rows)==s
    z=ring(name,notation(w)+'31313')
    assert z[5::6]==rows and len(z)==len(set(z))==5040
    assert z[-1].translate(str.maketrans(name,BELLS))=='2143765'
    return name,w,rows


def score_individually(rows,w,loss,pats,jobs,qs,perms):
    """Compare actual calls. No distance transform or gap prices."""
    letters=dict(zip(rows,w))
    goal=834-loss
    move_goal=834-min(16,loss if loss!=15 else 16)
    bits=mask(letters)
    pl=[sum(letters.get(x)=='P' for x in q) for q in qs]
    bo=[sum(letters.get(x)=='B' for x in q) for q in qs]
    possible=sum(max(a,b) for a,b in zip(pl,bo))
    ops=list(moves())
    names=[g for _,g in ops]
    all_rows=sum(3<<(2*ID[x]) for x in rows)
    count=0
    example=other=None
    for fixed,i,h in jobs:
        same=(bits&fixed).bit_count()
        if same+possible<min(goal,move_goal):
            continue
        g=names[h]
        second='2314567'.translate(str.maketrans(BELLS,g))
        active=fixed&~(3<<(2*ID[g]))
        extra=773-(active&all_rows).bit_count()+int(second in rows)
        delta=[bo[j]-pl[j] for j in perms[h]]
        lo,hi=sums(delta[:10]),sums(delta[10:])
        base=same+sum(pl)
        for v in pats[i]:
            n=base+lo[v&1023]+hi[v>>10]
            assert n<=goal and n-extra<=move_goal
            if n==goal:
                count+=1
                if example is None or n-extra==move_goal:
                    example=i,h,v
            if n-extra==move_goal:
                other=i,h,v
    assert count and example and other
    return count,example,other,move_goal+4168


def matched_steps(a,g,w,name):
    from saddleton_pair import ring,notation
    x=ring(name,notation(w)+'31313')
    y=ring(g,''.join('75'[c=='B']+'31313' for c in a)[:-2])
    assert x[0]==name and len(set(x))==5040
    assert y[0]==y[-1]==g and len(set(y))==5002
    return len(set(zip(x,x[1:]))&set(zip(y,y[1:])))


def samples(cases,pats,write):
    idx={i:s for s,i in bank()[3].items()}
    short={i:s for s,i in bank()[-1].items()}
    qs,perms,jobs=templates()
    ops=list(moves())
    collection={}
    totals=Counter()
    for j,t,k,bobs,loss in cases:
        name,w,v=restore(idx[j],t,k)
        assert w.count('B')==bobs
        if w in collection:
            assert collection[w][:2]==(bobs,loss)
            continue
        d=dict(zip(v,w))
        n,(i,h,x),(k,r,vv),move_goal=score_individually(v,w,loss,pats,jobs,qs,perms)
        rev2,g2=ops[r]
        a2=calling(short[k],vv)[::-1 if rev2 else 1]
        assert matched_steps(a2,g2,w,name)==move_goal
        rev,g=ops[h]
        a=calling(short[i],x)[::-1 if rev else 1]
        z=short_rows(a,g)
        assert len(set(zip(z,a))&set(d.items()))==834-loss
        totals[loss]+=1
        collection[w]=(bobs,loss,n,name,g,a,matched_steps(a,g,w,name))
    assert totals=={3:8,6:8,15:6,16:66}
    assert {w[::-1] for w in collection}==collection.keys()
    print('Replayed extremes and counted short words individually',totals)
    lines=['5,039 bobs\tBest matches\tWays\t5,039 start\t5,002 start\t5,002 bobs\tMatched changes on this example\t5,039 letters\t5,002 letters']
    for w,(bobs,loss,n,name,g,a,ncommon) in sorted(collection.items(),
            key=lambda item:(-item[1][1],item[1][0],item[0])):
        lines.append('\t'.join(map(str,(bobs,834-loss,n,name,g,a.count('B'),ncommon,w,a))))
    output('decision-extremes.tsv','\n'.join(lines)+'\n',write)


BY_SCORE={833:5341764,831:7478858,830:67598386,828:1207672,
          827:15393142,825:22560,824:326978,823:246,822:278,
          821:4592,819:6,818:66}


def table(keys,data,left,write,filename):
    cols=sorted(keys,reverse=True)
    labels=sorted({b for a,b in data}, reverse=left!='Bobs')
    lines=[left+'\t'+'\t'.join(map(str,cols))+'\tTotal']
    for b in labels:
        row=[data[c,b] for c in cols]
        lines.append('\t'.join(map(str,[b,*row,sum(row)])))
    lines.append('\t'.join(map(str,['Total',*(keys[c] for c in cols),sum(keys.values())])))
    output(filename,'\n'.join(lines)+'\n',write)


def audit(report,raw,details,write):
    from decision_sets import read
    shorts,gaps=read(raw)
    counts={i:v[0] for i,v in shorts.items()}
    open_count={int(v[1]):int(v[2]) for v in map(str.split,raw.read_text().splitlines())
                if v[0]=='2'}
    reps={i:w for s,i,w in representatives()}
    assert len(reps)==136
    joint=Counter()
    bobs=Counter()
    totals=Counter()
    tally=Counter()
    ext=[]
    parents=words=0
    final=None
    for line in report.read_text().splitlines():
        op,*v=line.split()
        assert final is None
        row=tuple(map(int,v))
        if op=='case':
            i,z,c,n,loss,over,t,k=row
            assert reps.pop(i)==z and c==open_count[i] and n==sum(gaps[i].values())
            assert over==0 and ((1<=loss<=16 and 0<=t<1<<20 and 0<=k<840) if n
                                else loss==t==0 and k==-1)
            parents+=z*c
            words+=z*n
        elif op=='sample':
            ext.append(row)
        elif op in ('steps','score'):
            x,y,n=row
            dest,sums_=(joint,tally) if op=='steps' else (bobs,totals)
            assert n>0 and (x,y) not in dest
            assert 4986<=y<=4168+x if op=='steps' else y in range(391,479,3)
            dest[x,y]=n
            sums_[x]+=n
        else:
            assert op=='end'
            final=row
    assert not reps and parents==37655176 and words==973745480
    assert final and 16<=final[0]<=24 and final[1:]==(parents,words//10)
    assert totals==tally==BY_SCORE and sum(totals.values())==97374548
    lines=(HERE / 'data' / '5039-twenty-counts.tsv').read_text().splitlines()
    hist={int(t.split()[0]):int(t.split()[-1]) for t in lines[1:-1]}
    assert set(hist)==set(range(391,479,3))
    assert all(sum(bobs[i,b] for i in totals)==n for b,n in hist.items())
    print('Best calling positions',sorted(totals.items(),reverse=True))
    print('Best changes',sorted((b,sum(joint[x,b] for x in totals)) for b in {q for x,q in joint}))
    table(totals,bobs,'Bobs',write,'decision-counts.tsv')
    table(totals,joint,'Best changes',write,'decision-steps.tsv')
    actual=witness(write)
    pats=patterns(details,counts)
    compare(pats,actual)
    samples(ext,pats,write)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,help='write input for decision_score.cpp')
    p.add_argument('--limit',type=int,choices=range(16,25),default=20)
    p.add_argument('--audit',type=Path,nargs=3,metavar=('SCORES','COUNTS','PATTERNS'))
    p.add_argument('--write',action='store_true',help='regenerate text tables')
    opt=p.parse_args()
    if opt.input:
        emit(opt.input,opt.limit)
    if opt.audit:
        audit(*opt.audit,opt.write)
    if not opt.input and not opt.audit:
        witness(opt.write)
