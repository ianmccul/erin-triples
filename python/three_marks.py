"""Try the parity sum of three full patterns, with six changes at 5,002."""
from collections import Counter
from pathlib import Path
from operator import itemgetter
from hashlib import sha256
import argparse

from check_parity import JOINT, ONES, binary, pack
from check_parts import BELLS
from mix_parities import SLOTS
from near_actions import project, setup, move, site
from near_distance import repair
from paired_actions import pair
from parity_groups import GROUP, ADJACENT
from parity_symmetry import action, labelled
from rotate_calls import WEEKS, image
from short_distance import inverse, change, extra_examples
from short_mixtures import examples, mirror
from near_count_check import selected, word, verify
from other_designs import read, normalized, ring as check_ring


def seeds(known, extended=False):
    fields={binary(x):k for x,(n,k) in known.items()}
    assert len(fields)==8301 and len(set(fields.values()))==34
    assert ONES not in fields
    fields[ONES] = 0
    if extended:
        n=normalized('A',check_ring('A',read()['A']))
        v=bytes(n[q]%2 for q in JOINT)
        for g in GROUP:
            p = action(g)
            assert fields.setdefault(binary(itemgetter(*p)(v)),61)==61
        assert len(fields)==8512
    ids = sorted(fields,key=lambda w:(fields[w],w))
    return ids,[fields[x] for x in ids]


def make(known,folder,extended=False):
    folder.mkdir(exist_ok=True)
    setup(folder,'W',WEEKS)
    ids,kind=seeds(known,extended)
    lookup = {v:i for i,v in enumerate(ids)}
    with (folder/'sample').open('w') as f:
        print(len(ids),file=f)
        for i,v in enumerate(ids):
            print(kind[i],*pack(v,SLOTS),file=f)
        print(*project(repair(WEEKS)),file=f)
        # The images of every labelled table need only be given on
        # adjacent swaps. Numbers increase in lexicographic order of
        # bell permutations, which is independent of the sample.
        for i in ADJACENT:
            g = GROUP[i]
            t = str.maketrans(BELLS,g)
            p = [GROUP.index(a.translate(t)) for a in GROUP]
            print(*p,file=f)
            dest = action(g)
            assert all(dest[dest[k]]==k for k in dest)
            read = itemgetter(*dest)
            change = [lookup[binary(read(bytes((v>>k)&1 for k in range(840))))] for v in ids]
            assert all(change[j]==i for i,j in enumerate(change))
            assert [kind[j] for j in change]==kind
            print(*change,file=f)
        # If g carries a raw triple to Weeks's orientation, the test
        # needed on the raw parity field uses the inverse image.
        for g in GROUP:
            print(*pair(inverse(g)),file=f)
    data = (folder/'W.geom').read_bytes()+(folder/'sample').read_bytes()
    (folder/'input').write_bytes(data)
    print(len(ids),len(set(kind)),sha256(data).hexdigest())


