"""Take ordinary starts from any two collections indexed by corrected counts.

For each of 35 patterns keep every start offered by a full family of
that pattern or by a 5,002 sample that has the pattern after six
additions. Include both directions and all placements. The short
sources are enlarged by keeping locally supported alternatives.
See pooled-starts.md. Use the fixed data file from the main README.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from operator import itemgetter
from pathlib import Path

import design_pairs
from check_fields import canonical, counts
from check_kinds import read_kinds
from check_parity import JOINT, bits
from check_parts import BELLS
from mix_starts import family
from near_distance import repair
from other_designs import normalized, read, domains, propagate, ring
from parity_groups import GROUP
from parity_symmetry import action
from short_distance import extra_examples
from short_mixtures import examples, mirror, LISTS
from singleton_plains import ROWS
from start_symmetry import operation


def local(holes, z):
    """A superset of all the starts. The seed need only satisfy balance."""
    tables, bad = domains(holes, Counter(dict(zip(JOINT, z, strict=True))))
    d = {a: set(range(len(v))) for a, v in tables.items()}
    assert propagate(d, bad)
    choices = set().union(*(v[i] for a,v in tables.items() for i in d[a]))
    first = set().union(*(v[min(d[a])] for a,v in tables.items()))
    return choices, first


def generate(path):
    seen = set()
    ref, seed = {}, {}
    families = []
    full, short = defaultdict(set), defaultdict(set)
    for (k,*_), s, b in read_kinds(path):
        c,h = canonical(s)
        n = counts(s)
        z = bytes(n[q] for q in JOINT)
        families.append((k,z,family(s,b)[0]))
        if c not in seen:
            seen.add(c)
            ref[k] = z
            seed[k] = s
    assert len(ref)==34 and len(families)==60
    n = normalized('A',ring('A',read()['A']))
    ref[61] = bytes(n[q] for q in JOINT)
    allowed, seed[61] = local((),ref[61])
    assert counts(seed[61]) == n
    # The index 61 denotes the pattern from A and B. The seed has
    # equal incoming and outgoing counts but need not ring.
    remap = defaultdict(list)
    for g in GROUP:
        f = itemgetter(*action(g))
        for k,z in ref.items():
            remap[bytes(f(z))].append((k,g))
    assert len(remap)==8511
    assert all(len({k for k,g in x})==1 for x in remap.values())
    for j,z,rows in families:
        for k,g in remap[z]:
            full[k].update(map(operation(g),rows))
    # After adding the six specified tallies we know exactly where
    # to place a short table. For every placement take ordinary
    # starts only. In particular there is no artificial replacement
    # for the original short group in the union of starts.
    for m,z in examples()+extra_examples():
        u = bytearray(z)
        for i in bits(repair(m)):
            u[i] += 1
        rows,_ = local(m,z)
        rows.remove(BELLS)
        possible = remap[bytes(u)]
        assert possible
        for k,g in possible:
            short[k].update(map(operation(g),rows))
    assert short[61] == allowed
    pools = []
    for i,k in enumerate(ref,1):
        a = full[k] | short[k]
        assert seed[k] <= a
        assert len(seed[k])==len({r[3:] for r in seed[k]})==840
        pools.append((a,seed[k]))
        print('Parent',i,'kind',k,'full',len(full[k]),'short',len(short[k]),
              'together',len(a),'stabilizer',len(remap[ref[k]]))
    return pools


def coverage(pools):
    """Compute the sizes of the double coset lists by Burnside's lemma."""
    classes = Counter(map(design_pairs.cycle_type,GROUP))
    types, orders = {}, {}
    for k,(choices,seed) in enumerate(pools,1):
        def preserves(g):
            f = operation(g)
            return all(f(r) in choices for r in choices)
        types[k] = Counter(design_pairs.cycle_type(g) for g in GROUP if preserves(g))
        orders[k] = sum(types[k].values())
        assert 5040 % orders[k]==0
    result = {}
    for j in range(1,len(pools)+1):
        for i in range(1,j+1):
            total = sum(v*types[j][t]*(5040//classes[t]) for t,v in types[i].items())
            count, rem = divmod(total,orders[i]*orders[j])
            assert not rem
            result[i,j] = (orders[i],orders[j],count)
    print('Alignments',sum(c for h,k,c in result.values()),'pairs',len(result))
    return result


def records(paths):
    for f in paths:
        for line in f.read_text().splitlines():
            name,*values = line.split()
            assert name in ('tested','checked'),line[:65]
            yield name,list(map(int,values)),line


def audit(expected,logs,short):
    data = {}
    totals = Counter()
    for name,v,line in records(logs):
        if short:
            assert name=='tested'
            number,i,j,h,k,p,c,t,a,b,n,alive,known,extra,lo,hi,w = v
            assert number == j*(j-1)//2+i-1 and c==p*2520 and t==c*184
            assert t>=a>=b and n>=b and alive+known<=n and known>=w
            assert not extra and 0<=lo<=hi<=840
            totals.update(positions=c,tests=t,passed=a,feasible=b,connected=alive,
                          known=known,weeks=w)
        else:
            assert name=='checked'
            i,j,h,k,p,n,probes = v
            assert probes>=0
            totals.update(probes=probes)
        assert (i,j) not in data and expected[i,j]==(h,k,p)
        data[i,j]=line
        assert n>=0
        totals.update(alignments=p,nodes=n)
    assert data.keys()==expected.keys()
    body=''.join(data[k]+'\n' for k in expected)
    print('Totals',dict(totals))
    print('SHA256',sha256(body.encode()).hexdigest())


def separate(expected):
    return {(i,i):(a,a,1) for (i,j),(a,b,c) in expected.items() if i==j}


def possible(holes,z):
    """Can this integer table occur, allowing any starts?"""
    tables, bad = domains(holes, Counter(dict(zip(JOINT,z,strict=True))))

    def visit(d):
        if not propagate(d,bad):
            return False
        conflicts = Counter()
        for (a,b), pairs in bad.items():
            conflicts[a] += sum(i in d[a] and j in d[b] for i,j in pairs)
        if not any(conflicts.values()):
            return True
        a = max(conflicts,key=conflicts.get)
        assert len(d[a]) > 1
        return any(visit({**d,a:{i}}) for i in d[a])
    return visit({a:set(range(len(v))) for a,v in tables.items()})


def check_tables(expected, files):
    """Audit the supplementary pass with the connection test turned off."""
    names = [r[3][:4] for r in ROWS[:840]]
    order = itemgetter(*(names.index(q) for q in JOINT))
    tables = [set(),set()]
    data, printed = {}, Counter()
    for path in files:
        with path.open('rb') as f:
            for line in f:
                tag,*v = line.split()
                if tag == b'possible':
                    i,j,g,h,r = map(int,v[:5])
                    assert i==j and g==0 and 0<=h<5040 and 0<=r<184
                    assert len(v)==6 and len(v[5])==840 and v[5].isdigit()
                    tables[int(i==35)].add((r,v[5]))
                    printed[i,j] += 1
                else:
                    assert tag == b'tested'
                    key,i,j,a,b,p,c,t,s,r,n,k,u,x,lo,hi,w = map(int,v)
                    assert not x and not w and (i,j) not in data
                    assert key == j*(j-1)//2+i-1 and (a,b,p)==expected[i,j]
                    assert c==2520 and t==c*184 and t>=s>=r and n>=r and n>=k+u
                    data[i,j] = u
    assert data.keys()==expected.keys() and printed==Counter(data)
    for group,sample in zip(tables,(examples(),extra_examples()),strict=True):
        checked = {(LISTS[j],bytes(x-48 for x in order(w))) for j,w in group}
        assert all(max(z)<=3 and sum(z)==834 for m,z in checked)
        inside = checked & set(sample)
        # If the parent has no reversing symmetry, its other direction
        # need not appear until we add all the reversals here.
        assert inside | {mirror(x) for x in inside} == set(sample)
        for m,z in checked - inside:
            assert not possible(m,z)
        print('Tables',len(group),'rejected',len(checked-inside),
              'left',len(inside),'with reversals',len(sample))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('--input',type=Path)
    p.add_argument('--full',type=Path,nargs='+',help='individual log, then pair logs')
    p.add_argument('--short',type=Path,nargs='+',help='individual log, then pair logs')
    p.add_argument('--tables',type=Path,nargs='+',help='all individual covers, omitting connectivity')
    args=p.parse_args()
    pools=generate(args.data)
    if args.input:
        design_pairs.write(args.input,args.data,pools)
        print('Input SHA256',sha256(args.input.read_bytes()).hexdigest(),flush=True)
    expected=coverage(pools)
    if args.tables:
        check_tables(separate(expected),args.tables)
    for short,logs in [(False,args.full),(True,args.short)]:
        if logs:
            audit(separate(expected),logs[:1],short)
            if len(logs)>1:
                audit(expected,logs[1:],short)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    main()
