"""Two open extents using the individual changes of Saddleton's 10,080.

Python 3.10+ with assertions. No libraries or input data required.
For a check against the published rows, use --rows 44142rows.json.
See saddleton-pair.md. The earlier composition is Complib 44142.
"""
import argparse
import json
from collections import Counter
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
R = '1234567'
ALL = {''.join(x) for x in permutations(R)}
NOTATION = {'3':'2135476', '1':'1325476', '5':'2143576', '7':'2143657'}
PN = {c:tuple(int(x)-1 for x in m) for c,m in NOTATION.items()}
CALL = {'P':'7','B':'5'}
X, Y = 'CUU', 'CVV'
ORIGINAL = (X+Y)*5 + (Y+X)*5
STEM = {
    'C':'PBPBBPPBPBBBBPPPPBPBBPPBP',
    'U':'PBBBBPBPBPBBBBP',
    'V':'PPBBPBPBPBBBBPBPBPBBBBPBPBPPBBPBPPPPBBBBP',
}
# Last call indexed by the present unit and the next.
JOINS = {'CU':'B', 'CV':'P', 'UC':'B', 'UU':'P', 'VC':'P', 'VV':'B'}
PLANS = [
    'VVVVVCVCUU CVVCUUCVCU UCVCUCUUCU  UUCUUCVCUU CVCUUCVCVV VVVCVCUUCV',
    'UCUUCUCVCU UCVVCUUCVC UUCVCVVVVV  VCUUCVCUUC VCVVVVVCVC UUCVCUUCUU',
]
PLANS = [s.replace(' ','') for s in PLANS]
PENTAGON = [s[i:]+s[:i] for s in ('12345','54321') for i in range(5)]
NODES = [(p,t) for p in PENTAGON for t in 'CUV']


def ring(start, notation):
    rows = [start]
    for c in notation:
        old = rows[-1]
        rows.append(''.join(old[i] for i in PN[c]))
    return rows


def notation(word):
    return ''.join('31313'+CALL[x] for x in word)


def entrance(p, t):
    """First row, immediately after the call closing the preceding unit."""
    a,b,c,d,e = p
    return a+c+b+e+{'C':d+'76', 'U':'6'+d+'7', 'V':'76'+d}[t]


def successor(p, t, letter):
    a,b,c,d,e = p
    new = {'C':e+d+c+b+a, 'U':b+a+e+d+c, 'V':e+a+b+c+d}[t]
    j, = [k[1] for k in JOINS if k[0]==t and JOINS[k]==letter]
    return new,j


def names(seq, start='12345'):
    v = (start,seq[0])
    for t,u in zip(seq,seq[1:]+seq[:1]):
        assert v[1]==t
        yield v
        v=successor(*v,JOINS[t+u])
    assert v==(start,seq[0])


def letters(seq):
    return ''.join(STEM[t]+JOINS[t+u] for t,u in zip(seq,seq[1:]+seq[:1]))


def full(seq, start='12345'):
    text = letters(seq)
    initial = entrance(start,seq[0])
    rows = ring(initial,notation(text))
    assert rows[-1]==initial and len(rows)==10081 and len(text)==1680
    assert set(rows)==ALL and set(Counter(rows[:-1]).values())=={2}
    return text,rows[:-1]


def arrows(r):
    return Counter(zip(r,r[1:]+r[:1]))


def rotate(seq, i):
    i %= len(seq)
    return seq[i:]+seq[:i]


def complete_runs(seq, size=5040):
    """Count different rows in every cyclic window of the given size."""
    now=Counter(seq[:size])
    for i,x in enumerate(seq):
        yield len(now)
        now[x]-=1
        if not now[x]:
            del now[x]
        now[seq[(i+size)%len(seq)]]+=1


