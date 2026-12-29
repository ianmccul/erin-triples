"""The remaining five-letter case of two-departures.md.

Generate one SAT instance per pair of endpoints, factoring out exchange of
the halves and reversal. Keep assertions enabled. The optional solver uses
python-sat. Writing DIMACS and checking the encoding use only Python.
"""
import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product

from almost_parts import move
from two_departures import (A5, CALL, ROWS, SIXES, boundary, conjugate, endpoints,
                            inverse, joints)

G, H = A5
HI = inverse(H)
ENDS = endpoints(G, H)
# F is allowed only in the optional extension to one formal closing call.
NEXT = {r: (*CALL[r], move(r, '3152674')) for r in ROWS}
PRE = [{v[b]: r for r, v in NEXT.items()} for b in range(3)]
J = '1265437'  # (36)(45)


def backwards(r):
    """Reverse a six and interchange labels 1,2 to restore even parity."""
    return move('2134567', move(r, '1325476'))


def rep(r):
    return min(r, move(G, r))


@cache
def calls(v, layer, shift):
    """Calls ending X (layer 0) or Y (layer 1) when the successor is v."""
    _, b = boundary(G, H, v)
    k = b if layer else 1 - b
    j = (k + shift) % 3
    jj = (1 - k + shift) % 3
    u = PRE[j][v]
    w = move(H if layer else G, u)
    assert NEXT[w][jj] == move(G if layer else H, v)
    return u, j, jj


@cache
def starts(case):
    i, j, x, y = case
    a, d = ENDS[i], ENDS[j]
    q = calls(a, 0, x)[0]
    t = calls(d, 1, y)[0]
    # The four intervals run inclusively between the following starts.
    r = move(G, d)
    return r, q, a, t, d, move(G, q), move(H, a), move(H, t)


def exchange(case):
    r, q, a, t, d, gq, ha, ht = starts(case)
    result = (ENDS.index(move(J, ha)), ENDS.index(move(J, r)), *case[2:])
    assert starts(result) == tuple(move(J, u) for u in (d, gq, ha, ht, r, q, a, t))
    return result


def reverse(case):
    r, q, a, t, d, gq, ha, ht = starts(case)
    result = (ENDS.index(backwards(t)), ENDS.index(backwards(q)), case[3], case[2])
    assert starts(result) == tuple(map(backwards, (gq, d, t, a, q, r, ht, ha)))
    return result


def valid(case):
    # Distinct end starts. If an interval has length one its two ends can
    # coincide. Test that possibility separately before using this filter.
    r, q, a, t, d, gq, ha, ht = starts(case)
    return len({v[3:] for v in (r, q, a, t, d, gq, ha, ht)}) == 8


def cases(gap=False, verbose=False):
    assert len(ENDS) == 72
    assert conjugate(J, G) == G and conjugate(J, H) == HI
    for r in ROWS:
        for b, v in enumerate(NEXT[r]):
            assert NEXT[backwards(v)][b] == backwards(r)
    offsets = [(0, 0)] if not gap else [(1, 0), (2, 0), (0, 1), (0, 2)]
    seen = set()
    keep = []
    hist = Counter()
    for i, j in product(range(72), repeat=2):
        for x, y in offsets:
            c = (i, j, x, y)
            if c in seen:
                continue
            orbit = {c, exchange(c), reverse(c), reverse(exchange(c))}
            assert all(reverse(z) in orbit and exchange(z) in orbit for z in orbit)
            assert all(z[2:] in offsets and z >= c for z in orbit)
            assert seen.isdisjoint(orbit)
            seen.update(orbit)
            assert all(valid(z) == valid(c) for z in orbit)
            hist[len(orbit), valid(c)] += 1
            if valid(c):
                keep.append(c)
            else:
                r, q, a, t, d, gq, ha, ht = starts(c)
                # If either interval could consist of one six, collapsing
                # its ends should give exactly two fewer distinct suffixes.
                assert len({v[3:] for v in starts(c)}) < 8-2*(r==q)-2*(a==t)
    assert len(seen) == 72*72*len(offsets)
    if verbose:
        print('Endpoint pairs', len(seen), 'orbits', sum(hist.values()), dict(hist))
        print('Distinct ends', len(keep))
    return keep


