# A 2,520 rung forwards and backwards

One 420-letter calling gives a complete extent in **two** round
blocks. Each has 207 bobs. The second is the first rung backwards
with the bells relabelled. Compare the
[earlier pair using the very same word twice](../overview/two-blocks.md).

Take [word A](../../callings/reverse-calls.txt#L4). A letter is `3.1.3.1.3`
followed by sevenths for `P` or fifths for `B`. A reversed word
here means the **letters** in the opposite order. Ring normal Erin
sixes in both blocks.

| Start | Calling | Bobs | Changes | Finish |
| --- | --- | ---: | ---: | --- |
| `1234567` | A | 207 | 2,520 | `1234567` |
| `1735462` | A backwards | 207 | 2,520 | `1735462` |

The relabelling is $g=(2376)$. The last row of the five internal
changes from rounds is `1325476`. Relabelling it by $g$ gives
`1735462`. From there, the five internal changes in reverse order
take us to $g$ applied to rounds. The next call is the reverse of
the final call of A. This explains the shift of five changes when
checking the rows against one another. After relabelling, the row
at change $i$ of the first block is the row at change $5-i$ modulo
2,520 of the second. The two lists have no row in common.

This is the **only** reversed pair at 207 bobs per block in the
[known count patterns](#how-many-such-pairs). The 207 is minimal
there for both the same calling and the reversed calling.

## The one missing change

Rotate the second block back five sixes, to start from `1234675`.
Its calling is now the first five letters of A backwards, followed
by the rest of A backwards. Both blocks end with a plain.

| Block | Before the final change | Plain | Bob |
| --- | --- | --- | --- |
| First | `2143657` | `1234567` | `1234675` |
| Second, rotated | `2143765` | `1234675` | `1234756` |

At the first finish, call a bob. This takes us straight into the
second block. Stop immediately before the last change. We have rung
**5,039 changes with 415 bobs** and visited every row exactly once,
including the initial rounds. Returning to rounds would require
the bells in fifths and sevenths to exchange places. The
[Q-set argument](../overview/two-blocks.md#what-stops-the-join) rules out a
single round block with any calls on the same starts.

The open calling has a particularly short description. Write $W$
for letters 7 through 419 of A, and $W^R$ for their reverse.

~~~text
PBBPPP   W   BPPBBPP   W reversed   (five internal changes)
~~~

There are 413 calls in one direction and then in reverse.
[No open extent can beat 413](../repetition/reverse-runs.md#the-sharp-result-at-5039),
even at unknown counts. A final plain would repeat change 2,520
and a final bob would repeat change 1,390.

Even the rows line up. Count the initial rounds as row zero. Read
rows 36 to 2,519, and then rows 5,039 down to 2,556. These are
two lists of 2,484 rows. Applying $(2376)$ to the first gives the
second term for term.

## Four quarters from 210 letters

There is an even shorter way to describe a different pair. This
costs three more bobs in each 2,520. Take
[word Q](../../callings/reverse-calls.txt#L12), just fifteen lines of fourteen
calls when laid out by courses.

| Quarter | Start | Calling | Finish |
| ---: | --- | --- | --- |
| 1 | `1234567` | Q | `1236745` |
| 2 | `1236745` | Q | `1234567` |
| 3 | `1326547` | Q backwards | `1324765` |
| 4 | `1324765` | Q backwards | `1326547` |

Each quarter takes 1,260 changes and 105 bobs. There is a break
between the second and third quarters. The relabelling for reversal
is now $(4567)$. Its square $(46)(57)$ takes the first quarter to
the second and the third to the fourth. Applying the reversal twice
really does advance one quarter within each block.

## How many such pairs?

[The exhaustive two-block calculation](../overview/two-blocks.md#how-many-pairs-are-there)
gives 1,809 inequivalent pairs of equal lengths within the 34
known count patterns. These counts take account of all exchanges,
all Q-set choices, all relabellings and reversal of the whole cover.
The table gives every pair in which one word is the same as the
other or its reverse, allowing rotations. The last column is a
subset of the preceding column.

| Bobs in each 2,520 | Same word | Reversed | Reversed, each made of two repeated quarters |
| ---: | ---: | ---: | ---: |
| 207 | 4 | 1 | 0 |
| 210 | 0 | 5 | 4 |
| 213 | 14 | 3 | 0 |
| 216 | 10 | 2 | 0 |
| 219 | 12 | 5 | 0 |
| 222 | 20 | 2 | 2 |
| 225 | 12 | 2 | 0 |
| 228 | 10 | 5 | 4 |
| 231 | 10 | 2 | 0 |
| 234 | 4 | 0 | 0 |
| **Total** | **96** | **27** | **10** |

For each reversed pair, try every cyclic alignment of the reverse
word. Each determines a unique relabelling by matching the first
five internal changes backwards. **Every one is a 4-cycle.** On the
17 pairs where the word has least period 420, there is only one
alignment. Applying the relabelling twice preserves the set of
rows of each block, but it need not preserve their order. A 4-cycle
taking the first block to the second backwards need not take the
second back to the first backwards.

On the other ten pairs the least period is 210. There are two
alignments and the stabilizer of the entire cover including calls
has order four. The [symmetry enumeration](../exact-parts/start-symmetry.md)
also gives a converse with no assumption on counts. If a 4-cycle
acting with reversal is a symmetry of the entire two-block cover
and exchanges the blocks, it must be one of those ten pairs.
Its square acts within each circuit, without a fixed row. It must
rotate the circuit by half its length, giving the 210-call repeat.

Run the [example checker](../../python/reverse_examples.py) without any census
data. The [two-block checker](../../python/two_blocks.py) verifies the table
as part of [its standard run](../overview/two-blocks.md#reproduction).

~~~sh
python3 -B python/reverse_examples.py
python3 -B python/reverse_examples.py --show
~~~
