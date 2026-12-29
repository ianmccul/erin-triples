"""Which 5,039s have all twenty intact, and where is a split made?

The family of starts is generated directly from Saddleton's 2005 calling.
Python 3.10+ with assertions. See twenty-open.md for the optional C++ count.
"""
import argparse
from collections import Counter
from io import StringIO
from pathlib import Path
import subprocess

from two_blocks import prepare, setting, shorten
from check_kinds import NEXT, SRC, SWAP, read_kinds, switches, canonical
from check_parts import BELLS, EVEN, ROWS
from saddleton_pair import (STEM, PLANS, ORIGINAL, HERE, full, notation, ring,
                             check_pentagon, rotate)
from erin_history import ours, scan_single

WORD=STEM['U']
RENAMES={424:'1325476',406:'1364725',391:'5126374',394:'6314527',466:'1642357',463:'1642357'}
EXPECTED={424:('4162537',54,4986,2520),391:('6314527',42,150,0)}


def target():
    heads=set()
    for cycle in ('12634','43621'):
        for i in range(5):
            a,b,c,d,e=rotate(cycle,i)
            heads.update((a+b+d+c+'5'+e+'7',a+d+c+e+b+'57'))
    assert len(heads)==20 and WORD==WORD[::-1]
    return {p:ring(p,notation(WORD)+'31313') for p in sorted(heads)}


def original(history):
    """The two orbits in the original X and Y, in Weeks's bell names."""
    goal=target()
    table=(HERE / 'data' / '5002-twenty.tsv').read_text().splitlines()
    assert len(table)==21 and {x.split()[0]:x.split()[1] for x in table[1:]}=={
        r:v[-1] for r,v in goal.items()}
    stabilizer=[]
    for names in sorted(ROWS):
        tr=str.maketrans(BELLS,names)
        if all(u.translate(tr) in goal for u in goal):
            stabilizer.append(tr)
    assert len(stabilizer)==10
    for u,v in goal.items():
        assert len(v)==96
        paired=u[2:4]+u[:2]+u[4:]
        assert ring(v[-1],'7')[-1]==paired and paired in goal
        assert ring(v[-1],'5')[-1]==u[2:4]+u[:2]+u[5:]+u[4]
        orbit={u.translate(s) for s in stabilizer}
        assert orbit=={z for z in goal if z.index('5')==u.index('5')}
    word,raw=full(ORIGINAL)
    r=rotate(raw,5)
    assert r[0]==BELLS
    if history:
        from erin_history import read
        assert read(history,44142)==(r,word)
    s=[x.translate(str.maketrans(BELLS,'1642357')) for x in r]
    k=0
    found=Counter()
    for letter in 'XY'*5+'YX'*5:
        for j in ((151,247) if letter=='X' else (199,451)):
            p=s[k+j]
            assert p.index('5')==(4 if letter=='X' else 5)
            assert s[k+j:k+j+96]==goal[p]
            found[p]+=1
        k+=348 if letter=='X' else 660
    assert k==10080 and found==Counter({p:2 for p in goal})
    assert sum((word+word).startswith(WORD,i) for i in range(1680))==40
    print('In Saddleton’s 10,080, X and Y each supply ten starts twice.')
    if history:
        for k,start,names in [(35002,'1325647','1324657'),(87549,'1325476','7125463'),
                              (165714,'1325476','1327645')]:
            w,_=scan_single(history,k)
            h=start.translate(str.maketrans(BELLS,names))
            rows=ring(h,notation(w)+'31313')
            assert {rows[i*6] for i in range(825) if w.startswith(WORD,i)}==set(goal)
            assert all(rows[rows.index(p):rows.index(p)+96]==g for p,g in goal.items())
            print(k,'start for comparison',h,'all twenty intact')


