"""Compare all 5,002s in the Weeks design row by row.

Run without arguments to prove the 4,816 and exhibit two attaining it.
Use --solver ./passage-pairs to count all such pairs and all 5,002s
by number of intact pairs of passages. See shared-passages.md.
"""
import argparse
from collections import Counter
from functools import cache
from pathlib import Path
import subprocess

from check_393 import (cheapest, cycles, minimum_words, options, read_table,
                       reduction, route, structure, weeks)
from check_parts import ring
from different_5002 import text_calling, tsv
from open_5039 import change
from weeks_5002 import SHORT, calling, replay

HERE = Path(__file__).resolve().parents[1]
T = 'PBBBBPBPBPBBBBP'
LONG = 'PBPPBBPBPPPPBBBBP'
HIST = {2:36,4:36,16:1,18:36,30:18,36:19,42:17,48:1,96:20,108:2}


@cache
def step(r,t):
    pn = ('313' if r==SHORT else '31313')+'75'[options(r).index(t)]
    v = list(ring(r,pn))
    assert v[-1]==t
    return list(zip(v,v[1:]))


def expand(g):
    arrow = {x:y for r,t in g.items() for x,y in step(r,t)}
    assert len(g)==834 and len(arrow)==5002 and arrow.keys()==set(arrow.values())
    return arrow


def switch_points(A,B,base,pairs):
    """Compute each switch separately. Check the 29 disjoint supports."""
    original = expand(base)
    keys = []
    other = {}
    def add(new,size):
        h = expand(new)
        assert h.keys()==original.keys()
        diff = sorted(r for r in h if h[r]!=original[r])
        assert len(diff)==size and other.keys().isdisjoint(diff)
        assert {h[r] for r in diff}=={original[r] for r in diff}
        other.update({r:h[r] for r in diff})
        keys.extend(diff)

    for pair in pairs:
        for j in pair:
            new = {r:options(r)[1] if t[:4]==j else t for r,t in base.items()}
            add(new,3)
    exchanges = []
    for group in structure(A,B):
        new,cost = cheapest((set(base)-{r for r,t in group})|{t for r,t in group})
        assert cost==369
        exchanges.append((base.items()-new.items(), new.items()-base.items()))
        add(new,14)
    assert len(keys)==len(set(keys))==186
    # Cross-check all 512 settings of the exchanges. With those starts
    # fixed, each of the twenty Q-sets can be altered independently.
    choices = {r:options(r) for r in set(A)|set(B)}
    joints = {j for pair in pairs for j in pair}
    for mask in range(512):
        edges = set(base.items())
        expected = original.copy()
        for i,(removed,added) in enumerate(exchanges):
            if (mask>>i)&1:
                edges.difference_update(removed)
                edges.update(added)
                for r in keys[60+14*i:74+14*i]:
                    expected[r] = other[r]
        g = dict(edges)
        assert len(g)==len(edges)==834 and g.keys()==set(g.values())
        assert len({r[3:] for r in g})==834
        assert sum(choices[r].index(t) for r,t in edges)==363+6*mask.bit_count()
        assert expand(g)==expected
        heavy = {r:(choices[r][1] if t[:4] in joints else t) for r,t in edges}
        expected.update({r:other[r] for r in keys[:60]})
        assert expand(heavy)==expected
    fixed = {r:t for r,t in original.items() if r not in other}
    assert len(fixed)==4816
    # The graph on these 186 ends is obtained by following all fixed moves.
    heads = []
    blocks = {}
    for r in sorted(original.keys()-set(fixed.values())):
        v = [r]
        while v[-1] in fixed:
            v.append(fixed[v[-1]])
        heads.extend(v)
        blocks[r] = v
    assert len(heads)==5002 and set(heads)==set(original)
    assert Counter(map(len,blocks.values()))==HIST
    ends = {r:keys.index(v[-1]) for r,v in blocks.items()}
    lines = [[ends[arrows[r]] for r in keys] for arrows in (original,other)]
    for line in lines:
        assert sorted(line)==list(range(186))
    return fixed, blocks, lines


def pattern(v):
    pn = ''.join(next(c for c in '1357' if change(a,c)==b) for a,b in zip(v,v[1:]))
    return pn.replace('31313','-').replace('7','P').replace('5','B')


