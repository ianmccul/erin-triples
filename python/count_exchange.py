"""How many sixes must change start to alter the joint counts?

Run on its own for the sharp example. Supply a compiled parity_search.cpp
as the sole argument for the bound and equality cases in count-exchange.md.
"""
import argparse
from collections import Counter, deque
from functools import cache
from itertools import combinations, product

from check_balances import EDGES
from check_fields import counts
from check_parity import changes, geometry, pack, relabellings
from four_starts import blocks

WORD = "BPPBPBBPPPBPBPPBPPPPBBPPPPPBPP"
PAIRS = (("1234567", "3412567"), ("1432765", "2341765"))


def example():
    (rows, a), (other, b) = [
        blocks("\n".join(r + " " + WORD*2 for r in pair)) for pair in PAIRS]
    assert rows == other and len(rows) == 720
    assert a.keys() == b.keys() and len(a) == 120
    assert sum(a[k][0] != b[k][0] for k in a) == 24
    assert sum(a[k][1] != b[k][1] for k in a) == 16
    assert sum(a[k][2] != b[k][2] for k in a) == 40
    x, y = (counts({r for r,w,t in group.values()}) for group in (a,b))
    assert sorted((x-y).values()) == sorted((y-x).values()) == [1]*8
    assert {''.join(sorted(s)) for s in (x-y) + (y-x)} == {'1234'}
    print('720 rows in each pair of 360s. Changed 24 starts and 16 counts.')
    print('Lost one at', *sorted(x-y))
    print('Gained one at', *sorted(y-x))


# Keep two colour bits at each of the first seven corners. The remaining
# colour at each corner and the eighth corner follow from the sums.
def contribution(edge, value):
    a, b = EDGES[edge]
    return ((value << (2*a)) ^ (value << (2*b+8))) & 16383


def distances():
    gen = [contribution(j, v) for j in range(12) for v in (1, 2, 3)]
    cost = [-1]*16384
    cost[0] = 0
    todo = deque([0])
    while todo:
        a = todo.popleft()
        for b in gen:
            c = a ^ b
            if cost[c] < 0:
                cost[c] = cost[a] + 1
                todo.append(c)
    assert min(cost) == 0
    return cost


COST = distances()
# A colour change alters the first two bits by 01, 10, or 11.
COLOURS = {1: (0,2), 2: (1,2), 3: (0,1)}


@cache
def shortest(target, start=0):
    """All minimum supports with their unordered pairs of colours."""
    if not target:
        return ((),)
    out = []
    for j in range(start, 13-COST[target]):
        for v in COLOURS:
            a = target ^ contribution(j, v)
            if COST[a] == COST[target]-1:
                out.extend(((j,v),) + rem for rem in shortest(a, j+1))
    return tuple(out)


def difference(edges, signs):
    delta = [0]*24
    for (j,v), s in zip(edges, signs):
        a,b = EDGES[j]
        for corner in (a, b+4):
            c,d = COLOURS[v]
            delta[3*corner+c] += s
            delta[3*corner+d] -= s
    return tuple(delta)


def triangles(keys, links):
    """A cost of 18 would require signs satisfying six inconsistent triangles."""
    active = [i for i, k in enumerate(keys) if k]
    assert len(active) == 18 and all(COST[keys[i]] == 1 for i in active)
    fields = {}
    for i in active:
        (e,), = shortest(keys[i])
        fields[i] = difference([e], [1])
    edges = {}
    for i in active:
        for j,v in enumerate(fields[i]):
            if not v:
                continue
            k,l,*_ = links[i,j]
            u = fields[k][l]
            assert abs(u) == abs(v) == 1
            pair = tuple(sorted((i,k)))
            assert edges.setdefault(pair, u*v) == u*v
    bad = []
    for triangle in combinations(active, 3):
        a,b,c = (edges.get(p, 0) for p in combinations(triangle, 2))
        if a*b*c == -1:
            bad.append(triangle)
    assert len(bad) == 6 and sorted(sum(bad, ())) == active
    # Any second solution with this single-edge boundary changes at least
    # three edges. The difference has minimum degree two on its support,
    # and the shortest circuit of a cube has four edges.
    assert 18 + len(bad)*2 > 24


def signed_tables(keys, links):
    active = {i for i,k in enumerate(keys) if k}
    options = {}
    for i in active:
        values = Counter()
        for edges in shortest(keys[i]):
            for signs in product((1,-1), repeat=len(edges)):
                v = difference(edges, signs)
                if all(not t or links[i,j][0] in active for j,t in enumerate(v)):
                    values[v] += 1
        options[i] = values
    assert all(len(values) == 2 for values in options.values())

    def search(pending, selected):
        if not pending:
            yield selected, 1
            return
        i = min(pending, key=lambda j: len(pending[j]))
        for v, mult in pending[i].items():
            left = pending.copy()
            del left[i]
            for j,t in enumerate(v):
                k,l,*_ = links[i,j]
                if k in left:
                    left[k] = {a:n for a,n in left[k].items() if a[l] == t}
            for answer, ways in search(left, selected | {i:v}):
                yield answer, mult*ways

    yield from search(options, {})


def proof(solver):
    links, names = geometry()
    totals = Counter()
    small = {}
    for m in changes(solver, list(relabellings()), radius=48):
        keys = pack(m, names, delta=True)
        w = sum(COST[k] for k in keys)
        totals[w] += 1
        if w <= 24:
            sig = (w, m.bit_count())
            assert sig not in small
            small[sig] = keys
    assert sum(totals.values()) == 1322
    assert sorted(small) == [(18,36), (24,16), (24,24), (24,36), (24,48)]
    print("Checked 1,322 orbits. Five have cost at most 24.")
    triangles(small[18,36], links)
    print("Cost 18 gives six disjoint triangles of inconsistent signs.")
    for n in (16,24,36,48):
        keys = small[24,n]
        res = list(signed_tables(keys, links))
        print(n, "different parities,", len(res), "integer tables,", sum(k for x,k in res),
              "ways to direct the changed edges")
        if n != 16:
            assert not res
            continue
        assert [k for x,k in res] == [6**8]*2
        assert Counter(COST[k] for k in keys) == {0:62, 3:8}
        for answer,_ in res:
            changes_at = {names[i][j]: t for i,v in answer.items()
                          for j,t in enumerate(v[:12]) if t}
            assert Counter(changes_at.values()) == {-1:8, 1:8}
            assert len({''.join(sorted(q)) for q in changes_at}) == 1
            # At each of the eight cubes the two marked corners are
            # opposite. A shortest change is a three-edge path.
            for i,v in answer.items():
                pos = [j for j,t in enumerate(v[:12]) if t]
                assert v[:12] == v[12:] and len(pos) == 2 and pos[0]//3 == pos[1]//3
                paths = shortest(keys[i])
                assert len(paths) == 6
                for path in paths:
                    assert len(path) == 3 and len({u for _,u in path}) == 1
    print("Any change in the counts needs at least 24 different starts.")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Keep assertions enabled.')
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('solver', nargs='?')
    args = arg.parse_args()
    example()
    if args.solver:
        proof(args.solver)
