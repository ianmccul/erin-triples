"""Can we exchange finishes to change which rows a 5,002 leaves out?

Use only the rows immediately before the 834 calling positions in the two
reference callings and their reversals. All omissions and both arrows at
each row are initially allowed. Python 3.10+, no SAT solver. See both-ways.md.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product

from back_calls import ALL, OTHER, WEEKS, omitted
from course_prefix import BELLS, END, HERE, LISTS, ROWS, examples, prefix, step, target
from different_5002 import ordered, ring, text_calling, tsv
from count_finishes import assignments
from weeks_finish import reduce


def row_set(w):
    r = ring(ordered(w))
    assert r[-1] == BELLS and len(r) == 5003 and len(set(r)) == 5002
    assert [t for t, c in prefix(w)] == r[0:4999:6]
    return set(r[:4999:6])


def sets():
    words = examples()
    w, cheap = words['468'], words['393']
    a, b = row_set(w) | row_set(cheap), row_set(w[::-1]) | row_set(cheap[::-1])
    assert len(a) == len(b) == 870 and len(a & b) == 378
    caps = Counter(Counter(r[3:] for r in a | b).values())
    assert caps == {1: 342, 2: 474, 3: 24}
    print('Available', len(a | b), 'common', len(a & b), 'capacities', dict(caps))
    # Independently list all pre-call sets at Weeks's table. This uses
    # no restriction to the four given layouts.
    union, n = set(), 0
    for matching in assignments('', w):
        n += 1
        union.update(r for choices in matching for q in choices for r, _, _ in q)
    assert n == 512 and union == a
    # Reverse each whole six by following 31313, then rename
    # 3215476 to rounds. The unique short label stays at rounds.
    mirror = str.maketrans(BELLS, '3215476')
    assert {r if r == BELLS else (r[0]+r[2]+r[1]+r[4]+r[3]+r[6]+r[5]).translate(mirror)
            for r in a} == b
    return a, b


def inc(r):
    """Joint named by the first four bells BEFORE its outgoing call."""
    return r[2]+r[0]+r[4]+r[1]


def joint_table(starts):
    entries = Counter(inc(END if r == BELLS else r) for r in starts)
    exits = Counter(r[:4] for r in starts)
    assert entries == exits
    return exits


def components(pool, word):
    """At each remaining suffix try changing the row. Group changes
    that can affect the same joint. Balance holds component by component.
    """
    ref = row_set(word)
    assert ref <= pool and len(pool-ref) == 36
    name = {r[3:]: r for r in ref}
    replacements = {name[r[3:]]: r for r in pool-ref}
    assert len(replacements) == 36 and BELLS not in replacements
    touched = {r: {q for v in (r, t) for q in (inc(v), v[:4])}
               for r, t in replacements.items()}
    groups = []
    todo = set(replacements)
    while todo:
        component = [min(todo)]
        todo.remove(component[0])
        for r in component:
            add = [s for s in sorted(todo) if touched[r] & touched[s]]
            component.extend(add)
            todo.difference_update(add)
        groups.append(component)
    assert list(map(len, groups)) == [4]*9
    expected = joint_table(ref)
    for group in groups:
        allowed = []
        for flags in product((0, 1), repeat=len(group)):
            change = [r for r, bit in zip(group, flags) if bit]
            alt = [replacements[r] for r in change]
            if (Counter(inc(r) for r in alt) + Counter(r[:4] for r in change) ==
                    Counter(inc(r) for r in change) + Counter(r[:4] for r in alt)):
                assert Counter(inc(r) for r in alt) == Counter(inc(r) for r in change)
                assert Counter(r[:4] for r in alt) == Counter(r[:4] for r in change)
                allowed.append(sum(flags))
        assert allowed == [0, 4]
    # Check all 512 settings. Each gives exactly twenty free Q-sets.
    for bits in product((0, 1), repeat=9):
        remove = {r for group, flag in zip(groups, bits) if flag for r in group}
        starts = (ref-remove) | {replacements[r] for r in remove}
        assert len(starts) == 834 and joint_table(starts) == expected
        for r in starts:
            if expected[r[:4]] == 1:
                assert any(target(step(r, c)) in starts for c in 'PB')
    assert sum(v == 3 for v in expected.values()) == 20
    print('36 variable labels in nine groups of four, 512 sets, 20 free Q-sets each')


def exclude(a, b, word):
    kept = []
    for j, m in enumerate(LISTS):
        result = reduce('', m, a | b)
        if result is None:
            continue
        live, must, edges = result
        kept.append(m)
        assert live == (a if m == WEEKS else b) and len(must) == 798
        print('List', j, *m, 'possible', len(live), 'required', len(must))
        components(live, word if m == WEEKS else word[::-1])
    assert set(kept) == {WEEKS, OTHER}


def short_paths(common, backward):
    """Test uniqueness of the short piece by counting unrestricted words."""
    start = END if backward else BELLS
    graph = defaultdict(list)
    for r in ROWS:
        for b in 'PB':
            t = step(r, b)
            assert inc(t) == r[:4]
            u, v = (t, r) if backward else (r, t)
            graph[u].append((b, v))
    assert all(len(links) == 2 for links in graph.values())
    # END is rounds followed by the two artificial changes. A true
    # passage cannot use the label 4567 again at an interior calling position.
    active = [(start, '', {start[3:]})]
    all_words = Counter([start])
    ends, counts = [], []
    while active:
        following = []
        counts.append(len(active))
        for r, w, used in active:
            assert all_words[r] == 1
            more = [(t, w+b, used | {t[3:]}) for b, t in graph[r]
                    if t in common and t[3:] not in used]
            if not more:
                ends.append(w)
            following.extend(more)
        active = following
        if active:
            new = Counter()
            for r, k in all_words.items():
                for b, t in graph[r]:
                    new[t] += k
            all_words = new
            assert all_words.total() == 2**len(counts)
    print('From', start, 'paths by length', counts, 'maximal', sorted(ends))
    assert len(counts) == 12
    assert sorted(ends) == ['PBPBBBB', 'PPPBBBBPPPP', 'PPPBPP']
    return sorted(ends)


def course_end(word, write):
    from erin5002 import generate
    original = ring(ordered(word))
    found = []
    choices = generate(word)
    assert len(choices) == len(set(choices)) == 40
    for v in choices:
        u = v[::-1]
        rows = ring(ordered(u))
        assert len(u) == 834 and u.count('B') == 393
        assert len(rows) == 5003 and rows[-1] == BELLS and ALL-set(rows) == omitted(OTHER)
        for j in range(1, 60):
            if rows[84*j] == original[84*j]:
                found.append((j, u, rows))
    (j, v, rows), = found
    assert j == 25 and rows[2100] == '2165734'
    note = "The 25th course ends at 2165734, as in Weeks's original."
    body = text_calling(v, rows).replace('Begin with a plain', note+'\nBegin with a plain')
    for ext, content in [('txt', body), ('tsv', tsv(v))]:
        file = HERE / ('callings' if ext == 'txt' else 'data') / ('5002-course25-393.'+ext)
        if write:
            file.write_text(content)
        assert file.read_text() == content
    print('Unique course end', j, rows[2100])
    for left, right in [(word, v), (v, word)]:
        splice = left[:350]+right[350:]
        r = ring(ordered(splice))
        assert r[-1] == BELLS
        d = Counter(r[1:])
        pair = splice.count('B'), 5002-len(d)
        assert max(d.values()) == 2
        assert pair == ((421, 1236) if left == word else (440, 1242))
        bad = next(s for s in d if d[s] == 2)
        print('Spliced', pair, 'bobs and repeated rows. Example', bad,
              [i for i, t in enumerate(r) if t == bad])


def total(word, exe):
    """Recount all 2^20 settings at each row set. Optional C++17 check."""
    from pathlib import Path
    from subprocess import run
    from tempfile import TemporaryFile
    with TemporaryFile(mode='w+') as data:
        n = 0
        for joints in assignments('', word):
            fixed, switches = {}, []
            for q in joints:
                if len(q) == 1:
                    for r, c, t in q[0]:
                        fixed[r] = c, t
                else:
                    assert len(q) == 2
                    rows = sorted(r for r, c, t in q[0])
                    assert len(rows) == 3
                    p, b = [{r: (c, t) for r, c, t in o} for o in q]
                    if p[rows[0]][0] == 'B':
                        b, p = p, b
                    assert sorted(b) == rows
                    for r in rows:
                        assert (p[r][0], b[r][0]) == ('P', 'B')
                        switches.append((r, p[r][1], b[r][1]))
            assert len(fixed) == 774 and len(switches) == 60
            table = switches + [(r, t, t) for r, (_, t) in fixed.items()]
            number = {r: i for i, (r, _, _) in enumerate(table)}
            assert len(number) == 834
            print(sum(c == 'B' for c, t in fixed.values()), file=data)
            for j in (1, 2):
                print(*(number[row[j]] for row in table), file=data)
            n += 1
        assert n == 512
        data.seek(0)
        out = run([Path(exe).resolve()], text=True, stdin=data,
                  capture_output=True, check=True)
    counts = dict(tuple(map(int, s.split())) for s in out.stdout.splitlines())
    assert set(counts) == set(range(393, 475, 3))
    assert counts[393] == 40 and counts[468] == 400
    assert sum(counts.values()) == 2_670_882
    print('Single circuits per direction', sum(counts.values()), 'at 393', counts[393])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    p.add_argument('--count', help='Path to the optional compiled both_ways.cpp')
    a = p.parse_args()
    if not __debug__:
        p.error('Use assertions')
    w = examples()['468']
    first, second = sets()
    exclude(first, second, w)
    for direction in (False, True):
        short_paths(first & second, direction)
    course_end(w, a.write)
    if a.count:
        total(w, a.count)


if __name__ == '__main__':
    main()
