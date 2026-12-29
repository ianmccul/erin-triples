"""Count components of the union of all legitimate arrows at fixed starts.

For order three, use the catalogue in lean/three. For orders five and
seven, compile start_symmetry.cpp and pass the executable as an argument.
See joining.md. No calls are required to be invariant.
"""
import argparse
from collections import Counter
from itertools import permutations
from pathlib import Path
from subprocess import run

from check_parts import EVEN
from round_parts import prepare, NEXT, SRC
from lean.three.short_check import labels, numberings, expand, orbit


def settings(p, solver):
    if p == 3:
        reps, owner = labels()
        return list(map(orbit, reps)), expand(numberings(reps, owner))
    groups, data = prepare(p)
    result = run([solver], input=data, stdout=-1, check=True)
    sets = set()
    for line in result.stdout.splitlines():
        w, d = line.split()
        assert w == b'1' and len(d)*p == 840 and set(d) <= set(b'012')
        bits = bytearray(len(groups))
        for i, c in enumerate(d):
            bits[3*i+c-48] = 1
        sets.add(bytes(bits))
    assert len(sets) == len(result.stdout.splitlines())
    return groups, sets


def rules(groups):
    # Number all 2,520 rows. For the three sources at one joint,
    # enumerate all matchings for each of its possible 6-bit patterns.
    rows = [s for g in groups for s in g]
    ix = {r:i for i,r in enumerate(rows)}
    assert ix.keys() == EVEN and len(rows) == len(ix)
    p = len(groups[0])
    tests = []
    for joint in SRC.values():
        s = sorted(joint)
        d = [NEXT[r][0] for r in s]
        possible = {}
        for bits in range(64):
            a = [r for i,r in enumerate(s) if bits >> i & 1]
            b = [r for i,r in enumerate(d) if bits >> (i+3) & 1]
            if len(a) != len(b):
                continue
            match = [w for w in permutations(b) if all(t in NEXT[r] for r,t in zip(a,w))]
            if match:
                assert len(match) == 1 + (len(a) == 3)
                possible[bits] = [(ix[r], ix[match[0][j]], ix[match[-1][j]])
                                  for j,r in enumerate(a)]
        assert len(possible) == 17
        tests.append((*[ix[r]//p for r in s+d], possible))
    assert len(tests) == 840
    return tests


def measure(v, tests):
    # At a complete Q-set the two sets of arrows are the two matchings.
    # Use one for parity and both for reachability.
    succ, alt = [-1]*2520, [-1]*2520
    active = []
    for a,b,c,d,e,f,rules_at_joint in tests:
        bits = v[a]+2*v[b]+4*v[c]+8*v[d]+16*v[e]+32*v[f]
        if bits:
            for i,j,k in rules_at_joint[bits]:
                succ[i], alt[i] = j,k
                active.append(i)
    assert len(active) == 840
    count, visited = 0, bytearray(2520)
    for r in active:
        if visited[r]:
            continue
        count += 1
        i = r
        while not visited[i]:
            visited[i] = 1
            i = succ[i]
        assert i == r
    # Every edge belongs to a cycle, so a directed search finds
    # the entire connected component of its starting point.
    visited = bytearray(2520)
    todo = [active[0]]
    visited[active[0]] = 1
    for i in todo:
        for j in (succ[i], alt[i]):
            if not visited[j]:
                visited[j] = 1
                todo.append(j)
    return count%2, len(todo) == 840


def check(p, solver):
    groups, found = settings(p, solver)
    assert len(found) == {3:90816,5:793,7:36}[p]
    assert len(groups)*p == 2520
    tests = rules(groups)
    result = Counter(measure(v, tests) for v in found)
    print('Order',p,'start sets',len(found),'odd',sum(result[1,c] for c in (False,True)),
          'connected',result[0,True]+result[1,True],'odd and connected',result[1,True],
          flush=True)
    odd,conn = {7:(2,0),5:(0,102),3:(108,1632)}[p]
    assert (result[1,False],result[0,True],result[1,True]) == (odd,conn,0)
    return result


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solver', type=Path)
    parser.add_argument('--quick', action='store_true', help='omit order three')
    args = parser.parse_args()
    for p in ([7,5] if args.quick else [7,5,3]):
        check(p, args.solver.resolve())
