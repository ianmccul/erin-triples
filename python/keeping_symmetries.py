"""How many of the symmetries of a count table can the starts keep?

Use the 34 joint-count vectors only. No input callings or sets of starts.
Check every subgroup, minimise the number of disagreeing sixes by voting,
then count fixed sets and covers separately using Boolean constraints.
See notes/starts/keeping-symmetries.md. Python 3.10+, standard library.
With --sat, also test each subgroup directly, using python-sat.
"""
import argparse
from collections import Counter, defaultdict
import csv
from functools import cache
from io import StringIO
from itertools import combinations, product
from math import prod
from pathlib import Path

import majority_check as m
from majority_check import ALL, BELLS, FRONTS, INDEX, ROWS, check, odd
from pairing_tables import DATA, end, ring

REVERSED = [end(x) for x in ROWS]
TWO = (1, 1, 1, 2, 2)
THREE = (1, 2, 2, 2)


@cache
def move(g):
    tr = str.maketrans(BELLS, g)
    return tuple(INDEX[x.translate(tr)] for x in (REVERSED if odd(g) else ROWS))


def multiply(g, h):
    return h.translate(str.maketrans(BELLS, g))


def cyclic(g):
    x = BELLS
    orbit = set()
    while x not in orbit:
        orbit.add(x)
        x = multiply(g, x)
    return frozenset(orbit)


def subgroups(group):
    """Extend every subgroup by one element at a time, recording generators."""
    table = {g: {h: multiply(g, h) for h in group} for g in group}
    first = frozenset([BELLS])
    output = {first: ()}
    queue = [first]
    for s in queue:
        todo = group-s
        while todo:
            g = min(todo)
            gens = (*output[s], g)
            seen, job = set(s), list(s)
            for x in job:
                for a in gens:
                    y = table[a][x]
                    if y not in seen:
                        job.append(y)
                        seen.add(y)
            key = frozenset(seen)
            if key not in output:
                output[key] = gens
                queue.append(key)
            # Extending by g*h for h already in s generates the very same group.
            todo -= {table[g][x] for x in s}
    check(group in output, 'failed to generate whole group')
    return output


def action(d, g):
    """Bit i is 1 if the indicated choices differ from the reference cover."""
    a = {}
    for u, v in enumerate(move(g)):
        check(d.values[u] == d.values[v], 'different available starts')
        if u in d.flip:
            i, j = d.flip[u], d.flip[v]
            s = int((u in d.rows) != (v in d.rows))
            check(a.setdefault(i, (j, s)) == (j, s), 'not well defined')
    check({j for j, s in a.values()} == d.bits, 'not a permutation of bits')
    return a


def impose(a):
    # A fixed cover needs bit j = bit i XOR s.
    return {(i, v, j, v ^ s ^ 1) for i, (j, s) in a.items() for v in (0, 1)
            if i != j or s}


def votes(d):
    """Compute the majority and identify tied statements with identical voters."""
    def count(extra):
        return prod(m.factors(d.bits, d.bad | extra))

    majority = {}
    ties = set()
    for i in d.bits:
        twice = 2*count({(i, 0, i, 0)})
        if twice == d.size:
            ties.add(i)
        else:
            majority[i] = int(twice > d.size)
    # No two distinct components have identical nonconstant votes.
    # The all-zero reference makes an equality possible, never an opposition.
    pieces = m.Partition(d.bits)
    for i, u, j, v in d.bad:
        pieces.merge(i, j)
    same = m.Partition(ties)
    for nodes in pieces.groups().values():
        for i, j in combinations(ties.intersection(nodes), 2):
            if not count({(i, 0, j, 0), (i, 1, j, 1)}):
                same.merge(i, j)
    return majority, {i: same.find(i) for i in ties}


class Ballot:
    def __init__(self, d, group):
        self.d = d
        self.actions = {g: action(d, g) for g in group}
        self.majority, self.tied = votes(d)
        self.perms = {}
        for g, mapping in self.actions.items():
            a = {}
            for i, (j, s) in mapping.items():
                if i in self.tied:
                    x, y = self.tied[i], self.tied[j]
                    check(a.setdefault(x, (y, s)) == (y, s), 'not an action on ties')
                else:
                    check(self.majority[i] == self.majority[j] ^ s, 'majority moved')
            self.perms[g] = a

    def choose(self, group, fallback=None):
        """Keep each untwisted orbit fixed. On the rest copy a valid vote."""
        tied = {}
        broken = set()
        for x in sorted(set(self.tied.values())):
            if x in tied or x in broken:
                continue
            orbit = {self.perms[g][x] for g in group}
            if (x, 1) in orbit:
                broken.update(y for y, s in orbit)
            else:
                for y, s in orbit:
                    check(tied.setdefault(y, s) == s, 'contrary votes')
        use = self.majority.copy()
        for i, x in self.tied.items():
            use[i] = (0 if fallback is None else fallback[i]) if x in broken else tied[x]
        check(not any((use[i], use[j]) == (u, v) for i, u, j, v in self.d.bad),
              'illegal majority')
        # A broken class forces disagreement on both alternatives of each such six.
        forced = {i for i, x in self.tied.items() if x in broken}
        return use, forced


