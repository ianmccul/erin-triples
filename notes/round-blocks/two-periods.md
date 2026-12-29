# Two round blocks with repeated parts

Suppose two true bobs-only round blocks together use every row of
Erin Triples exactly once. Let $d>1$ be a number of identical parts
in **each** block. The lengths, words and part ends may differ.

* **Only two and five are possible.**
* For two equal lengths, only **two** is possible. A [210-letter
  word and its reverse](reverse-halves.md#four-quarters-from-210-letters)
  give an example, each word used twice.
* There are exactly **four** five-part designs, up to relabelling
  and reversal. All have unequal lengths. Even if only one block is
  known to be in five parts, the other can have no nontrivial repeat
  count except five.

The two circuits close separately. These results impose no periodicity
on a hypothetical one-block peal. Without assuming repetitions there
is still a [bound on symmetries of the two sets of rows](block-partition.md).

## The four five-part pairs

[Here are the words and part ends](../../callings/five-part-pairs.txt). For each
block ring its own word **five times**, always using ordinary sixes.
The two starts are independent. A letter `P` stands for
`3.1.3.1.3.7`, a `B` for `3.1.3.1.3.5`.

| Pair | Shorter block | Longer block | Calls per part | Bobs | Total bobs |
| --- | ---: | ---: | --- | --- | ---: |
| A | 780 | 4,260 | 26 and 142 | 55 + 395 | 450 |
| B | 1,260 | 3,780 | 42 and 126 | 120 + 345 | 465 |
| C | 1,290 | 3,750 | 43 and 125 | 130 + 290 | 420 |
| D | 1,290 | 3,750 | 43 and 125 | 130 + 290 | 420 |

C and D use the very same 1,290. Their long blocks give two
inequivalent ways to use the remaining rows. The [row census](row-partitions.md#counting-the-divisions)
identifies the three divisions A, B and C/D as precisely the ones with
five symmetries preserving both sides in the 34 known patterns.

## Joining three quarters

Start with the 480-bob plan E in [four 1,260s](four-quarters.md#the-two-callings).
Leave the first quarter intact. Change these three bobs to plains.
Count the sixes separately from one in each quarter.

| Quarter | Six | Start | Old next start | New next start |
| ---: | ---: | --- | --- | --- |
| 2 | 107 | `2715463` | `1247563` | `1247356` |
| 3 | 196 | `2716435` | `1247635` | `1247563` |
| 4 | 44 | `2713456` | `1247356` | `1247635` |

The destinations move cyclically. Starting in quarter 2, we enter 4,
then 3, then come back into 2. This gives **a single 3,780 with
357 bobs**. Every six keeps its starting row. Any one of the following
five joints works. In fact **any nonempty subset** of the five works.

~~~text
1247   2614   4176   6721   7462
~~~

At a selected joint replace the three bobs giving that prefix by
plains. Each joint saves three bobs. All five together give the
345-bob long block of pair B, with the five-part symmetry restored.

Here is why the switches do not undo each other. The five joints form
one orbit under the five-cycle. Each switch therefore transfers us to
the next quarter in the same cycle of three. Along each quarter the
joints come 42 sixes apart, in the cyclic order given by the part end
of that quarter. The four part ends are the four distinct nonzero
powers of the five-cycle. Any three contain two inverse powers.

Keep just the marks where the switches are made. Following a quarter
from mark to next mark gives a cyclic permutation of these marks.
On the two opposite quarters these permutations are inverses, even
after deleting unselected marks. Returning to the first quarter after
three switches composes the three permutations once each. Choose the
starting quarter so the inverse pair is consecutive. They cancel,
leaving a single cycle on the marks. Every remaining arc of all three
quarters lies on the route. This proves the join, including the
one-mark case.

The [checker](../../python/five_part_pairs.py) tries all 32 settings for each of
the four choices of untouched quarter. The zero setting leaves three
circuits. The other 31 make one. Parity prevents joining the last
two blocks by further [Q-set switches](../overview/two-blocks.md#what-stops-the-join).

## Why only these numbers of parts?

Read the blocks in the direction giving even six starts. If necessary,
reverse one whole block, beginning at the last internal row of a six.
This preserves its rows and number of parts. Each word of one part
gives an even relabelling of order exactly $d$. An earlier return would
repeat a row. Element orders in $A_7$ are 1 through 7. Six parts
imply three by taking pairs of consecutive parts.

Let $K\le A_7$ be the group preserving the **set of rows** of the first
block. It also preserves the complement. Thus the two cyclic part-end
groups lie in the same $K$, even when the starts or calls of the two
blocks have different symmetries.

### Five and seven

The [row-set lemma](suffix-symmetry.md#five-and-seven-parts) proves
that when one block is in $p$ parts for $p=5$ or 7, $K$ is precisely
its cyclic group of order $p$. Thus any part end of the other block
belongs to the very same group, without changing either block.

In fact when both are in $p$ parts their two part ends are inverses.
Use the front-four mean increment of the lemma, numbering the moving
bells so the first part end adds one. Over a complete set of orbits
the sum of the increments is zero. Exchanging positions four and five
of the suffix data interchanges the two front sets and negates the
increment, and this exchange commutes with the part end. The sum for
the second block must therefore be $-1$.

### Four

Here and for three parts there is a useful extra freedom. **Relabel
only the second block** by an element of $K$. It still uses exactly
the required complementary rows, and its part-end group has been
conjugated. For the purpose of excluding a pair this is sufficient.

By conjugacy of Sylow subgroups in $K$, both cyclic groups of order
four can now be put in the same Sylow 2-subgroup of $K$. This lies
in a Sylow 2-subgroup of $A_7$. Such a group is dihedral of order
eight, for example the group generated by $(4567)(23)$ and
$(45)(67)$. It has only one cyclic subgroup of order four.
The two part-end groups can therefore be made identical.

### Checking the common cyclic groups

Use the [direct start-set enumeration](../exact-parts/start-symmetry.md#direct-test-of-a-group)
for a fixed cyclic group. On each solution every joint has a unique
routing except at complete Q-sets. At the latter make one choice
of plains or bobs per orbit of joints. A closed circuit in a partial
routing stays closed. If two have already closed while arcs remain
to be chosen, another circuit is inevitable. Keep the complete
routings having exactly two circuits.

| Order | Generator as images of `1234567` | Start sets | Symmetric routings | In two blocks |
| ---: | --- | ---: | ---: | ---: |
| 4 | `1325674` | 1,694 | 106,646 | 0 |
| 5 | `1245673` | 793 | 527,113 | 32 |
| 7 | `2345671` | 36 | 50 | 0 |

The last column even allows a group to permute the two circuits.
For five it must stabilize both, since its order is odd. Each of
the 32 answers therefore gives two blocks in five parts. The
normalizer in $S_7$ has order 40, from the five translations,
four nonzero multipliers and two permutations on the fixed bells.
An odd relabelling includes reversal of both blocks to restore even
starts. The four examples above each give eight distinct answers under
this normalizer, with no overlap. A relabelling between any two
standardized answers has to normalize the fixed group, by the
row-set lemma. This proves completeness and inequivalence.

### Three

For a common group generated by a single 3-cycle, the 24 suffixes
of the four fixed bells have no fixed start. For a common group
generated by a double 3-cycle, the [independent three-part
enumeration](../exact-parts/start-symmetry.md#the-three-part-case) gives **at least
16 blocks**, even without requiring symmetric calls.

If the two groups differ, apply the same conjugation argument as
for four parts. A Sylow 3-subgroup of $A_7$ is generated by two
disjoint 3-cycles $a,b$. Its four subgroups of order three are
generated by $a,b,ab,ab^{-1}$. Two distinct ones generate the whole
group of order nine. Interchanging the triples, inverting either
cycle and interchanging the two blocks leave just three cases.
If a relabelling is odd, read both blocks backwards as well.

Write S for a single cycle and D for a double. The two blocks each
use a union of orbits of suffixes under the group of order nine.
There are 16 orbits of size three and 88 of size nine. A bit at each
orbit assigns it to the first or second block. Only these **104 bits**
couple the two tests. The starts and calls on each side are required
to respect just that side's group of order three.

1. For each side, keep one vertex and two arc variables per orbit
   of even starting rows. There are 840 such orbits. A selected
   vertex means using that start. Its two arcs represent plain and bob.
2. At a suffix assigned to this side require one selected start.
   At all other suffixes require none. A suffix fixed by this side's
   part end cannot be used here, since the start would have to be fixed.
3. At every start, set the incoming sum and outgoing sum both equal
   to the vertex, as integer equations. The additional clauses just
   record that selected predecessors and successors must exist for
   one and two steps. Both sides must be nonempty.
4. Forbid a circuit of seven plains or five bobs. A side is a single
   circuit of length divisible by three in sixes. Neither of these
   circuits could be the whole side.

There is no need to require connectedness any further. Even the
relaxed equations are inconsistent.

| Case | Part-end generators | Variables | Clauses | Result |
| --- | --- | ---: | ---: | --- |
| SS | $(234)$, $(567)$ | 5,144 | 32,514 | UNSAT |
| SD | $(234)$, $(234)(567)$ | 5,144 | 32,522 | UNSAT |
| DD | $(123)(456)$, $(123)(465)$ | 5,144 | 32,530 | UNSAT |

[The program](../../python/two_periods.py) also constructs the full graph directly
from the place notation, identifies the variables in each orbit and
checks equality of the two clause lists with multiplicities.

## Reproduction

The example check and the clause comparison use standard Python
3.10 or later. Solving the last three cases uses `python-sat`
`1.9.dev27`. Keep assertions enabled.

~~~sh
python3 -B python/five_part_pairs.py
python3 -B python/reverse_examples.py
python3 -B python/two_periods.py --check-only
python3 -B python/two_periods.py --solver kissat404
python3 -B python/two_periods.py --solver cadical195
g++ -std=c++20 -O3 -march=native cpp/start_symmetry.cpp -o /tmp/erin-starts
python3 -B python/five_part_pairs.py --solver /tmp/erin-starts
~~~

The separate calculation for a common double 3-cycle is described in
[the symmetry census](../exact-parts/start-symmetry.md).
