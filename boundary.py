"""Block parity from marks on the plain courses of Erin Triples.

See boundary.md. Run with Python 3.10+ and the path to kinds60.txt.
"""

from collections import Counter
from itertools import product
from random import Random
from sys import argv

from check_fields import ARROWS, all_plain_q, arrow_parity, arrows, components, counts, cube
from check_kinds import DST, NEXT, SRC, count, matchings, read_kinds
from check_parts import EVEN
from local_sign import TRIPLES, alternatives, bob_complete, exponent, forced_plain, tables, terms


P = {r: p for r, (p, b) in NEXT.items()}
B = {r: b for r, (p, b) in NEXT.items()}
PREV = {p: r for r, p in P.items()}
D = {r: PREV[B[r]] for r in EVEN}


def ordered_cycles(step, length):
    cycles, seen = [], set()
    for head in sorted(EVEN):
        if head in seen:
            continue
        orbit, r = [], head
        while r not in seen:
            seen.add(r)
            orbit.append(r)
            r = step[r]
        assert r == head and len(orbit) == length
        cycles.append(tuple(orbit))
    return tuple(cycles)


PLAINS = ordered_cycles(P, 7)
BOBS = ordered_cycles(B, 5)
JOINTS = ordered_cycles(D, 3)
P_ORDER = tuple(r for c in PLAINS for r in c)
D_ORDER = tuple(r for c in JOINTS for r in c)
POS = {r: i for i, r in enumerate(P_ORDER)}
JPOS = {r: i for i, r in enumerate(D_ORDER)}


def marks(starts):
    """r is marked exactly when r and P r have different selection bits."""
    return starts ^ {PREV[r] for r in starts}


def inversions(positions):
    seen = total = 0
    for j in positions:
        total += (seen >> j).bit_count()
        seen |= 1 << j
    return total


def shuffle(marked):
    return inversions(JPOS[r] for r in P_ORDER if r in marked)


def quadratic(marked):
    """On even incidences, this is the sign exponent of the permutation on starts."""
    return (shuffle(marked) + len(marked)//2 +
            sum(POS[r] % 7 + JPOS[r] % 3 for r in marked)) % 2


def breakable(starts):
    """Plain arcs with both ends present that can be avoided."""
    return {r for r in starts if P[r] in starts and alternatives(r, starts)}


def shortcuts(starts):
    """Try every present plain arc, then match the sole exit and entrance.

    A direct jump to P D^2 r is for the calculation only. Its legal
    replacement is a pair of bobs, which swaps two destinations.
    """
    base = {}
    middle = set()
    full = set()
    for group in JOINTS:
        x = {r for r in group if r in starts}
        y = {r for r in group if P[r] in starts}
        if len(x) != len(y):
            raise ValueError("Unbalanced joint")
        for r in x & y:
            base[r] = P[r]
        if x == y:
            if len(x) == 3:
                full.update(x)
            continue
        r, = x - y
        s, = y - x
        base[r] = P[s]
        if D[r] != s:
            if D[r] not in x & y:
                raise ValueError("Forbidden singleton")
            middle.add(D[r])
    return base, middle, full


def check_shortcuts(starts):
    base, middle, full = shortcuts(starts)
    assert set(base) == set(base.values()) == starts
    switched = base.copy()
    for v in middle:
        u = D[D[v]]
        switched[u], switched[v] = switched[v], switched[u]
        assert (switched[u], switched[v]) == (B[u], B[v])
    assert not middle & full and middle | full == breakable(starts)
    assert all(v in NEXT[r] for r, v in switched.items())
    switched.update({r: B[r] for r in full})
    assert switched == bob_complete(starts)
    assert (count(base) + len(middle)) % 2 == count(switched) % 2
    check_pairing(starts, count(base), len(middle))
    return count(base), len(middle), len(full)//3


