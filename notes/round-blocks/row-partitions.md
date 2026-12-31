# Which rows belong to each half?

The [1,809 known pairs of 2,520s](../overview/two-blocks.md#how-many-pairs-are-there)
use only **787 divisions of the rows**, up to relabelling. For 362
of the divisions there is just one way to ring each half. At the
other extreme [one division gives six choices for each half](../../callings/six-halves.txt).

A stronger test asks whether a peal could use one of these divisions.
Allow it to use **completely different starts and calls**, and even to
go back and forth between the halves. For every one of the 787 divisions
a peal would have to enter **each side at least seven times**.
[Here is the test](#how-many-times-must-a-peal-cross).

For [unequal blocks](#unequal-blocks) there are two different results.
On the **67,690 known divisions with at least 720 changes on each
side**, ringing the sides separately gives exactly **425,401
inequivalent pairs**. Even choosing different starts cannot change
either side's joint counts. On the 67,563 divisions with at least
**882 changes** on each side we can also say that a peal would
have to enter each side at least twice.

The list of divisions comes from the 34 known patterns of joint counts.
The new tests on each given division have no such restriction. There
may be further divisions. The question of a single 5,040 remains open.

If we allow **38 missing rows**, [781 divisions](../5002/join-limits.md)
into halves can give a single 5,002 with one continuous stretch per
side. The remaining six stop at 4,994 under that rule.

## An open extent with two splits

[This calling](../../callings/open-5039-406.txt) rings 5,039 changes from rounds,
with 406 bobs. It reaches `1234756` at halfway, `1234675` at 4,848,
and stops at `2143765`. The 5,040 rows including the start are all
different. The two possible last changes explain the two splits.

| Six | Start | Before the call | Plain | Bob | In the open calling |
| ---: | --- | --- | --- | --- | --- |
| 420 | `2415367` | `2143576` | `1234756` | `1234567` | Plain |
| 808 | `2416375` | `2143657` | `1234567` | `1234675` | Bob |
| 840 | `2417356` | `2143765` | `1234675` | `1234756` | Stop |

* Make all three **bobs**. Six 420 brings up rounds, and six 840
  returns to the start of six 421. The blocks have **2,520 changes
  each**, with **183 and 225 bobs**.
* Make all three **plains**. Six 808 brings up rounds, and six 840
  returns to the start of six 809. The blocks now have **4,848 and
  192 changes**, with **385 and 20 bobs**.

Both are genuine pairs of separate round blocks. Every six keeps its
start. The 192 calls `PBBBBPBPBPBBBBPP` twice. This is a rotation by
nine letters of the word for the 192 in the [391-bob open extent](../overview/open-extent.md#another-5039-with-33-fewer-bobs).

### The minimum at halfway

Suppose an open 5,039 from rounds finishes at `2143765`, and the
first 2,520 rows, counting rounds, are the rows of a possible round
block. Give the seven positions weights `3 2 4 1 0 0 0`. Their
[changes](../overview/open-extent.md#recovering-the-first-four-bells) depend only
on the suffix of each six. All the weight changes on this half must
sum to zero for each bell, since the rows can be rung as a round
block. Its 2,520th change therefore leaves the first four places as
`1234`. This step cannot give rounds, so it gives one of the two
other even rows with that prefix.

Close the open list formally by the forbidden exchange $F$ back to
rounds. Interchange the destinations of the halfway and closing steps.
This replaces $F$ and one ordinary step by two ordinary steps. Indeed,
at a joint the three possible maps of the back three are the three
cyclic shifts. Swapping the targets of two distinct sources using
different shifts gives two copies of the remaining shift. There are
now two ordinary closed circuits. Conversely, starting with two such
circuits, the interchange works precisely when the two cut calls are
alike. If they differ, both new links are forbidden.

We can therefore count every such open word for the 787 divisions
by taking every pair of closed circuits on them and trying every cut
at a common joint. There is **one** prescribed halfway cut in an open
word. Even at a full joint the other possible cut would have a
different length. This explains a difference from the [count for
arbitrary cuts](../overview/open-extent.md#counting-the-words).

| Result on the 787 divisions | Number |
| --- | ---: |
| Labelled closed pairs | 8,835,120 |
| Least total bobs in a closed pair | 408 |
| Inequivalent closed pairs at 408 | 3 |
| Open words from rounds | 361,218 |
| Least bobs in an open word | 406 |
| Words at 406, counting both directions | 312 |

The three cheapest closed pairs all have 183 and 225 bobs. The
halves of the 406s therefore cost 182 and 224, with a plain at
halfway and the closing bob omitted. Among the 312 words, 240 have
only this split. Of the others, 36 can also be split after 192
changes and 36 after 4,848. The example above is the unique one
with only 39 distinct lines when arranged in lines of fourteen
sixes, the last line ending with a gap.

For this count multiply the number of choices on a fixed partition by
the number of its labellings. Divide the path count by 2,520 to start
each word at rounds. A path with its initial row specified determines
every six start, both halves and both original calls. The use of
reversal in transporting partitions preserves the halfway cut.

## Six choices on each side

Choose **any** of [the six 420-letter words](../../callings/six-halves.txt) to ring
from rounds. Independently choose any of them to ring **in reverse
letter order** from `1536472`. Use ordinary Erin sixes throughout.
All 36 pairs cover the extent. Two words have 213 bobs, two have 216,
and two have 219.

The words all have the same set of 420 starts. Only four complete
joints can change. Read the following choices on arrival at prefixes
`2513`, `3265`, `5216` and `6532` respectively, in the first half.
Apply the same call to all three sources of each joint. Changing a
joint changes the order of the sixes, which is why we supply the
resulting words too.

| Bobs | Four choices |
| ---: | --- |
| 213 | `PPPB` or `PBPP` |
| 216 | `BPPB` or `PBBP` |
| 219 | `PBBB` or `BBPB` |

The odd relabelling `1354627` takes the rows of either half to
the other. The row after the first five changes from rounds is
`1325476`, whose image is `1536472`. This accounts for the direction
and start of the second block. The [example checker](../../python/six_halves.py)
rings all the words in both directions and verifies all 36 pairings.
Up to relabelling there are nine pairs on this division.

## Recovering the callings from the rows

A six consists of six rows. Its three even rows have the same ordered
last four bells, called the suffix. They are the three possible starts.
Take one side of a proposed division and, independently, its complement.

1. Give each used suffix the three possible start patterns $100,010,001$.
   At every other suffix put $000$.
2. A joint has three possible sources and their three plain targets.
   Its name is the common four-bell prefix of the targets. List the
   [17 possible selections](../block-parity/local-sign.md#the-short-proof-of-locality)
   admitting a matching. Each start bit occurs at its suffix and at
   two joints.
3. Whenever all the patterns at one of these places agree on a bit,
   delete the conflicting patterns at its other occurrences. Repeat.

For **every one of the 1,574 sides**, these deletions alone fix the
number of starts at every joint. This works even if a side may consist
of many circuits. The number of suffixes still admitting two start
choices is always 0, 4, 8 or 12. Try the surviving choices and, at
each full joint, choose all plains or all bobs. Retain a routing for a
2,520 exactly when it has one circuit.

| Sixes still undecided | Sides | Independent binary choices of starts |
| ---: | ---: | ---: |
| 0 | 959 | 0 |
| 4 | 572 | 1 |
| 8 | 39 | 2 |
| 12 | 4 | 3 |

The 14,736 routings before the circuit test include all choices on
each of the 1,574 sides separately. After the test 1,425 sides admit
only one set of starts, 142 admit two, six admit three and one admits
four. This leaves 660 divisions with the starts forced on both sides.
The calls can still vary. On one fixed labelling of each of the 787
divisions, there are 1,938 pairs of callings, reducing to 1,809 under
symmetry. The number of pairs on **each** fixed division agrees with
the independent [census below](#counting-the-divisions).

### How much does the rule against jumping matter?

Allow, for this test only, the forbidden exchange of places five and
seven across sixths, with the usual swaps in front. This gives the
third link $F(abcdefg)=caebfgd$. It is **not** an Erin call.
For a selection of starts it now suffices that numbers of sources and
targets at a joint agree. Try changing the vector of 840 counts for
a given side. The [integer search](../../python/half_jumps.py) imposes one start
per used suffix and these equalities only. It branches on individual
bits after exhausting the forced choices.

* On 1,565 of the 1,574 sides, even this relaxation forces all the counts.
* Each of the remaining nine sides has just one extra count vector.
  In all, there are 348 choices of starts at the extra vectors. Every
  choice requires at least 15 jumps at singletons.
* Just **one side of one division** admits a single circuit with
  new counts. It requires **at least 45 jumps**. The program prints
  a formal word attaining 45.

For a connectivity test join every selected source to every selected
target at its joint, and forget directions. The numbers of choices
with 1, 3, 4, 5 or 6 components are respectively 4, 40, 160, 136
and 8. Only the first four choices need further testing. Each has
one full joint. Try all six permutations there and start with the
ordinary matching at every double joint. Singletons are forced.

Each double can instead swap its two destinations, costing one or
two jumps. Make a graph whose vertices are the present circuits and
whose edges are those possible switches with those costs. Joining
everything requires a connected spanning set. Conversely any spanning
tree works, since each of its edges joins two circuits that are still
separate when the edge is taken. Thus a minimum spanning tree gives
the exact extra cost. Skip choices at the full joint that leave the
graph disconnected. The four minima, including the fixed costs, are
45, 47, 47 and 49.

## How many times must a peal cross?

Keep one of the divisions, colouring its sides A and B. Use an
arbitrary new bobs-only cover, allowing calls between sides. At
each joint $q$ calculate

$$
  b_q=\#\text{selected sources in A}-\#\text{selected targets in A}.
$$

This equals the number of A to B steps at the joint less the number
of B to A steps. Group the joints by the cyclic order $T$ of the
three rear bells in the targets. In the source `abcdefg` this order
is $[dfg]$, independent of which start we choose on the six. In a
target it is simply the cyclic order of the last three bells.

**For each $T$ the sum of the $b_q$ is zero.** The number of source
sixes in A at $T$ and the number of target sixes in A at $T$ depend
only on the rows of A. They are equal since A can be rung as a
separate round block. Call $T$ exceptional if any of its $b_q$ are
nonzero. Each exceptional $T$ therefore accounts for at least one
crossing each way. Crossings at different $T$ cannot be the same step.

Here is the [finite test](../../python/half_joins.py). Use one start bit for each
of the 2,520 even rows. Require one per suffix and a legal matching
at each joint. Use one flag for each of the 70 cyclic triples.
Unless its flag is set require $b_q=0$ at each of its twelve joints.
Bound the number of flags. Finally require at least one of the
840 **total** joint counts to differ from the vector supplied by
the two separate blocks.

With at most six flags the result is UNSAT on all 787 divisions.
The remaining possibility is the original total counts, which are
a labelling of pattern 6. [All settings at these counts](../overview/two-blocks.md#why-the-count-covers-all-34-patterns)
have at least two circuits. This proves the bound stated at the start.
It is a necessary condition on a peal. The calculation does not
produce a join with seven passages on either side.

## Unequal blocks

Suppose we have two round blocks, of any lengths, that together
use the extent. Could we rearrange their rows to get a peal that
rings first all of one block, then all of the other?

If so, start the peal at entry into A. As in the
[halfway argument](#the-minimum-at-halfway) add up the changes to
the weights `3 2 4 1 0 0 0` while ringing A. Those changes depend
only on the suffixes. Their sum is zero because the old A was a
round block. The start of B must therefore have the same ordered
first four bells as the start of A. Both crossings occur at the
**same joint**. They cancel, giving $b_q=0$ there and everywhere
else. This necessary condition allows many more complicated
interchanges too.

For each known division, try three tests. The answers below concern
**joint counts**. Different starts or calls can still give those
counts.

* Ring just the shorter side, allowing any number of circuits.
  Are its counts forced? **Yes for all 67,743 divisions.**
* Do the same for the longer side. Are its counts forced?
  **Yes for all 67,690 with shorter length at least 720.**
* Ring the whole extent allowing any steps between the sides, subject
  only to $b_q=0$ at every joint. Is the **sum** of the counts
  forced? **Yes for all 67,563 with shorter length at least 882.**

The first two tests make the census exact for the given divisions
down to 720. There are 288 different splits by length, 340,686,864
labelled divisions and 2,143,510,992 labelled pairs. Up to relabelling
and reversal, [420,791 of the 425,401 pairs can give a 5,002](../5002/join-limits.md#fix-the-rows-allow-any-calling-on-each-side).
Just 53 of the 67,743 divisions fall below this cut.

Ringing one side straight after the other is a different question.
From 882 upwards the third test forces the total counts of pattern 6,
so we still have at least two circuits. A peal using those rows would
have to leave and return to each side. These are limits of the
calculations. A shorter length need not give a counterexample.

For the first two tests use the same deletions as in
[recovering the callings](#recovering-the-callings-from-the-rows).
In the third use all suffixes and remove the joint patterns with
$b_q\ne 0$. If any counts remain undecided, try the surviving starts
one at a time. Delete a start if choosing it leads to a contradiction.
Repeat until there are no further deletions or all counts are forced.
Here are the numbers of **divisions** still needing examination
at or above the minimum for each test.

| Test | Minimum shorter length | After forced bits | After trial starts | Different counts possible |
| --- | ---: | ---: | ---: | ---: |
| Shorter | All | 0 | 0 | 0 |
| Longer | 720 | 1,979 | 440 | 0 |
| Whole with $b_q=0$ | 882 | 5,266 | 1,174 | 0 |

For the last column, start afresh on the remaining cases without
the deletions. Require each selected start to have one incoming and
one outgoing ordinary call and require some count to differ from
the original. In the third test impose equality of the numbers
of selected sources and targets in A at each joint. For each test
the original pair supplies a witness when the requirement of a
different count is dropped.

## Counting the divisions

Allow any relabelling, using [reversal for odd permutations](suffix-symmetry.md#the-set-of-rows-and-the-set-of-sixes)
when recording suffixes. Exchange of the two sides is immaterial.
A partition here records just the two sets of rows.

| Shorter and longer in changes | Divisions up to relabelling | Labelled divisions | Pairs of callings per fixed division |
| --- | ---: | ---: | ---: |
| 180 + 4,860 | 1 | 2,520 | 518,223 |
| 192 + 4,848 | 1 | 1,260 | 3,992,974 |
| 2,520 + 2,520 | 787 | 3,704,400 | 1 to 36 |
| All 312 splits | 67,743 | 340,930,044 | 1 to 3,992,974 |

Below a shorter length of 720 the calling counts here are restricted
to the known patterns. Exactly 21,765 divisions in the last line have
one pair of callings at the known counts. The largest group of relabellings fixing each set
of rows has order five. These three divisions are the ones in the
[five-part examples](two-periods.md#the-four-five-part-pairs). On fixed
rows, A admits one pair of callings, B admits 101 and C and D share
a division admitting 32. These counts allow arbitrary periods.

For the equal splits let $a$ be the order preserving each half and
$b$ the order also allowing interchanges.

| $a$ | $b$ | Divisions |
| ---: | ---: | ---: |
| 1 | 1 | 692 |
| 1 | 2 | 74 |
| 2 | 2 | 3 |
| 2 | 4 | 18 |

The [two-block enumeration](../overview/two-blocks.md#counting-kind-6) reduces
the 1,024 choices of starts of pattern 6 to 72 representatives.
For each, compress the paths to 60 positions. A position consists
of one full-joint source and every forced start leading up to it.
All its suffixes stay together. Enumerate the $2^{20}$ routings
of the full joints. When there are exactly two circuits, record
the mask of positions in the circuit missing position zero.
Accumulate the number of occurrences and the sum of the orders of
the stabilizers of the complete routings.

Expand each such mask to the actual 840 suffix bits. For an odd
relabelling replace `defg` by `edgf` before applying the permutation.
Use the smaller side, trying both at equality. For speed sort the
bells by their counts of co-occurrences with other bells in the two
pairs of places 45 and 67, ignoring order within each pair. Try every
permutation consistent with that sorting and compare all 840 bits.
Equivalence is decided by exact equality of the canonical bit sets.

Weight the counts at each start representative by its orbit size.
If the resulting total on a division is $z$, there are $252z$
labelled pairs there, since the count pattern has 252 labellings.
There are $5040/b$ labelled divisions in the orbit, giving
$zb/20$ callings per fixed division. The stabilizer-weighted sum
divided by 20 counts inequivalent callings. Summing over the
divisions recovers all [two-block totals](../overview/two-blocks.md#how-many-pairs-are-there).

## Reproduction

For the callings alone run the first two commands. For the census use
the [pinned file](../block-parity/local-sign.md#reproduce) as `$data`. The last two searches
use `python-sat` 1.9.dev27. Keep assertions enabled.

~~~sh
python3 -B python/six_halves.py
python3 -B python/open_5039.py --bobs 406
g++ -std=c++20 -O3 -march=native cpp/row_partitions.cpp -o /tmp/row-partitions
python3 -B python/row_partitions.py "$data" /tmp/row-partitions --save /tmp/partitions.txt
python3 -B python/half_choices.py "$data" /tmp/partitions.txt
python3 -B python/half_paths.py "$data" /tmp/partitions.txt
python3 -B python/half_jumps.py "$data" /tmp/partitions.txt
python3 -B python/half_joins.py "$data" /tmp/partitions.txt --limit 6
g++ -std=c++20 -O3 -march=native cpp/side_counts.cpp -o /tmp/sidec
python3 -B python/side_counts.py "$data" /tmp/partitions.txt --program /tmp/sidec --save /tmp/propagation.txt --propagation-only
python3 -B python/side_summary.py /tmp/partitions.txt /tmp/propagation.txt
~~~

The [summary checker](../../python/side_summary.py) takes the divisions
in their original order and checks the [solver results](../../data/side-counts.tsv)
against every case left after propagation. The index starts at zero.
The times are elapsed seconds per test. To repeat the longer solver
runs, use the following commands. The length arguments are in sixes.

~~~sh
python3 -B python/side_counts.py "$data" /tmp/partitions.txt --resume /tmp/propagation.txt --minimum 120 --modes 1
python3 -B python/side_counts.py "$data" /tmp/partitions.txt --resume /tmp/propagation.txt --minimum 147 --modes 2
~~~

The [census driver](../../python/row_partitions.py) supplies the data for the
[mask enumeration](../../cpp/row_partitions.cpp). The other checks are the
[closed circuits](../../python/half_choices.py), [open paths](../../python/half_paths.py),
[formal jumps](../../python/half_jumps.py) and [passages between sides](../../python/half_joins.py).
At each joint the passages test lists minimal partial selections
forcing a nonzero $b_q$ and checks the resulting clauses on all 17
legal patterns. Its `--alternate` option writes the two inequalities
for balance directly and uses a sequential counter in place of a
totalizer. Both encodings excluded all 787 cases at limit six.

The [test on unequal blocks](../../python/side_counts.py) uses
[forced bits and trial starts](../../cpp/side_counts.cpp) followed by a SAT
test. The runs above use the 17 local selections at each joint.
The alternative `--arcs` uses individual call variables. Where both
sides have at least 1,008 changes we also checked this alternative.
Both choices gave the same 71 and 847 exclusions there.
