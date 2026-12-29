"""Can a different 5,002 use the ordinary starts of two known full families?

Input preparation and checking for design_pairs.cpp.
"""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path

from check_parts import BELLS, EVEN
from course_prefix import END, LISTS, examples, prefix
from mix_starts import emit, row_index
from near_extent import reverse_short
from near_count_check import selected
from short_mixtures import HERE
from singleton_plains import ROWS

def write(path, data, pools=None):
    order = sorted(EVEN, key=row_index)
    # A joint is named by the common prefix of its three targets.
    names = [r[3][:4] for r in ROWS[:840]]
    assert len(set(names)) == 840
    assert all({r[:4] for r in row[3:]} == {q} for row,q in zip(ROWS[:840],names))
    labels = {r[3:]: row_index(r)//3 for r in order}
    assert len(labels) == 840
    for r in order:
        assert row_index(r)//3 == labels[r[3:]]
    tables = set()
    for line in (HERE / 'data' / 'near-counts.txt').read_text().splitlines():
        if line.startswith('5002 '):
            _, *v = line.split()
            m = tuple(v[:6])
            starts = selected(m, list(map(int,v[6:])))
            c = Counter(t[:4] for t in starts)
            assert len(starts)==834 and BELLS in starts
            tables.add((LISTS.index(m), ''.join(str(c[q]) for q in names)))
    assert len(tables) == 156
    if pools is not None:
        from check_parity import INDEX
        from short_distance import extra_examples
        for m, n in extra_examples():
            tables.add((LISTS.index(m), ''.join(str(n[INDEX[q]]) for q in names)))
        assert len(tables) == 160
    full = examples()
    pool, wcounts = [],{}
    for d in (1,-1):
        rows = [dict(prefix(full[name][::d])) for name in ('468','393')]
        u = set(rows[0]) | set(rows[1])
        c = Counter(t[:4] for t in rows[0])
        assert c==Counter(t[:4] for t in rows[1]) and len(u)==870
        m = tuple(sorted(set(labels)-{r[3:] for r in u}))
        j=LISTS.index(m)
        assert (j,''.join(str(c[q]) for q in names)) in tables
        pool.append((j,sorted(row_index(r) for r in u-{BELLS})))
        wcounts[j]=''.join(str(c[q]) for q in names)
    assert [i for i,u in pool]==[176,146]
    assert all(reverse_short(m) in LISTS for m in LISTS)
    assert len(LISTS)==184 and len(set(LISTS))==184
    with path.open('w') as f:
        if pools is None:
            emit(f,data,False)
        else:
            from mix_starts import write_joints
            from itertools import permutations
            write_joints(f)
            print(*order,file=f)
            for g in permutations(BELLS):
                r = ''.join(g)
                print(r, int(r not in EVEN), file=f)
            assert len(pools) == 35
            for i, (choices, seed) in enumerate(pools, 1):
                assert seed <= choices and len(seed) == 840
                print(i,len(choices),*sorted(map(row_index,choices)),*sorted(map(row_index,seed)),file=f)
        print(row_index(BELLS),row_index(END),file=f)
        for m in LISTS:
            print(*(labels[s] for s in m),file=f)
        for i,counts in sorted(tables):
            print(i,counts,file=f)
        for i,v in pool:
            print(i,*v,wcounts[i],file=f)

def cycle_type(p):
    unseen = set(BELLS)
    lengths = []
    while unseen:
        a = min(unseen)
        b = a
        n = 0
        while b in unseen:
            unseen.remove(b)
            b = p[int(b)-1]
            n += 1
        assert a == b
        lengths.append(n)
    return tuple(sorted(lengths))


def alignments(path, six):
    """Burnside's lemma. Count alignments without listing double cosets."""
    from two_blocks import stabilizer
    from check_kinds import read_kinds, switches
    from itertools import permutations
    classes = Counter(cycle_type(p) for p in permutations(BELLS))
    types, orders = {}, {}
    for (k,*_),s,b in read_kinds(path):
        free,u,_ = switches(s,b)
        group = stabilizer(s, free, u)
        types[k] = Counter(map(cycle_type,group))
        orders[k] = len(group)
    assert sum(5040//h for h in orders.values()) == 75636
    number = 0
    for j in range(1,61):
        for i in range(1,j+1):
            if not six or i==6 or j==6:
                v = sum(a*types[j][t]*(5040//classes[t]) for t,a in types[i].items())
                n,rem = divmod(v,orders[i]*orders[j])
                assert not rem
                yield number,(i,j,orders[i],orders[j],n)
            number += 1


def audit(path, files, six):
    todo = dict(alignments(path, six))
    printed = {}
    totals = Counter()
    for log in files:
        for line in log.read_text().splitlines():
            tag,*v = line.split()
            assert tag=='tested',line[:80]
            num,i,j,h,k,pairs,positions,tests,passed,feasible,nodes,connected,known,loose,lo,hi,home = map(int,v)
            if six and 6 not in (i,j):
                continue
            assert todo.pop(num) == (i,j,h,k,pairs)
            assert positions == pairs*2520 and tests == positions*184
            assert tests>=passed>=feasible and feasible<=nodes
            assert connected<=nodes and known+connected<=nodes and not loose
            assert 0<=lo<=hi<=840 and known>=home
            if 6 in (i,j):
                assert home>0
            totals.update(pairs=pairs,positions=positions,tests=tests,passed=passed,
                          feasible=feasible,nodes=nodes,connected=connected,known=known,home=home)
            printed[num]=line+'\n'
    assert not todo,sorted(todo)[:20]
    assert totals['pairs']==(3953 if six else 598275)
    print('Kind pairs',len(printed))
    print('Totals',dict(totals))
    print('Ordered digest',sha256(''.join(printed[i]for i in sorted(printed)).encode()).hexdigest())


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("--input",type=Path)
    p.add_argument("--audit",type=Path,nargs='+')
    p.add_argument("--with-six",action="store_true",help="Only pairs containing kind 6")
    a=p.parse_args()
    if not __debug__:p.error("Keep assertions enabled")
    if a.input:
        write(a.input,a.data)
    if a.audit:
        audit(a.data,a.audit,a.with_six)
    if not a.input and not a.audit:
        p.error("Choose --input or --audit")

if __name__=='__main__': main()
