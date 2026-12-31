"""Check majority closure and count all choices at the 34 known tables.

Run python3 -B python/majority_check.py with Python 3.10 or later.
Uses the supplied first-four-counts.tsv and the standard library.
A witness for each table is constructed directly from those counts.
"""
from pairing_tables import Placement, ring, tables
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations
from math import prod
from operator import itemgetter


def check(test, why):
    if not test:
        raise ValueError(why)


def odd(x):
    return sum(a > b for i, a in enumerate(x) for b in x[i+1:]) % 2


BELLS = '1234567'
ALL = [''.join(x) for x in permutations(BELLS)]
ROWS = [x for x in ALL if not odd(x)]
INDEX = {x: i for i, x in enumerate(ROWS)}
FRONTS = [''.join(x) for x in permutations(BELLS, 4)]
POS = {x: i for i, x in enumerate(FRONTS)}


def change(row, place):
    pos = [i for i in range(7) if i != place-1]
    out = list(row)
    for j in range(0, 6, 2):
        a, b = pos[j:j+2]
        check(b == a+1, 'change does not swap adjacent bells')
        out[a], out[b] = row[b], row[a]
    return ''.join(out)


def geometry():
    sixes, lead = [], []
    backs, source, target = defaultdict(list), defaultdict(list), defaultdict(list)
    for i, start in enumerate(ROWS):
        rows = [start]
        for p in (3, 1, 3, 1, 3):
            rows.append(change(rows[-1], p))
        u, v = (change(rows[-1], p) for p in (7, 5))
        check(u[:4] == v[:4], 'different joint names')
        sixes.append(frozenset(rows))
        lead.append((INDEX[u], INDEX[v]))
        backs[start[3:]].append(i)
        source[u[:4]].append(i)
        target[start[:4]].append(i)
    check(set(backs) == set(source) == set(target) == set(FRONTS), 'missing names')
    check(all(len(v) == 3 for d in (backs, source, target) for v in d.values()), 'wrong sizes')
    check(all(sixes[a] == sixes[b] == sixes[c] for a, b, c in backs.values()), 'bad six')
    check(set().union(*(sixes[v[0]] for v in backs.values())) == set(ALL), 'missing row')
    for x in FRONTS:
        check(all(sum(j in lead[i] for i in source[x]) == 2 for j in target[x]), 'bad joint')
    return backs, source, target, lead


BACK, SOURCE, TARGET, NEXT = geometry()


def read():
    examples = {}
    for kind, counts in tables():
        problem = Placement(counts)
        starts = problem.witness(problem.reduce([1]*len(problem.starts)))
        ring(starts, counts)
        rows = {INDEX[x] for x in starts}
        n = bytes(counts[x] for x in FRONTS)
        check(kind not in examples and len(rows)==840, 'invalid column')
        examples[kind] = rows, n
    return examples


def conjugacy_class(g):
    seen = set()
    cycles = []
    for v in BELLS:
        if v in seen:
            continue
        start = len(seen)
        while v not in seen:
            seen.add(v)
            v = g[int(v)-1]
        cycles.append(len(seen)-start)
    return tuple(sorted(cycles))


def classify(examples):
    # On reversal abcd becomes badc before the bells are renamed.
    names = {}
    for i, (_, n) in examples.items():
        names.setdefault(n, i)
    same = {n: names[n] for n in names}
    stabilizers = defaultdict(list)
    for g in ALL:
        renaming = str.maketrans(BELLS, g)
        rev = odd(g)
        order = [POS[(q[1]+q[0]+q[3]+q[2] if rev else q).translate(renaming)] for q in FRONTS]
        take = itemgetter(*order)
        for n, i in names.items():
            image = bytes(take(n))
            if image in names:
                same[n] = min(same[n], names[image])
            if image == n:
                stabilizers[i].append(g)
    return {i: stabilizers[i] for i in sorted(set(same.values()))}


@cache
def supports(options, width):
    # One bit for each remaining local assignment. The bit masks in yes
    # answer which assignments include each start. At most nine options.
    yes = [sum(1 << j for j, a in enumerate(options) if (a >> i) & 1) for i in range(width)]
    force = [[(i, int(bool(m & y))) for i, y in enumerate(yes) if not (m & y and m & ~y)]
             for m in range(1 << len(options))]
    return yes, force


