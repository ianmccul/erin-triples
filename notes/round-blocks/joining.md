# Why the last join can fail

[Printable version with diagrams](../../pdf/joining.pdf) ·
[The forward symmetries in Lean](../../lean/joins/README.md) ·
[Reversal in Lean](../../lean/mirrors/README.md) ·
[Verification record](../../data/joining-checks.txt)

Suppose we have every one of the 5,040 rows, in several true round
blocks of Erin Triples. Can we change the calls and make a single
round block?

**If there are two blocks to begin with, changing calls alone cannot
join them.** We have to change at least one of the chosen starting
rows of the sixes. In fact we have to [change at least four](four-starts.md).

There is a second obstruction. Suppose simply that some nonidentity
renaming of the bells takes the **set of six starts** to itself.
The corresponding calls may differ. A single bobs-only 5,040 is
still impossible. We can allow odd renamings with reversal too.

Throughout we use even six starts. Six consecutive changes preserve
row parity. We can reverse an individual block with odd starts,
beginning at the other end of a six, to make its starts even.

## How much three changed calls can do

Take [pair B](../../callings/five-part-pairs.txt) of the five-part arrangements.
The blocks are a 1,260 from rounds and a 3,780 from `5326417`.
At three points the next six starts with `1426`.

| Original block | Six number | Start before the call | As rung, bob | Substitute plain |
| --- | ---: | --- | --- | --- |
| 1,260 | 107 | `4615273` | `1426573` | `1426357` |
| 3,780 | 615 | `4613257` | `1426357` | `1426735` |
| 3,780 | 583 | `4617235` | `1426735` | `1426573` |

The first new plain takes us into the long block. Another takes
us back. The piece of the long block from six 584 through six 615
is left on its own. That is 32 sixes, or 192 changes. We have made
a 4,848 and a 192. Every row is still there.

We can carry on. In each line change the calls of all three sixes
leading to the specified first four. Keep all the changes already
made in previous lines.

| Action | Two round blocks | Bobs in those blocks |
| --- | --- | --- |
| Original | 1,260 and 3,780 | 120 and 345 |
| `1426` to plains | 192 and 4,848 | 20 and 442 |
| `2614` to bobs | 696 and 4,344 | 68 and 397 |
| `7146` to plains | 1,260 and 3,780 | 117 and 345 |
| `1247` to bobs | **2,520 and 2,520** | 231 and 234 |

The last two blocks start at `1236745` and `1234567` respectively.
[The checker](../../python/joint_walk.py) rings out every line of this table.
It can also print the two half-peals in full.

## Why one block is impossible here

Write an arrow from each six start to the next one. At a start
$abcdefg$ the next start is $caebgdf$ with a plain and $caebdfg$
with a bob. Group arrows according to the four letters $caeb$.
Call each such place a joint. The three possible sources each have
two possible targets. The three excluded pairings are all different.

With the starts specified we know which sources and targets are
present. The empty joint has nothing to do. With one or two pairs
there is at most one way of matching them. With all three pairs
there are just two, all plain or all bob. This is a complete Q-set.

Switching one complete Q-set cycles three destinations. It has
exactly the effect of two successive swaps of destinations. A swap
joins two circuits or splits one in two. The two swaps together
change the number of blocks by $-2,0$ or $2$. **Its parity cannot
change.** The intermediate swaps are a counting argument and need
not themselves be possible calls.

Pair B has 20 complete Q-sets. The 1,048,576 choices give 83,308
settings with two blocks, in 36 different pairs of lengths. There
are 260 equal pairs. The fewest switches needed from the original
to make the blocks equal is four, and ten choices of four work.
All these figures concern this one choice of starts.

## Claude's two-bell comparison when the calls can differ

Suppose a nonidentity renaming $g$ of order two preserves the
starts. Pick two bells $X,Y$ exchanged by $g$. We will first find
one possible set of calls **having** the symmetry. By the preceding
argument it suffices to count the blocks modulo two for that choice.

Use Claude's rule to decide which of $X,Y$ wins at a row. Compare
their places in the order

$$
               3,\quad 1,\quad 2,\quad 4,\quad 5,\quad 6,\quad 7 .
$$

The later place wins, except that fifths beats sevenths. The back
three thus form a cycle. A plain or a bob from the same start
gives the same winner at the next start. The alternative just
cycles the last three places.

1. Keep every arrow for which $X$ wins at the **destination**.
   Add the images of those arrows under $g$.
2. Every destination occurs once. Indeed $g$ interchanges winners.
   Every source occurs once too. Of $r,gr$ just one supplied a kept
   arrow since the winner at the destination is independent of the
   call. Thus these are legitimate calls, now paired by $g$.
