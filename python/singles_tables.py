"""Why every two-single peal on the 34 known tables uses kind 6.

See two-singles.md. Inputs are the 60 kinds and the count_peals executable.
Use assertions throughout. No SAT solver required.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import subprocess

from check_fields import canonical, counts, cube, fillings
from check_fifths import setup as setup21
from check_kinds import DST, NEXT, SRC, read_kinds
from count_patterns import SHA
from count_peals import calling, cross, end, single
from two_blocks import census


def bits(s):
    while s:
        b = s & -s
        yield b.bit_length()-1
        s ^= b


def prune(d, links):
    """Only remove an option when a neighbour has no compatible option."""
    def propagate(state, queue):
        for i in queue:
            for j, allowed in links[i]:
                keep = sum(1 << k for k in bits(state[j]) if allowed[k] & state[i])
                if not keep:
                    return False
                if keep != state[j]:
                    state[j] = keep
                    queue.append(j)
        return True
    if not propagate(d,list(range(70))):
        return False
    # Also try a single choice provisionally before requiring its removal.
    while True:
        old = d.copy()
        for i in range(70):
            if d[i].bit_count() == 1:
                continue
            for j in bits(d[i]):
                if not (d[i]>>j & 1):
                    continue
                test = d.copy()
                test[i] = 1 << j
                if not propagate(test,[i]):
                    d[i] ^= 1 << j
                    if not d[i] or not propagate(d,[i]):
                        return False
        if old == d:
            return True


def singleton_tests(starts):
    """Both exceptional joins are across sixths. At least one is a singleton."""
    stats = Counter()
    n = counts(starts)
    by_cube = defaultdict(set)
    for v in starts:
        by_cube[cube(v)].add(v)
    choices = [fillings(s) for s in by_cube.values()]
    assert len(choices) == 70 and all(choices)
    which = {q:i for i,q in enumerate(by_cube)}
    owner = {v:which[cube(v)] for v in NEXT}
    entries = {r:sum(1 << k for k,m in enumerate(opts) if r in m)
               for opts in choices for r in set().union(*opts)}
    full = [(1 << len(v))-1 for v in choices]
    normal = {}
    # Each ordinary singleton at q must avoid its one forbidden target.
    # At a double with one cross removed, the remaining pair must avoid
    # the same obstruction. Larger ordinary joints always have a matching.
    for q in n:
        if n[q] not in (1,2):
            continue
        i, = {owner[v] for v in SRC[q]}
        j, = {owner[v] for v in DST[q]}
        assert i != j
        normal[q] = i,j

    def forbid(links,q,removed):
        i,j = normal[q]
        a,b = [full[j]]*len(choices[i]),[full[i]]*len(choices[j])
        changed = False
        for x in SRC[q] - removed:
            u,v = entries.get(x,0),entries.get(cross(x),0)
            if u and v:
                changed = True
                for k in bits(u):
                    a[k] &= ~v
                for k in bits(v):
                    b[k] &= ~u
        if changed:
            links[i].append((j,b))
            links[j].append((i,a))

    # Group by the two affected fronts to avoid rebuilding all constraints.
    pending = defaultdict(list)
    for x in sorted(NEXT):
        y = end(single(end(x)))
        if x >= y:
            continue
        t,u = cross(x), cross(y)
        assert single(t) == u
        q,h = t[:4], u[:4]
        if min(n[q],n[h]) != 1:
            continue
        stats['pairs'] += 1
        if not all(r in entries for r in (x,y,t,u)):
            continue
        stats['present'] += 1
        pending[q,h].append((x,y,t,u))
    for (q,h),cases in pending.items():
        ordinary = [[] for _ in choices]
        for k in normal.keys() - {q,h}:
            if n[k] == 1:
                forbid(ordinary,k,set())
        for x,y,t,u in cases:
            d = full.copy()
            for z in (x,y,t,u):
                d[owner[z]] &= entries[z]
            if not all(d):
                continue
            stats['jointly'] += 1
            links = [a.copy() for a in ordinary]
            if n[q] == 2:
                forbid(links,q,{x})
            if n[h] == 2:
                forbid(links,h,{y})
            # A triple with one source and one target removed is a
            # double and always has an ordinary matching.
            assert not prune(d,links), (x,y,t,u)
    return stats


def four(solver, data):
    """Could two destination swaps followed by a join connect all four?"""
    text, _, moves, base, changes, active = setup21()
    assert data[21][1:] == (active,base)
    feed = '\n'.join(text.splitlines()[:21])+'\n'
    answer = subprocess.run([solver.resolve(strict=True),'--four'], input=feed,
                            text=True, stdout=subprocess.PIPE, check=True).stdout
    n = counts(active)
    assert max(n.values()) == 2
    union = active.union(*(b for a,b in moves))
    pairs = []
    for x in sorted(union):
        y = end(single(end(x)))
        if x < y and {y,cross(x),cross(y)} <= union:
            assert n[cross(x)[:4]] == n[cross(y)[:4]] == 2
            pairs.append((x,y))
    assert len(pairs) == 20
    tested = set()
    touched = Counter()
    slots = sorted(base)
    for line in answer.splitlines():
        mask, word = line.split()
        mask = int(mask)
        assert mask not in tested and 0 <= mask < 1<<20
        tested.add(mask)
        s, g = active, base
        for i, ((a,b),diff) in enumerate(zip(moves,changes,strict=True)):
            if mask>>i & 1:
                s, g = (s-a)|b, g|diff
        component = dict(zip(slots,word,strict=True))
        assert set(word) == set('0123')
        assert all(component[r] == component[v] for r,v in g.items())
        for x,y in pairs:
            if not {x,y,cross(x),cross(y)} <= s:
                continue
            cuts = []
            for r in (x,y):
                q = cross(r)[:4]
                a, = (s & SRC[q])-{r}
                b, = (s & DST[q])-{cross(r)}
                if b not in NEXT[a]:
                    break
                assert g[r[3:]] == b[3:] and g[a[3:]] == cross(r)[3:]
                cuts.extend([r,a])
            else:
                touched[len({component[v[3:]] for v in cuts})] += 1
    assert len(tested) == 1849 and touched == {1:5160,2:3870}
    print('Kind 21',len(tested),'four-block settings. Blocks touched',touched)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('--solver',type=Path,required=True)
    args = p.parse_args()
    assert sha256(args.data.read_bytes()).hexdigest() == SHA
    book = {h[0]:(h,x,b) for h,x,b in read_kinds(args.data)}
    assert sorted(book) == list(range(1,61))
    seen = set()
    stats = Counter()
    for k,(header,starts,_) in book.items():
        key,order = canonical(starts)
        if k == 6:
            rows = calling()[0][1]
            assert canonical(set(rows[::6])) == (key,order) and order == 20
        if key in seen:
            continue
        seen.add(key)
        stats.update(singleton_tests(starts))
    assert len(seen) == 34
    assert stats['pairs'] == 23853 and stats['present'] == 5302
    print('No exceptional singleton on any of the 34 tables',stats,flush=True)
    census(book)
    four(args.solver,book)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