class Propagation:
    def __init__(self, n):
        self.masks = []
        self.info = []
        self.links = [[] for _ in ROWS]
        self.values = [-1] * len(ROWS)
        queue = []

        def add(keys, options):
            slot = len(self.masks)
            mask = (1 << len(options))-1
            yes, force = supports(tuple(options), len(keys))
            self.masks.append(mask)
            self.info.append((keys, force))
            for j, row in enumerate(keys):
                self.links[row].append((slot, yes[j]))
            queue.extend((keys[j], v) for j, v in force[mask])

        for triple in BACK.values():
            add(triple, [1, 2, 4])
        for x, k in zip(FRONTS, n):
            a, b = SOURCE[x], TARGET[x]
            options = []
            for left in combinations(range(3), k):
                for right in combinations(range(3), k):
                    if k == 1 and b[right[0]] not in NEXT[a[left[0]]]:
                        continue
                    options.append(sum(1 << j for j in left)+sum(8 << j for j in right))
            add(a+b, options)
        check(self.apply(self.masks, self.values, queue), 'inconsistent input')

    def apply(self, masks, values, todo):
        while todo:
            i, v = todo.pop()
            if values[i] != -1:
                if values[i] != v:
                    return False
                continue
            values[i] = v
            for slot, yes in self.links[i]:
                old = masks[slot]
                new = old & (yes if v else ~yes)
                if new == old:
                    continue
                if not new:
                    return False
                masks[slot] = new
                keys, force = self.info[slot]
                for j, w in force[new]:
                    a = keys[j]
                    if values[a] == -1:
                        todo.append((a, w))
                    elif values[a] != w:
                        return False
        return True

    def reduce(self, reference):
        rejected = []
        for i in range(len(ROWS)):
            if self.values[i] != -1:
                continue
            # The reference satisfies the constraints. Only test the other value.
            v = int(i not in reference)
            if not self.apply(self.masks.copy(), self.values.copy(), [(i, v)]):
                rejected.append(('+' if v else '-')+ROWS[i])
                check(self.apply(self.masks, self.values, [(i, 1-v)]), 'contradictory trial')
        check(all(v in (-1, int(i in reference)) for i, v in enumerate(self.values)), 'lost reference')
        return self.values, rejected


class Partition:
    def __init__(self, indices):
        self.parent = {x: x for x in indices}

    def find(self, x):
        while x != self.parent[x]:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def merge(self, a, b):
        a, b = self.find(a), self.find(b)
        self.parent[max(a, b)] = min(a, b)

    def groups(self):
        d = defaultdict(list)
        for i in self.parent:
            d[self.find(i)].append(i)
        return d


def factors(bits, constraints, verify=False):
    # A constraint forbids two specified values from occurring together.
    # Solve the connected components independently by Boolean implications.
    together = Partition(bits)
    implies = defaultdict(set)
    for a, i, b, j in constraints:
        together.merge(a, b)
        implies[a, i].add((b, 1-j))
        implies[b, j].add((a, 1-i))
    result = []
    for nodes in together.groups().values():
        reached = set()

        def solutions(values, queue):
            while queue:
                x, v = queue.pop()
                if x in values:
                    if values[x] != v:
                        return 0
                    continue
                values[x] = v
                queue.extend(implies[x, v])
            for y in nodes:
                if y not in values:
                    return sum(solutions(values.copy(), [(y, b)]) for b in (0, 1))
            reached.update(values.items())
            return 1

        result.append(solutions({}, []))
        if verify:
            check(len(reached) == 2*len(nodes), 'unattainable remaining option')
    return result


