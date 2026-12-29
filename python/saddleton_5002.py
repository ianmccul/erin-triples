"""Build Richard Weeks's 5,002 and 79 others from Saddleton's units.

Keep all the common moves from the 10,080 except for two shortcuts.
See from-xy.md. Use Python 3.10+ with assertions turned on.
"""
import argparse
from collections import Counter
from itertools import product
from pathlib import Path

from saddleton_pair import (ALL, CALL, JOINS, LINE, NODES, ORIGINAL, PLANS,
    R, SIX_PIECES, STEM, arrows, check_pentagon, full, notation, ring, successor,
    ring_rule, open_letters, names, rotate, pattern)
from different_5002 import missing, ordered, text_calling, tsv
from weeks_5002 import weeks

HERE=Path(__file__).resolve().parents[1]
RELABEL=str.maketrans(R,'1642357')
BRIDGES={'2351746':'3215476','1734652':'7143625'}
AT='4136 4312 1243 1426 2614 2163 6321 6234 3462 3641'.split()
WEEKS='BBPBPBBPBB'
TWO=('BPBPBPBPBB','BBPBPBPBPP')


def rename(rows):
    return [r.translate(RELABEL) for r in rows]


def segments():
    bodies={k:rename(v) for k,v in check_pentagon().items()}
    words={}
    for node,b in bodies.items():
        for t in 'PB':
            u=successor(*node,t)
            end=bodies[u][0]
            assert ring(b[-1],CALL[t])[-1]==end
            assert b[-1][:4]==AT[LINE.index(u[0])]
            words[b[-1],t]=end
    normal={r:s for b in bodies.values() for r,s in zip(b,b[1:])}
    assert len(words)==60 and len(normal)==5010
    original=arrows(rename(full(ORIGINAL)[1]))
    assert Counter({m:2 for m in normal.items()})+Counter(
        (r,t) for (r,c),t in words.items())==original
    skip=set()
    for p,t,i,n,r,y in [('12345','C',77,12,'2351746','7143625'),
                        ('51234','V',11,26,'1734652','3215476')]:
        b=bodies[p,t]
        assert b[i]==r and b[i+1+n]==y
        skip.update(b[i+1:i+1+n])
    assert skip==missing() and len(skip)==38
    assert ring('2351746','7')[-1]==BRIDGES['2351746']
    assert ring('1734652','5')[-1]==BRIDGES['1734652']
    common={x:y for x,y in normal.items() if x not in skip}|BRIDGES
    assert len(common)==4972
    assert set(common.items())-set(original)==set(BRIDGES.items())
    return bodies,normal,common,words,original


def settings(s,words):
    assert len(s)==10
    return {r:t for (r,c),t in words.items() if c==s[AT.index(r[:4])]}


def components(h):
    assert set(h)==set(h.values())
    out=[]
    used=set()
    for x in h:
        if x in used:
            continue
        r=x
        cycle=[]
        while r not in used:
            cycle.append(r)
            used.add(r)
            r=h[r]
        assert r==x
        out.append(cycle)
    return out


def letters(rows):
    assert rows[0]==R and len(rows)==5002 and set(rows)==ALL-missing()
    w=''.join('B' if ring(rows[i],'5')[-1]==rows[i+1] else 'P'
              for i in range(0,4999,6))
    assert ring(R,ordered(w))==rows+[R]
    return w


def paths(s,bodies):
    """Follow each unit from H as far as the next entrance to H."""
    walks={}
    all_units=[]
    for t in 'CUV':
        out=[]
        node=(LINE[0],t)
        while not out or node[0]!=LINE[0]:
            assert node not in out
            out.append(node)
            pos=successor(*node,'P')[0]
            node=successor(*node,s[LINE.index(pos)])
        assert out[-1][1]==t
        walks[t]=out
        all_units+=out
    assert len(all_units)==30 and set(all_units)==set(NODES)
    assert (LINE[6],'V') in walks['V']
    for order in ('UCV','VCU'):
        nodes=sum((walks[t] for t in order),[])
        concatenated=sum((bodies[v] for v in nodes),[])
        w=open_letters(''.join(t for p,t in nodes))
        assert pattern(nodes)==s[1:]
        assert ring(concatenated[0],notation(w)+'31313')==concatenated
        assert w.count('B')==451+3*s[1:].count('B')
        assert len(concatenated)==len(set(concatenated))==5040
    return {t:''.join(u for q,u in v) for t,v in walks.items()}


