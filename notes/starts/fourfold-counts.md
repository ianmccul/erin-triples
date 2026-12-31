# Four symmetries force a known table

[Check the figures](../../python/fourfold_counts.py) · [Seven sets of results](../../data/fourfold-counts.json.xz) · [Checking package](../../downloads/fourfold-counts.zip)

Take all 5,040 rows of Erin Triples in one or more round blocks,
using only plains and bobs. At the 840 six starts count each
ordered front four. If **four or more** changes of bell names
preserve these counts, the counts belong to one of the
[34 known tables](../overview/count-patterns.md).

This is a computational result. It puts no symmetry requirement on
the actual starts or the calling. The identity counts as a symmetry.
An odd change of bell names includes reading backwards, so the
front four `abcd` becomes `badc` before renaming.

None of those tables [can give a single round block](../block-parity/heptagon.md#proof-for-all-known-count-patterns).
Thus a bobs-only peal could have **at most three symmetries of the
counts**. If we only mark the front fours occurring an odd number
of times, the [corresponding bound for the marks](orbit-sections.md)
remains four.

## Why there are seven tests

[Five or more symmetries](orbit-sections.md) already force a known
table, even for the marks. This leaves a group of order four. Such
a group either consists of powers of a permutation of order four
or has three nonidentity elements, each of order two. In the
latter case any two of the three commute and generate the group.

Among permutations of the seven bells there are 420 cyclic
subgroups of order four and 875 of the second sort, the Klein
four-groups. The checker generates all 1,295 and verifies that
renaming the bells puts each into exactly one of the seven classes
below. In particular we have included the groups involving reversal.

Each string gives the new names of `1234567` in order. The two
generators in the fourth and last rows include the identity because
the other generator suffices.

| Generators | Joint orbits | Tables up to the remaining renamings | Labelled tables | Kinds | Cases closed |
|---|---:|---:|---:|---:|---:|
| `1235467 1234576` | 210 | 8 | 39 | 8 | 4,950 |
| `1325467 1234576` | 216 | 14 | 23 | 12 | 9,487 |
| `1324576 1235476` | 210 | 25 | 61 | 37 | 15,308 |
| `1235674 1234567` | 210 | 22 | 135 | 37 | 138,667 |
| `1236745 1235476` | 210 | 7 | 57 | 8 | 28,832 |
| `1326745 1235476` | 222 | 23 | 43 | 30 | 10,766 |
| `1325674 1234567` | 210 | 9 | 13 | 13 | 174,343 |

A joint is named by the front four. The remaining renamings are
those carrying the specified group to itself. The number of cases
closed is a property of the solver run. The same table can turn
up under more than one group.

Between them the seven searches found 47 of the 60 known kinds
and **32 of the 34 tables**. Only tables 11 and 14 are absent.
Each has a group of order 21, so neither can contain a subgroup
of order four. These are also the two tables on which the tails of
21 forced five-bob blocks [orient a Fano plane](../exact-parts/comparison-order.md#the-two-odd-values-of-the-leader-test).

## Where the results came from

Claude, working with Ian McCulloch, ran the seven complete searches
with the [`numfield` program](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/cubes/numfield.cpp)
from [Claude’s bells repository](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/cubes/README.md#symmetric-numbers).
The family allowed all the tables of local counts. The solver found
a table, exhausted its possibilities for the starts up to the usual
exchanges and symmetries, excluded the images of that table and
continued. The list of known kinds was used to identify answers.
The known tables were **not** excluded in advance in these seven runs.

The [saved results](../../data/fourfold-counts.json.xz) contain the
seven solver logs and all 145 sets of 840 starts output in the
runs. The file is XZ-compressed JSON. Each key gives the generators
joined by `+`. Each value contains the full text of the log and
then the text of the sets of starts, one set per line.

The independent check by Codex starts with [the 34 columns](../../data/first-four-counts.tsv).
It counts all their labelled images and predicts the orbits
fixed by each specified group. It compares the sizes of those
orbits, the orders of the stabilizers, the numbers of kinds per
orbit and the list of kinds with the solver log. It rings the
sixes for every saved answer and checks the joint matches and the
symmetry of the resulting counts. All seven logs end with the
search complete and zero new kinds.

The evidence for exhaustion is the completed solver runs. The
check does not re-run the searches or verify formal refutations.

## Reproduce the checks

From the repository root, or the unpacked checking package, use
Python 3.10 or later. The standard library suffices.

~~~sh
python3 -B python/fourfold_counts.py
~~~

To repeat a search independently, write a DIMACS file for a SAT
solver. Substitute any of the seven pairs in the table, with a `+`
between the generators. The example below uses the first group.

~~~sh
python3 -B python/fourfold_counts.py --group 1235467+1234576 --dimacs first.cnf
~~~

This second encoding has one bit for each possible start and one
for each possible plain or bob. For every back four, select exactly
one start. At every selected start, select exactly one incoming
and one outgoing call. Select neither at a start left out. Thus
the selected sixes form round blocks.

For each orbit of joints, three further bits record whether a
count is at least 1, 2 or 3. Use the same bits for every joint in
the orbit. Tie them to the actual number of selected starts
there. One clause per known labelled table rules out that exact
list of counts. The resulting question asks whether there is
**any other table**. There is no choice of starting row fixed in
advance and no need to try part ends.

With `--include-known` the last exclusions are omitted. The
optional control below, using `python-sat` with CaDiCaL 1.9.5,
puts the starts of each of the 145 examples into both versions.
Every one is accepted with the known tables allowed and rejected
when they are excluded.

~~~sh
python3 -B python/fourfold_counts.py --controls
~~~
