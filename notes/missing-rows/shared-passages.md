# How much of a 5,002 is fixed?

[Three-page note](../../pdf/shared-passages.pdf) · [All 186 passages](../../data/5002-common.tsv) · [The twenty starting rows](../../data/5002-twenty.tsv) · [Notes, callings and checks](../../downloads/shared-passages.zip)

In all **2,670,882** round 5,002s with Richard Weeks's omissions and
counts of each ordered front four at six starts, **4,816 of the 5,002
rows always lead to the same next row**. That leaves 186 places
where anything can change. There are **5,550 pairs** of callings that
differ at all 186. The two members always have 840 bobs between them.

This uses the [usual start and Weeks's direction](../overview/weeks-5002.md).
Begin with a calling position at change 1 from rounds, ring `3.1.3.1.3`
between calling positions and `3.1.3` after the last one. There are 834
calling positions. Reverse the letters first if the calling goes the other
way. These results concern the known single round blocks. No
assumption about all possible designs is needed for the
[converse](#seven-rows-from-each-passage).

## What does the same passage mean?

Take the row `1236547`. The next 95 changes always give exactly the
same rows, ending at `6321457`. After that we have a choice.

| Calling | First change no. | Last change no. | Next | Gives |
|---|---:|---:|---|---|
| [Weeks, 468](https://complib.org/composition/124721) | 1,375 | 1,470 | Bob | `3612475` |
| [Printed 393](../../callings/5002-393.txt) | 3,643 | 3,738 | Plain | `3612547` |
| [Paired 393](../../callings/5002-shared-393.txt) | 1,891 | 1,986 | Bob | `3612475` |
| [Paired 447](../../callings/5002-shared-447.txt) | 619 | 714 | Plain | `3612547` |

Count rounds as change 0. The same 96 rows move round the
composition. Nineteen of the [twenty such passages](../../data/5002-twenty.tsv)
change position between Weeks and the printed 393. Only `4261357`
stays at change 7. The last two callings in the table make one of
the 5,550 pairs. They differ at **452 of the 834 letter positions**.
Comparing the next rows instead gives exactly 186 differences.
Weeks and the printed 393 have 147 differences on this measure.

For each of the twenty, ring

    PBBBBPBPBPBBBBP

with `3.1.3.1.3` before each letter and once again at the end.
These are precisely the twenty passages discussed by Wren. Even
if we allow all 870 possible six starts at once, trying the word
from each start gives just these twenty places for it, among
complete ordinary sixes. The [complete table](../../data/5002-common.tsv) also
gives two longer passages of 108 rows. At `1364572` and `3124576`
use `PBPPBBPBPPPPBBBBP` in the same way.

## Why exactly 4,816?

The [fixed-count proof](../overview/weeks-5002.md#precisely-what-is-minimal)
leaves 798 compulsory starts and 36 choices of one start out of
two. The latter go in nine groups of four. In each group we must
take all four choices one way or all four the other way. These
exchange groups affect disjoint joints. A joint is the ordered
front four just after a plain or bob.

At twenty other joints three sources meet three destinations.
Each such Q-set allows three plains or three bobs. The remaining
calls are forced once the starts are chosen.

Begin with the cheapest starts and all twenty Q-sets plain.
There are 363 bobs, in several blocks. Write down the successor
of every row, including all five internal changes of each six.
Now change each setting separately.

| Choice | How many | Changed successors per choice | Total |
|---|---:|---:|---:|
| Exchange of four starts | 9 | 14 | 126 |
| Q-set | 20 | 3 | 60 |
| All | 29 | | 186 |

The [checker](../../python/shared_passages.py) verifies that these 29 sets are
pairwise disjoint. It also reconstructs all 512 choices of the nine
exchanges twice, with the Q-sets all plain and all bobbed. The same
186 sources are sufficient throughout. Hence at least
$5002-186=4816$ successors are fixed. The paired 393 and 447 are
both true round blocks and differ at every one of the 186 sources,
so the bound is attained.

Remove those 186 arrows. The other arrows form the following
directed paths, accounting for all 5,002 rows.

| Rows per path | 2 | 4 | 16 | 18 | 30 | 36 | 42 | 48 | 96 | 108 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Paths | 36 | 36 | 1 | 36 | 18 | 19 | 17 | 1 | 20 | 2 |

In `5002-common.tsv` the positions of the first row are measured in
changes from the initial rounds. One path crosses rounds. A dash
in the last column stands for `3.1.3.1.3`. An isolated `313` is
literal place notation. P and B mean `7` and `5`.

## How many stay together in pairs?

In the cheapest setting the twenty passages of 96 rows form ten
separate blocks of 192 changes. At the end of each passage a plain
leads to its partner and a bob takes us elsewhere. Each exit belongs
to a different Q-set. Leaving both exits plain would keep that 192
as a separate block. Thus each pair allows BP, PB or BB, and each
of the first two choices keeps a pair of passages together.

With $i$ exchanges and $d$ double-bobbed pairs of Q-sets there are
$10-d$ intact pairs of passages and

$$
             363+6i+3(10+d)=393+6i+3d
$$

bobs. Check the $512\times3^{10}=30{,}233{,}088$ settings on the
186 paths. Follow the successors from one path until it recurs.
Reaching all 186 means a single round block.

| Intact pairs | Callings | Intact pairs | Callings |
|---:|---:|---:|---:|
| 0 | 0 | 6 | 506,006 |
| 1 | 182 | 7 | 712,488 |
| 2 | 2,526 | 8 | 657,296 |
| 3 | 18,354 | 9 | 357,842 |
| 4 | 82,106 | 10 | 88,536 |
| 5 | 245,546 | **Total** | **2,670,882** |

In particular **every one keeps at least one pair together**.
Weeks keeps three. All forty 393s keep ten. [Full counts by
exchanges and pairs](../../data/5002-pairs.tsv)

## The 5,550 opposite pairs

To differ on all 186 exits we must reverse every one of the 29
choices. A BB would become PP, which is impossible. Each member
therefore has all ten pairs intact. If the first makes $i$ exchanges,
the second makes $9-i$. Together they have
$393+6i+393+6(9-i)=840$ bobs.

Of the 88,536 eligible callings only 11,100 have an opposite
setting that is itself a single block. Count each pair once.

| Fewer bobs | More bobs | Pairs |
|---:|---:|---:|
| 393 | 447 | 21 |
| 399 | 441 | 143 |
| 405 | 435 | 645 |
| 411 | 429 | 1,778 |
| 417 | 423 | 2,963 |
| | **Total** | **5,550** |

Of the 21 successful 393s, the one here has the most differences in
corresponding letter positions from its partner. The original
printed 393 has no such partner. Its opposite setting splits into
circuits of 168, 252 and 414 groups, counting the short group once.

[Paired 393](../../callings/5002-shared-393.txt) · [Grid](../../data/5002-shared-393.tsv) ·
[Paired 447](../../callings/5002-shared-447.txt) · [Grid](../../data/5002-shared-447.tsv)

## Seven rows from each passage

Here is a converse allowing **any** true round 5,002 with plains
and bobs, in the usual convention. Take the twenty first rows
in [the list](../../data/5002-twenty.tsv). From each, generate the 95 changes
above and mark the rows at offsets

    5   29   35   47   53   71   95

For example, from `1236547` mark

    1325674   2173546   1325746   5432167   4256371   3764215   6321457

If all 140 marked rows occur just before calling positions in ordinary
sixes, under one consistent change of bell names, **the design
must be Weeks's in one direction or the other**. This does not
prescribe the order of these rows, the calls at them, any other
starts, or the missing rows. The calling position at rounds after the
short group cannot be used for a mark.

The [finite check](../../python/twenty_5002.py) takes about ten seconds on
one current CPU. It works with even rows immediately **before**
calling positions. The same convention is used in the [opening test](../5002/course-prefix.md).

1. Generate the twenty heads from `1236547` and `1364257`. Take
   all five powers of the renaming `2641537`, with or without
   applying `2136547` afterwards. The marked rows are even.
   The 2,520 even renamings give 252 different sets of marks.
2. Try the [184 possible omission lists](../other-designs/near-extent.md#the-possible-lists).
   Reject any overlap with a missing class or the class `4567`
   containing rounds. This leaves 13,542 cases.
3. In each class with a given back four choose one of three rows,
   or none in an omitted class. In the class of rounds choose rounds.
   From a chosen row ring a plain or bob and then `3.1.3.1.3`. To
   handle the short group, redirect the arrival at `3124567` to
   rounds two changes earlier and forbid the ordinary arrival at
   rounds. The row `3124567` itself cannot be chosen.
4. The ordinary transitions group into 840 sets of three sources
   and three destinations. Each source can reach two of the three.
   There are seventeen ways of choosing subsets that admit a matching.
   Delete choices contradicting any decision already made. Where the
   remaining choices all agree on a row, use that decision everywhere.
   A class or joint with no choice left is impossible.
5. Only two cases remain. The first is the original list of marks,
   with Weeks's omissions. The second renames the marks by `1273456`
   and gives the reversed omissions. In each case 798 rows are forced
   and 870 are possible. Convert back to starts after the calls,
   reversing the second case. The sets are exactly the intersection
   and union of the starts of Weeks and the printed 393.
6. The 36 remaining choices lie in the nine disjoint groups above.
   In each group try all 16 ways of choosing four starts. Just two
   give equal numbers coming in and going out, and both preserve
   Weeks's counts. Thus no alternative design passes the test.

## Repeat the checks

Use Python 3.10 or later and a C++20 compiler. Leave assertions on.
The first command verifies the shared moves and rings both witnesses.
The second checks the converse. The last two count all the settings.

~~~sh
python3 -B python/shared_passages.py
python3 -B python/twenty_5002.py
c++ -O3 -std=c++20 cpp/passage_pairs.cpp -o passage-pairs
python3 -B python/shared_passages.py --solver ./passage-pairs
~~~

Add `--write` to the last command to regenerate the two callings,
their grids and both result tables. The calculation uses Weeks's
supplied calling and the printed 393. No catalogue or network access
is required.
