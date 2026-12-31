"""Rename just the 120 six starts with 7 in sixths. Python 3.10+."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile

from combined_marks import COMMON, DATA, GROUP, OWNER, SIX, even, instance
from common_sixty import QUESTIONS, TURNS, examples

H = {SIX.translate(t) for t, _ in GROUP}
GENERATORS = {2: '125634', 3: '231645', 5: '136524'}


def rename(x, h):
    return x.translate(str.maketrans(SIX, h))


def cyclic(g):
    v = {SIX}
    a = g
    while a != SIX:
        assert a not in v
        v.add(a)
        a = rename(a, g)
    return frozenset(v)


def groups():
    # A renaming preserving the 120 starts fixes 7 and preserves parity.
    # Anyone else trying to move COMMON would prescribe two different
    # turns for some back fours.
    for p in permutations(SIX):
        t = ''.join(p)
        if even(t):
            both = COMMON | {rename(x, t) for x in COMMON}
            size = len(both), len({x[3:] for x in both})
            assert size == ((60, 60) if t in H else (120, 96))
    assert len(H) == 60
    for h in H:
        assert {rename(x, h) for x in H} == H
        assert {rename(x, h) for x in QUESTIONS} == set(QUESTIONS)
    assert {rename(QUESTIONS[0], h) for h in H} == set(QUESTIONS)
    inv = {g: next(h for h in H if rename(h, g) == SIX) for g in H}
    assert Counter(len(cyclic(g)) for g in H) == {1: 1, 2: 15, 3: 20, 5: 24}
    for p, g in GENERATORS.items():
        C = cyclic(g)
        assert len(C) == p
        images = {frozenset(rename(rename(inv[h], y), h) for y in C) for h in H}
        assert images == {cyclic(t) for t in H if len(cyclic(t)) == p}


def paired_orbits(p):
    C = cyclic(GENERATORS[p])
    normal = {t for t in H if {rename(t, a) for a in C} == {rename(a, t) for a in C}}
    assert len(normal) == 2*p
    h = min(normal - C)
    blocks = {tuple(sorted(rename(x, g) for g in C)) for x in QUESTIONS}
    assert len(blocks)*p == 60 and all(len(set(b)) == p for b in blocks)
    ordered = []
    for a in sorted(blocks):
        if a in ordered:
            continue
        b = tuple(sorted(rename(x, h) for x in a))
        assert b in blocks and b != a and b not in ordered
        assert tuple(sorted(rename(x, h) for x in b)) == a
        ordered.extend((a, b))
    assert len(ordered) == len(blocks)
    return ordered


def swap(word):
    return ''.join(y+x for x, y in zip(word[::2], word[1::2]))


def surviving(blocks, solutions):
    found = {}
    for rows, tables in solutions.items():
        answer = [{str(i) for x in b for i, r in enumerate(TURNS[x]) if r in rows} for b in blocks]
        assert all(len(v) for v in answer)
        if all(len(v) == 1 for v in answer):
            word = ''.join(next(iter(v)) for v in answer)
            assert word not in found
            found[word] = tables
    assert all(swap(w) in found and found[w] == found[swap(w)] for w in found)
    return found


def setup(p, blocks, found):
    cases = [w for w in sorted(found) if w <= swap(w)]
    source = instance(COMMON).decode().splitlines()
    assert source[0] == '840 840 120' and source.pop() == '1 0'
    source[0] = '840 840 60'
    source.append(str(p))
    for b in blocks:
        source.append(' '.join(str(OWNER[r]) for x in b for r in TURNS[x]))
    source.append(str(len(cases)))
    source.extend(str(int(w, 3)) for w in cases)
    return ('\n'.join(source)+'\n').encode()


def prefixes(d):
    for a in product('012', repeat=d):
        s = ''.join(a)
        if s <= swap(s):
            yield s


DEPTH = {2: 8, 3: 4, 5: 0}
COLUMNS = 'Order Prefix Lists Live Classes Examples ExampleClasses Branched Nodes SHA256'.split()


def verify(p, prefix, found, values):
    covered, live, tested, positives, good, forks, nodes = values
    assert len(prefix) % 2 == 0 and prefix <= swap(prefix)
    assert covered == (1 + (prefix < swap(prefix)))*3**(60//p-len(prefix))
    assert 0 <= good <= tested <= live <= min(2*tested, covered)
    assert 0 <= positives <= live and 0 <= forks <= tested-good
    assert nodes == 0 or nodes >= tested-good+forks
    expected = [w for w in found if w.startswith(prefix) and w <= swap(w)]
    assert good == len(expected)
    assert positives == sum(1 + (w < swap(w)) for w in expected)


def execute(exe, p, data, found, prefix, filtering=False):
    case = prefix or '-'
    cmd = [str(exe.resolve())] + (['--filter'] if filtering else [])
    digest = sha256()
    n = alive = 0
    wanted = {2*int(w, 3) + (w < swap(w)) for w in found if w <= swap(w) and w.startswith(prefix)}
    lo = int(prefix or '0', 3)*3**(60//p-len(prefix))
    hi = lo + 3**(60//p-len(prefix))
    last = -1
    with TemporaryFile() as out:
        z = run(cmd, input=data + (case + '\n').encode(), stdout=out, stderr=-1)
        if z.returncode:
            raise RuntimeError(z.stderr.decode())
        tag, *rest = z.stderr.decode().split()
        assert tag == case and len(rest) == 7
        values = tuple(map(int, rest))
        verify(p, prefix, found, values)
        out.seek(0)
        for line in out:
            digest.update(line)
            code = int(line)
            assert 2*lo <= code < 2*hi and last < code
            last = code
            n += 1
            alive += 1 + (code & 1)
            wanted.discard(code)
    assert not wanted and (alive, n) == values[1:3]
    if not filtering:
        assert values[6] >= values[2]-values[4]
    return (str(p), case, *map(str, values), digest.hexdigest())


def plans(solutions):
    for p in (5, 3, 2):
        blocks = paired_orbits(p)
        found = surviving(blocks, solutions)
        examples_by_table = Counter(tuple(sorted(t)) for t in found.values())
        assert sum(examples_by_table.values()) == {2: 6, 3: 7, 5: 2}[p]
        data = setup(p, blocks, found)
        yield p, found, data, list(prefixes(DEPTH[p]))


def distinct():
    # Count by the exact subgroup preserving the choices. The action
    # on the 60 reference rows is free and transitive.
    identity = frozenset([SIX])
    lattice = {identity}
    todo = [identity]
    mul = {(a, b): rename(a, b) for a in H for b in H}
    while todo:
        s = todo.pop()
        for t in H-s:
            big = set(s)
            stack = [t]
            while stack:
                x = stack.pop()
                if x in big:
                    continue
                big.add(x)
                for y in big:
                    if mul[x, y] not in big:
                        stack.append(mul[x, y])
                    if mul[y, x] not in big:
                        stack.append(mul[y, x])
            b = frozenset(big)
            if b not in lattice:
                todo.append(b)
                lattice.add(b)
    assert Counter(map(len, lattice)) == {1: 1, 2: 15, 3: 10, 4: 5, 5: 6, 6: 10, 10: 6, 12: 5, 60: 1}
    for ways, total in [(2, 16116276856), (3, 3088401707165301)]:
        exact = {}
        for s in sorted(lattice, key=len, reverse=True):
            exact[s] = ways**(60//len(s)) - sum(n for t, n in exact.items() if s < t)
            assert exact[s] >= 0
        assert sum(exact.values()) == ways**60
        assert ways**60-exact[identity] == total
        print(f'{total:,} different lists with a nonidentity renaming and {ways} choices.')


def marked(solutions):
    # Read arbitrary sets of marked places, or the ordered places of
    # two named bells. Answers to questions with identical observations
    # must agree. The number of observations is 60 / stabilizer size.
    from itertools import combinations
    expected = {0: (1, [3]), 1: (6, [3, 7]), 2: (15, [3, 27, 31, 32]),
                3: (10, [3]), 'pair': (30, [3, 7, 7, 27, 31, 32])}
    seen = set()
    for k, (n, target) in expected.items():
        choices = permutations(SIX, 2) if k == 'pair' else combinations(SIX, k)
        for names in choices:
            def reading(x):
                v = tuple(x.index(t) for t in names)
                return v if k == 'pair' else tuple(sorted(v))

            stab = [h for h in H if reading(h) == reading(SIX)]
            assert len(stab)*n == 60 and len(stab) > 1
            decisions = {}
            for x in QUESTIONS:
                decisions.setdefault(reading(x), set()).add(x)
            assert len(decisions) == n
            for xs in decisions.values():
                x = min(xs)
                assert xs == {rename(x, h) for h in stab}
            result = surviving_readings(solutions, decisions.values())
            assert sorted(min(solutions[part]) for part in result) == target
            if k == 'pair':
                seen.update(result)
    assert seen == set(solutions)
    print('Checked all subsets up to complementation, and every ordered pair of bells.')


def surviving_readings(solutions, observations):
    for_reading = set()
    for rows in solutions:
        if all(len({i for x in b for i, r in enumerate(TURNS[x]) if r in rows}) == 1 for b in observations):
            for_reading.add(rows)
    return for_reading


def load_results():
    import lzma
    with lzma.open(DATA/'repeat-starts.tsv.xz', 'rt') as f:
        it = csv.reader(f, delimiter='\t')
        assert next(it) == COLUMNS
        found = {}
        for line in it:
            p, case, *values, digest = line
            assert len(values) == 7 and len(digest) == 64 and int(digest, 16) >= 0
            key = int(p), '' if case == '-' else case
            assert key not in found
            found[key] = tuple(line)
    return found


def audit(solutions, solver=None, filtering=False, order=None, prefix=None):
    saved = load_results()
    repeated = 0
    for p, positive, data, items in plans(solutions):
        totals = [0]*7
        for word in items:
            expected = saved.pop((p, word))
            numbers = tuple(map(int, expected[2:-1]))
            verify(p, word, positive, numbers)
            assert numbers[-1] >= numbers[2]-numbers[4]+numbers[5]
            totals = [x+y for x, y in zip(totals, numbers)]
            if solver and order in (None, p) and prefix in (None, word):
                actual = execute(solver, p, data, positive, word, filtering)
                # The heuristic may select a different branch when compiled
                # with different tools. Require the same list of cases, without
                # relying on a particular count of branches or search nodes.
                assert actual[:7] == expected[:7] and actual[-1] == expected[-1], (actual, expected)
                repeated += 1
                if repeated % 100 == 0:
                    print(repeated, 'jobs repeated', flush=True)
        assert totals[0] == 3**(60//p) and totals[3] == len(positive)
        assert totals[4] == sum(w <= swap(w) for w in positive)
        print('Order', p, 'saved totals', *totals, flush=True)
    assert not saved
    if solver:
        assert repeated
        if filtering:
            print('Repeated the forced choices in', repeated, 'jobs. No completion searches repeated.')
        else:
            print('Repeated', repeated, 'jobs including completion searches. No further lists found.')
    else:
        print('The records and examples have been checked. The exclusions have not been repeated.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--solver', type=Path, help='compiled C++ checker to rerun')
    parser.add_argument('--filter', action='store_true', help='only repeat forced choices')
    parser.add_argument('--order', type=int, choices=[2, 3, 5], help='repeat just one order')
    parser.add_argument('--prefix', help='within the given order repeat just this row of the results')
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Enable Python assertions.')
    if (args.filter or args.order) and not args.solver:
        parser.error('--filter and --order require --solver')
    if args.prefix and not args.order:
        parser.error('--prefix requires --order')
    groups()
    _, solutions = examples()
    distinct()
    marked(solutions)
    audit(solutions, args.solver, args.filter, args.order, '' if args.prefix == '-' else args.prefix)


if __name__ == '__main__':
    main()
