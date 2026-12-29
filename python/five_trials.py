"""Audit or repeat the two-disagreement exclusions. See five-bells.md.

Use --audit with a directory of solver results. Use --replay with the
compact list of tests. Index intervals [start, stop) can be replayed
independently. A letter specifies a solver and an encoding, not a proof
certificate. The replay actually runs the SAT tests unless --inputs-only
is given.
"""
import argparse
from collections import Counter
from hashlib import sha256
from json import loads
from pathlib import Path
from time import monotonic

from five_bells import cases, formula as joints
from five_edges import formula as arcs


TESTS = {'J': (joints, 'kissat404'), 'A': (arcs, 'cadical195'),
         'K': (arcs, 'kissat404'), 'C': (joints, 'cadical195')}
VERSION = '1.9.dev27'


def fingerprint(clauses):
    return sha256(repr(clauses).encode()).hexdigest()


def audit(directory, gap, inputs, save):
    assert not list(directory.glob('*.sat'))
    out = {}
    for path in directory.glob('*.ok'):
        i, case, key, solver, version, wall, cpu, stats, status = loads(path.read_text())
        assert 0 <= i < len(inputs) and path.stem == str(i) and i not in out
        assert tuple(case) == inputs[i] and version == VERSION and status == 'UNSAT'
        assert wall > 0 and cpu > 0 and isinstance(stats, dict)
        out[i] = solver, key, cpu
    assert out
    choices = []
    overall = sha256()
    total = 0
    for i, (solver, key, cpu) in sorted(out.items()):
        total += cpu
        for letter, (make, engine) in TESTS.items():
            if solver == engine and fingerprint(make(inputs[i])[1]) == key:
                choices.append(letter)
                break
        else:
            raise ValueError(('Test differs from the original input', i, key))
        overall.update(bytes.fromhex(key))
        if len(choices) % 250 == 0:
            print('Audited', len(choices), 'of', len(out), flush=True)
    print('Verified', len(out), 'of', len(inputs), Counter(choices),
          'CPU hours', round(total/3600, 3))
    if save:
        assert set(out) == set(range(len(inputs)))
        text = f'{int(gap)} {len(inputs)} {VERSION} {overall.hexdigest()}\n'
        save.write_text(text + ''.join(''.join(choices[i:i+80])+'\n'
                                       for i in range(0, len(choices), 80)))


def replay(path, start, stop, inputs_only):
    head, *body = path.read_text().splitlines()
    gap, n, version, check = head.split()
    assert gap in ('0', '1') and version == VERSION
    choices = ''.join(body)
    inputs = cases(bool(int(gap)))
    assert len(choices) == len(inputs) == int(n) and set(choices) <= TESTS.keys()
    if stop is None:
        stop = len(inputs)
    assert 0 <= start < stop <= len(inputs)
    if not inputs_only:
        from pysat.solvers import Solver
    overall = sha256()
    for i in range(start, stop):
        make, engine = TESTS[choices[i]]
        _, clauses = make(inputs[i])
        overall.update(bytes.fromhex(fingerprint(clauses)))
        if not inputs_only:
            t = monotonic()
            with Solver(name=engine, bootstrap_with=clauses) as solver:
                if solver.solve() is not False:
                    raise RuntimeError(('No exclusion', i, inputs[i]))
            print(i, choices[i], *inputs[i], 'UNSAT', round(monotonic()-t, 3), flush=True)
    if start == 0 and stop == len(inputs):
        assert overall.hexdigest() == check
    print('Inputs checked' if inputs_only else 'Cases excluded', stop-start,
          Counter(choices[start:stop]))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group(required=True)
    modes.add_argument('--audit', type=Path)
    modes.add_argument('--replay', type=Path)
    ap.add_argument('--save', type=Path)
    ap.add_argument('--gap', action='store_true')
    ap.add_argument('--start', type=int, default=0)
    ap.add_argument('--stop', type=int)
    ap.add_argument('--inputs-only', action='store_true')
    args = ap.parse_args()
    if args.audit:
        if args.start or args.stop is not None or args.inputs_only:
            ap.error('Ranges and --inputs-only apply to --replay')
        audit(args.audit, args.gap, cases(args.gap, verbose=True), args.save)
    else:
        if args.gap or args.save:
            ap.error('Replay reads the mode from the file and does not use --save')
        replay(args.replay, args.start, args.stop, args.inputs_only)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions enabled')
    main()
