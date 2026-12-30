# A hand proof of the bob counts

[Check the numbers](../../python/bob_clock.py) · [All 30 counts for the open extents](../../data/5039-twenty-counts.tsv) · [The 70 local counts](../block-parity/local-sign.md#the-short-proof-of-locality)

A bobs-only extent of Erin Triples or Stedman Triples has a multiple
of three bobs. The same is true if all the rows are divided between
several round blocks of whole sixes. On 28 June 2012
[Philip Saddleton proved this on ringing-theory](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2012-June/023774.html)
for **each of seventy groups of twelve sixes separately**, following
[a question about Erin from Robert Bennett](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2012-June/023760.html).
The grouping works even without a complete Q-set.

[Wren asked](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2026-December/027369.html) how to give the rows scores so a bob scores one more than a
plain and the gain at a plain depends only on the six. Here is a choice
that works. It also tells us where the extra bob must fall in a 5,039.
At 5,002 it gives a short proof of divisibility without classifying the
possible omissions.

[Counting both ends of a six](singles-mod3.md) gives a version with
ordinary singles, even if the six starts change parity. With exactly
two, the bell that stays in the same place tells us the remainder.

## The score Wren wanted

For three bells $xyz$, read them cyclically, starting with the smallest,
and number them 0, 1, 2 in that order. Let $s(xyz)$ be the number on
$x$. For example

$$
s(567)=0,\qquad s(675)=1,\qquad s(756)=2.
$$

Give a row the score of its last three bells. Read a six from just
after one calling position to just after the next.

| Start | Internal changes | Plain | Bob |
|---|---|---|---|
| `abcdefg` | `3.1.3.1.3` in Erin or slow Stedman | `caebgdf` | `caebdfg` |
| `abcdefg` | `1.3.1.3.1` in quick Stedman | `abecgdf` | `abecdfg` |
| `abcdefg` | `3.1.3` in the short group of 5,002 | `bceagdf` | `bceadfg` |

In every line the change in score, modulo three, is

$$
                s(dfg)-s(efg)-1+\mathbf{1}_{\rm bob}.
$$

Indeed, $gdf$ begins one place earlier than $dfg$ in the same cycle.
Only the back four of the start enter the calculation.

In an extent of whole sixes, use even starts. Reverse a block if
necessary, which preserves its calls since the five changes inside
each six read the same both ways. Each six supplies the three even
rows with its particular back four $defg$. So the 840 starts use
each ordered back four exactly once. In the sum of the formula,
interchanging $d$ and $e$ cancels the first two terms. The 840 copies
of $-1$ contribute zero. The score returns to its initial value in
each block, so the **total** number of bobs is zero modulo three.
An individual block need not have a multiple of three.

## Exactly where the extra bob is

For a true bobs-only 5,039 from rounds at a six boundary, counting
initial rounds among the distinct rows, add a trial plain. The 840
starts still use every back four once. The [finish argument](../overview/5039-finish.txt)
puts `1234` at the front of the trial row. Its score gives the bob
count $b$ of the 839 actual calls.

| $b$ modulo three | Row after 5,039 | After the trial plain | To come round |
|---:|---|---|---|
| 0 | `2143657` | `1234567` | Plain |
| 1 | `2143765` | `1234675` | Neither |
| 2 | `2143576` | `1234756` | Bob |

All 97,374,548 callings in the [known count](../pentagon/twenty-open.md) are in
the middle line. Proving this for every true bobs-only 5,039 would be
equivalent to ruling out a bobs-only 5,040.

Now group the starts by the bells in **places 4, 6 and 7**, in that
order. Consider the columns `567`, `675` and `756`. Each contains
four sixes, one for each possible bell in fifths. A bob sends the
column name unchanged to the last three places of the next start.
A plain sends the preceding rotation.

With a complete extent, each of those endings occurs four times.
If the bob counts are $x,y,z$, the arrivals ending `567` give
$x+4-y=4$, so $x=y$. The same argument gives $y=z$. This is
Saddleton's local argument, expressed at the starts of the sixes.

With a 5,039 stopping at `2143765` the missing arrival is rounds,
ending `567`. The last six starts at `2417356`, in column `756`.
Thus the first two arrival equations become

$$
                x+4-y=3,\qquad y+3-z=4 .
$$

Consequently **$y=x+1=z+1$**. The other 69 groups are unaffected.
For the four callings in [the table of letters](../../callings/erin-5039-callings.txt)
we get

| Bobs | `567` | `675` | `756` |
|---:|---:|---:|---:|
| 391 | 1 | 2 | 1 |
| 394 | 0 | 1 | 0 |
| 406 | 0 | 1 | 0 |
| 424 | 1 | 2 | 1 |

In the common bell names, [ten of Saddleton's groups](../../pdf/back-three.pdf)
give a further count. Within each of those ten the least of the
three tallies gives the number of fully bobbed Q-sets. This applies
to the known design of the 5,039 and to Weeks's 5,002s.

## An application to every round 5,002

This argument allows an unknown design and an unknown list of omissions.
The [end fragments of the block](../other-designs/near-extent.md#the-two-ends-of-the-block)
give 833 whole sixes and one short group with four rows. There are six
unused back fours. At each of the 834 calling positions we lose $d$ from the
front four and gain $e$, even at the short group.

Choose a bell $t$ absent from fourths on the six omitted labels. There
are seven bells and only six labels. The total losses and gains of
each bell at the front agree around the block. The same is true of the
complete set of labels, so $t$ is absent from fifths on the omitted
labels too. It therefore occurs 120 times in fifths on the used starts.

Use place weights $3,2,4,1,0,0,0$. A bell gains four from fifths and
loses one from the front four. At the short group there is a correction
of $-1,+2,-1$ for the bells in the first three places respectively,
zero for the rest. This follows from the last line of the table above.
Thus $t$ occurs at the front at least $4\cdot120-1=479$ times. Out
of the full 480 appearances, at most one is missing. So on **at least
five** of the six omitted labels $t$ is in $f$ or $g$.

We can choose the order of the bells used for the score. Put $t$ first.
If there is an exceptional omitted label without $t$, put its bell $f$
second. Now for every omitted label the least bell of $dfg$ and $efg$
is the same and in the same position. Hence

$$
                s(dfg)-s(efg)=0
$$

on **each** omission. The sum therefore still cancels over the used
labels. The score returns to its initial value and 834 is divisible
by three. So **the bobs in any true round 5,002 are a multiple of
three**.

In fact the exceptional label cannot occur. Over the whole block
$dfg$ and $efg$ give the same multiset of cyclic triples, since each
transition carries the first into a rotation of the second on the
next row. Subtract from the complete multiset and this holds for the
omissions too. A single label without $t$ would need $dfg$ and $efg$
to be rotations of one another, despite $d$ and $e$ being different.

In [Weeks’s calling](https://complib.org/composition/124721) and the
[393 and 462](../../pdf/three-join.pdf), read from immediately after a calling position,
the omitted back fours are `1362 2456 3562 4276 5764 7162`. Here $t$
is 6. The first group in the proof starts at `3215476`, goes through
rounds and ends with the opening plain. Its start is odd. Converting
each suffix to even-row notation by swapping places 4–5 and 6–7
accounts for the different labels in [the omission lists](../missing-rows/omission-lists.md).

## Checks

Run `python3 python/bob_clock.py` with Python 3.10 or later. It checks both
choices from all 5,040 rows for each of the three kinds of group, rings
the four open callings and the two joined 5,002s and checks every
frequency in the last column of [the count table](../../data/5039-twenty-counts.tsv).
The [enumeration](../pentagon/twenty-open.md) describes how the table was produced.