3. Put the 840 starts in 420 pairs $r,gr$, writing the $X$-winner
   first. Following the new arrows permutes whole pairs and may
   reverse their internal order. Exchanging two whole pairs costs
   two swaps, so only the internal reversals count for the sign.
4. An internal reversal occurs precisely when the comparison
   changes. The list of positions where that happens is the same
   in both members of each pair.

| Places occupied by $X,Y$ at the start | Sixes where the comparison changes |
| --- | ---: |
| One of the front three and fifths | $2\cdot5\cdot4\cdot3=120$ |
| Fourths and fifths, fourths and sevenths, or fifths and sevenths | $3\cdot2\cdot5\cdot4=120$ |

These positions follow by applying the bob to the seven places.
For the counts use the 840 ordered last fours, each of which
occurs once. The 240 changes give 120 internal reversals, an even
number. A permutation on 840 starts with $k$ cycles has sign
$(-1)^{840-k}$. Thus $k$ is even. The original calls give even
$k$ too.

This covers every renaming of even order acting forwards, since
one of its powers has order two. The same argument works for
unequal blocks of any sizes. [The Lean proof](../../lean/joins/Exchange.lean)
uses just the usual Lean axioms.

## What about odd order?

Take a power of prime order. On seven bells this leaves 3, 5
or 7. A single 3-cycle already fails at a six with those three
bells in front. It would require all three rotations of the
front, where exactly one is allowed. That leaves these three
possibilities, up to naming.

For each feasible set of starts form a graph with **all arrows
that can occur in a legal matching**. At a complete Q-set include
both choices. If the graph falls into several pieces no calling
can make a peal. If it is connected the parity condition still
has to hold.

| Renaming | Sets of starts | Odd block count | Connected | Both |
| --- | ---: | ---: | ---: | ---: |
| $(123)(456)$ | 90,816 | 108 | 1,632 | 0 |
| $(34567)$ | 793 | 0 | 102 | 0 |
| $(1234567)$ | 36 | 2 | 0 | 0 |

The figures are for the specified relabellings with the bells
labelled. Each start set counts once. In particular all 840 sixes
can be connected in 102 of the fivefold examples, including the
one at the beginning. None can be rung in one circuit.

The [Lean proof](../../lean/joins/README.md) uses a different last test.
It verifies a legal matching of even sign or a forced short block.
At order three the short block is a 30 of bobs. At orders five
and seven the test looks for a plain course of 42. This also
explains why the argument is consistent with the existence of
odd covers.

## If we read the ringing backwards

With all starts even, a reversal has to be accompanied by an odd
renaming. A power has order two. If that power acts forwards, the
comparison already deals with it. Otherwise there are one or
three pairs of bells interchanged.

Write $R(abcdefg)=g(acbedgf)$. The row in parentheses is reached
after the five internal changes of a six. A legal arrow $a\to b$
becomes a legal arrow $Rb\to Ra$, with the same type of call.
A joint $abcd$ becomes $g(badc)$.

For a single interchange no joint is fixed and no start is fixed.
Take one joint from each pair of joints. Copy its matching
backwards to its partner using $R$. This gives a symmetric choice
of calls. Write $f$ for the resulting successor. Both $R$ and
$Rf$ are involutions without fixed starts. A fixed point of $Rf$
would be an arrow taken to itself and would require a fixed joint.
Each involution therefore consists of 420 transpositions. Their
product $f$ has even sign. Once again the parity rule lets the
calls vary freely.

For three interchanges the argument needs more care. There are
24 fixed starts and there can be fixed arrows. Here is the
[direct count and an example](mirror-blocks.md). Even freeing the
calls, **at least 20 blocks** are needed. A [separate check in
Lean](../../lean/mirrors/README.md) addresses the parity question.

Thus any bobs-only 5,040 would have to lose **every** symmetry
of its chosen starts, including reversal. This leaves the
unrestricted existence question open.

## Checking the figures

From the project directory use Python 3.10 or later with assertions
enabled and a C++20 compiler.

~~~sh
python3 -B python/joint_walk.py --all --show
g++ -std=c++20 -O3 -march=native cpp/start_symmetry.cpp -o /tmp/erin-arrows
python3 -B python/join_starts.py /tmp/erin-arrows
~~~

The first program cuts at the 60 sources with a choice. It follows
each forced path as far as the next cut, retaining its length. This
gives a small permutation for each of the $2^{20}$ settings. The
second program checks both parity and reachability on the actual
840 starts. Use `--quick` for orders five and seven only. At order
three it uses the small [catalogue](../../lean/three/README.md), whose
completeness is checked separately.
