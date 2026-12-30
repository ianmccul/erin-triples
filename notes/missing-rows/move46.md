# Move 46 bobs, recover 36 rows

[Print both callings](../../pdf/move46.pdf) · [Download and check](../../downloads/move46.zip)

Keep 374 of the 420 bobs in the same positions and move 46.
Both callings give a true 5,002. A misses exactly the 38 rows left
out by [Richard Weeks](https://complib.org/composition/124721).
B rings 36 of those rows. Only `1325476` and `3124567` are missing
from both. The latter two are [forced by the finish](../../pdf/different-5002.pdf).
The callings remain different under any rotation or reversal.

| Calling | Far calls | Complib grid | First course |
| --- | --- | --- | --- |
| A | [420 bobs](../../callings/5002-420-a.txt) | [TSV](../../data/5002-420-a.tsv) | `PPPBBBBPPPPBPB` |
| B | [420 bobs](../../callings/5002-420-b.txt) | [TSV](../../data/5002-420-b.tsv) | `PBBBPBPPPBBPPP` |

Count the opening plain as position one. A plain is 7, a bob is 5,
and `3.1.3.1.3` separates every two letters. Finish with `3.1.3`
after letter 834. The callings agree from 174 to 544 inclusive.
The set of omissions changes even though all 371 of these letters
stay put.

## Three ways through the middle

Keep positions 1 to 173 and 545 to 834 of A, or both ends of B.
[These instructions](../../callings/5002-46.txt) give **all** the true middles,
the same three for either choice. M1 gives 420 bobs, M2 and M3 give
423. The 46 bobs to remove and the 46 to add are identical in each
case. They are printed on page 4.

This result allows **any** missing rows, bob count and choice of
sixes. The only assumptions are a true 5,002 of Erin with plains and
bobs, these two ends, and the stated position of rounds. The check
in [move46.py](../../python/move46.py) uses no SAT solver.

1. Each row immediately before a call is even. Its last four bells
   label the six. From `abcdefg` the next such row is `bdafcge`
   after a plain or `bdaecfg` after a bob. Check every step against
   the individual changes. Work backwards from rounds for the end.
2. The two ends, including the rows on the two boundaries of the
   gap, account for 464 labels. Of the [184 possible lists](../../pdf/back-calls.pdf)
   of six missing labels, twelve avoid these in A and six in B.
   Try them all. Walk forwards and backwards in the remaining graph.
   The 371 steps need 372 different labels, including the boundaries.
   Only one list on each side has that many reachable both ways.
3. Each of the 372 labels must be used. Force every unique choice
   of row and every unique way in or out of a required row.
   Remove incompatible choices and dead ends. Of the original 604
   rows just 372 remain, with 359 steps forced. The two graphs agree
   under the renaming `1234567` to `1352476`.
4. Each of the four remaining groups of three calls needs three
   plains or three bobs. Of the sixteen possibilities, thirteen
   leave a separate circuit. The other three give exactly M1–M3.

## How far do the records extend?

Here the comparison is restricted to two families. Family A contains
all 2,670,882 callings with Weeks's omissions and his counts of the
ordered front four at the starts of sixes. Family B contains their
reversals. The [description of the search](../../pdf/5002-393.pdf) gives the
reduction to nine exchanges of starts and ten pairs of Q-sets.

Among all **7,133,610,657,924** pairs with one member in each family,
the fewest disagreements is **92**, even allowing unequal bob counts.
There are six such pairs. They are the three above, and the three
obtained by reversing both callings and exchanging A and B. Within A
the minimum is 32, with just [one pair, each of 396 bobs](../round-blocks/two-switches.md).
It preserves the omissions.

| Bobs in each | Fewest differences between families | Bobs moved |
| ---: | ---: | ---: |
| 393 | 340 | 170 |
| 414 | 118 | 59 |
| 420 | 92 | 46 |
| 423 | 92 | 46 |
| 468 | 238 | 119 |

[All bob counts](../../data/calling-distances.tsv) are shown separately. These
minima allow **both** callings to vary. The answer can be larger
when the first is specified.

## Longest uninterrupted agreement

[Two other pairs](../../callings/5002-passages.txt) attain a different record in the
same families. Compare corresponding positions without moving the start.

| Bobs | Matching positions in the example | Length | Number of pairs attaining this record | Possible middles with these ends |
| --- | ---: | ---: | ---: | ---: |
| 423 and 429, unrestricted totals | 121–741 | 621 | 8 | 4 |
| 414 each, equal totals | 73–686 | 614 | 32 | 16 |

The renamings in the examples are `2531476` and `5237416` respectively.
The latter fixes the second and third. Count the five internal changes
before the matching letters and both bells do the same work for 3,689
changes. For each printed example every possible middle for A also
works for B, and vice versa. This count of middles again allows any
omissions and any bob total. All keep their respective omissions.

To check the records, a run of at least 320 letters contains 256 whole
letters starting at a multiple of 64, counting from zero. Sort on each
of the ten possible blocks of 256. Compare **every** pair with matching
blocks, skipping a block if the preceding 64 letters also match. Extend
in both directions to find the full run. This counts every qualifying
run once. A run longer than half the calling can occur only once per
pair. See [the totals and witnesses](../../data/equal-passages.txt).

## Check the callings

Run from this directory with Python 3.10 or newer, assertions enabled.
The first two checks use only the standard library.

```sh
python3 -B python/move46.py
python3 -B python/equal_passages.py
```

The optional `python3 -B python/equal_passages.py --fill` needs `python-sat`
with CaDiCaL 1.9.5. It tries every feasible list, selects one row per
remaining label, matches the steps, excludes separate circuits and
enumerates paths until there are no more. Each complete path is checked
by ringing it. The two printed examples give four and sixteen answers
on each side respectively.

## Repeat the comparison

Use a little-endian machine and allow at least 300 MB of temporary disk
space. The binary has 14 little-endian 64-bit words per calling.
Calling position 1 is the low bit and a set bit means a bob. Retain assertions.
The dump program enumerates the family. Reading the log checks
the 406 supplied records by ringing their witnesses. It does not
repeat the many trillions of comparisons.

```sh
d=$(mktemp -d)
g++ -std=c++17 -O3 -march=native -DERIN_EMIT_WORDS cpp/opening_calls.cpp -o "$d/dump"
python3 -B python/calling_pairs.py "$d/db" --generate "$d/dump"
python3 -B python/calling_pairs.py "$d/db" --read data/calling-distances.txt --table
python3 -B python/pair_check.py "$d/db"
g++ -std=c++20 -O3 -march=native cpp/equal_passages.cpp -o "$d/runs"
python3 -B python/equal_passages.py --compare "$d/db" "$d/runs"
```

SHA-256 of the generated file `db` on the test machine is
`54e035bb95d8ae691ba6417f81b7707b7d908ac64eb14cd414b55e37cd7b29b3`.

The following two exhaustive passes take considerably longer.
The first uses two workers. The second can be divided by left
index, as in the nine parts of [the supplied check](../../data/pair-cross-check.txt).
Without extra arguments the second runs as one part.

```sh
g++ -std=c++20 -O3 -march=native cpp/calling_pairs.cpp -o "$d/compare"
python3 -B python/calling_pairs.py "$d/db" --compare "$d/compare" --jobs 2 --save "$d/log"
cmp "$d/log" data/calling-distances.txt
g++ -std=c++20 -O3 -march=native cpp/verify_pairs.cpp -o "$d/verify"
"$d/verify" "$d/db" > "$d/cross"
python3 -B python/pair_check.py "$d/db" "$d/cross"
```

* [First count](../../data/calling-distances.txt). For each pair of bob counts
  the first four entries are the two costs and group sizes. Each
  further group of four gives minimum distance, ties and two witness
  ranks, numbered from zero within each cost. Compare straight, then
  with the second reversed. For equal costs use distinct ranks in
  increasing order and add a third result for self against reversal.
  Reversing both strings preserves distance, so interchanging distinct
  inputs gives the other pair.
* [Second count](../../cpp/verify_pairs.cpp). Ignore costs and compare the full
  square across families and the triangle of distinct pairs within A.
  First compare 256 distinct positions, numbered `37k mod 834` from
  zero. Drop a pair only if these already exceed 92 or 32 differences
  respectively. Every possible tie or improvement survives. Each
  `done` row gives part, modulus, reversal flag, comparisons and
  survivors. The `near` rows give reversal flag, distance, cost and
  rank on each side, then both absolute indices. [The checker](../../python/pair_check.py)
  verifies coverage, reads the witnesses, rings both sides and checks
  that all pairs at 92 come from the three middles above.
