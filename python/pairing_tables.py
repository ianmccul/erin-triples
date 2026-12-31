"""Five pairings or the other ten on the 34 known tables in Erin Triples.

Python 3.10+, standard library. Input is just the table of first-four counts.
No SAT solver, catalogue of starts or assumption of connectivity is needed.
Run without arguments to compare the two output tables with the supplied files.
"""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
INPUT = DATA / 'first-four-counts.tsv'
DIGEST = '9e9deb06de52ac2483829a41a341f572865e8771f0fb589378320b4812682dfc'
BELLS = '1234567'
NAMES = tuple(''.join(p) for p in permutations(BELLS))
FRONTS = sorted({r[:4] for r in NAMES})


def check(ok, why):
    if not ok:
        raise ValueError(why)


def even(row):
    return sum(x > y for i, x in enumerate(row) for y in row[i+1:]) % 2 == 0


EVEN = frozenset(r for r in NAMES if even(r))


def tables():
    check(sha256(INPUT.read_bytes()).hexdigest() == DIGEST, 'different input table')
    with INPUT.open(newline='') as f:
        front, *columns = zip(*csv.reader(f, delimiter='\t'))
    check(list(front[1:]) == FRONTS and len(columns) == 34, 'table shape')
    for column in columns:
        n = dict(zip(FRONTS, map(int, column[1:])))
        check(sum(n.values()) == 840 and set(n.values()) <= set(range(4)), column[0])
        yield int(column[0].split()[1]), n


def end(row):
    """The five internal changes 3.1.3.1.3."""
    a, b, c, d, e, f, g = row
    return a+c+b+e+d+g+f


def forbidden(row):
    """The third start at the next joint, unreachable by plain or bob."""
    a, b, c, d, e, f, g = row
    return c+a+e+b+f+g+d


def groups():
    """Group the sixes by the cyclic order of the three bells at the front."""
    layout = defaultdict(lambda: defaultdict(set))
    for row in EVEN:
        a, b, c = row[:3]
        key = min(a+b+c, b+c+a, c+a+b)
        layout[key][row[4]].add(row[3:])
    check(len(layout) == 70, 'group count')
    for key, by_fifth in sorted(layout.items()):
        check(len(by_fifth) == 4, key)
        yield key, [(e, sorted(v)) for e, v in sorted(by_fifth.items())]


def fillings(key, by_fifth, n):
    """Try all ways to meet the outgoing counts, then test incoming ones."""
    rotations = [key[i:]+key[:i] for i in range(3)]
    targets = sorted(x+d for x in rotations for d, suffixes in by_fifth
                     for _ in range(n[x+d]))
    choices = []
    for e, suffixes in by_fifth:
        colours = [a+b+c for a, b, c in rotations for _ in range(n[c+a+e+b])]
        check(len(colours) == len(suffixes) == 3, (key, e))
        choices.append([tuple(x+s for x, s in zip(p, suffixes))
                        for p in sorted(set(permutations(colours)))])
    for pick in product(*choices):
        starts = sum(pick, ())
        if sorted(x[:4] for x in starts) == targets:
            check(len(starts) == 12 and set(starts) <= EVEN, key)
            yield frozenset(starts)


class Placement:
    """One list per group. Each bit records a possible location for the gap."""

    def __init__(self, n):
        self.lists = []
        self.starts = []
        at = defaultdict(list)
        group = {}
        for key, layout in groups():
            ids = []
            for rows in fillings(key, layout, n):
                i = len(self.starts)
                ids.append(i)
                self.starts.append(rows)
                for x in rows:
                    at[x].append(i)
                    group[x] = len(self.lists)
            check(ids, ('no filling', key))
            self.lists.append(ids)

        # Bit 0 permits no exceptional joint. Other bits permit one specified
        # singleton to use its forbidden edge. At counts 2 and 3 a legal
        # matching always exists, so the possible starts need no extra rule.
        gaps = {q: 1 << i for i, q in enumerate((q for q in FRONTS if n[q] == 1), 1)}
        self.any_gap = (1 << (len(gaps)+1)) - 1
        self.tests = []
        for r in sorted(at):
            s = forbidden(r)
            gap = gaps.get(s[:4])
            if not gap or s not in at:
                continue
            check(group[r] != group[s], 'singleton inside a group')
            for x, y in ((r, s), (s, r)):
                avoid = [i for i in self.lists[group[y]] if y not in self.starts[i]]
                self.tests.append((at[x], avoid, gap))

    def reduce(self, masks):
        """Discard only choices that have lost all support at the opposite end."""
        while True:
            before = masks.copy()
            for using, avoid, gap in self.tests:
                possible = gap
                for i in avoid:
                    possible |= masks[i]
                for i in using:
                    masks[i] &= possible
            allowed = self.any_gap
            for ids in self.lists:
                union = 0
                for i in ids:
                    union |= masks[i]
                allowed &= union
                if not allowed:
                    return None
            masks = [x & allowed for x in masks]
            if masks == before:
                return masks

    def force(self, masks, ids, chosen):
        trial = masks.copy()
        for i in ids:
            if i != chosen:
                trial[i] = 0
        return self.reduce(trial)

    def refine(self, masks):
        """Try each remaining filling on its own, keeping all gap locations."""
        result = masks.copy()
        for ids in self.lists:
            live = [i for i in ids if masks[i]]
            if len(live) > 1:
                for i in live:
                    if self.force(masks, live, i) is None:
                        result[i] = 0
        return self.reduce(result)

    def bounds(self, masks):
        check(masks is not None, 'empty lists')
        certain, possible = set(), set()
        for ids in self.lists:
            live = [self.starts[i] for i in ids if masks[i]]
            certain.update(live[0].intersection(*live[1:]))
            possible.update(*live)
        return certain, possible

    def witness(self, masks, required=()):
        """Find one example without a gap, to check that the bounds are attained."""
        if masks is None:
            return None
        if required:
            first, *rest = required
            for ids, i in first:
                if masks[i]:
                    solution = self.witness(self.force(masks, ids, i), rest)
                    if solution is not None:
                        return solution
            return None
        choices = [[i for i in ids if masks[i]] for ids in self.lists]
        branch = min((v for v in choices if len(v) > 1), key=len, default=None)
        if branch is None:
            return set().union(*(self.starts[v[0]] for v in choices))
        for i in branch:
            solution = self.witness(self.force(masks, branch, i))
            if solution is not None:
                return solution
        return None


