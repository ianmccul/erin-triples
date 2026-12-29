"""Fix the face sums of the front-cube parities and recover all counts.

Use parity_search.cpp compiled with assertions. See face-parity.md.
The optional --cases argument selects a subset of the 32 tests.
"""

import argparse
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path
from subprocess import PIPE, Popen
from tempfile import TemporaryFile

from boundary_space import basis, combine, kernel, reduce_by
from check_fields import canonical, counts
from check_kinds import read_kinds
from check_parity import INDEX, JOINT, ONES, binary, bits, decode, geometry, pack, relabellings
from check_parts import BELLS, ROWS
from cube_sign import FACES

# The two nontrivial overlaps. A second representative is transported
# into the labelling of the first test by the program, not by this list.
OVERLAP = {16: (16, 19), 33: (33, 36)}


def equations(slots):
    """Return the homogeneous parity equations and the additional face equations."""
    basic, face = [], []
    for names in slots:
        x = [1 << INDEX[q] for q in names]
        assert len(set(x)) == len(x) == 24
        basic.extend(sum(x[3*i:3*i+3]) for i in range(8))
        basic.extend(sum(x[j::3]) for j in range(3))
        for square in FACES[:3]:
            face.extend(sum(x[3*v+j] for v in square) for j in range(2))
    return basic, face


@cache
def space():
    links, slots = geometry()
    eq, face = equations(slots)
    p = basis(eq+face)
    free = [j for j in range(840) if j not in p]
    words = kernel(eq+face, 840)
    assert len(basis(eq)) == 840-231 and len(free) == len(words) == 27
    assert all(binary(x >> i for i in free) == (1 << k) for k, x in enumerate(words))
    assert all(not (x & b).bit_count() % 2 for x in words for b in eq+face)
    return links, slots, words, basis(words), free


def encode(x):
    _, _, words, _, free = space()
    z = binary(x >> j for j in free)
    assert combine(z, words) == x
    return z


def move(x, g):
    return sum(1 << g[i] for i in bits(x))


def generators(group):
    """Choose generators, verifying that they generate exactly the given subgroup."""
    result = []
    seen = {BELLS}
    for g in sorted(group):
        if g in seen:
            continue
        result.append(g)
        todo = [BELLS]
        seen = set(todo)
        tr = [str.maketrans(BELLS, h) for h in result]
        while todo:
            x = todo.pop()
            for t in tr:
                y = x.translate(t)
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
    assert seen == set(group)
    return result


def references(data):
    """Group the known fields by equality of face sums, up to the 5040 actions."""
    _, _, _, p, _ = space()
    group = {g: tr for g, (_, tr) in zip(sorted(ROWS), relabellings(), strict=True)}
    seen, samples, fields = set(), {}, {}
    for (k, *_), s, _ in read_kinds(data):
        n, _ = canonical(s)
        if n in seen:
            continue
        seen.add(n)
        samples[k] = counts(s)
        fields[k] = binary(samples[k][q] for q in JOINT) ^ ONES
    assert len(fields) == 34
    target = {k: reduce_by(x, p) for k, x in fields.items()}
    for k, x in fields.items():
        if k in (19, 36):
            continue
        stabilizer = {}
        matches = defaultdict(list)
        # Find the images of this field in the labelling of each supplied
        # pattern, then invert the relabelling to align its actual counts.
        positions = list(bits(x))
        for labelling, g in group.items():
            y = sum(1 << g[i] for i in positions)
            z = reduce_by(y, p)
            if z == target[k]:
                stabilizer[labelling] = g
            for j, value in target.items():
                if z == value:
                    matches[j].append(g)
        assert set(matches) == set(OVERLAP.get(k, (k,))), (k, list(matches))
        known = {}
        for j, alignments in matches.items():
            assert len(alignments) == len(stabilizer)
            g = alignments[0]
            counts_here = {q: samples[j][JOINT[g[i]]] for i, q in enumerate(JOINT)}
            y = binary(counts_here[q] for q in JOINT) ^ ONES
            code = encode(x ^ y)
            orbit = {move(y, h) for h in stabilizer.values()}
            assert all(reduce_by(a, p) == target[k] for a in orbit)
            assert code not in known
            known[code] = counts_here, len(orbit)
        yield k, x ^ ONES, stabilizer, known


def write_header(stream):
    links, slots, words, _, _ = space()
    for c in range(70):
        for j in range(24):
            print(*links[c, j], file=stream)
    for word in words:
        print(*pack(word, slots, delta=True), file=stream)


def write_test(stream, k, base, stabilizer, known):
    _, slots, words, _, _ = space()
    gens = generators(stabilizer)
    print(k, len(known), len(gens), file=stream)
    print(*pack(base, slots), file=stream)
    for h in gens:
        g = stabilizer[h]
        print(encode(move(base, g) ^ base), *(encode(move(w, g)) for w in words), file=stream)
    for code, (n, size) in known.items():
        assert binary(n[q] for q in JOINT) == base ^ combine(code, words)
        print(code, size, file=stream)
        for row in slots:
            print(*(n[q] for q in row[:12]), file=stream)


def solve_faces(stream, solver, keys):
    """Check every parity vector for each of the specified face patterns."""
    stream.seek(0)
    totals = Counter()
    with Popen([solver.resolve(), "--faces"], stdin=stream, stdout=PIPE, text=True) as proc:
        for k in keys:
            while True:
                line = proc.stdout.readline()
                if line.startswith("witness"):
                    s = decode(line)
                    print("A cover with other counts", k, *sorted(s), flush=True)
                    raise RuntimeError("The claimed list is incomplete.")
                row = line.split()
                assert len(row) == 5 and int(row[1]) == k, line
                print(line.strip(), flush=True)
                if row[0] == "complete":
                    assert int(row[3]) == 1 << 27
                    totals.update(orbits=int(row[2]), vectors=int(row[3]), nodes=int(row[4]))
                    break
                assert row[0] == "progress"
        assert not proc.stdout.read() and proc.wait() == 0
    print("Complete totals", dict(totals))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", help="the pinned kinds60.txt")
    parser.add_argument("--solver", type=Path, help="compiled parity_search.cpp")
    parser.add_argument("--cases", type=int, nargs="+", help="representatives to check, in order")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep assertions enabled.")
    space()
    print("Basic dimension 231, independent face sums 204, remaining dimension 27.", flush=True)
    cases = {}
    for k, *spec in references(args.data):
        cases[k] = spec
    assert len(cases) == 32
    patterns = sum(5040//len(stab) for _, stab, _ in cases.values())
    vectors = sum((5040//len(stab))*sum(v[1] for v in known.values())
                  for _, stab, known in cases.values())
    assert (patterns, vectors) == (7735, 8301)
    print("Labelled face patterns", patterns, "known count vectors", vectors, flush=True)
    keys = args.cases or list(cases)
    if not set(keys) <= cases.keys() or len(set(keys)) != len(keys):
        parser.error(f"Choose distinct case numbers among {sorted(cases)}")
    with TemporaryFile(mode="w+") as stream:
        write_header(stream)
        for k in keys:
            base, stabilizer, known = cases[k]
            print("Face sums", k, "stabilizer", len(stabilizer), "known vectors",
                  sum(v[1] for v in known.values()), flush=True)
            write_test(stream, k, base, stabilizer, known)
        if not args.solver:
            return
        print(0, file=stream)
        solve_faces(stream, args.solver, keys)


if __name__ == "__main__":
    main()