def check_pentagon():
    bodies={}
    for node in NODES:
        p,t=node
        body=ring(entrance(p,t),notation(STEM[t])+'31313')
        bodies[node]=body
        assert len(body)==len(set(body))==6*(len(STEM[t])+1)
        for c in CALL:
            target=successor(p,t,c)
            assert target in NODES
            assert ring(body[-1],CALL[c])[-1]==entrance(*target)
    assert sum(map(len,bodies.values()))==5040
    assert set().union(*map(set,bodies.values()))==ALL
    return bodies


def original(bodies, source):
    w,r=full(ORIGINAL)
    # The published start immediately precedes the first calling position.
    r=rotate(r,5)
    assert r[0]==r[5040]==R and w.count('B')==930
    assert (w+w).index(w,1)==1680
    assert r[::1008]==['1234567','4512367','2345167','5123467','3451267',
                       '1234567','3451267','5123467','2345167','4512367']
    if source:
        data=json.loads(source.read_text())
        assert data['id']==44142 and data['methodid']==27984
        assert [a[0] for a in data['rows'][1:]]==r+[R]
        print('All 10,081 published rows agree, including initial and final rounds.')
    scores=list(complete_runs(r))
    assert scores[0]==scores[5040]==3780 and max(scores)==4128
    print('Original, different rows from rounds',scores[0],'best of all cuts',max(scores))
    units=list(names(ORIGINAL))
    assert Counter(units)==Counter({n:2 for n in NODES})
    for h in (units[:30],units[30:]):
        assert Counter(Counter(h).values())=={1:20,2:5}
        assert {t for (p,t),k in Counter(h).items() if k==2}=={'V'}
    # All directed junctions occur once, all interior moves twice.
    moves=arrows(r)
    assert Counter(moves.values())=={2:5010,1:60}
    assert {(bodies[u][-1],bodies[successor(*u,c)][0]) for u in NODES for c in CALL}=={
        edge for edge,n in moves.items() if n==1}
    return r


def possibilities():
    """Visit every directed path on the thirty different named units.

    Relabelling the pentagon permits 12345 at the start of any path.
    Test both possible links to the second half. The second visit to
    each unit must take the other exit. This determines the rest.
    """
    graph={v:[successor(*v,c) for c in 'PB'] for v in NODES}
    two=[]
    counts=Counter()
    bobs={'U':Counter(), 'V':Counter()}
    patterns={'U':set(), 'V':set()}
    def visit(start,path,used):
        if len(path)<30:
            for u in graph[path[-1]]:
                if u not in used:
                    visit(start,path+[u],used|{u})
            return
        counts[start[1]]+=1
        s=''.join(t for p,t in path)
        bobs[start[1]][open_letters(s).count("B")]+=1
        pat=pattern(path)
        assert pat not in patterns[start[1]]
        patterns[start[1]].add(pat)
        assert start not in graph[path[-1]]  # no Hamiltonian circuit
        for v in graph[path[-1]]:
            spare={u:graph[u][1-graph[u].index(t)] for u,t in zip(path,path[1:]+[v])}
            second=[]
            while v not in second:
                second.append(v)
                v=spare[v]
            if len(second)==30 and v==start:
                two.append(''.join(t for p,t in path+second))
    for t in 'CUV':
        begin=('12345',t)
        visit(begin,[begin],{begin})
    print('Open paths per initial orientation',dict(counts))
    assert counts=={'U':80,'V':80}
    assert bobs['U']==bobs['V']=={463:5,466:20,469:30,472:20,475:5}
    allowed=ring_rule()
    assert patterns['U']==patterns['V']==allowed
    assert sorted(two)==sorted(PLANS+[rotate(x,30) for x in PLANS])
    return two


def passage_order(seq,p):
    # Each unit in the 60-term circuit is unique when labelled by its
    # ten possible positions, type and actual call at the exit.
    return [(v,JOINS[t+u]) for v,t,u in zip(names(seq,p),seq,seq[1:]+seq[:1])]