def ring(rows, n):
    """Check a witness directly by place notation and local matchings."""
    check(rows is not None and len(rows) == 840, 'no positive example')
    check(Counter(r[:4] for r in rows) == Counter(n), 'wrong counts')
    seen = set()
    incoming, outgoing = defaultdict(set), defaultdict(list)
    for start in rows:
        r = start
        incoming[r[:4]].add(r)
        for change in ('2135476', '1325476', '2135476', '1325476', '2135476'):
            seen.add(r)
            r = ''.join(r[int(j)-1] for j in change)
        seen.add(r)
        check(r == end(start), 'internal changes')
        p, b = (''.join(r[int(j)-1] for j in x) for x in ('2143657', '2143576'))
        check(p[:4] == b[:4] and forbidden(start) not in (p, b), 'calls')
        outgoing[p[:4]].append((p, b))
    check(seen == set(NAMES), 'not an extent')
    for q in FRONTS:
        check(any(len(v) == len(set(v)) and set(v) == incoming[q]
                  for v in product(*outgoing[q])), ('missing local join', q))


def pairing(r):
    a, b, c, d, e, f, g = r
    return tuple(sorted(''.join(sorted(z)) for z in (a+c, b+d, e+g)))


def ends(rows):
    for label, items in (('start', rows), ('before call', {end(x) for x in rows})):
        for b in BELLS:
            yield (label, b), frozenset(r for r in items if r[5] == b)


def exact_sets(problem, n, masks, key, low, high):
    """Where the bounds differ, test every intermediate set of pairings.

    A rejection must work with a gap. An acceptance must have a witness
    without one. Failure of either check leaves the case undecided and stops.
    """
    side, b = key
    row = end if side == 'before call' else lambda x: x
    marks = [{pairing(row(x)) for x in choice if row(x)[5] == b}
             for choice in problem.starts]
    optional = sorted(high - low)
    check(1 <= len(optional) <= 4, key)
    verified = []
    for count in range(len(optional)+1):
        for omit in combinations(optional, count):
            target = high.difference(omit)
            trial = problem.reduce([v if mark.isdisjoint(omit) else 0
                                    for v, mark in zip(masks, marks)])
            if trial is None:
                continue
            available = set().union(*(s for i, s in enumerate(marks) if trial[i]))
            if available != target:
                continue
            require = [[(ids, i) for ids in problem.lists for i in ids
                        if trial[i] and x in marks[i]] for x in sorted(target-low)]
            rows = problem.witness(problem.reduce([v & 1 for v in trial]), require)
            if rows is None:
                check(problem.refine(trial) is None, (key, omit, 'undecided'))
                continue
            ring(rows, n)
            check({pairing(x) for x in dict(ends(rows))[key]} == target, (key, omit))
            verified.append(target)
    check(verified, (key, 'no witnesses'))
    return verified