def check_choice(d, group, witness, forced, n, checked):
    # Directly test the 840 chosen rows against every image.
    changed = frozenset(i for i, b in d.flip.items() if witness[b])
    rows = d.rows ^ changed
    if changed not in checked:
        ring([ROWS[i] for i in rows], n)
        checked.add(changed)
    disagreements = set()
    fixed = set()
    for g in group:
        image = set(map(move(g).__getitem__, rows))
        if image == rows:
            fixed.add(g)
        else:
            disagreements.update(rows-image)
    required = {i for i in rows if d.flip.get(i) in forced}
    check(required == disagreements, 'did not attain the lower bound')
    check(len(fixed) * (2 if forced else 1) == len(group), 'wrong stabilizer size')
    return len(disagreements)


def fixed_qsets(g, full):
    tr = str.maketrans(BELLS, g)
    images = {(q[1]+q[0]+q[3]+q[2] if odd(g) else q).translate(tr) for q in full}
    check(images == full, 'wrong action on Q-sets')
    return sum(q == (q[1]+q[0]+q[3]+q[2] if odd(g) else q).translate(tr) for q in full)


def fixed_sixes(g, d):
    """In a three-pair reversal all 24 fixed sixes need their unique fixed start."""
    p = move(g)
    fixed = [i for i, v in enumerate(p) if v == i]
    suffixes = {q for q, ids in m.BACK.items() if ROWS[p[ids[0]]][3:] == q}
    check(len(fixed) == len(suffixes) == 24, 'wrong fixed sixes')
    check({ROWS[i][3:] for i in fixed} == suffixes, 'wrong fixed starts')
    return sum(d.values[i] == 0 for i in fixed)


def triangle(d, n, counts):
    """The three joints in the worked example of table 23."""
    def possible(indices):
        return {ROWS[i] for i in indices if d.values[i] != 0}

    links = [('3561', '5134672 5137624', '3561247 3561472', 'AB', (1, 0)),
             ('3564', '5431627 5432671', '3564127 3564271', 'CB', (0, 1)),
             ('3541', '5137462 5136427', '3541762 3541627', 'AC', (0, 1))]
    names = {}
    for q, left, right, ab, bad in links:
        check(n[q] == 1, 'not a singleton')
        x, y = left.split(), right.split()
        for label, part, options in zip(ab, (m.SOURCE, m.TARGET), (x, y)):
            check(possible(part[q]) == set(options), 'different choices at '+q)
            for k, r in enumerate(options):
                i = INDEX[r]
                key = d.flip[i], (i in d.rows) ^ k
                check(names.setdefault(label, key) == key, 'switches not tied')
        illegal = [(i, j) for i, j in product((0, 1), repeat=2) if INDEX[y[j]] not in m.NEXT[INDEX[x[i]]]]
        check(illegal == [bad], 'wrong incompatible pair')
    for part, q, a, b in [
            (m.TARGET, '5137', '5137624', '5137462'),
            (m.SOURCE, '6325', '3561247', '3564271'),
            (m.BACK, '1627', '5431627', '3541627'),
            (m.BACK, '4127', '5634127', '3564127')]:
        check(possible(part[q]) == {a, b}, 'wrong link')
    check(multiply('1254376', '7654312') == '6734512', 'wrong product')
    check([counts[g] for g in ('1254376', '7654312', '6734512')] == [524288, 512, 0],
          'wrong fixed counts')
    check(ROWS[move('6734512')[INDEX['5134672']]] == '5634127', 'wrong image')


