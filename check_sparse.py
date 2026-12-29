"""Check whether at most four four-sets can have nonzero corner balances.

No census data needed. Optional compiled backtracking as described in balances.md.
"""
import argparse
from io import StringIO
from itertools import product
from pathlib import Path
from subprocess import PIPE, run

from check_balances import (CUBES, INDEX, JOINTS, OPTIONS, ROW, SETS, Search, balances,
                            check_distance, colourings, orbits, stabilizer, supports)
from check_fields import counts
from check_kinds import BACK, SRC, SWAP, TR, matchings
from check_parts import BELLS

ONES = (1,) * 24
ZERO = balances(ONES)


def uniform_orbits():
    """Classes of a single balanced cube under even and reversed odd relabellings."""
    names = {v: r for r, v in ROW.items()}
    base = [names[0, j] for j in range(36)]
    actions, move = [], {}
    for rows in (base, [BACK[r] for r in base]):
        for g in TR:
            c = ROW[rows[0].translate(g)][0]
            if c != 0 and c in move:
                continue
            perm = [ROW[r.translate(g)][1] for r in rows]
            assert all(ROW[r.translate(g)][0] == c for r in rows)
            assert sorted(perm) == list(range(36))
            if c == 0:
                actions.append(perm)
            move[c] = perm
    assert len(move) == 70 and len(actions) == 72
    configs = colourings()[0]
    index = {p: j for j, p in enumerate(configs)}
    assert len(index) == 1755

    def transform(i, perm):
        out = [None] * 12
        for j, v in enumerate(configs[i]):
            edge, colour = divmod(perm[3*j + v], 3)
            out[edge] = colour
        return index[tuple(out)]

    seen, cases = set(), []
    for i, config in enumerate(configs):
        if i in seen:
            continue
        orbit = {transform(i, g) for g in actions}
        assert not seen & orbit
        seen.update(orbit)
        masks = [sum(1 << transform(j, move[c]) for j in orbit) for c in range(70)]
        diversity = sorted(len(set(config[u:u+3])) for u in range(0, 12, 3))
        cases.append((diversity, -len(orbit), i, masks))
    assert len(seen) == 1755 and len(cases) == 38
    # Prefer cases with fewer colours at their corners. Order affects speed only.
    remaining = [(1 << 1755) - 1] * 70
    for _, _, i, masks in sorted(cases):
        assert masks[0] & (1 << i)
        dom = remaining.copy()
        dom[0] = 1 << i
        yield dom, {}
        for c, mask in enumerate(masks):
            assert remaining[c] & mask == mask
            remaining[c] ^= mask
    assert not any(remaining)


def symmetry(h):
    """Transform the four exceptional tables by symmetries preserving the balances."""
    changed = {k: OPTIONS[q] for k, q in enumerate(h) if q != ZERO}
    assert len(changed) == 4
    for backwards in (False, True):
        for g in TR:
            if backwards:
                g = str.maketrans(BELLS, BELLS.translate(SWAP).translate(g))
            image = {k: SETS.index("".join(sorted(SETS[k].translate(g)))) for k in changed}
            if set(image.values()) != changed.keys():
                continue
            action = {}
            for k, values in changed.items():
                dest = image[k]
                keys = JOINTS[k]
                if backwards:
                    keys = [q[1] + q[0] + q[3] + q[2] for q in keys]
                perm = [INDEX[q.translate(g)][1] for q in keys]
                indices = []
                for z in values:
                    w = [None] * 24
                    for j, x in zip(perm, z):
                        w[j] = x
                    if tuple(w) not in changed[dest]:
                        break
                    indices.append(changed[dest].index(tuple(w)))
                if len(indices) != len(values):
                    break
                action[dest] = k, indices
            if len(action) == 4:
                yield action


def exceptional(h):
    """Representatives for all count choices on four exceptional four-sets."""
    actions = list(symmetry(h))
    positions = sorted(actions[0])
    seen = set()
    values = [range(len(OPTIONS[h[k]])) for k in positions]
    for v in product(*values):
        if v in seen:
            continue
        assignment = dict(zip(positions, v))
        for g in actions:
            seen.add(tuple(g[k][1][assignment[g[k][0]]] for k in positions))
        yield None, assignment
    assert all(v in seen for v in product(*values))


def pure_python(search, cases):
    """Use the same backtracking as for the neighbourhood test."""
    for dom, forced in cases:
        allowed = [(1 << len(g)) - 1 for g in search.options]
        if dom is None:
            dom = search.data[0].copy()
        todo = set(range(70))
        if all(search.restrict(k, 1 << i, allowed, dom, todo) for k, i in forced.items()):
            search.walk(allowed, dom, todo)
    return search.nodes


def compiled(search, cases, program):
    """Pass exactly the same bit sets and constraints to the optional C++ search."""
    text = StringIO()
    def write(*items):
        print(*items, file=text)
    base, starts, groups = search.data
    write(len(CUBES), len(SETS))
    for x in base:
        write(format(x, "x"))
    for options in groups:
        write(len(options))
        for group in options:
            assert len(group) == 8
            for c, mask in group.items():
                write(c, format(mask, "x"))
    for row in search.forbid:
        write(len(row))
        for need, d, remove in row:
            write(format(need, "x"), d, format(remove, "x"))
    write(len(cases))
    for dom, forced in cases:
        for x in (base if dom is None else dom):
            write(format(x, "x"))
        write(len(forced))
        for k, i in forced.items():
            write(k, i)
    result = run([program], input=text.getvalue(), stdout=PIPE, text=True, check=True)
    values = result.stdout.split()
    if values[0] == "witness":
        chosen = list(map(int, values[1:]))
        rows = {r for r, (c, j) in ROW.items() if starts[c][j] & (1 << chosen[c])}
        assert len(rows) == len({r[3:] for r in rows}) == 840
        assert all(matchings(rows, key) for key in SRC)
        n = counts(rows)
        assert all(tuple(n[q] for q in keys) in options
                   for keys, options in zip(JOINTS, search.options))
        raise AssertionError(("Feasible sparse cover", sorted(rows)))
    assert len(values) == 3 and values[:2] == ["complete", str(len(cases))]
    return int(values[2])


def check(name, h, cases, program):
    search = Search(h)
    cases = list(cases)
    if program:
        nodes = compiled(search, cases, program)
    else:
        nodes = pure_python(search, cases)
    print(f"{name}  cases {len(cases)}  search nodes {nodes}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", type=Path, help="optional compiled balance_search executable")
    parser.add_argument("--zero-only", action="store_true", help="skip four exceptional sets")
    args = parser.parse_args()
    program = args.solver.resolve() if args.solver else None
    check_distance()
    # Reversing a call exchanges the first two and the next two letters of
    # its joint name, followed by the fixed parity-restoring swap of bells.
    for q, rows in SRC.items():
        target = (q[1] + q[0] + q[3] + q[2]).translate(SWAP)
        assert {BACK[r][:4] for r in rows} == {target}
    base = (ZERO,) * 35
    check("All zero", base, uniform_orbits(), program)
    if args.zero_only:
        return
    group = list(stabilizer([ONES] * 35))
    assert len(group) == 2520
    assert not any(orbits(base, supports(3), group))
    patterns = list(orbits(base, supports(4), group))
    assert len(patterns) == 12
    for j, h in enumerate(patterns):
        check(f"Four sets, orbit {j+1:2}", h, exceptional(h), program)
    print("No cover has nonzero balances on fewer than five four-sets.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    main()