@cache
def joint_clauses():
    """Minimal inconsistent partial assignments for one joint."""
    good = [u+8*v for u, v in product(range(8), repeat=2)
            if u.bit_count() == v.bit_count() and not (u == v and u.bit_count() == 1)]
    assert len(good) == 17
    clauses = []
    for k in range(1, 7):
        for positions in combinations(range(6), k):
            for values in product((0, 1), repeat=k):
                pattern = tuple(zip(positions, values))
                if any(all((z >> i) & 1 == v for i, v in pattern) for z in good):
                    continue
                if not any(set(c).issubset(pattern) for c in clauses):
                    clauses.append(pattern)
    assert Counter(map(len, clauses)) == {3: 6, 4: 12}
    for z in range(64):
        forbidden = any(all((z >> i) & 1 == v for i, v in c) for c in clauses)
        assert forbidden == (z not in good)
    return clauses


def formula(case):
    """Variables (0, row or suffix) on X modulo G, (1, row or suffix) on Y."""
    assert valid(case)
    r, q, a, t = starts(case)[:4]
    variables = {}
    clauses = []

    def num(side, v):
        key = side, v if side else rep(v)
        return variables.setdefault(key, len(variables)+1)

    def one(literals):
        assert len(set(map(abs, literals))) == len(literals)
        clauses.append(tuple(literals))
        clauses.extend((-i, -j) for i, j in combinations(literals, 2))

    for s in SIXES:
        one([num(0, s), num(1, s), num(1, move(HI, s))])
    for side, first, last in ((0, r, q), (1, a, t)):
        head = num(side, first)
        tail = num(side, last)
        clauses.extend([(head,), (tail,)])
        rotations = defaultdict(list)
        for u in ROWS:
            if side or u[3:] == rep(u[3:]):
                rotations[u[3:]].append(num(side, u))
        for s, choices in rotations.items():
            assert len(choices) == 3
            one(choices + [-num(side, s)])
        # Join only the internal steps. The last start sends nothing
        # and the first receives nothing. Both are selected above.
        for left, right in joints():
            if not side and right[0][:4] != rep(right[0][:4]):
                continue
            ids = [num(side, u) for u in (*left, *right)]
            for c in joint_clauses():
                clause = []
                for i, v in c:
                    bit = ids[i]
                    if bit == (tail if i < 3 else head):
                        if v:
                            break
                    else:
                        clause.append(-bit if v else bit)
                else:
                    assert clause
                    clauses.append(tuple(clause))
    assert len(variables) == 5040
    return variables, clauses


def dimacs(case, stream):
    variables, clauses = formula(case)
    print('p cnf', len(variables), len(clauses), file=stream)
    for clause in clauses:
        print(*clause, 0, file=stream)


def solve(case, solver='kissat404'):
    from pysat.solvers import Solver
    variables, clauses = formula(case)
    with Solver(name=solver, bootstrap_with=clauses) as sat:
        result = sat.solve()
        if result is False:
            return None
        if result is not True:
            raise RuntimeError('Solver returned unknown')
        model = set(sat.get_model())
        assert all(any(v in model for v in c) for c in clauses)
        return [key for key, v in variables.items() if v in model]


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Keep assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gap', action='store_true')
    parser.add_argument('--index', type=int)
    parser.add_argument('--dimacs')
    parser.add_argument('--solve', action='store_true')
    parser.add_argument('--solver', default='kissat404')
    args = parser.parse_args()
    batch = cases(args.gap, verbose=True)
    if args.index is not None:
        batch = [batch[args.index]]
    if args.dimacs:
        if len(batch) != 1:
            parser.error('--dimacs also requires --index')
        with open(args.dimacs, 'w') as f:
            dimacs(batch[0], f)
    if args.solve:
        for c in batch:
            model = solve(c, args.solver)
            if model is not None:
                raise RuntimeError((c, model))
            print('UNSAT', *c, flush=True)
