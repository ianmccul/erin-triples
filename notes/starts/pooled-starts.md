# How much freedom do the new designs give?

Take either of [the two new designs](../5002/other-designs.md). Allow every
possible ordinary six start at either table, under every change of
names or reversal aligning their corrected counts. Lift **all**
restrictions on how those starts are used together. Choose a fresh
short group, any of the 184 lists of omissions and any calls.

**Only A, B and their reverses are possible with those starts.**
This remains true even if we allow any number of separate blocks.
In particular, mixing the two cannot give a single round 5,002.

Even if we also use the collections of starts from the **34 full
patterns**, each enlarged by all earlier short examples with the
same corrected counts, the same test on **any two collections**
leaves [Weeks's design](../5002/design-pairs.md) or its reverse as the
only possibility for a single round 5,002.

## Collecting the starts

An ordinary six has a four-bell suffix and three possible starting
rows. Work round the block in the direction of `3.1.3.1.3` and
then a decision. Fix the starting row of the short group at rounds
for counting purposes. Read the first four bells of each starting
row. Every 5,002 in [the earlier sample](../other-designs/near-mixtures.md) and
both new examples admit the [same type of correction](../other-designs/near-distance.md).
Add one to each of six specified entries. The resulting 840 counts
satisfy the equations for a full cover.

Bring A and B to their common corrected table. All 24 symmetries
of the table can be used to place the ordinary starts. Omit the
original short start. For safety we include all alternatives still
allowed by the local matching tests in [the checker](../../python/other_designs.py).
Any start in a solution at the given counts survives. This gives
the following freedom.

| Number of available starts at a suffix | Suffixes | Starts |
| ---: | ---: | ---: |
| 1 | 648 | 648 |
| 2 | 168 | 336 |
| 3 | 24 | 72 |
| **Total** | **840** | **1,056** |

The corrected counts even have a *balanced* selection of 840
starts within these 1,056. That means equal numbers entering
and leaving every joint. The [eight-corner test](../5002/other-designs.md)
shows that no such selection can be matched legally all the way round.

## Testing for other short covers

There are 2,520 places for a new short start in this labelling.
Try all 184 omission lists at each. The [price test](../5002/design-pairs.md#a-short-way-to-reject-many-choices-of-omissions)
uses only the balanced selection above to make the sum of the
prices vanish. It works even when that selection cannot be rung.
Of the 463,680 tests, 1,056 pass the price check and 432 survive
the initial propagation. Even using every possible arrow still
available in each case, none can reach all 834 groups from the
short start.

Now omit the reachability check. In each remaining trial branch
on the starting row of an ordinary six. Stop when the counts of
all 840 joints are fixed. This gives 421 leaves and 26 different
proposed tables after returning the short start to rounds.

* Four are A, B and their reverses. The explicit callings prove
  they work. They need at least 32 or 30 blocks.
* Test the other 22 again at fixed counts, allowing **all** starts
  and calls. At each cyclic front triple list the possible rotations
  realizing its prescribed entrance and exit counts. Only a joint
  with one arrow can forbid a pairing. Remove choices with no
  compatible neighbour. If incompatible pairs remain, try each
  possible choice at one of their ends and repeat. All 22 fail.

## Including the 60 full families

The [60 full families](mixing-starts.md) have 34 count patterns,
allowing relabelling and reversal. Use a separate collection of
available starts for each pattern. Put **all** the families with
that pattern into the same collection in every alignment giving
the specified counts. Also include ordinary starts as above from
each of the 156 earlier short tables, using the corrected counts
to choose the collection and all matching alignments. Add the
collection for A and B as number 35.

The 35 collections range from 840 to 1,113 starts. Twenty-three
receive starts from short tables, including the new collection.
For fifteen of the original 34 the short tables add possibilities
beyond the full families. When checking a new short cover,
the short start is again free and the calls can be chosen afresh.

One collection alone gives **exactly the 160 tables** in the
expanded sample, including reversals, when several blocks are
allowed. The first 34 collections give 131 before adjoining
their reverses. All are in the original sample. The 35th gives
the four above.

For a full 5,040, choose starts independently from **any two**
of these collections, including any two alignments of the same
one. The 630 pairs give 10,494 alignments up to the symmetries
of the two sets of available rows. Every feasible count table
still has one of the original 34 patterns. This step allows
separate blocks. None of those patterns can give a
[peal](../block-parity/local-sign.md#what-the-census-check-establishes).

## Could two collections together give a different round 5,002?

Allow the 833 ordinary sixes to start in either collection,
independently at every suffix. Test all 10,494 alignments, in each
case giving the short group any of 2,520 positions and trying
all 184 possible lists of omissions. For example, it is fine to
borrow starts from A and B for some of the sixes and use starts
from several full families with the same count pattern for the rest.

| Stage | Number |
| --- | ---: |
| Positions of the short group, counting all alignments | 26,444,880 |
| Tests with proposed omissions | 4,865,857,920 |
| Pass the price check | 595,919,297 |
| Survive initial propagation | 9,295,939 |
| Search nodes, including the surviving roots | 75,188,500 |
| Unresolved leaves | 0 |

We can close a branch as soon as the counts are fixed to those
of a table already checked. Outside that sample we can also close
it whenever the available arrows cannot reach every remaining
six from the short group. The result for two collections concerns
a **single** block. This test would miss a new design that
necessarily splits. Within the sample, the
[original calculation](../other-designs/near-mixtures.md#from-counts-to-blocks) and
[the new minima](../5002/other-designs.md) leave only Weeks in either
direction. Thus a new round 5,002 would have to include an ordinary
six start outside each pair of collections, in every alignment.

## How the calculation is checked

Use [the data file specified in the README](../../README.md#reproduction).
Compile the programs with assertions. The full search uses the
[full-cover test](mixing-starts.md) and the short search uses
[the two-family test](../5002/design-pairs.md). The local matching
conditions may force more from the initial restrictions alone.
Recheck every unsettled joint after installing the short group
and omissions, even when that joint is untouched by those changes.

The program tests individual collections separately. When testing
pairs it can therefore stop whenever the remaining ordinary starts
all lie in just one of the two collections. At 5,040 the 8,301
labelled tables from full covers and the 210 impossible tables
from A and B close a branch. At 5,002 the analogous check uses the
160 tables. The pass with `ERIN_COVERS` omits both this stopping
rule and the connectivity test.

~~~sh
python3 -B python/pooled_starts.py "$data" --input collections.in
g++ -O3 -march=native -std=c++20 -DERIN_POOLED cpp/mix_starts.cpp -o full
g++ -O3 -march=native -std=c++20 -DERIN_POOLED cpp/design_pairs.cpp -o short
g++ -O3 -march=native -std=c++20 -DERIN_POOLED -DERIN_COVERS cpp/design_pairs.cpp -o covers
./covers individual {1..35} <collections.in >tables.txt
./full individual 1 35 <collections.in >one.full
./full full 1 35 <collections.in >two.full
./short individual {1..35} <collections.in >one.short
./short 0 630 <collections.in >two.short
python3 -B python/pooled_starts.py "$data" --tables tables.txt --full one.full two.full --short one.short two.short
~~~

The SHA-256 of `collections.in` is
`2d15a1b52aa0073e9faf1be639d047f3bca0bad815549940d2ce7f7d088e004e`.
[The Python program](../../python/pooled_starts.py) checks the alignment counts
independently using the fixed points of each pair of symmetries.
It also checks all the proposed tables from the run without
connectivity. Repeated leaves can have the same table.