class Choices:
    def __init__(self, rows, n):
        self.rows = rows
        state = Propagation(n)
        values, self.trials = state.reduce(rows)
        self.values = values
        self.sides = Counter()
        self.sixes = Counter()
        # For a start still in doubt, its bit says whether its membership
        # differs from the reference. An unknown pair contributes one start.
        p = Partition(i for i, v in enumerate(values) if v == -1)
        for part in (BACK, SOURCE, TARGET):
            for q, ids in part.items():
                unknown = [i for i in ids if values[i] == -1]
                fixed = sum(values[i] == 1 for i in ids)
                k = 1 if part is BACK else n[POS[q]]
                check(len(unknown) in (0, 2) and k == fixed+len(unknown)//2, 'non-binary side')
                if unknown:
                    a, b = unknown
                    check((a in rows) != (b in rows), 'bad pair')
                    p.merge(a, b)
                if part is BACK:
                    self.sixes[2 if unknown else 1] += 1
                elif k == 1:
                    self.sides[2 if unknown else 1] += 1
        self.flip = {i: p.find(i) for i in p.parent}
        self.bits = set(self.flip.values())
        bad = set()
        for q, k in zip(FRONTS, n):
            if k != 1:
                continue
            for a in SOURCE[q]:
                for b in TARGET[q]:
                    if b in NEXT[a] or values[a] == 0 or values[b] == 0:
                        continue
                    check(values[a] == values[b] == -1, 'forced forbidden pair')
                    (i, u), (j, v) = sorted([(self.flip[a], int(a not in rows)),
                                             (self.flip[b], int(b not in rows))])
                    if i == j and u != v:
                        continue
                    bad.add((i, u, j, v))
        self.bad = bad
        self.pieces = factors(self.bits, bad, verify=True)
        self.size = prod(self.pieces)

    def fixed(self, g):
        # Equal membership for each row and its image, even if the chosen
        # reference does not itself have the required symmetry.
        check(not odd(g), 'expected an even relabelling')
        translation = str.maketrans(BELLS, g)
        constraints = set(self.bad)
        for i, row in enumerate(ROWS):
            j = INDEX[row.translate(translation)]
            check(self.values[i] == self.values[j], 'support is not invariant')
            if i not in self.flip:
                continue
            parity = int((i in self.rows) != (j in self.rows))
            for v in (0, 1):
                constraints.add((self.flip[i], v, self.flip[j], v ^ parity ^ 1))
        return prod(factors(self.bits, constraints))


def main():
    examples = read()
    reps = classify(examples)
    check(len(reps) == 34, 'unexpected number of orbits')
    cls = (1, 3, 3)
    conjugates = sum(conjugacy_class(g) == cls for g in ALL)
    check(conjugates == 280, 'wrong conjugacy class')
    centralizer = len(ALL)//conjugates
    singleton, sixes = Counter(), Counter()
    fields = starts = ntrials = touched = 0
    invariant = all_starts = fixed_starts = 0
    print('Kind   sets of starts     tables fixed by g    choices fixed by g')
    for i, group in reps.items():
        model = Choices(*examples[i])
        singleton.update(model.sides)
        sixes.update(model.sixes)
        ntrials += len(model.trials)
        touched += bool(model.trials)
        check(5040 % len(group) == 0, 'bad stabilizer')
        fields += 5040//len(group)
        starts += model.size*(5040//len(group))
        # There are |C(g)| ways to conjugate g to each member h of its
        # conjugacy class. Divide by the field stabilizer to count images.
        fixed = [model.fixed(h) for h in group if conjugacy_class(h) == cls]
        check(all(fixed), 'a symmetry did not lift')
        a, r = divmod(centralizer*len(fixed), len(group))
        b, s = divmod(centralizer*sum(fixed), len(group))
        check(r == s == 0, 'fractional orbit')
        invariant += a
        all_starts += a*model.size
        fixed_starts += b
        print(f'{i:4} {model.size:16,} {a:21,} {b:21,}')
        if model.trials:
            print('     failed assumptions', ' '.join(model.trials))
    print('Singleton sides by number of choices', sorted(singleton.items()))
    print('Sixes by number of choices', sorted(sixes.items()))
    print('Additional failed assumptions', ntrials, 'in', touched, 'tables')
    print('All labelled tables', f'{fields:,}', 'sets of starts', f'{starts:,}')
    print('For the specified double 3-cycle')
    print('  Invariant labelled tables', f'{invariant:,}')
    print('  All sets of starts at these tables', f'{all_starts:,}')
    print('  Sets of starts themselves invariant', f'{fixed_starts:,}')
    check((fields, starts) == (8301, 28658395895718), 'different catalogue total')
    check((invariant, fixed_starts) == (177, 90816), 'different order-three total')
    check(all_starts == 663579711024, 'wrong number of choices')
    check(singleton == {1: 28134, 2: 3388}, 'wrong choices at singletons')
    check(sixes == {1: 25973, 2: 2587}, 'wrong counts of sixes')


if __name__ == '__main__':
    main()