def sat_check(n, groups, numbers, d, errors):
    """Optional second test. Work on all 2,520 possible starts without reducing them."""
    from pysat.solvers import Cadical195

    clauses = []

    def exact(indices, k):
        for choice in combinations(indices, 4-k):
            clauses.append([i+1 for i in choice])
        for choice in combinations(indices, k+1):
            clauses.append([-i-1 for i in choice])

    for triple in m.BACK.values():
        exact(triple, 1)
    for q in FRONTS:
        exact(m.SOURCE[q], n[q])
        exact(m.TARGET[q], n[q])
        for i in m.SOURCE[q]:
            clauses.append([-i-1, *(j+1 for j in m.NEXT[i])])
    # Independently bound the number of disagreeing sixes. If no row on a
    # suffix can occur alongside its image by g, the suffix must disagree
    # under g or its inverse. Both operations are in the subgroup.
    mandatory = {}
    with Cadical195(bootstrap_with=clauses) as s:
        for i, v in enumerate(d.values):
            check(s.solve(assumptions=[i+1]) == (v != 0), 'different support')
            check(s.solve(assumptions=[-i-1]) == (v != 1), 'different forced start')

        @cache
        def together(i, j):
            return s.solve(assumptions=[i+1, j+1])

        for g in max(groups, key=len):
            p = move(g)
            mandatory[g] = set()
            for q, ids in m.BACK.items():
                if not any(d.values[i] == 1 or (d.values[i] != 0 and
                           together(min(i, p[i]), max(i, p[i]))) for i in ids):
                    mandatory[g].add(q)
    for h, gens in groups.items():
        check(len(set().union(*(mandatory[g] for g in h))) == errors[h],
              'different minimum disagreement')
        with Cadical195(bootstrap_with=clauses) as s:
            for g in gens:
                for i, j in enumerate(move(g)):
                    s.add_clause([-i-1, j+1])
            check(s.solve() == bool(numbers[h][0]), 'different SAT verdict')
            if numbers[h][0]:
                rows = {i-1 for i in s.get_model() if i > 0}
                check(all(rows == set(map(move(g).__getitem__, rows)) for g in h), 'lost symmetry')
                ring([ROWS[i] for i in rows], n)


