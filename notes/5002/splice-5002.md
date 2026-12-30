# Joining two 2,520s to make 5,002

Start with the **same 420 calls** rung from rounds and from
`1564237`. These are [two disjoint round blocks](../../callings/two-covers.txt)
covering the extent. Lose 26 consecutive rows in one and 12 in the
other. A plain and a bob join what remains into one true 5,002.
It rings **36 of the 38** rows missing from
[Richard Weeks's 5,002](https://complib.org/composition/124721).
The only shared omissions are `1325476` and `3124567`, both forced
by the finish.

[Four-page note with all the letters](../../pdf/splice-5002.pdf) ·
[Program](../../python/splice_5002.py)

| Original blocks | Bobs after joining | Omissions in common with Weeks | Calling grid |
| --- | ---: | ---: | --- |
| Same calling twice | [423](../../callings/5002-halves-423.txt) | 2 | [TSV](../../data/5002-halves-423.tsv) |
| Different halves | [405](../../callings/5002-halves-405.txt) | 38 | [TSV](../../data/5002-halves-405.tsv) |
| Two five-part blocks | [462](../../callings/5002-five-462.txt) | 38 | [TSV](../../data/5002-five-462.tsv) |
| The preceding calling read the other way | [462](../../callings/5002-five-462-reversed.txt) | 2 | [TSV](../../data/5002-five-462-reversed.tsv) |

Throughout, `P` makes sevenths and `B` makes fifths.
For each 5,002 start with the first letter at change one, ring
`3.1.3.1.3` between letters and finish `3.1.3`. Each 5,002
can also be read with the **834 letters in reverse order**.
Keep the same start and finish. This exchanges the two sets of
omissions. The examples here give no third set.

## The same 420 letters twice

Let $W$ be the 420 letters on page 1. Number them from 1, with both
ends included in each range. The new calling is

~~~text
P   W259–420   W1–255   B   W73–420   W1–67
~~~

Both copies go forwards. In the two original halves only, ring
`3.1.3.1.3` **before** each letter. Begin A at rounds and B at
`1564237`. Number the starting row 0. Begin the join at A 405.

| Leave | Row | New change | Enter | Row |
| --- | --- | --- | --- | --- |
| A 405 | `3514276` | Plain | B 1,548 | `5341726` |
| B 1,535 | `7123654` | Bob | A 432 | `1732645` |

Between the two new changes keep ringing B, through its old start
and on to B 1,535. After the bob keep ringing A until reaching the
new start. Omit just A 406–431 and B 1,536–1,547. Rename `3514276`
to rounds throughout. In skipping `PPB` and `BPBBP` we lose four
of the original 426 bobs. Put one back, giving 423.

## Why the gaps must be 26 and 12

Suppose any two round blocks of complete sixes cover the extent
between them. Take one continuous stretch of each. Join the stretches
by two legal changes to give a true round 5,002.

Each of the 840 classes of six rows belongs wholly to one block.
Thirds and lead stay in a class, so the new links must both be
calls. The fragments at rounds belong to the same class. Taken
together they contain four rows, since 5,002 leaves remainder four
on division by six. The other 833 classes used are complete. The
three changes in the short group are `3.1.3`. They must be three
consecutive changes of an old six, so its first four or last four
rows are retained. The middle four have `1.3.1`.

Read everything backwards if necessary to retain the last four.
Call this block A, the other B. Name the fourth row rounds. The
short group now reads

~~~text
3215476   2314567   2135476   1234567
~~~

One new call enters A at `3215476`. Let A lose $i$ whole sixes
besides the two rows at the front of this group. B loses $6-i$
whole sixes. Write $a$ and $b$ for the last rows before leaving A
and B respectively.

* The old way from $a$ to `3215476` takes $i+1$ calls followed by
  `3.1`. Choose the calls and work back to $a$.
* The new way from $b$ to `3215476` takes one call. Work back to $b$.
* The old way from $b$ to the new entry into B takes $7-i$ calls.
  The new way from $a$ takes one. Check whether the endpoints agree.

There are seven choices of $i$ and a plain or bob at each of ten calling positions, giving
7,168 small tests. These are **all** the matches.

| $a$ | $b$ | Old A | Old B | A to B | B to A |
| --- | --- | --- | --- | --- | --- |
| `1637452` | `2351467` | `PBBPP` | `PPP` | B | B |
| `1637524` | `2351467` | `BBBPP` | `PPB` | P | B |
| `1734526` | `2351746` | `BBBPB` | `BPB` | P | P |
| **`1734652`** | **`2351746`** | **`PBBPB`** | **`BPP`** | **B** | **P** |

Every match has $i=4$, proving the result. The four lines are local
possibilities. Only the last has occurred in the complete pairs
examined. The two ending in a plain give Weeks's omissions. For
either ending in a bob the six whole classes missing would have
even-row suffixes `1624 2746 3124 5324 6574 7245`. It is open
whether a true 5,002 with those omissions exists.

## Recovering the old blocks from a 5,002

In the last line the two new steps are

~~~text
1734652  bob    7143625
2351746  plain  3215476
~~~

Write the 5,002 as $X$ `B` $Y$ `P`, with the displayed bob
immediately after `1734652`. For both old blocks put `3.1.3.1.3`
**after** every letter, including the last.

| Block | Start | Letters |
| --- | --- | --- |
| A | `1234567` | $X$ `PBBPB` |
| B | `2351746` | `BPP` $Y$ |

The two inserted passages fill the 38 omissions exactly. They
close the two old blocks and restore three bobs. One can check this
by ringing just the inserted passages. The short group itself
stays in A.

| Calling | Number of letters in $X$ | A | B | Bobs before the join |
| --- | ---: | ---: | ---: | ---: |
| The printed 393 | 805 | 4,860 | 180 | 386 and 10 |
| Richard Weeks | 635 | 3,840 | 1,200 | 355 and 116 |
| Page 3 | 415 | 2,520 | 2,520 | 225 and 183 |
| Page 4 | 205 | 1,260 | 3,780 | 120 and 345 |

The little 180 in the first line is `BPPPPBBPPPBPBPP` **twice**.
On page 4 the original blocks both have five exact parts.
The resulting 5,002 needs just thirteen different course callings.

## How many joins are there?

Every choice of the two callings works on 781 of the 787 known
divisions into halves. On the other six the longest such join is
4,994. In the direction of the table there are 10,471 different
5,002s from equal halves, seven of them at the minimum of 405 bobs.

The wider search allows unequal blocks. Every one of the 2,670,882
5,002s at Weeks's omissions and counts can be split by the last
line of the table. There are 613 possible lengths of A. These
figures refer to the known counts. The separate census and its
scope are described in `join-limits.md` in the research directory.

## Check the examples

The example files and checks travel together in `splice-5002.zip`.
Use Python 3.10 or later, with assertions enabled. No other packages
are needed. The program reads the parent callings, checks every
row, repeats the 7,168 tests and compares the four printed callings
and grids. It also recovers the old pairs for the 393 and for Weeks.

~~~sh
python3 -B python/splice_5002.py
python3 -B python/splice_5002.py --rows 423
~~~

Use `405`, `462` or `462R` to list a different example. Each listing
includes the opening and closing rounds. The large census is a
separate computation.