def study():
    report = ['First kind\tEnd\tBell\tForced rows\tAvailable rows\t'
              'Pairings in forced rows\tPairings in available rows\t'
              'Exact counts\tDistinct sets of pairings']
    small = {}
    refined = []
    totals = Counter()
    seen = 0
    for k, n in tables():
        problem = Placement(n)
        masks = problem.reduce([problem.any_gap]*len(problem.starts))
        lower, upper = problem.bounds(masks)
        if any(len({pairing(r) for r in s}) <= 10 and len(s) < 120
               for _, s in ends(lower)):
            masks = problem.refine(masks)
            lower, upper = problem.bounds(masks)
            refined.append(k)

        example = problem.witness(problem.reduce([1]*len(problem.starts)))
        ring(example, n)
        check(lower <= example <= upper, ('bounds', k))
        possible = dict(ends(upper))
        for key, fixed in ends(lower):
            rest = possible[key]
            low = {pairing(r) for r in fixed}
            high = {pairing(r) for r in rest}
            choices = [low] if low == high else exact_sets(problem, n, masks, key, low, high)
            counts = tuple(sorted({len(s) for s in choices}))
            totals[counts] += 1
            seen += len(choices)
            report.append('\t'.join(map(str, (k, *key, len(fixed), len(rest), len(low),
                                               len(high), ' '.join(map(str, counts)), len(choices)))))
            if counts[0] <= 10:
                check(fixed == rest and len(fixed) == 120, (k, key, 'undecided'))
                small[(k,) + key] = fixed
    check(len(report) == 477 and len(small) == 8, 'coverage')
    check(totals == {(5,): 4, (10,): 4, (11,): 4, (13,): 4, (14,): 43,
                     (14, 15): 21, (15,): 396}, totals)
    check(seen == 503, 'number of labelled sets')
    print('34 tables, both ends, all seven bells. Extra single-filling tests on', *refined)
    print('Exact counts across the 476 tests', dict(sorted(totals.items())))
    print('All 503 answers have witnesses checked by ringing all 5,040 rows.')
    return report, small


def matching(text):
    return tuple(sorted(text.split()))


FIVE = tuple(map(matching, ('15 24 36', '25 16 34', '56 14 23', '35 12 46', '45 13 26')))
ALL = {pairing(r) for r in EVEN if r[5] == '7'}
OTHER = ALL.difference(FIVE)


def rotations():
    """Predict all eleven sets from the five pairings alone."""
    base = sorted((r for r in EVEN if r[5] == '7' and pairing(r) in FIVE), key=lambda r: r[3:])
    check(len(ALL) == 15 and len(OTHER) == 10 and len({r[3:] for r in base}) == 120, 'five')
    columns = ['Bell '+x for x in '123456']+['Pairing '+' '.join(v) for v in FIVE]
    report = ['\t'.join(['Back four', 'Five', 'Choice'] + columns)]
    results = [set() for _ in columns]
    for r in base:
        a, b, c, d, e, _, g = r
        left, right = b+c+a+r[3:], c+a+b+r[3:]
        ab = ''.join(sorted(a+b))
        line, = [v for v in FIVE if ab in v]
        variable = ''.join(sorted(c+e)) in line
        check(variable != (''.join(sorted(c+g)) in line), 'wrong partners')
        pick = [x in (a, e) for x in '123456']
        bc = ''.join(sorted(b+c))
        pick += [ab not in v and bc not in v for v in FIVE]
        values = [left if variable and use else right for use in pick]
        for s, v in zip(results, values):
            s.add(v)
        report.append('\t'.join([r[3:], r, 'varies' if variable else 'fixed'] + values))
    six = {frozenset(v) for v in results[:6]}
    five = {frozenset(v) for v in results[6:]}
    check((len(six), len(five), len(six | five)) == (6, 5, 11), 'eleven sets')
    check(len(set.intersection(*results)) == 60, 'common rows')
    for s in six | five:
        check(len(s) == 120 and {pairing(r) for r in s} == OTHER, 'ten')
        for t in six | five:
            overlap = 120 if s == t else 84 if s in five and t in five else 88
            check(len(s & t) == overlap, 'intersection')
    return report, {'original': {frozenset(base)}, 'bell': six, 'pairing': five}


def compare(small, expected):
    cases = {(k, side, '5'): 'original' for k in (4, 6) for side in ('start', 'before call')}
    cases.update({(7, side, '5'): 'bell' for side in ('start', 'before call')})
    cases.update({(27, 'start', '5'): 'pairing', (30, 'start', '4'): 'pairing'})
    check(cases.keys() == small.keys(), 'which tables')
    for key, rows in sorted(small.items()):
        k, side, bell = key
        family = cases[key]
        found = set()
        names = 0
        for p in NAMES:
            if p[int(bell)-1] != '7' or (p in EVEN) != (side == 'start'):
                continue
            tr = str.maketrans(BELLS, p)
            renamed = frozenset(r.translate(tr) for r in rows)
            support = {pairing(x) for x in renamed}
            if support not in (set(FIVE), OTHER):
                continue
            names += 1
            found.add(renamed)
        check(names == 60 and found == expected[family], (key, 'row sets'))
        freq = sorted(Counter(pairing(r) for r in rows).values())
        target = {'original': [24]*5, 'bell': [10]*5 + [14]*5, 'pairing': [12]*10}
        check(freq == target[family], (key, 'multiplicities'))
        print(k, side, bell, len(freq), 'pairings,', len(found), 'aligned set(s)')


def output(name, lines, write):
    text = ('\n'.join(lines)+'\n').encode('ascii')
    path = DATA / name
    if write and not path.exists():
        with path.open('xb') as f:
            f.write(text)
    else:
        check(path.read_bytes() == text, ('comparison failed', name))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='create missing output files')
    args = parser.parse_args()
    bounds, small = study()
    rotated, expected = rotations()
    compare(small, expected)
    output('pairing-tables.tsv', bounds, args.write)
    output('pairing-rotations.tsv', rotated, args.write)
    print('Checked all 120 rows in each of the eleven sets.')