def audit(known, extended, base, logs):
    """Reconstruct every witness and check it against the three inputs."""
    from run_marks import tally
    ids, kind = seeds(known, extended)
    n = len(ids)
    want = set(examples())
    if extended:
        want.update(extra_examples())
    expected = set()
    for m, z in want:
        if any(image(m,t)==WEEKS for t in site(WEEKS)):
            expected.add((m,z))
    assert expected | {mirror(x) for x in expected} == want
    assert len(expected)*2 == len(want)
    expected_full = {z for z, k in known.values()}
    leading = {kind.index(k) for k in set(kind)}
    used = set()
    first = set()
    others = Counter()
    for path in [base]+list(logs):
        lines = path.read_text().splitlines()
        if path == base:
            count, weight, skipped, positions, hits, full, _ = tally(lines)
            assert (count, weight, skipped, positions) == (len(leading), 0, 0, n)
            assert full == 34 and hits == len(expected)
            lines.pop()
        elif lines and lines[-1].startswith('summary '):
            tally(lines)
            lines.pop()
        for line in lines:
            op,*v = line.split()
            if op == 'full':
                key,*code = map(int,v)
            else:
                assert op == 'hit'
                gi,key,ix,*code = map(int,v)
            ab,c = divmod(key,n)
            a,b = divmod(ab,n)
            assert len(code) == 70
            if path == base:
                assert a == b == 0 and c in leading
            else:
                assert 0 <= a < b < c < n
                others[op] += 1
            parity = ids[a] ^ ids[b] ^ ids[c]
            if op == 'full':
                z = verify(5040, (), code)
                assert binary(z) == parity
                if path == base:
                    assert z in expected_full and c not in first
                    first.add(c)
                elif z not in expected_full:
                    print('New full table',key,*code)
                continue
            assert 0 <= gi < 5040 and 0 <= ix < len(site(WEEKS))
            t = site(WEEKS)[ix]
            starts = selected(WEEKS, code)
            assert t in starts and len(starts)==834
            m = image(WEEKS, inverse(t))
            f = str.maketrans(t, BELLS)
            w = word({r.translate(f) for r in starts})
            z = verify(5002, m, w)
            assert binary(change(z,t)) == move(GROUP[gi],parity) ^ repair(WEEKS)
            if path == base:
                assert (m,z) in expected and (m,z) not in used
                used.add((m,z))
            elif (m,z) not in want:
                print('New short table',key,gi,ix,*m,*w)
    assert used == expected
    assert first == {i for i in leading if kind[i] not in (0,61)}
    print('Reference fields',n,'representatives',len(leading),
          'full tables',len(first),'short tables',len(used),'plus reverses')
    print('Other witnesses',dict(others))



def recipes(known,folder):
    """Audit triples that are themselves references. A label is fixed here,
    so divide by the orbit size of the resulting table, not the triple."""
    from math import comb
    import struct
    ids,kind = seeds(known, True)
    index = {x:i for i,x in enumerate(ids)}
    assert len(ids)==len(index)==8512
    orbit_size = Counter(kind)
    ways = Counter()
    rows = weight = reused = 0
    with (folder/'tuples').open('rb') as f:
        while data:=f.read(8*100000):
            for a,b,c,n in struct.iter_unpack('<4H',data):
                assert a<b<c<len(ids) and 5040%n==0
                rows += 1
                weight += n
                z = index.get(ids[a]^ids[b]^ids[c])
                if z is not None:
                    reused += 1
                    ways[kind[a],kind[b],kind[c],kind[z]] += n
    assert (rows,weight,reused)==(20633976,comb(8512,3),160)
    assert sum(ways.values())==80028
    assert all(w%orbit_size[k]==0 for (*_,k),w in ways.items())
    results = Counter()
    for (a,b,c,k),w in sorted(ways.items()):
        if a!=0 and c!=61:
            results[a,b,c,k] = w//orbit_size[k]
    def fixed(k):
        return {(a,b,c):n for (a,b,c,z),n in results.items() if z==k}
    assert fixed(6)=={(3,4,5):1,(5,5,6):5}
    assert fixed(61)=={(1,15,32):1,(1,34,38):4,(2,27,27):2,
                       (2,34,34):2,(3,16,31):1}
    print('Reference triples',reused,'weighted',sum(ways.values()))
    for k in (6,61):
        print('From three full tables',k, fixed(k))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('--extend',action='store_true')
    p.add_argument('--recipes',action='store_true',help='count triples returning a reference')
    p.add_argument('--base',type=Path,help='audit results of the base pass')
    p.add_argument('--logs',nargs='*',type=Path,default=[],help='audit merged or individual triple results')
    args=p.parse_args()
    known = labelled(args.data)
    if args.recipes:
        assert args.extend and not args.base and not args.logs
        recipes(known,args.folder)
    elif args.base:
        assert (args.folder/'input').read_bytes() == ((args.folder/'W.geom').read_bytes()
                                                     +(args.folder/'sample').read_bytes())
        audit(known,args.extend,args.base,args.logs)
    else:
        assert not args.logs
        make(known,args.folder,args.extend)


if __name__=='__main__':
    main()
