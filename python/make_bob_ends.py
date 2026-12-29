"""Generate the examples in plain-bob-ends.tsv and two-lead-ends.tsv.

This is a witness search. The independent checker plain_bob_ends.py has
no dependency on the search. Run in a scratch folder or give an output
directory. Requires Python 3.10 or later.
"""
import argparse
from pathlib import Path
from random import Random

from plain_bob_ends import CALLS, LEAD, R, STEP, TARGETS, even, lower, ring, two_choices


def paths(target, codes, cost):
    """Alternating paths minimizing the number of Cs, then singles."""
    plain = STEP[codes['P']]
    max_b = 0
    r = plain[R]
    while True:
        r = plain[STEP[codes['B']][r]]
        if r == plain[R]:
            break
        max_b += 1

    def visit(x, nb):
        if x == target:
            yield ''
            return
        c, s = cost[x]
        for mark in 'CSB':
            if mark not in codes or (mark == 'B' and nb == max_b):
                continue
            y = plain[STEP[codes[mark]][x]]
            nc, ns = c+(mark == 'C'), s+(mark == 'S')
            if nc > cost[target][0] or ns > cost[target][1] or cost[y] != (nc, ns):
                continue
            for tail in visit(y, nb+1 if mark == 'B' else 0):
                yield mark+tail

    yield from visit(plain[R], 0)


class Leads:
    def __init__(self, codes, seed=77234):
        self.codes = codes
        self.cost = lower(codes)
        self.rng = Random(seed)
        self.pos = {r: i for i, r in enumerate(LEAD)}
        self.hunt = [self.pos[STEP['1'][r]] for r in LEAD]
        self.links = {c: [self.pos[STEP[v][r]] for r in LEAD] for c, v in codes.items()}
        p, b = self.links['P'], self.links['B']
        self.groups = []
        used = set()
        for r in range(720):
            if r in used:
                continue
            group = [r, p[r]]
            while b[group[-1]] != r:
                y = b[group[-1]]
                group.extend([y, p[y]])
            self.groups.append(tuple(group))
            used.update(group)
        assert len(used) == 720

    def solve(self, target, path, limit, attempts):
        """Fill the other lead ends with a single path through all 360 leads."""
        # mate[x] is the other end of the current segment starting at x.
        # Before we make any joins, every segment is just one lead.
        last = self.pos[target]
        mate, pick = self.hunt.copy(), [-1]*720
        used = {0, last}

        def link(x, y):
            i, j = mate[x], mate[y]
            if i == y:
                return False  # This would make a circuit, losing two free ends.
            mate[i], mate[j] = j, i
            pick[x], pick[y] = y, x
            return True

        p = self.links['P']
        x = p[0]
        for c in path:
            y = self.links[c][x]
            if x in used or y in used or not link(x, y):
                return None
            used.update((x, y))
            x = p[y]
        assert x == last

        free = []
        for group in self.groups:
            if used.isdisjoint(group):
                free.append(group)
            else:
                # The shortest path used whole plain pairs in this group.
                # The untouched part can still be filled with plains.
                for x in group:
                    if x not in used:
                        assert p[x] not in used
                        if not link(x, p[x]):
                            return None
                        used.update((x, p[x]))

        def complete(i):
            nonlocal nodes
            if i == len(free):
                assert mate[0] == last
                return True
            nodes += 1
            if nodes > limit:
                return False
            group = free[i]
            saved = [mate[x] for x in group]
            for offset in ((-1, 0) if self.rng.randrange(2) == 0 else (0, -1)):
                if all(link(group[j], group[j+1])
                       for j in range(offset, len(group)+offset, 2)):
                    if complete(i+1):
                        return True
                # Restore every segment that could have changed. Values
                # of pick on unused ends are overwritten at the next join.
                for x, y in zip(group, saved):
                    mate[x], mate[y] = y, x
            return False

        for _ in range(attempts):
            self.rng.shuffle(free)
            nodes = 0
            if complete(0):
                out, x = '', self.hunt[0]
                while x != last:
                    y = pick[x]
                    out += next(c for c, v in self.links.items() if v[x] == y)
                    x = self.hunt[y]
                    assert len(out) <= 359
                return out
        return None

    def witness(self, t):
        for limit, attempts in ((400, 10), (4000, 20), (40000, 60)):
            for path in paths(t, self.codes, self.cost):
                w = self.solve(t, path, limit, attempts)
                if w:
                    assert (w.count('C'), w.count('S')) == self.cost[t]
                    assert ring(w, self.codes) == t
                    return w
        raise RuntimeError(f'No witness found for {t} with {self.codes}')


def examples():
    graph = Leads(CALLS)
    yield ('Finish', 'Parity', '123', 'Singles', 'Bobs', 'Closes with', 'Calling')
    for t in sorted(TARGETS):
        w = graph.witness(t)
        call = next((k for k, pn in CALLS.items() if STEP[pn][t] == R), '-')
        yield (t, 'even' if even(t) else 'odd', w.count('C'), w.count('S'),
               w.count('B'), call, w)


def pairs():
    yield ('A', 'B', 'Finish', 'Calling')
    for (a, b), targets in sorted(two_choices().items()):
        graph = Leads({'P': a, 'B': b})
        for t in sorted(targets):
            yield a, b, t, graph.witness(t).replace('P', 'A')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    dest = ap.parse_args().folder
    dest.mkdir(parents=True, exist_ok=True)
    for name, data in [('plain-bob-ends.tsv', examples()), ('two-lead-ends.tsv', pairs())]:
        with (dest/name).open('w', encoding='ascii') as f:
            for row in data:
                print(*row, sep='\t', file=f)
        print('Wrote', dest/name)


if __name__ == '__main__':
    main()