def tsv(rows):
    out = StringIO()
    csv.writer(out, delimiter='\t', lineterminator='\n').writerows(rows)
    return out.getvalue().encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', type=Path, help='write TSVs to an existing directory, no overwrites')
    parser.add_argument('--sat', action='store_true', help='also test all subgroups using python-sat')
    args = parser.parse_args()
    examples = m.read()
    symmetries = m.classify(examples)
    check(len(symmetries) == len(examples) == 34, 'missing columns')
    summary = [['Table', 'All starts', 'Symmetries', 'Even', 'With all even', 'With all symmetries',
                'Most kept', 'Fewest sixes disagreeing', 'Subgroups', 'Can keep', 'Orbits of starts',
                'Orbits with calls']]
    details = [['Table', 'Order', 'Even', 'Generators', 'Fixed starts', 'Fixed covers',
                'Fewest sixes disagreeing', 'Exact starts', 'Exact covers']]
    by_type = defaultdict(Counter)
    copies = Counter(m.conjugacy_class(g) for g in ALL)
    totals, missing = Counter(), Counter()
    census = defaultdict(Counter)
    for kind, names in symmetries.items():
        group = frozenset(names)
        d = m.Choices(*examples[kind])
        n = dict(zip(FRONTS, examples[kind][1]))
        full = {q for q in FRONTS if n[q] == 3}
        even = frozenset(g for g in group if not odd(g))
        groups = subgroups(group)
        ballot = Ballot(d, group)
        relations = {g: impose(a) for g, a in ballot.actions.items()}
        qfixed = {g: fixed_qsets(g, full) for g in group}
        size = len(group)
        weight = 5040//size
        numbers = {}
        for h, gens in groups.items():
            conditions = d.bad.union(*(relations[g] for g in gens))
            fixed = prod(m.factors(d.bits, conditions))
            nq, rem = divmod(sum(qfixed[g] for g in h), len(h))
            check(rem == 0, 'fractional number of Q-set orbits')
            numbers[h] = (fixed, fixed << nq)
        accepted = [h for h in groups if numbers[h][0]]
        best = max(accepted, key=len)
        check(len(best)*(1 if group in accepted else 2) == size, 'unexpected best subgroup')
        exemplar, none = ballot.choose(best)
        check(not none, 'best subgroup failed')
        singles = {g: cyclic(g) for g in group}
        fixed_by = {g: numbers[h][0] for g, h in singles.items()}
        obstruct = {g for g in group if g != BELLS and multiply(g, g) == BELLS and not fixed_by[g]}
        if kind == 23:
            triangle(d, n, fixed_by)
        for g, h in singles.items():
            t = m.conjugacy_class(g)
            z = fixed_by[g]
            if not z:
                check(t in (TWO, THREE, (1, 6)), 'different forbidden symmetry')
                check(t != TWO or kind == 23, 'different table for double swap')
                if t == (1, 6):
                    check(not fixed_by[multiply(g, multiply(g, g))], 'cube still works')
            if t == THREE:
                k = fixed_sixes(g, d)
                check(bool(k) != bool(z), 'different reflection criterion')
                missing[k] += weight
            by_type[t].update(tables=weight, choices=weight*d.size, possible=weight*bool(z),
                              starts=weight*z, covers=weight*numbers[h][1])
        # Subtract strict supergroups to count exact rather than required symmetries.
        ordered = sorted(groups, key=lambda h: (-len(h), groups[h]))
        exact, errors, checked = {}, {}, set()
        for h in ordered:
            check(bool(numbers[h][0]) == all(fixed_by[g] for g in h) == h.isdisjoint(obstruct),
                  'joint and separate tests disagree')
            choices, forced = ballot.choose(h, exemplar)
            check(bool(numbers[h][0]) != bool(forced), 'voting and counting disagree')
            errors[h] = check_choice(d, h, choices, forced, n, checked)
            exact[h] = tuple(value-sum(a[i] for k, a in exact.items() if h < k)
                             for i, value in enumerate(numbers[h]))
            check(min(exact[h]) >= 0, 'negative exact count')
            details.append([kind, len(h), len(h & even), ' '.join(groups[h]) or BELLS,
                            *numbers[h], errors[h], *exact[h]])
            for obj, number in enumerate(exact[h]):
                for limit in range(1, 6):
                    if len(h & even) >= limit:
                        census[limit][obj] += len(h)*number*weight
        if args.sat:
            sat_check(n, groups, numbers, d, errors)
        if kind == 23:
            check(d.sixes == {1: 648, 2: 192}, 'different support on table 23')
            check(errors[even] == errors[singles['6734512']] == 64, 'different example')
        orbits = []
        for i in range(2):
            a, b = divmod(sum(numbers[h][i] for h in singles.values()), size)
            check(b == 0 and a*size == sum(len(h)*x[i] for h, x in exact.items()), 'orbit mismatch')
            orbits.append(a)
        summary.append([kind, d.size, size, len(even), numbers[even][0], numbers[group][0],
                        len(best), errors[group], len(groups), len(accepted), *orbits])
        print('%2d   %3d of %3d symmetries, %3d sixes disagree, %3d of %3d subgroups' %
              (kind, len(best), size, errors[group], len(accepted), len(groups)), flush=True)
        totals.update(full=bool(numbers[group][0]), even=bool(numbers[even][0]),
                      groups=len(groups), possible=len(accepted))
    per_perm = [['Cycle lengths', 'Labelled tables', 'All starts there', 'Admit fixed starts',
                 'Fixed starts', 'Fixed covers']]
    for t, k in sorted(copies.items()):
        item = by_type[t]
        check(all(x % k == 0 for x in item.values()), 'nonintegral class average')
        per_perm.append([' '.join(map(str, t)), *(item[field]//k for field in
                        ('tables', 'choices', 'possible', 'starts', 'covers'))])
    check(totals == dict(full=15, even=33, groups=1739, possible=1044), 'different totals')
    check(max(row[7] for row in summary[1:]) == 160, 'different worst case')
    check(missing == {0: 12*105, 4: 54*105, 12: 80*105, 16: 30*105, 24: 3*105},
          'different reflection counts')
    print('All symmetries on 15 tables, all even on 33. 1,044 of 1,739 subgroups work.')
    print('Orbits of starts and of covers including calls by minimum number of even symmetries')
    for i, wanted in enumerate([(5686661442, 10316563649468119728860950), (796973, 17667230575721),
                                (10783, 278686384), (3361, 3054593), (436, 105371)], 1):
        pair = tuple(census[i][j] for j in (0, 1))
        check(pair == tuple(x*5040 for x in wanted), ('different orbit count', i, pair))
        print(i, *wanted)
    for stem, rows in [('keeping-symmetries', summary), ('fixed-groups', details),
                       ('fixed-renamings', per_perm)]:
        raw = tsv(rows)
        if args.write:
            with (args.write/(stem+'.tsv')).open('xb') as f:
                f.write(raw)
        else:
            check((DATA/(stem+'.tsv')).read_bytes() == raw, 'different file '+stem)
    if args.sat:
        print('Direct SAT agrees on all supports, all subgroups and all minimum disagreements.')
        print('One witness per successful subgroup also checked directly by place notation.')


if __name__ == '__main__':
    main()
