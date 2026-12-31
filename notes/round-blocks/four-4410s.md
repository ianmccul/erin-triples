# Four 4,410s and twenty-one 30s

[The four callings](../../callings/four-4410s.txt) · [Illustrated note](../../pdf/four-4410s.pdf) · [Checking package](../../downloads/four-4410s.zip)

The longest possible round block in a bobs-only extent on **table 11**
of Erin Triples is **4,410 changes**. Up to moving the start and
reading backwards, there are just **four callings**. Three have
390 bobs and the fourth has 396. Each is a one-part composition.

All four ring **the same 4,410 rows** when started as in the file.
The remaining 630 rows fall into 21 separate blocks of five bobs.
Each pair of bells takes its turn in sixths and sevenths for one
of these 30s. It stays there at the six starts.

This is a result about [one table](../../data/first-four-counts.tsv).
We count a 4,410 only when it occurs in a set of round blocks
covering the extent at those counts. The 21 little blocks are
compulsory. The question is whether everything else will go round
in one.

## A way to see the four

Each of the following three rings has seven places. Read along a
line and back to the beginning, or go the other way round.

~~~text
 A     123   234   347   476   576   165   125
 B     137   375   275   245   246   146   136
 C     172   267   263   356   354   154   174
~~~

There is also a circle of seven places to mark.

| Place | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Front three | 273 | 167 | 142 | 457 | 153 | 364 | 256 |

The three rings cannot all go the same way. Call the odd one out
A, by renaming bells if necessary. Here are all the answers up to
shifting the marks round the circle.

| Calling | A | B | C | Mark | Bobs in the 4,410 |
|---:|---|---|---|---|---:|
| 1 | Backward | Forward | Forward | 1, 2 | 390 |
| 2 | Backward | Forward | Forward | 1, 3 | 390 |
| 3 | Forward | Backward | Backward | 1, 3 | 390 |
| 4 | Forward | Backward | Backward | 1, 3, 5 | 396 |

Thus **one extra mark** takes calling 3 to calling 4. Just nine
sixes change their starting rows. The order in which the sixes are
rung changes considerably.

[Twenty-one blocks become one](marks-and-lines.md) shows how to
build the four. It also gives a shortcut to the count. Seven
triples of marks each trap a 234, whatever the other choices.
The [diagram](../../pdf/marks-and-lines.pdf) shows which ones.

## What do the places stand for?

At a six boundary use an even row. The six consists of this row and
the next five, reached by `3.1.3.1.3`. A plain is then 7 and a bob
is 5. From `abcdefg` these give `caebgdf` and `caebdfg` respectively.
So both calls give the same next front four.

The last four bells at the start pick out the six as a set of rows.
Its three possible even starts differ by rotating the first three.
For example, on `4567` the starts are `1234567`, `2314567` and
`3124567`. They all belong to group `123`. There are twelve sixes
in the group and 70 such groups in the extent.

[Table 11](../../data/first-four-counts.tsv) specifies how many
starts have each front four. A **joint** consists of the sixes
leading to a particular front four and those starting with it.
The two numbers must agree. Here the numbers are 0, 1 and 2.
Once we have chosen the starts there is at most one legal match
at each joint. With two on each side, one of the two ways of
matching must work and the other cannot. Each source has just one
forbidden target, different for each source.

For each group write down all choices on its twelve sixes giving
the prescribed numbers at both ends. Twenty-one groups have one
choice and 49 have two. At joints used once discard a choice if
no choice on the other side can join it. This settles 21 more
groups. Every remaining combination works, as one can check at
each joint separately. That leaves **28 independent choices**.

* In 21 groups we can change the starts of four sixes together.
  These are the places on rings A, B and C.
* In seven groups we can change the starts of nine sixes together.
  These are the places to mark. Marking one adds six bobs.
  Changing any of the other 21 choices leaves the bob count alone.

The [list of starts](../../data/4410-starts.tsv) gives both options.
For a ring read the left column for forward and the right for backward.
For a numbered group read the left for unmarked and the right for
marked. A dash means keep the left entry. Take all twelve rows of
a group the same way.

## Why each ring has to go one way

Write down the 504 possible blocks of five bobs, each from its
least six start. Check which choices give the five required joins.
Just 42 of the blocks are possible. [Here they are](../../data/4410-fives.tsv).
The first 21 are inevitable, giving the bound
$5,040-21\times30=4,410$. The other 21 must all be avoided if
we are to reach it.

For example, take the forward choice at `123` and the backward
choice at `234`. The following five bobs then come round on their own.

~~~text
1634257   3126457   2341657   4263157   6412357   1634257
~~~

Draw an arrow at each place on A towards the next place for forward
or the previous place for backward. These two arrows point at each
other. **Every neighbouring pair** on the three rings gives just
such an extra 30 if the arrows face each other. These are all 21
obstructions. The seven choices on the circle of marks play no part.

If there are arrows of both sorts on one ring, there is somewhere a
forward arrow followed by a backward one. So the only way to avoid
all the extra 30s is to go consistently round each of A, B and C.

## Finishing the count

There were $2^{28}=268,435,456$ settings. Only $2^3\times2^7=1,024$
remain. For each, set aside the compulsory 30s and see whether the
other 735 sixes go round in one. There are 483 bobs in the whole
extent before marking any place. The compulsory 30s take 105.
So with $h$ marks the long block has $378+6h$ bobs.

| Ring directions | Settings tried | With 390 bobs | With 396 bobs |
|---|---:|---:|---:|
| All the same | 256 | 0 | 0 |
| One backward | 384 | 42 | 0 |
| One forward | 384 | 21 | 21 |
| **Total** | **1,024** | **63** | **21** |

For the actual bell names of the table, a shift of the seven
marks by one comes from the permutation `4765321` in one-line
notation. The permutation `1375642` takes A to B, B to C and C to A.
Numbering the marks from 0 for this sentence, it doubles their
positions modulo 7. Both preserve the counts. The four lines above
give all $4\times3\times7=84$ labelled answers.

Read the calls round each long block and compare cyclic words in
both directions. There are four different words up to this comparison.
All 735 rotations of each and all 735 of its reverse are different.
Renaming the bells to put rounds at the start therefore gives
**5,880 words from rounds**, counting both directions.

## Checks and background

The [Python check](../../python/four_4410s.py) takes only the counts as
input. It constructs the choices, tests every joint and every potential
five-bob block, and rings all 84 answers by place notation. It verifies
the four callings in the file, where the common start `1235764` has
been renamed rounds. Run from the repository root with standard
Python 3.10 or later.

~~~sh
python3 -B python/four_4410s.py
~~~

Table 11 is named after the first example with these counts in
[Claude’s original list](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
See also [where the tables come from](../overview/count-patterns.md)
and [the pairs in sixths and sevenths](../exact-parts/comparison-order.md#the-two-odd-values-of-the-leader-test).
The seven places to mark are themselves the lines of a Fano plane.
Each pair of bells occurs in exactly one of those seven triples.
