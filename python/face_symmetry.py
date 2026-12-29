"""Classify the face patterns fixed by large subgroups of S7.

The action and recorded count vectors are the ones in parity_symmetry.py.
A pattern that occurs in the census is already covered by face_parity.py.
"""
import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryFile

from boundary_space import basis, combine, kernel, reduce_by, span
from check_parity import ONES, binary
from face_parity import move, solve_faces, space, write_header, write_test
from parity_groups import GROUP, INDEX, TRANSLATE, classes, generated
from parity_symmetry import BASIC, FACE, action, labelled


def transversal(group):
    """Representatives of gH. Each image of an H-invariant pattern occurs here."""
    unseen, reps = set(range(5040)), []
    for i, name in enumerate(GROUP):
        if i not in unseen:
            continue
        coset = {INDEX[GROUP[j].translate(TRANSLATE[i])] for j in group}
        assert coset <= unseen and len(coset) == len(group)
        unseen.difference_update(coset)
        reps.append(action(name))
    assert not unseen and len(reps)*len(group) == 5040
    return reps


def image_space(gens):
    """Joint parities y such that g.y + y is in the face kernel, modulo it."""
    equations = BASIC.copy()
    for g in gens:
        bits = [1 << i for i in action(g)]
        equations.extend(row ^ combine(row, bits) for row in FACE)
    words = kernel(equations, 840)
    p = space()[3]
    fixed = list(basis(reduce_by(w, p) for w in words).values())
    assert len(fixed) + 27 == len(words)
    for w in fixed:
        assert all(not (w & eq).bit_count() % 2 for eq in equations)
    return fixed


def tests(data, cutoff):
    p = space()[3]
    recorded = {reduce_by(binary(row) ^ ONES, p) for row in labelled(data)}
    assert len(recorded) == 7735
    seen = set()
    totals, checked = Counter(), Counter()
    key = 200
    for j, (order, _, gens) in enumerate(classes()):
        if order < cutoff:
            break
        group = generated([INDEX[g] for g in gens])
        assert len(group) == order
        reps = transversal(group)
        fixed = image_space(gens)
        for w in span(fixed):
            if w in seen:
                continue
            # Groups are visited in order of decreasing size. An unseen
            # word cannot have a larger stabilizer. Verify it via the orbit.
            orbit = {reduce_by(move(w, g), p) for g in reps}
            assert w in orbit and len(orbit)*order == 5040 and not orbit & seen
            seen.update(orbit)
            totals[order] += 1
            if w in recorded:
                assert orbit <= recorded
                continue
            assert not orbit & recorded
            key += 1
            checked[order] += 1
            print("Test", key, "class", j, "order", order, flush=True)
            yield key, w ^ ONES, {GROUP[i]: action(GROUP[i]) for i in group}
    print("Face orbits by stabilizer order", dict(totals),
          "additional orbits", dict(checked), "labelled", len(seen), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', help='pinned kinds60.txt')
    parser.add_argument('--cutoff', type=int, default=60, choices=(36, 40, 42, 48, 60, 72, 120))
    parser.add_argument('--solver', type=Path, help='compiled parity_search.cpp')
    parser.add_argument('--cases', type=int, nargs='+', help='subset of tests to run')
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    with TemporaryFile(mode='w+') as f:
        keys = []
        write_header(f)
        for k, y, group in tests(args.data, args.cutoff):
            if args.cases and k not in args.cases:
                continue
            keys.append(k)
            write_test(f, k, y, group, {})
        if args.cases and set(keys) != set(args.cases):
            parser.error("A selected case was outside the range for this cutoff.")
        if args.solver:
            print(0, file=f)
            solve_faces(f, args.solver, keys)


if __name__ == '__main__':
    main()