def check_pairing(starts, raw, doubles):
    """Compare the two pair lists in the proof and trace their alternating cycles."""
    u = marks(starts)
    runs, links = {}, {}
    w = 0
    for group in PLAINS:
        w += set(group) <= starts
        members = [r for r in group if r in u]
        for i, r in enumerate(members):
            if r not in starts:
                runs[r] = members[(i+1) % len(members)]
                assert runs[r] in starts
    for group in JOINTS:
        members = [r for r in group if r in u]
        if members:
            a, b = sorted(members, key=lambda r: r not in starts)
            assert a in starts and b not in starts
            links[a] = b
    assert set(runs) == set(links.values()) and set(links) == set(runs.values())
    assert set(runs) | set(links) == u
    h = count({r: links[v] for r, v in runs.items()})
    assert w + h == raw
    wp = sum(POS[r] > POS[v] for r, v in runs.items())
    wd = sum(JPOS[r] > JPOS[v] for r, v in links.items())
    assert sum(POS[v] - POS[r] for r, v in runs.items()) == len(starts) - 7*(w + wp)
    assert sum(JPOS[v] - JPOS[r] for r, v in links.items()) == len(u)//2 + doubles - 3*wd
    assert (shuffle(u) + wp + wd) % 2 == h % 2


def check_local():
    """Check all 64 pairs of 3-bit words and both local sign identities."""
    assert {frozenset(c) for c in JOINTS} == {frozenset(c) for c in SRC.values()}
    q = P[JOINTS[0][0]][:4]
    group = JOINTS[0]
    tally = Counter()
    for bits in product((0, 1), repeat=6):
        starts = {r for r, b in zip(group + tuple(P[u] for u in group), bits) if b}
        x = [i for i, r in enumerate(group) if r in starts]
        y = [i for i, r in enumerate(group) if P[r] in starts]
        opts = matchings(starts, q)
        if not opts:
            continue
        u = set(x) ^ set(y)
        z = {i for i, r in enumerate(group) if alternatives(r, starts)}
        note = tuple(sorted(str(int(i in x)) + str(int(i in y)) for i in z))
        tally[len(x), note] += 1
        for match in opts:
            dest = [next(j for j in y if P[group[j]][3:] == match[group[i][3:]]) for i in x]
            cost = (inversions(dest) + sum(i > j for i in x for j in y)
                    + len(x)*(len(x)-1)//2)
            assert (cost - sum(u) - len(u)//2) % 2 == 0
    assert tally == {(0, ()): 1, (1, ()): 6, (2, ("00",)): 3, (2, ("11",)): 3,
                     (2, ("01", "10")): 3, (3, ("11", "11", "11")): 1}
    for word in product((0, 1), repeat=7):
        x = [i for i, t in enumerate(word) if t]
        y = sorted((i - 1) % 7 for i in x)
        u = set(x) ^ set(y)
        cost = (inversions((j+1) % 7 for j in y) + sum(i > j for i in x for j in y)
                + len(x)*(len(x)-1)//2)
        assert (cost - sum(u)) % 2 == 0


def check_sign(starts, expected):
    u = marks(starts)
    assert all(sum(r in u for r in c) % 2 == 0 for group in (PLAINS, JOINTS) for c in group)
    assert quadratic(u) == expected
    assert (shuffle(EVEN - u) + shuffle(EVEN) + len(u)//2) % 2 == expected
    return u


def check_blocks(starts, successors):
    """Check the sign separately for every block, even those of odd length."""
    unseen = set(starts)
    by_suffix = {r[3:]: r for r in starts}
    total = 0
    while unseen:
        head = r = next(iter(unseen))
        block = set()
        while r in unseen:
            unseen.remove(r)
            block.add(r)
            t = by_suffix[successors[r[3:]]]
            assert t in NEXT[r]
            r = t
        assert r == head
        assert quadratic(marks(block)) == (len(block) + 1) % 2
        total += 1
    return total


def reordered(groups, rng):
    """Vary both the order of the groups and the head of every group."""
    order = []
    for c in rng.sample(groups, len(groups)):
        cut = rng.randrange(len(c))
        order.extend(c[cut:] + c[:cut])
    return order


def check_reordered(u, expected, rng):
    plain = reordered(PLAINS, rng)
    joint = {r: j for j, r in enumerate(reordered(JOINTS, rng))}
    inv = inversions(joint[r] for r in plain if r in u)
    shift = sum(i % 7 + joint[r] % 3 for i, r in enumerate(plain) if r in u)
    assert (inv + len(u)//2 + shift) % 2 == expected


def arrow_settings(starts):
    moves = max(components(starts), key=len)
    delta = {}
    for move in moves:
        for c in {cube(r) for r in move}:
            part = {r for r in move if cube(r) == c}
            assert part == delta.setdefault(c, part)
    for arcs in arrows():
        change = set().union(*(delta[c] for a in arcs for c in ARROWS[a]))
        yield tuple(sorted(arcs)), starts ^ change


def witness(starts):
    """Same breakable arcs, same forced courses and their joints, opposite signs."""
    settings = dict(arrow_settings(starts))
    assert len(settings) == 163
    for a, s in settings.items():
        check_sign(s, arrow_parity(a))
    triple = ((0, 1), (2, 1), (3, 1))
    other = settings[triple]
    # Direct recipe for the other cover, independent of the arrow construction.
    substitutions = {
        "126": ("612", "4735 5374 4357 5743"),
        "156": ("615", "3274 7432 3427 7243"),
        "237": ("723", "4516 6154 4165 6541"),
        "267": ("726", "1354 5413 1435 5341"),
        "315": ("531", "4627 7264 4276 7642"),
        "375": ("537", "2164 6421 2416 6142"),
    }
    flipped = {p + s for a, (b, suffixes) in substitutions.items()
               for p in (a, b) for s in suffixes.split()}
    assert starts ^ other == flipped
    zchange = {r for r in EVEN if alternatives(r, starts) != alternatives(r, other)}
    assert len(zchange) == 9
    assert {P[r][:4] for r in zchange} == {"6125", "7236", "5317"}
    assert {r for r in zchange if alternatives(r, starts)} == {"1567243", "2675341", "3756142"}
    for s, target in ((starts, (2032, 184, 36)), (other, (2032, 186, 39))):
        out, inc = tables(s)
        assert tuple(map(sum, zip(*(terms(t, out[t], inc[t]) for t in TRIPLES)))) == target
    forced = forced_plain(starts)
    broken = breakable(starts)
    assert len(forced) == 13 and len(broken) == 48
    assert counts(starts) == counts(other)
    assert forced_plain(other) == forced and broken == breakable(other)
    around = {P[r][:4] for c in forced for r in c}
    assert len(around) == 91
    touched = set().union(*(SRC[j] | DST[j] for j in around))
    assert not (starts ^ other) & touched
    assert len(starts ^ other) == 48
    square = ((), ((0, 3),), ((1, 3),), ((0, 3), (1, 3)))
    assert not (settings[square[0]] ^ settings[square[1]] ^
                settings[square[2]] ^ settings[square[3]])
    for a, blocks in zip(square + (triple,), (58, 52, 52, 49, 49)):
        s = settings[a]
        assert forced_plain(s) == forced and not (starts ^ s) & touched
        raw, middle, whole = check_shortcuts(s)
        z = {r for r in EVEN if alternatives(r, s)}
        mixed = sum(r in s and P[r] not in s for r in z)
        actual = count(bob_complete(s))
        assert actual == blocks
        if a in ((), triple):
            w = sum(set(c) <= s for c in PLAINS)
            assert (w, raw-w, middle, whole) == ((20, 43, 12, 12) if a else (26, 50, 12, 12))
        plained = count(all_plain_q(s))
        print(f"{str(a):26} {len(z):3} {mixed:3} {len(breakable(s)):3}"
              f" {raw:3} {middle:3} {whole:3} {plained:3} {actual:3}")


def main(path):
    check_local()
    rng = Random(7)
    blocks = 0
    seen = set()
    # These need not be covers. The sign exponent is then k + number of starts.
    for group in (PLAINS, BOBS):
        for orbit in group:
            check_sign(set(orbit), 0)
    for (kind, n, *_), starts, base in read_kinds(path):
        assert kind not in seen and count(base) == n
        seen.add(kind)
        actual = check_blocks(starts, base)
        assert actual == n
        blocks += actual
        check_shortcuts(starts)
        check_reordered(check_sign(starts, n % 2), n % 2, rng)
        assert exponent(starts) == n % 2
        if kind == 33:
            print("Arrows                       Z   M   Y raw  BB   Q   P   B")
            witness(starts)
    assert seen == set(range(1, 61)) and blocks == 2584
    print("Checked local identities, 864 single orbits, 60 kinds, 2,584 blocks and 163 arrow diagrams.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    main(argv[1])