def breaks(seq,p):
    old=passage_order(ORIGINAL,'12345')
    new=passage_order(seq,p)
    assert len(set(old))==len(old)==len(new)==len(set(new))==60 and set(old)==set(new)
    idx=[old.index(x) for x in new]
    cuts=[a for b,a in zip(idx[-1:]+idx[:-1],idx) if a!=(b+1)%60]
    fragments={}
    for x in cuts:
        i=x
        while (i+1)%60 not in cuts:
            i=(i+1)%60
        fragments[x]=i
    rebuilt=[]
    for i in cuts:
        for j in range((fragments[i]-i)%60+1):
            rebuilt.append(old[(i+j)%60])
    assert rebuilt==rotate(new,idx.index(cuts[0]))
    return cuts,fragments


def check_rearrangements(source):
    positions=Counter()
    all_cycles=set()
    for num,seq in enumerate(PLANS):
        w=letters(seq)
        assert Counter(seq[:30])==Counter(seq[30:])=={'C':10,'U':10,'V':10}
        assert (w+w).index(w,1)==len(w) and w[::-1] not in w+w
        assert [w[:839].count('B'),w[840:1679].count('B')]==[466,463]
        assert w[839]+w[-1]==('PB','BP')[num]
        x,y=letters(X),letters(Y)
        assert w.count('B')==930
        indices=lambda z:[i for i in range(1680) if (w+w).startswith(z,i)]
        assert len(indices(x))==8 and len(indices(y))==1
        assert indices(x+y+x)==[[278],[184]][num]
        first,second=w[:839],w[840:1679]
        assert all(s.count(x)==4 for s in [first,second])
        assert first.count(y)==1 and second.count(y)==0
        assert len(indices(x[:24]))==20
        for p in PENTAGON:
            units=list(names(seq,p))
            assert set(units[:30])==set(units[30:])==set(NODES)
            assert units[0][0]==units[30][0]==p
            cuts,_=breaks(seq,p)
            positions[len(cuts)]+=1
            calls,rows=full(seq,p)
            assert calls==w and arrows(rows)==arrows(source)
            assert set(rows[:5040])==ALL==set(rows[5040:])
            assert [i for i,n in enumerate(complete_runs(rows))if n==5040]==[0,5040]
            for i in [0,5040]:
                assert rows[i+5039].translate(str.maketrans(rows[i],R))=='2143765'
            order=passage_order(seq,p)
            all_cycles.add(tuple(rotate(order,order.index(min(order)))))
    print('Circular cuts',dict(positions),'different named circuits',len(all_cycles))
    assert positions=={20:6,24:14} and len(all_cycles)==20
    a,b=map(letters,PLANS)
    assert b not in a+a and b[::-1] not in a+a
    return positions


def open_letters(s):
    return ''.join(STEM[t]+JOINS[t+u] for t,u in zip(s,s[1:])) + STEM[s[-1]]


# Walk from the distinguished junction by C, U, C, U, ... and back.
LINE='12345 54321 45123 32154 23451 15432 51234 43215 34512 21543'.split()
SIX_PIECES=['VVVVV','CVCUUCVVCUUCVCUUCVC','UCUUCU',
            'UU','CUUC','VCUUCVCUUCVCVVVVVCVCUUCV']
SADDLETON_5070='UC'*4+'U'+'UC'*5+'V'*5+'C'+'V'*5


def pattern(path):
    """Read the P/B settings at the other nine junctions, in line order."""
    out={p:[] for p in LINE}
    for node,(q,t) in zip(path,path[1:]):
        c=JOINS[node[1]+t]
        assert successor(*node,c)==(q,t)
        out[q].append(c)
    assert path[0][0]==LINE[0] and sorted(out[LINE[0]])==['B','P']
    assert all(len(out[q])==3 and len(set(out[q]))==1 for q in LINE[1:])
    return ''.join(out[q][0] for q in LINE[1:])