def locate(n,w,r):
    assert len(w)==839 and w.count('B')==n
    assert len(r)==len(set(r))==5040
    assert ring(r[0],notation(w)+'31313')==r
    to=str.maketrans(BELLS,RENAMES[n])
    pos={x.translate(to):i for i,x in enumerate(r)}
    hits=set()
    answers={}
    split=[]
    for p,rows in target().items():
        where=[pos[x] for x in rows]
        breaks=[j for j in range(1,96) if where[j]!=where[j-1]+1]
        assert len(breaks)<=1
        assert where[0]%6==0
        if breaks:
            j,=breaks
            assert j%6==0
            split.append((p,j,where[0],where[j]))
            assert ring(rows[j-1],{'P':'7','B':'5'}[WORD[j//6-1]])[-1]==rows[j]
            pieces=[where[:j],where[j:]]
        else:
            hits.add(where[0]//6)
            pieces=[where]
        answers[p]=' + '.join(f'{x[0]}-{x[-1]}' for x in pieces)
    assert split==([EXPECTED[n]] if n in EXPECTED else [])
    assert hits=={i for i in range(825) if w.startswith(WORD,i)}
    print(n,'intact',len(hits),'split',split)
    return answers


def intact():
    """Rejoin the same two blocks as in the supplied 391, at a different joint."""
    w,_=ours(391)
    old=ring(BELLS,notation(w)+'31313')
    v=w[25:31]+'B'+w[:24]+'B'+w[787:]+'B'+w[32:786]
    new=old[150:192]+old[:150]+old[4722:]+old[192:4722]
    assert ring(new[0],notation(v)+'31313')==new
    assert new[0]=='4527136' and new[-1]=='5472631'
    assert v.count('B')==394 and len(v)==839
    assert v.count(WORD+'P'+WORD)==10 and v.startswith(WORD+'P'+WORD)
    change=str.maketrans(new[0],BELLS)
    rows=[r.translate(change) for r in new]
    assert rows[-1]=='2143765'
    return v,rows


def open_print():
    w,r=intact()
    lines=['5039 Erin Triples with 394 bobs',
           'Start at rounds. Each P is 3.1.3.1.3.7 and each B is 3.1.3.1.3.5.',
           'The final dash is 3.1.3.1.3 only. No closing change is rung.',
           '', 'Sixes      Calls in groups of ten                                               End row']
    for j in range(0,840,60):
        line=' '.join((w+'-')[k:k+10] for k in range(j,j+60,10))
        end=r[min((j+60)*6,5039)]
        lines.append(f'{j+1:3}-{j+60:3}    {line}    {end}')
    return '\n'.join(lines)+'\n'


def examples():
    data={}
    for n in (424,406,391):
        w,_=ours(n)
        data[str(n)]=locate(n,w,ring(BELLS,notation(w)+'31313'))
    data['394']=locate(394,*intact())
    for version,s in zip(('I','II'),PLANS):
        w,r=full(s)
        for n,j in [(466,0),(463,840)]:
            data[f'{version} {n}']=locate(n,w[j:j+839],r[j*6:j*6+5040])
    lines=['Weeks start\tWeeks end\t'+'\t'.join(data)]
    for x,y in sorted(target().items()):
        lines.append('\t'.join([x,y[-1],*(z[x] for z in data.values())]))
    return '\n'.join(lines)+'\n'


def family(data):
    # Relabel the odd six starts to even ones, and choose all the mixed
    # decisions plain. This gives one full collection of circuits.
    a={};starts=set()
    for rows in check_pentagon().values():
        v=[x.translate(SWAP) for x in rows[::6]]
        starts.update(v)
        for x,y in zip(v,v[1:]):
            assert y in NEXT[x]
            a[x[3:]]=y[3:]
        a[v[-1][3:]]=NEXT[v[-1]][0][3:]
    assert len(starts)==len(a)==len(set(a.values()))==840 and starts<=EVEN
    case=prepare({6:(None,starts,a)})
    if data:
        info,original,base=next(t for t in read_kinds(data) if t[0][0]==6)
        original_union=switches(original,base)[1]
        assert canonical(original_union)==canonical(
            starts|set().union(*(b for _,b in case.free)))
        print('Same family as kind 6 in the supplied census.')
    return case


def passages(case):
    # Ignore constraints on all calls. Use every candidate six start at once.
    union=case.starts|set().union(*(b for _,b in case.free))
    fixed=case.starts-set().union(*(a for a,_ in case.free))
    assert len(union)==880 and len(fixed)==800
    valid={}
    for head in sorted(union):
        p=head
        seq=[p]
        for c in WORD:
            p=NEXT[p]['PB'.index(c)]
            if p not in union:
                break
            seq.append(p)
        else:
            valid[head]=seq
    assert len(valid)==20
    rename=str.maketrans(BELLS,'6142357')  # 1 and 2 exchanged before 1642357
    assert {x.translate(rename) for x in valid}==set(target())
    assert len(set().union(*map(set,valid.values())))==320
    assert all(set(seq)<=fixed for seq in valid.values())
    internal={x:(r,j,y) for r,seq in valid.items()
              for j,(x,y) in enumerate(zip(seq,seq[1:]),1)}
    assert len(internal)==300
    meetings=Counter()
    for src in SRC.values():
        seen=src&internal.keys()
        if not seen:
            continue
        assert len({internal[x][0] for x in seen})==1
        meetings[tuple(sorted(internal[x][1] for x in seen))]+=1
    assert {k:v for k,v in meetings.items() if len(k)>1}=={(1,6):20,(10,15):20}
    print('All 880 candidates together admit 20 starts. All 320 sixes are fixed.')
    for m in range(1024):
        chosen,forced=setting(case,m)
        assert all(forced.get(x)==y for x,(h,j,y) in internal.items())
    print('All 300 internal decisions forced in each of the 1,024 settings.')
    return internal


def encode(case,internal):
    f=StringIO()
    print(len(case.classes),file=f)
    for mask,weight in case.classes.items():
        starts,forced=setting(case,mask)
        steps,slot=shorten(case,forced)
        print(weight,file=f)
        for side in steps:
            for k,length,cost in side:
                print(k,cost,file=f)
        cuts=[]
        for src in SRC.values():
            sources=src&starts
            if len(sources)!=2:
                continue
            x,y=sorted(sources)
            z=NEXT[x].index(forced[x])
            if NEXT[y].index(forced[y])!=z or slot[x]==slot[y]:
                continue
            assert (forced[x] in NEXT[y]) != (forced[y] in NEXT[x])
            which=[internal[p][1] for p in sources if p in internal]
            assert len(which)<=1
            i=which[0] if which else 0
            cuts.append((slot[x],slot[y],min(i,16-i),1-3*z))
        print(len(cuts),file=f)
        for cut in cuts:
            print(*cut,file=f)
    return f.getvalue()


def spectrum(case,internal,solver):
    result=subprocess.run([solver.resolve()],input=encode(case,internal),
                          capture_output=True,text=True)
    if result.returncode:
        raise ValueError(result.stderr)
    result=[list(map(int,line.split())) for line in result.stdout.splitlines()]
    assert [r[0] for r in result]==list(range(391,479,3))
    z,t,u,v=map(sum,zip(*(r[1:] for r in result)))
    assert z+t+u+v==97374548
    print('All 20',z,'only 19',t+u+v,'positions 3/13, 4/12, 7/9',t,u,v)
    table=['Bobs\t20 intact\tSplit at 3 or 13\tSplit at 4 or 12\tSplit at 7 or 9\t19 intact\tTotal']
    for b,i,j,k,l in result+[['Total',z,t,u,v]]:
        table.append('\t'.join(map(str,[b,i,j,k,l,j+k+l,i+j+k+l])))
    return '\n'.join(table)+'\n'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--kinds',type=Path)
    ap.add_argument('--history',type=Path)
    ap.add_argument('--solver',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    original(args.history)
    files={'5039-twenty.tsv':examples(),'open-5039-394.txt':open_print()}
    case=family(args.kinds)
    internal=passages(case)
    if args.solver:
        files['5039-twenty-counts.tsv']=spectrum(case,internal,args.solver)
    for key,value in files.items():
        f=HERE / ('callings' if key.endswith('.txt') else 'data') / key
        if args.write:
            f.write_text(value,encoding='utf8')
        if f.exists():
            assert f.read_text(encoding='utf8')==value
            print('Checked',key)


if __name__=='__main__':
    main()
