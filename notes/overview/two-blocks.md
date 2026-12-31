# Two separate 2,520s of Erin Triples

[The second example](../../callings/two-covers.txt#L23) gives the **same 420 calls**
starting from rounds and from `1564237`. Each copy returns to its own
starting row after 2,520 changes. The blocks have no row in common
and cover all 5,040 rows. For a smaller pair where four changes
of start **can** join the two copies, see [the 720](../round-blocks/four-starts.md).

| Starting row | Bobs | Plains | After 2,520 changes |
| --- | ---: | ---: | --- |
| `1234567` | 213 | 207 | `1234567` |
| `1564237` | 213 | 207 | `1564237` |

Swapping bells 2 with 5 and 3 with 6 carries each row to its mate
in the other block. The relabelling gives a way to write down the
second block. It is not a change from the end of the first block.
From rounds, repeating the word immediately rings the first 2,520 again.

This is the type of solution called *Erin2* by Andrew Johnson.
[Knuth, page 5](https://cs.stanford.edu/~knuth/erin-bobs.pdf#page=5)
discusses his half peal, the single-swap way to join it, and earlier
work by Philip Saddleton. The [two-part argument](exact-parts.md#two-parts)
explains why a circuit covering all 420 pairs of sixes has to close
after 420 sixes when lifted to the full problem. The counter for
bells 2 and 5 flips exactly 120 times. Arriving at the relabelled start
would interchange them and require an odd number of flips.

A [second way to pair the two halves](../round-blocks/reverse-halves.md) uses a
420-call word with 207 bobs and then its reverse. Another example
there needs just 210 letters to describe all four quarters.
[Two is the only possible common repeat count above one](../round-blocks/two-periods.md)
for equal halves. With unequal lengths, five also occurs in precisely
[four designs](../round-blocks/two-periods.md#the-four-five-part-pairs).

[Joining the identical halves](../5002/splice-5002.md) gives a true **5,002**
by omitting 26 rows of A and 12 of B. On [781 of the 787 known
divisions](../5002/join-limits.md) any pair of callings can be joined at
this length. [Print four examples](../../pdf/splice-5002.pdf)

## What stops the join?

Look at the two sixes leading to rounds and to `1234675`. A plain
makes sevenths at the last change, a bob makes fifths.

| Block and six | Six start | Just before last change | Bob gives | Plain gives |
| --- | --- | --- | --- | --- |
| A, 420 | `2415367` | `2143576` | `1234567` | `1234756` |
| B, 307 | `2416375` | `2143657` | `1234675` | `1234567` |

Using a plain at B, 307 and stopping at the gap at A, 420 gives a
[true 5,039](open-extent.md) visiting all 5,040 rows.

Both original calls are bobs. Interchanging the two destinations would join the
blocks. The second six can go to rounds with a plain. In the first,
reaching `1234675` would require the bells in fifths and sevenths
to trade places in one change.

The obstruction applies to **all** choices of calls on these same
840 six starts, even if we change many calls at once.

* The first four bells at the next six are determined before choosing
  a call. The three sources for any one ordered prefix and the three
  targets with that prefix form a joint. The allowed edges make a
  hexagon, two per source.
* At an empty, single or double joint the matching on the selected
  vertices is unique if it exists. Two distinct matchings at a double
  would need a four-cycle in the hexagon.
* At a full joint a switch from all plains to all bobs, or back,
  cycles three destinations. A 3-cycle is even. Since a permutation
  of 840 sixes with $k$ cycles has sign $(-1)^k$, every switch preserves
  the parity of the number of blocks.

Here the joint sizes $0,1,2,3$ occur $260,340,220,20$ times. All
$2^{20}$ settings of the Q-sets therefore have an even number of
blocks. This argument leaves the more general question of changing
which rows start the sixes. A [further test](../round-blocks/row-partitions.md#how-many-times-must-a-peal-cross)
allows all starts and calls to change. Each of the two row sets
would have to be entered at least seven times.

## Joining the same two blocks with two changes outside the rules

### Same calling twice

Replace the bob at the **39th six in each copy** by `12567`. The bells
in places 3 and 4 swap and all five others stay put.

| Row before the change | Bob | `12567` |
| --- | --- | --- |
| `2571436` | `5217463` | `2517436` |
| `5271463` | `2517436` | `5217463` |

This swaps the two destinations exactly. The original paths reach
the other block's starting row after the remainder of the 420 calls.
The resulting single circuit is at `1564237` after 2,520 changes and
rounds after 5,040. It uses 424 bobs, 414 plains and two occurrences
of `12567`. There are five choices if we require a change at the
same six in both copies and leave all other calls untouched.

| Number from 1 | Original call | Substitute |
| ---: | --- | --- |
| 39 | Bob | `12567` |
| 92 | Bob | `34567` |
| 98 | Plain | `12567` |
| 113 | Plain | `12567` |
| 336 | Bob | `12567` |

**Why two changes are needed with these starts.** Even if the other
839 calls are free, a single exceptional link would have to land
at the usual joint. Otherwise one joint has too many targets to
fill and another too few. To reach its prefix the bells in places
1 and 2, and 3 and 4, must swap. The row before this change is odd
and the next start even. With only adjacent swaps that leaves just
one more pair to swap, either 5 and 6 or 6 and 7. Those are precisely
a plain and a bob. The preceding parity argument now applies.

### Two ordinary singles

The [places at the singles](../singles/singles-mod3.md) also determine the
number of bobs modulo three, for any 5,040 with exactly two singles.

Another possibility uses the [standard single `567`](https://complib.org/composition/167097)
twice. It swaps places 1 and 2 and places 3 and 4, leaving the back
three alone. Cut the first block at its 6th six and the second at
its 359th. Both original calls are plains.

| Cut | Before | After |
| --- | --- | --- |
| A, 6 | `1325764` | `3152674` |
| B, 359 | `3152764` | `1325674` |

Join the two **before** rows with a single. Ring B **backwards**,
then join the two **after** rows with a single. This works because
`3.1.3.1.3` reads the same both ways and each change is an involution.
The singles are now at sixes 6 and 426 of 840. The result has 426
bobs, 412 plains, two singles and 5,040 distinct rows. There are eight
pairs of cuts giving this kind of join on the example. The example
with unequal bob totals also admits such a join.

[near_blocks.py](../../python/near_blocks.py) verifies both constructions by
swapping adjacent places one change at a time. It uses no census data.
The first run rings all four supplied covers. The second also prints
both full callings with the extra changes marked.

~~~sh
python3 -B python/near_blocks.py
python3 -B python/near_blocks.py --show
~~~

## How many pairs are there?

These counts apply to **all covers with the 34 known patterns of
joint counts**, allowing any labelling or reversal. No claim is made
that this is the full list of patterns for Erin. Equivalence in this
table allows relabelling and reading the whole cover backwards. There
is no distinguished starting point on a round block or order on a pair
of blocks. Different Q-set choices and four-six exchanges are counted
separately unless equivalent by the stated symmetries.

| Lengths in changes | One labelling of pattern 6 | All labellings | Inequivalent |
| --- | ---: | ---: | ---: |
| Any two blocks | 37,655,176 | 9,489,104,352 | 1,883,065 |
| 4,860 and 180 | 5,182,230 | 1,305,921,960 | 259,155 |
| 2,520 and 2,520 | 35,060 | 8,835,120 | 1,809 |
| Two copies of the same calling | 960 | 241,920 | 96 |

The shortest possible second block here is 30 sixes, leaving 810
for the longest. The [first example](../../callings/two-covers.txt#L4) realizes
this as 4,860 changes plus 180. In all there are 312 possible
shorter lengths, counted in sixes. The total number of bobs in
a two-block cover takes every multiple of three from 393 to 477.

Forgetting the order of ringing gives [787 divisions into halves](../round-blocks/row-partitions.md)
and 67,743 divisions in all. The [cheapest equal pairs](../round-blocks/row-partitions.md#the-minimum-at-halfway)
have 408 bobs, split 183 and 225. On the [67,690 divisions with
both sides at least 720](../round-blocks/row-partitions.md#unequal-blocks), the rows
on each side force its joint counts. The 425,401 inequivalent pairs
on these divisions are therefore all the possibilities. For the
67,563 divisions with at least 882 changes on both sides, a single
peal would have to enter each side at least twice.

There is a direct comparison of the two cyclic words for all 35,060
equal pairs in one labelling. The first applicable row gives each class.

| Relation of the words | One labelling | Inequivalent |
| --- | ---: | ---: |
| Same up to rotation | 960 | 96 |
| Same after reversing one and rotating | 390 | 27 |
| Same total bobs, otherwise different | 10,590 | 530 |
| Different total bobs | 23,120 | 1,156 |

The 96 repeated callings split as follows.

* At corresponding six ends there are always two plains and two
  bobs that can be changed to `12567` in both halves. There are
  also zero, one or two bobs that work with `34567`. The respective
  numbers of inequivalent pairs are 10, 50 and 36.
* Allowing different cut positions and taking the second block
  backwards, the numbers with 0, 4, 8 or 12 choices for a pair
  of standard singles are 4, 50, 34 and 8 respectively.

For all two-block covers in the table, including unequal blocks,
at least two different pairs of six ends admit a join by two
`12567` changes. For equal blocks there are at least 20 such pairs.
These bounds allow different positions in the two words. The
4,860 and 180 pairs never admit a join by reversing the shorter
block with two standard singles at the cuts.

## Why the count covers all 34 patterns

The [fixed-count calculation](../block-parity/local-sign.md#what-the-census-check-establishes)
counts all choices of starts at fixed integer joint counts, without
requiring any particular move to reach the choices. Independently,
take the [60 kinds and moves](exact-parts.md#which-moves-are-included).
For each kind form the union $U$ of all starts attainable by its
exchanges. The exchanges are independent and change disjoint sets
of four starts. Each preserves all the integer counts. Each full
Q-set can then be chosen either way.

Use the group of all even relabellings and all odd relabellings
with reversal, of order 5,040. Let $h$ be the stabilizer order of
the counts and $s$ that of $U$. Every transformation preserving
$U$ preserves its fixed starts and permutes its pairs of alternatives,
possibly interchanging the members of some pairs. This is checked
directly. Thus it preserves the entire class of settings and the
counts. At a fixed labelling of the counts the kind contributes

$$
                        (h/s)\,2^e
$$

settings of the starts, where $e$ is the number of independent
exchanges. The factor $h/s$ counts distinct images of $U$.
Two classes sharing a setting have identical unions by closure
under all available moves. The 60 unions are inequivalent.

Adding these contributions agrees with the independent fixed-count
total on each of the 34 patterns, accounting for 28,658,395,895,718
labelled choices of starts. This comparison matters particularly in
the four cases where several kinds share the counts.

| Pattern named by its first kind | Kinds | Choices of starts for one labelling |
| ---: | --- | ---: |
| 8 | 8, 9, 21, 22 | $16\cdot 2^{20}$ |
| 11 | 11, 12, 39 to 48 | $128\cdot 2^{21}$ |
| 23 | 23, 24 | $4\cdot 2^{32}$ |
| 33 | 33, 49 to 59 | $163\cdot 2^{12}$ |

The [exact minima](exact-parts.md#checking-all-60-minima) exclude
every kind except 6 from having two blocks. Kind 21 has at least
four blocks and direct enumeration of its $2^{20}$ settings gives
a longest block of 393 sixes. Every other kind outside 6 and 21
has at least 14 blocks. A round block needs at least five sixes,
as one sees by trying the 30 shorter words from rounds.
This leaves at most $840-13\cdot5=775$ sixes for its longest block.
It therefore suffices to compute the longest block for kind 6.

## Counting kind 6

There are ten independent exchanges and twenty Q-sets.
The stabilizer has order 20 for both the counts and $U$.
It splits the 1,024 choices of starts into 72 orbits. Keep one
choice from each and use the orbit size as a multiplier.

For each choice, follow the forced paths between the 60 sources at
complete Q-sets. All 840 sixes are accounted for on these paths.
Represent each path by its destination source, length and number
of bobs. At each Q-set choose a routing for its three paths, giving
$2^{20}$ small permutations to inspect.

| Choices of starts | Minimum number of blocks | Longest in sixes |
| ---: | ---: | ---: |
| 902 | 2 | 810 |
| 121 | 2 | 808 |
| 1 | 4 | 390 |

For each pair of possible cuts, test both changed transitions directly
in place notation. The destination of each original cut lies in the
same block as the next Q-source reached along the forced path. In
the scan, require that the original calls are present and the two
Q-sources are on different cycles. This counts the advertised joins.

A second calculation skips the reduction to 72 orbits. It inserts
the 20 Q-sets one at a time and keeps the ends and lengths of the
open paths, closing a cycle whenever its ends meet. Over all $2^{30}$
settings the two computations agree on the block histogram, the
longest block for each number of blocks and all 312 two-block length
counts.

### Removing relabellings and reversal

There are $5040/20=252$ labelled images of the counts. To count
inequivalent covers, use the orbit-counting lemma within the stabilizer
of this one labelling. The fixed totals in each row are **per element**.

| Order | Elements | All pairs fixed | 4,860 and 180 | Equal | Equal with blocks exchanged |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 37,655,176 | 5,182,230 | 35,060 | 0 |
| 2 | 5 | 1,192 | 174 | 204 | 192 |
| 4 | 10 | 10 | 0 | 10 | 10 |
| 5 | 4 | 16 | 0 | 0 | 0 |

An element must fix the exchange setting and the calls must be
constant on its orbits of Q-sets. For the three nonidentity orders
this leaves respectively $64\cdot2^{10}$, $8\cdot2^5$ and $4\cdot2^4$
settings to test. Summing each fixed column with multiplicities and
dividing by 20 gives the first three orbit counts above.

For the last count seek an **even** relabelling that interchanges
the two directed blocks. It must have even order and hence order two.
Every such pair has identical cyclic words. To check the converse
for this dataset, the driver also scans the 2,827 equal-block
settings left after reducing just the exchange choices. It tries
every cyclic alignment of the two words. Whenever they agree, the
word has least period 420 and the relabelling matching their aligned
initial rows is checked to square to the identity. Thus it takes the
second circuit back to the first as well. For each setting multiply
its exchange-orbit size by the order of its full stabilizer and
divide by 20 to count its contribution to the word comparison table.

Distinct involutions have product of order five, which cannot fix
an equal pair. An element of order four uses reversal, and its square
fixes each block separately. Thus the stabilizer of a pair exchanged
by an even involution consists precisely of that involution and the
identity. Each orbit has size ten. This gives $5\cdot192/10=96$.

None of the two-single joins above gives an exact two-part. The two
singles would have to be 420 sixes apart, and the uncut words would
have to agree after reversing one of them. The checker tries every
such cut of all the reverse-word pairs.

## Reproduction

Use the [pinned input](../block-parity/local-sign.md#reproduce) in `$data` and keep
assertions enabled. The first command checks the witnesses against
kind 6, the coverage calculation and the nonidentity rows of the
fixed-point table. The last command also computes the identity row,
the join counts and the independent path check.

~~~sh
python3 -B python/two_blocks.py "$data" --census
g++ -std=c++20 -O3 -march=native cpp/two_blocks.cpp -o /tmp/erin-blocks
g++ -std=c++20 -O3 -march=native cpp/two_paths.cpp -o /tmp/erin-paths
python3 -B python/two_blocks.py "$data" --solver /tmp/erin-blocks --alternate /tmp/erin-paths --save /tmp/erin-spectrum.txt
~~~

The [driver](../../python/two_blocks.py) constructs the forced paths for the
[cycle traversal](../../cpp/two_blocks.cpp) and the [path traversal](../../cpp/two_paths.cpp).
To verify a saved output table against the listed totals and rebuild
a witness at every length and every bob total use
`python3 -B python/two_blocks.py "$data" --verify /tmp/erin-spectrum.txt`.