def ring_rule():
    for i,p in enumerate(LINE):
        q=LINE[(i+1)%10]
        t='CU'[i%2]
        assert successor(p,t,'B')[0]==q and successor(q,t,'B')[0]==p
    for j in [0,1]:
        v=LINE[j]
        orbit=set()
        for _ in range(5):
            orbit.add(v)
            v=successor(v,'V','B')[0]
        assert orbit==set(LINE[j::2]) and v==LINE[j]
    good=set()
    for c in product('PB',repeat=9):
        # A plain at an odd position turns back a U arriving from the right.
        # A later plain at an even position would trap a separate circuit.
        if any(c[i]==c[j]=='P' for i in range(0,9,2) for j in range(i+1,9,2)):
            continue
        if 'P' not in c[::2]:  # the separate five V circuit
            continue
        good.add(''.join(c))
    opposite=str.maketrans('PB','BP')
    paired={s for s in good if s.translate(opposite) in good}
    assert len(good)==80 and paired=={'PBPBPBPBB','BPBPBPBPP'}
    return good


def six_pieces(bodies):
    packs=[]
    for piece in SIX_PIECES:
        w=open_letters(piece)
        r=ring(entrance('12345',piece[0]),notation(w)+'31313')
        packs.append(r)
    assert [len(p) for p in packs]==[1260,3084,696,192,504,4344]
    assert [open_letters(p).count('B') for p in SIX_PIECES]==[119,278,68,20,46,396]
    assert [(r[0],r[-1]) for r in packs]==[
        ('1325764','3152746'), ('1325476','3152674'), ('1325647','3152467'),
        ('1325647','3152467'), ('1325476','3152674'), ('1325764','3152746')]
    for seq,order,joins in zip(PLANS,[[0,1,2,3,4,5],[2,1,0,5,4,3]],['PBPBPB','BPBPBP']):
        assert ''.join(SIX_PIECES[i] for i in order)==seq
        nodes=list(names(seq))
        assert pattern(nodes[:30])=='PBPBPBPBB' and pattern(nodes[30:])=='BPBPBPBPP'
        words=[]
        for i,j,c in zip(order,order[1:]+order[:1],joins):
            assert ring(packs[i][-1],CALL[c])[-1]==packs[j][0]
            words.append(open_letters(SIX_PIECES[i])+c)
        assert ''.join(words)==letters(seq)
        assert full(seq)[1]==sum((packs[i] for i in order),[])
        assert sum((bodies[v] for v in nodes),[])==full(seq)[1]
    print('Six pieces verified, in both orders.')


def strip_table(source):
    # Unit number 1 begins five changes before the first published rounds.
    beg=[-5]
    for t in ORIGINAL:
        beg.append(beg[-1]+6*(1+len(STEM[t])))
    word,new=full(PLANS[0])
    cuts,end=breaks(PLANS[0],'12345')
    assert len(cuts)==20
    index=passage_order(PLANS[0],'12345').index(passage_order(ORIGINAL,'12345')[cuts[0]])
    offset=sum(6*(len(STEM[t])+1) for t in PLANS[0][:index])
    rebuilt=[]
    lines=['Order\tFirst unit\tLast unit\tAfter original change\tChanges\tFrom\tTo\tAfter new change (open start)']
    for number,i in enumerate(cuts,1):
        j=end[i]
        a,b=beg[i]%10080,beg[j+1]%10080
        size=(b-a)%10080
        at=(offset+len(rebuilt))%10080
        assert source[a]==new[at] and source[b]==new[(at+size)%10080]
        lines.append(f'{number}\t{i+1}\t{j+1}\t{a}\t{size}\t{source[a]}\t{source[b]}\t{at}')
        rebuilt.extend(rotate(source,a)[:size])
    assert rebuilt==rotate(new,offset)
    return '\n'.join(lines)+'\n'


def far(word):
    groups=[]
    for i,c in enumerate(word,1):
        if c=='B':
            if groups and groups[-1][-1]==i-1:
                groups[-1].append(i)
            else:
                groups.append([i])
    return '.'.join(f'{g[0]}-{g[-1]}' if len(g)>=3 else '.'.join(map(str,g)) for g in groups)


