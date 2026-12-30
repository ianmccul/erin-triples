"""A small search with the two explicit sources for 5,002.

Use python-sat for the optional exhaustive check. Ring the examples
directly using three_blocks.py, which has no dependencies.
"""
import argparse
from collections import Counter
from hashlib import sha256

from course_prefix import calls, step, END, WEEKS
from three_blocks import parents, closed, ROUNDS, read


def problem(limit):
    from pysat.card import CardEnc, EncType
    q, cases, edges = calls('', None)
    sources = parents()
    assert len(sources) == 1238
    assert all(z != END for z, _ in sources)
    assert all(step(z, c) != END for z, c in sources)
    other = [i for i, (r, c, _) in edges.items() if (r, c) not in sources]
    last = max(abs(v) for clause in q for v in clause)
    q.extend(CardEnc.atmost(other, bound=limit, top_id=last,
                            encoding=EncType.seqcounter).clauses)
    return q, cases, edges, set(other)


def search(limit, solver):
    from pysat.solvers import Solver
    q, cases, edges, other = problem(limit)
    summary = Counter()
    words = set()
    print('Clauses', len(q), 'SHA-256', sha256(q.dimacs()).hexdigest())
    with Solver(name=solver, bootstrap_with=q) as sat:
        while sat.solve():
            model = set(sat.get_model())
            chosen = edges.keys() & model
            missing, = (m for i, m in cases.items() if i in model)
            assert missing == WEEKS and len(chosen) == 834
            new = len(other & chosen)
            assert new <= limit
            arrows = {edges[i][0]: edges[i][1:] for i in chosen}
            assert len(arrows) == len({r[3:] for r in arrows}) == 834
            assert {r[3:] for r in arrows}.isdisjoint(missing)
            blocks = []
            rows = set()
            while arrows:
                h = ROUNDS if not blocks else min(arrows)
                word, v = '', h
                while v in arrows:
                    c, v = arrows.pop(v)
                    word += c
                assert v == h
                a = closed(h, word, not blocks)
                assert rows.isdisjoint(a)
                rows.update(a)
                blocks.append(word)
            assert len(rows) == 5002
            summary[len(blocks), new, sum(w.count('B') for w in blocks)] += 1
            if len(blocks) == 1:
                assert blocks[0] not in words
                words.add(blocks[0])
            # This set of 834 calls determines all the ringing.
            sat.add_clause([-i for i in sorted(chosen)])
    print('By number of blocks, new calling positions and bobs', sorted(summary.items()))
    print('Single round blocks', len(words))
    thirteen = {line.split()[1] for line in read('source-joins.txt')}
    assert {w for w in words if w.count('B') == 462} == thirteen
    if limit <= 4:
        assert words == thirteen and sum(summary.values()) == 22
    else:
        assert Counter(w.count('B') for w in words) == {459: 75, 462: 13, 468: 12}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--limit', type=int, choices=range(3, 7), default=3)
    p.add_argument('--solver', default='cadical195')
    ns = p.parse_args()
    search(ns.limit, ns.solver)
