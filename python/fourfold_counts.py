"""Check the seven searches for four symmetries of the counts in Erin Triples.

From the 34 columns, construct the 8,301 labelled tables. Classify all
subgroups of order four, predict the labelled tables, their orbits and
the kinds, then check the search logs and ring every supplied witness.
This does not verify SAT refutations. --dimacs gives independent problems.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import csv
import json
import lzma
from operator import itemgetter
from pathlib import Path
import re

from pairing_tables import DATA, BELLS, EVEN, NAMES, FRONTS, check, end, ring, tables

CLASSES = {
    '1235467+1234576': 39, '1325467+1234576': 23, '1324576+1235476': 61,
    '1235674+1234567': 135, '1236745+1235476': 57, '1326745+1235476': 43,
    '1325674+1234567': 13
}
DIGEST = 'c3e5be4fd6f506a8be6644773e27ec37e298bacaad64bad6491d452aa831e966'
TR = {g: str.maketrans(BELLS, g) for g in NAMES}
INDEX = {x: i for i, x in enumerate(FRONTS)}


def compose(g, h):
    return h.translate(TR[g])


def generated(s):
    a, b = s.split('+')
    h = {BELLS}
    todo = [BELLS]
    while todo:
        x = todo.pop()
        for y in (a, b):
            z = compose(x, y)
            if z not in h:
                h.add(z)
                todo.append(z)
    return frozenset(h)


def classify():
    # Every group of order four is cyclic or has three involutions.
    involutions = [g for g in NAMES if g != BELLS and compose(g, g) == BELLS]
    groups = {generated(g+'+'+BELLS) for g in NAMES if compose(g, g) in involutions}
    cyclic = len(groups)
    for g, h in combinations(involutions, 2):
        if compose(g, h) == compose(h, g):
            groups.add(frozenset([BELLS, g, h, compose(g, h)]))
    seen = set()
    normalizers = {}
    for s in CLASSES:
        H = generated(s)
        check(len(H) == 4, 'group order')
        images = set()
        normalizers[s] = []
        for g in NAMES:
            inv = BELLS.translate(str.maketrans(g, BELLS))
            w = frozenset(compose(g, compose(h, inv)) for h in H)
            if w == H:
                normalizers[s].append(g)
            images.add(w)
        check(images <= groups and seen.isdisjoint(images), 'conjugacy overlap')
        check(len(images)*len(normalizers[s]) == 5040, 'normalizer size')
        seen.update(images)
    check(seen == groups, 'missing class')
    print(len(groups), 'subgroups of order four,', cyclic, 'cyclic and',
          len(groups)-cyclic, 'Klein four-groups, in seven classes.')
    return normalizers


def action(g):
    # A reversal exchanges source and target, and abcd becomes badc.
    tr = TR[g]
    if g in EVEN:
        return tuple(INDEX[q.translate(tr)] for q in FRONTS)
    return tuple(INDEX[(b+a+d+c).translate(tr)] for a, b, c, d in FRONTS)


def catalogue():
    with (DATA/'count-patterns.tsv').open(newline='') as f:
        _, *rows = csv.reader(f, delimiter='\t')
    members = {int(row[0]): (set(map(int, row[1].split())), int(row[-2])) for row in rows}
    check(sorted(i for u, v in members.values() for i in u) == list(range(1, 61)), 'kind numbers')
    ref = {k: bytes(a[q] for q in FRONTS) for k, a in tables()}
    labels = {}
    for g in NAMES:
        read = itemgetter(*action(g))
        for k, v in ref.items():
            n = bytes(read(v))
            check(labels.setdefault(n, k) == k, 'overlapping columns')
    check(set(ref) == set(members) and len(labels) == 8301, 'label count')
    sizes = Counter(labels.values())
    check(all(sizes[k]*order == 5040 for k, (group, order) in members.items()), 'column stabilizers')
    return labels, members


def fixed(group, labels):
    maps = [itemgetter(*action(g)) for g in group.split('+')]
    return {n: k for n, k in labels.items() if all(bytes(f(n)) == n for f in maps)}


def partition(group, normals, labels, members):
    quot = [action(g) for g in generated(group)]
    rep = [min(g[i] for g in quot) for i in range(840)]
    maps = [action(t) for t in normals]
    induced = {tuple(rep[i] for i in a) for a in maps}
    check(len(induced)*4 == len(normals), 'unexpected kernel')
    fixed_labels = fixed(group, labels)
    check(len(fixed_labels) == CLASSES[group], 'reported fixed tables')
    descriptions = Counter()
    seen = set()
    for n, k in fixed_labels.items():
        if n in seen:
            continue
        orbit = {bytes(itemgetter(*a)(n)) for a in maps}
        check(all(fixed_labels.get(z) == k for z in orbit) and seen.isdisjoint(orbit), 'bad orbit')
        seen |= orbit
        descriptions[members[k][1], len(orbit), len(members[k][0])] += 1
    kinds = {i for k in fixed_labels.values() for i in members[k][0]}
    return rep, fixed_labels, descriptions, kinds


def read_log(group, text, nclasses, maps, descriptions, kinds):
    lines = text.splitlines()
    check(lines[:3] == [f'group {group}: rings in {nclasses} classes',
                        f'group {group}: own maps {maps}',
                        'start 1234567 fixed without loss: no'], 'group header')
    check(lines[3] == f'own maps act as {maps//4}, standard position fixed at 1 ring classes, '
                      f'{3*(maps//4-1)} clauses', 'choice of representative')
    check(re.fullmatch(r'clauses \d+, different ones \d+', lines[4]), 'solver header')
    done = re.fullmatch(
        r'COMPLETE: group ([1-7+]+): cases finished (\d+), open 0, split (\d+), deepest \d+, '
        r'share done 1\.0000, [\d.]+ s; patterns of numbers (\d+), kinds (\d+), new 0 '
        r'\| ([1-9][\d ]+) \| solved whole \d+', lines[-1])
    check(done and done[1] == group, 'unfinished search or unexpected result')
    check(list(map(int, done[6].split())) == sorted(kinds) and int(done[5]) == len(kinds),
          'wrong kinds')
    patterns = Counter()
    seen, found = [], []
    for line in lines[5:-1]:
        entry = re.fullmatch(r' *[\d.]+s pattern (\d+), kept by (\d+) maps, images (\d+): all, '
                             r'(\d+) solutions in [\d.]+ s, kind([ \d]*)', line)
        if entry:
            seen.append(int(entry[1]))
            patterns[int(entry[2]), int(entry[3]), int(entry[4])] += 1
            found.extend(map(int, entry[5].split()))
        else:
            check(re.fullmatch(r' *[\d.]+s cases finished \d+, open \d+, split \d+, '
                               r'deepest \d+, share done [\d.]+', line), 'unexpected line')
    check(sorted(found) == sorted(kinds), 'kinds in the running log')
    check(sorted(seen) == list(range(1, int(done[4])+1)), 'missing pattern')
    check(patterns == descriptions, ('orbit data', group, patterns, descriptions))
    return int(done[2])


def witnesses(words, labels, kinds, members):
    lines = words.splitlines()
    check(len(lines) == len(kinds), 'missing witnesses')
    actual = Counter()
    unique = set()
    for line in lines:
        rows = frozenset(line.split())
        check(len(line.split()) == len(rows) == 840 and rows <= EVEN, 'row labels')
        check(len({x[3:] for x in rows}) == 840, 'repeated six')
        check(rows not in unique, 'repeated witness')
        unique.add(rows)
        counts = Counter(x[:4] for x in rows)
        table = bytes(counts[q] for q in FRONTS)
        check(table in labels, 'wrong table or symmetry')
        actual[labels[table]] += 1
        ring(rows, counts)
    expected = Counter({k: len(members[k][0]) for k in labels.values()})
    check(actual == expected, ('witness counts', actual, expected))


def independent_formula(rep, labels, exclude_known):
    """One variable apiece for a start, a plain and a bob. Match by explicit arcs."""
    rows = sorted(EVEN)
    number = {x: i for i, x in enumerate(rows, 1)}
    pred, tails, fronts = (defaultdict(list) for _ in range(3))

    def route(v, a, b):
        # Exactly one arc at a selected row and neither at an absent row.
        return [(-v, a, b), (-a, -b), (-a, v), (-b, v)]

    for x, i in number.items():
        a, b, c, d, e, f, g = end(x)
        u, v = b+a+d+c+f+e+g, b+a+d+c+e+g+f
        plain, bob = 2519+2*i, 2520+2*i
        pred[u].append(plain)
        pred[v].append(bob)
        tails[x[3:]].append(i)
        fronts[x[:4]].append(i)
        yield from route(i, plain, bob)
    check(set(pred) == EVEN, 'wrong changes')
    for x in rows:
        yield from route(number[x], *pred[x])
    for v in tails.values():
        yield tuple(v)
        for x, y in combinations(v, 2):
            yield (-x, -y)

    # The threshold variables for a joint are shared throughout its orbit.
    def threshold(i, k):
        return 7560+3*rep[i]+k

    for i, q in enumerate(FRONTS):
        for k in (1, 2, 3):
            z = threshold(i, k)
            for part in combinations(fronts[q], k):
                yield (z, *(-j for j in part))
            for part in combinations(fronts[q], 4-k):
                yield (-z, *part)
    if exclude_known:
        for n in sorted(labels):
            off = []
            for i in sorted(set(rep)):
                if n[i]:
                    off.append(-threshold(i, n[i]))
                if n[i] < 3:
                    off.append(threshold(i, n[i]+1))
            yield tuple(off)


def write_problem(path, rep, labels, exclude_known):
    clauses = list(independent_formula(rep, labels, exclude_known))
    n = max(abs(x) for c in clauses for x in c)
    with path.open('x') as f:
        print('p cnf', n, len(clauses), file=f)
        for clause in clauses:
            print(*clause, 0, file=f)
    print('Wrote', path, 'with', len(clauses), 'clauses.')


def controls(words, rep, labels):
    """Optional test of each saved set of starts in both versions of the formula."""
    from pysat.solvers import Solver
    numbers = {x: i for i, x in enumerate(sorted(EVEN), 1)}
    for exclude in (False, True):
        clauses = list(independent_formula(rep, labels, exclude))
        check(len(clauses) == 35280 + exclude*len(labels), 'unexpected formula size')
        with Solver(name='cadical195', bootstrap_with=clauses) as sat:
            for line in words.splitlines():
                assumptions = [numbers[x] for x in line.split()]
                check(sat.solve(assumptions=assumptions) is (not exclude), 'control answer')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--group', choices=CLASSES, help='group whose problem is to be exported')
    cli.add_argument('--dimacs', type=Path, help='write a SAT instance to a new file')
    cli.add_argument('--include-known', action='store_true', help='also allow the known labelled tables')
    cli.add_argument('--controls', action='store_true', help='test 145 witnesses both ways using python-sat')
    args = cli.parse_args()
    if bool(args.group) != bool(args.dimacs) or (args.include_known and not args.group):
        cli.error('for export give both --group and --dimacs')
    path = DATA/'fourfold-counts.json.xz'
    check(sha256(path.read_bytes()).hexdigest() == DIGEST, 'different run data')
    records = json.loads(lzma.decompress(path.read_bytes()))
    check(set(records) == set(CLASSES), 'missing run')
    normalizers = classify()
    labels, members = catalogue()
    seen, columns = set(), set()
    total = 0
    print('generators        joints  maps  orbits  labels  kinds    cases')
    for s, gs in normalizers.items():
        rep, tables_here, descriptions, kinds = partition(s, gs, labels, members)
        seen.update(kinds)
        columns.update(tables_here.values())
        text, words = records[s]
        count = read_log(s, text, len(set(rep)), len(gs), descriptions, kinds)
        witnesses(words, tables_here, kinds, members)
        if s == args.group:
            write_problem(args.dimacs, rep, tables_here, not args.include_known)
        if args.controls:
            controls(words, rep, tables_here)
        total += len(kinds)
        print(f'{s}   {len(set(rep)):5}  {len(gs):4}  {sum(descriptions.values()):6}  '
              f'{len(tables_here):6}  {len(kinds):5}  {count:7}', flush=True)
    check(set(range(1, 61))-seen == {11, 12, 14, *range(39, 49)}, 'union')
    check(set(members)-columns == {11, 14} and total == 145, 'columns')
    print(total, 'witnesses checked for 5,040 rows and all local joins.')
    print(len(seen), 'known kinds represented. All seven logs agree with the predicted orbits.')
    print(len(columns), 'of the 34 tables occur. Only 11 and 14 are absent.')
    if args.controls:
        print('All 145 examples were accepted without exclusions and rejected with them.')


if __name__ == '__main__':
    main()