def twenties(A,B,base,pairs,blocks):
    long = [v for v in blocks.values() if len(v)==108]
    assert {v[0] for v in long}=={'1364572','3124576'}
    assert all(pattern(v)=='-'+'-'.join(LONG)+'-' for v in long)
    seq = {h:v for h,v in blocks.items() if len(v)==96}
    assert all(pattern(v)=='-'+'-'.join(T)+'-' for v in seq.values())
    valid = A.keys()|B.keys()
    def fits(r):
        for c in T:
            if r==SHORT:
                return False
            r = options(r)[c=='B']
            if r not in valid:
                return False
        return r!=SHORT
    assert len(valid)==870 and {r for r in valid if fits(r)}==seq.keys()

    # A plain at either of the two Q-sets in a pair leads directly to
    # the other passage. A bob at the same cut never does.
    joints = {}
    for h,v in seq.items():
        r = v[-6]
        p,b = options(r)
        assert p==base[r] and p in seq and b not in seq
        assert p[:4] not in joints
        joints[p[:4]] = (h,p)
    assert len(joints)==20
    assert [sum(g[v[-6]] in seq for v in seq.values()) for g in (A,B)]==[3,10]
    for j,k in pairs:
        assert joints[j]==joints[k][::-1]

    u,v = weeks()[1][:-1],read_table()[1][:-1]
    table = (HERE / 'data' / '5002-twenty.tsv').read_text().splitlines()
    assert len(table)==21 and {row.split()[0] for row in table[1:]}==seq.keys()
    for row in table[1:]:
        a,b,*sizes = row.split()
        i,j = u.index(a),v.index(a)
        assert u[i:i+96]==v[j:j+96]==seq[a] and b==seq[a][-1]
        assert [i,i+95,j,j+95,1+(i+5)//6,1+(j+5)//6]==list(map(int,sizes))
    assert [h for h in seq if u.index(h)==v.index(h)]==['4261357']


def witnesses(A,B,base,pairs,fixed):
    opposite, cost = cheapest(A)
    assert cost==417
    joints = {j for pair in pairs for j in pair}
    def flip(h):
        return {r:options(r)[1-options(r).index(h[r])] if t[:4] in joints else t
                for r,t in opposite.items()}
    assert sorted(map(len,cycles(flip(B))))==[168,252,414]
    choices = []
    minima = minimum_words(base,pairs)
    assert len(minima)==40
    for s in minima:
        target = flip(route(replay(s)))
        if len(next(cycles(target)))!=834:
            continue
        t = calling(target)
        assert t.count('B')==447 and replay(t)[0]=='1234567'
        choices.append((sum(x!=y for x,y in zip(s,t)),s,t))
    assert len(choices)==21
    distance,s,t = max(choices)
    assert distance==452
    rows = [replay(w) for w in (s,t)]
    def moves(r):
        return set(zip(r,r[1:]))
    assert set(rows[0])==set(rows[1])==set(weeks()[1])
    assert moves(rows[0]) & moves(rows[1]) == fixed.items()
    assert len(moves(weeks()[1]) & moves(read_table()[1]))==4855
    print(len(choices),'minimum words with a partner. Chosen pair differs at',distance,
          'letters and',5002-len(fixed),'successors.')
    return s,t


def write_or_compare(name,s,write):
    path = HERE / ('callings' if name.endswith('.txt') else 'data') / name
    if write:
        path.write_text(s)
    assert path.read_text()==s


def save_examples(s,t,blocks,write):
    for w in (s,t):
        assert w[0]==w[-1]=='P'
        stem = f'5002-shared-{w.count("B")}'
        text = text_calling(w,replay(w)).replace('393 bobs',f'{w.count("B")} bobs')
        write_or_compare(stem+'.txt',text,write)
        write_or_compare(stem+'.tsv',tsv(w),write)
    ringings = [weeks()[1], read_table()[1], replay(s),replay(t)]
    positions = [{r:j for j,r in enumerate(v[:-1])} for v in ringings]
    lines = ['First row\tLast row\tRows\tWeeks\tPrinted 393\tPaired 393\tPaired 447\tInternal changes']
    for a,v in sorted(blocks.items(),key=lambda kv:positions[0][kv[0]]):
        indices = [d[a] for d in positions]
        for q,i in zip(ringings,indices):
            assert (q[:-1]*2)[i:i+len(v)]==v
        lines.append('\t'.join(map(str,[a,v[-1],len(v),*indices,pattern(v)])))
    write_or_compare('5002-common.tsv','\n'.join(lines)+'\n',write)


def count(lines,solver,write):
    data = ''.join(' '.join(map(str,q))+'\n' for q in lines)
    result = subprocess.run([solver.resolve(strict=True)],input=data,text=True,
                            check=True,capture_output=True)
    pairing = {}
    intact, costs = Counter(),Counter()
    output = ['Exchanges\tJoined pairs\tBobs\tCount']
    for line in result.stdout.splitlines():
        cmd,*fields = line.split()
        if cmd=='pair':
            lo,hi,n = map(int,fields)
            assert lo+hi==840 and lo not in pairing
            pairing[lo]=n
        else:
            assert cmd=='count' and len(fields)==12
            k = int(fields[0])
            for doubles,v in enumerate(fields[1:]):
                n = int(v)
                b = 393+6*k+3*doubles
                if n:
                    intact[10-doubles]+=n
                    costs[b]+=n
                    output.append(f'{k}\t{10-doubles}\t{b}\t{n}')
    assert set(costs)==set(range(393,475,3)) and sum(costs.values())==2670882
    assert costs[393]==40 and costs[468]==400 and costs[423]==176306
    assert pairing=={393:21,399:143,405:645,411:1778,417:2963}
    assert sum(pairing.values())==5550 and intact[10]==88536
    print('Total',sum(costs.values()),'paired passages',sorted(intact.items()))
    print('Complementary pairs',pairing,'total',sum(pairing.values()))
    write_or_compare('5002-pairs.tsv','\n'.join(output)+'\n',write)


def main():
    if not __debug__:
        raise RuntimeError('Keep assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--solver',type=Path)
    args=p.parse_args()
    A,B = route(weeks()[1]),route(read_table()[1])
    base,pairs = reduction(A,B)
    fixed,blocks,lines = switch_points(A,B,base,pairs)
    print('Fixed moves',len(fixed),'passages',len(blocks),sorted(HIST.items()))
    twenties(A,B,base,pairs,blocks)
    s,t = witnesses(A,B,base,pairs,fixed)
    save_examples(s,t,blocks,args.write)
    if args.solver:
        count(lines,args.solver,args.write)


if __name__=='__main__':
    main()