def callings():
    w,r=full(PLANS[0])
    # Rounds immediately before a calling position, with the other rounds at 6108.
    assert [i for i,x in enumerate(r) if x==R]==[1265,5237]
    printed=rotate(w,(5237-5)//6)
    a=rotate(r,5237)
    assert a[6108]==R and a[4843]==r[0] and a[9883]==r[5040]
    assert ring(R,''.join(CALL[c]+'31313' for c in printed))==a+[R]
    lines=['10080 Erin Triples with 930 bobs',
           'Rearrangement of Philip A B Saddleton’s 10,080 (Complib 44142)',
           'Version I. Rounds at changes 6108 and 10080.',
           'The two open extents start after changes 4843 and 9883, reading cyclically.',
           'Calling position 1 is the first change. P makes 7 and B makes 5.',
           'Ring 3.1.3.1.3 after every calling position, including the last.',
           '', 'No.  End row    Calls           Bob positions']
    grid=['\t'.join(map(str,range(1,15)))]
    for i in range(120):
        word=printed[i*14:i*14+14]
        end=a[(i+1)*84%10080]
        lines.append(f'{i+1:3}  {end}    {word}  {far(word)}')
        grid.append('\t'.join('-' if c=='B' else '' for c in word)+':')
    assert ''.join('B' if x=='-' else 'P' for line in grid[1:] for x in line[:-1].split('\t'))==printed
    return '\n'.join(lines)+'\n','\n'.join(grid)+'\n'


def open_text():
    lines=['Two open extents from Philip A B Saddleton’s 10,080 (Complib 44142)',
           'Each line of letters starts just after a calling position.',
           'For each P ring 3.1.3.1.3.7 and for each B ring 3.1.3.1.3.5.',
           'After the 839 letters ring 3.1.3.1.3 to complete 5039 changes.',
           'The separate join is a single 7 for P or a single 5 for B.',
           'To ring either passage by itself, rename its first row to rounds.',
           'It will end at 2143765. A final P gives 1234675 and a B gives 1234756.']
    for sec,seq in zip(['I','II'],PLANS):
        w,r=full(seq)
        lines+=['',f'Version {sec}']
        for j in (0,840):
            s=w[j:j+839]
            start=j*6
            bridge=w[j+839]
            lines+=['',f'{r[start]} to {r[start+5039]} with {s.count("B")} bobs',
                    'First calling position on each line, then groups of 14 letters']
            for off in range(0,839,84):
                lines.append(f'{off+1:3}  '+' '.join(s[i:i+14] for i in range(off,off+84,14)))
            lines.append(f'Join by {bridge} to {r[(start+5040)%10080]}.')
            rows=ring(R,notation(s)+'31313')
            assert set(rows)==ALL and rows[-1]=='2143765'
            assert [ring(rows[-1],c)[-1] for c in '75']==['1234675','1234756']
    return '\n'.join(lines)+'\n'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rows',type=Path,help='Optional Complib 44142 rows JSON')
    ap.add_argument('--write',action='store_true',help='Regenerate the four accompanying files')
    args=ap.parse_args()
    bodies=check_pentagon()
    src=original(bodies,args.rows)
    possibilities()
    check_rearrangements(src)
    six_pieces(bodies)
    calling,grid=callings()
    files={'10080-reordered.txt':calling,'10080-reordered.tsv':grid,
           '10080-two-paths.txt':open_text(),'10080-cuts.tsv':strip_table(src)}
    for key,value in files.items():
        path=HERE / ('callings' if key.endswith('.txt') else 'data') / key
        if args.write:
            path.write_text(value,encoding='utf-8')
        if path.exists():
            assert path.read_text(encoding='utf-8')==value
            print('Checked',key)


if __name__=='__main__':
    main()
