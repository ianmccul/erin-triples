"""What can the count vectors from the section searches actually do?

For each specified subgroup, count *all* settings at the count vectors,
not just the ones in which the starts respect the given symmetry.
This uses the independently checked list of counts as a data source.
The completeness tests are separate. See count-sections.md.
"""
import argparse
from collections import Counter
from functools import cache
from operator import itemgetter

from check_fields import canonical, components, parity_counts, without_plain
from check_kinds import read_kinds
from parity_symmetry import action, labelled, normalizer
from six_sections import EXAMPLES
from start_symmetry import GENERATORS


def report(data, cases):
    fields = labelled(data)
    original = {h[0]: s for h, s, _ in read_kinds(data)}

    @cache
    def statistics(k):
        starts = original[k]
        n, stab = canonical(starts)
        parts = list(components(starts))
        even, odd = parity_counts(starts, parts)
        free = without_plain(starts, parts)
        assert 0 <= free <= even + odd
        print('Kind', k, 'group', stab, 'even', even, 'odd', odd,
              'admitting no plain course', free, 'complete joints', n.count(3))
        return even, odd, free, n.count(3), stab

    for case in cases:
        order = {82: 5, 73: 7}.get(case, 6)
        gen = (EXAMPLES[case][0] if case in EXAMPLES else GENERATORS[case]).split()
        read = [itemgetter(*action(g)) for g in gen]
        vectors = {n: k for n, k in fields.values() if all(bytes(f(n)) == n for f in read)}
        orbits = Counter()
        cosets = [itemgetter(*action(g)) for g in normalizer(gen, order)]
        totals = Counter()
        for n, k in vectors.items():
            orbit = {bytes(f(n)) for f in cosets}
            assert all(vectors[m] == k for m in orbit)
            if n == min(orbit):
                orbits[k] += 1
                totals['vectors'] += len(orbit)
            a, b, free, full, stab = statistics(k)
            assert n.count(3) == full and stab % order == 0
            totals['even'] += a
            totals['odd'] += b
            totals['free'] += free
            totals['callings'] += (a+b) * 2**full
        assert totals['vectors'] == len(vectors)
        print('Group', case, 'kinds and frequencies', sorted(Counter(vectors.values()).items()))
        print('Normalizer orbits', sum(orbits.values()), sorted(orbits.items()))
        print('Totals for', case, dict(totals), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data')
    p.add_argument('--cases', nargs='+', type=int, choices=[73, 82, *EXAMPLES],
                   default=[73, 82, *EXAMPLES])
    args = p.parse_args()
    report(args.data, args.cases)
