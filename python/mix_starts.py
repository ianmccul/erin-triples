"""What can be made by taking starts from two of the known families?

See mixing-starts.md. Uses the 60 supplied examples for the catalogues.
The optional short-block test uses the printed 5,002s as well.
"""
import argparse
from collections import Counter
from itertools import permutations
from pathlib import Path
from subprocess import Popen, PIPE
from tempfile import TemporaryFile

import check_kinds as ck
from check_fields import counts
from check_parts import BELLS, EVEN
from singleton_plains import row_index, write_joints


def family(starts, base):
    """Within one union every balanced selection keeps all joint counts."""
    exchanges, union, _ = ck.switches(starts, base)
    touched = set()
    for a, b in exchanges:
        assert ck.TOUCH[a] == ck.TOUCH[b] and touched.isdisjoint(ck.TOUCH[a])
        assert len(ck.TOUCH[a]) == 8
        touched.update(ck.TOUCH[a])
        original = sorted(a)
        other = {r[3:]: r for r in b}
        incoming = Counter(r[:4] for r in a)
        outgoing = Counter(ck.NEXT[r][0][:4] for r in a)
        legal = []
        for mask in range(16):
            trial = [other[r[3:]] if mask >> k & 1 else r for k, r in enumerate(original)]
            i = Counter(r[:4] for r in trial)
            o = Counter(ck.NEXT[r][0][:4] for r in trial)
            if i + outgoing == o + incoming:
                assert i == incoming and o == outgoing
                legal.append(mask)
        assert legal == [0, 15]
    assert counts(starts)
    return union, len(exchanges)


def short_data(f):
    from check_393 import read_table, reduction
    from check_parts import ring
    from weeks_5002 import route, weeks

    a, b = weeks()[1], read_table()[1]
    reduction(route(a), route(b))
    # Reverse so that 3.1.3 comes first. The 833 whole starts are even.
    union = set(a[::-1][4:-1:6]) | set(b[::-1][4:-1:6])
    assert union <= EVEN and len(union) == 869
    suffixes = {r[3:] for r in union}
    assert len(suffixes) == 833 and BELLS[3:] not in suffixes
    omitted = sorted({row_index(r)//3 for r in EVEN
                      if r[3:] not in suffixes and r[3:] != BELLS[3:]})
    assert len(omitted) == 6
    end = tuple(list(ring(BELLS, "313" + c))[-1] for c in "75")
    out, = [r for r in EVEN if ck.NEXT[r] == end]
    assert out == "3124567"
    print(*sorted(map(row_index, union)), file=f)
    print(*omitted, row_index(BELLS), row_index(out), file=f)


def emit(f, path, short):
    write_joints(f)
    print(*sorted(EVEN, key=row_index), file=f)
    for p in permutations(BELLS):
        r = "".join(p)
        print(r, int(r not in EVEN), file=f)
    seen, tests = set(), 0
    for (n, *_), s, base in ck.read_kinds(path):
        union, k = family(s, base)
        print(n, len(union), *sorted(map(row_index, union)), *sorted(map(row_index, s)), file=f)
        seen.add(n)
        tests += k
    assert seen == set(range(1, 61)) and tests == 1026
    if short:
        short_data(f)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("solver", type=Path, help="compiled mix_starts.cpp")
    ap.add_argument("--short", action="store_true", help="5,002 with the omissions of Weeks")
    ap.add_argument("--first", type=int, default=1, help="first right-hand family")
    ap.add_argument("--last", type=int, default=60, help="last right-hand family")
    args = ap.parse_args()
    assert 1 <= args.first <= args.last <= 60
    commands = [args.solver.resolve(), "short" if args.short else "full",
                str(args.first), str(args.last)]
    expected = {(i, j) for j in range(args.first, args.last+1)
                for i in ([0] if args.short else range(1, j+1))}
    orders, total = {}, Counter()
    with TemporaryFile(mode="w+") as f:
        emit(f, args.data, args.short)
        f.seek(0)
        with Popen(commands, stdin=f, stdout=PIPE, text=True) as p:
            for line in p.stdout:
                print(line.rstrip(), flush=True)
                key, i, j, h, k, n, nodes, probes = line.split()
                assert key == "checked"
                i, j, h, k = map(int, (i, j, h, k))
                expected.remove((i, j))
                assert orders.setdefault(i, h) == h and orders.setdefault(j, k) == k
                assert 5040 % k == 5040 % h == 0
                total.update(representatives=int(n), nodes=int(nodes), probes=int(probes))
            assert not p.wait()
    assert not expected
    if args.first == 1 and args.last == 60:
        assert sum(5040//orders[j] for j in range(1, 61)) == 75636
        assert total["representatives"] == (75636 if args.short else 598275)
    print("Totals", dict(total))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
