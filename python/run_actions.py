"""Batch driver for near_actions.cpp. Each completed batch has its own output."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
from tempfile import TemporaryFile
import argparse
import time


def batches(folder, first, last, power):
    group = None
    batch, size = [], 0
    for row in (folder/'jobs').read_text().splitlines():
        i, name, k, d, *rest = row.split()
        if not first <= int(k) <= last:
            continue
        if batch and (name != group or size + (1 << int(d)) > 1 << power):
            yield group, size, batch
            batch, size = [], 0
        group = name
        batch.append(int(i))
        size += 1 << int(d)
    if batch:
        yield group, size, batch


def compute(solver, folder, out, job):
    letter, size, ids = job
    path = out/f'{ids[0]}-{ids[-1]}.log'
    if path.exists():
        return
    start = time.monotonic()
    print('begin', *[ids[0], ids[-1], size], flush=True)
    active = path.with_suffix('.part')
    with TemporaryFile() as f, active.open('wb') as g:
        f.write((folder/f'{letter}.geom').read_bytes())
        for i in ids:
            f.write((folder/f'{i}.in').read_bytes())
        f.seek(0)
        run([solver], stdin=f, stdout=g, check=True)
    done = [line.split() for line in active.read_text().splitlines()
            if line.startswith('complete ')]
    assert [int(r[1]) for r in done] == ids and sum(int(r[2]) for r in done) == size
    active.rename(path)
    print('end', ids[0], ids[-1], size, round(time.monotonic()-start, 2),
          sum(int(r[5]) for r in done), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('solver')
    p.add_argument('folder', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--workers', type=int, default=1)
    p.add_argument('--power', type=int, default=18)
    p.add_argument('--first', type=int, default=0)
    p.add_argument('--last', type=int, default=200)
    p.add_argument('--slice', type=int, nargs=2, default=(0, 1))
    args = p.parse_args()
    a, n = args.slice
    assert 0 <= a < n
    args.out.mkdir(exist_ok=True)
    jobs = list(batches(args.folder, args.first, args.last, args.power))[a::n]
    with ThreadPoolExecutor(args.workers) as pool:
        list(pool.map(lambda j: compute(args.solver, args.folder, args.out, j), jobs))


if __name__ == '__main__':
    main()