def check_twenty(bodies,common):
    stems={}
    for (p,t),b in bodies.items():
        for i in range(0,len(b)-95,6):
            r=b[i:i+96]
            if ring(r[0],notation(STEM['U'])+'31313')==r:
                assert all(common[x]==y for x,y in zip(r,r[1:]))
                stems[r[0]]=(p,t,i)
    assert len(stems)==20 and Counter((t,i) for p,t,i in stems.values())=={
        ('U',0):10,('V',48):10}
    table=(HERE / 'data' / '5002-twenty.tsv').read_text().splitlines()[1:]
    assert set(stems)=={line.split()[0] for line in table}


def enumerate_all():
    bodies,normal,common,words,original=segments()
    check_twenty(bodies,common)
    known,ref=weeks()
    assert dict(zip(ref,ref[1:]))==common|settings(WEEKS,words)
    assert len(set(zip(ref,ref[1:]))&set(original))==5000
    good=ring_rule()
    counts=Counter()
    sizes=Counter()
    data={}
    for s in map(''.join,product('PB',repeat=10)):
        z=settings(s,words)
        assert len(z)==30
        h=common|z
        components_short=components(h)
        accepted=len(components_short)==1
        assert accepted==(s[0]=='B' and s[1:] in good)
        if not accepted:
            continue
        v=components_short[0]
        v=rotate(v,v.index(R))
        w=letters(v)
        assert w.count('B')==447+3*s.count('B')
        assert len(set(h.items())&set(original))==5000
        assert set(h.items())-set(original)==set(BRIDGES.items())
        counts[w.count('B')]+=1
        old=components(normal|z)
        sizes[tuple(sorted(map(len,old)))]+=1
        assert len(old)==2
        a,=[x for x in old if '2351746' in x]
        b,=[x for x in old if '1734652' in x]
        assert a!=b
        seq=paths(s,bodies)
        assert len(a)==6*sum(len(STEM[k])+1 for k in seq['C']+seq['U'])
        assert len(b)==6*sum(len(STEM[k])+1 for k in seq['V'])
        if s in TWO:
            offset=3*TWO.index(s)
            for piece in SIX_PIECES[offset:offset+3]:
                assert seq[piece[0]]==piece
            for order,plan in zip(('VCU','UCV') if not offset else ('UCV','VCU'),PLANS):
                assert ''.join(seq[t] for t in order)==plan[offset*10:offset*10+30]
        data[s]=(len(a),len(b),seq,w)
    assert len({v[-1] for v in data.values()})==len(data)==80
    assert data[WEEKS][-1]==known and data[WEEKS][:2]==(1200,3840)
    assert counts=={462:5,465:20,468:30,471:20,474:5}
    assert sizes=={(1260,3780):31,(696,4344):20,(1200,3840):16,
                   (1704,3336):9,(2208,2832):4}
    print('5,002s by bob count',sorted(counts.items()))
    print('Restored pairs of lengths',sorted(sizes.items()))
    print('Weeks',WEEKS,'and the two halves',TWO)
    return data


def texts(data):
    lines=['H and positions 1 to 9\tBobs\tC and U block\tV block\tC route\tU route\tV route\tCalling']
    for s,(a,b,seq,w) in sorted(data.items(),key=lambda x:(x[0].count('B'),x[0])):
        lines.append('\t'.join([s,str(w.count('B')),str(a),str(b),
                                seq['C'],seq['U'],seq['V'],w]))
    yield '5002-from-xy.tsv','\n'.join(lines)+'\n'
    for s in TWO:
        w=data[s][-1]
        b=w.count('B')
        v=ring(R,ordered(w))
        body=text_calling(w,v).replace('393 bobs',f'{b} bobs').replace(
            'After Richard Weeks','After Philip A B Saddleton and Richard Weeks')
        yield f'5002-from-xy-{b}.txt',body
        yield f'5002-from-xy-{b}.tsv',tsv(w)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    for name,text in texts(enumerate_all()):
        path=HERE / ('callings' if name.endswith('.txt') else 'data') / name
        if args.write:
            path.write_text(text,encoding='utf8')
        if path.exists():
            assert path.read_text(encoding='utf8')==text
            print('Checked',name)


if __name__=='__main__':
    main()
