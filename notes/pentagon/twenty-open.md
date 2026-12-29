# The twenty passages in 5,039 of Erin Triples

[Four-page note](../../pdf/twenty-open.pdf) · [Four complete callings](../../callings/erin-5039-callings.txt) ·
[Find each passage](../../data/5039-twenty.tsv) · [Counts by bobs](../../data/5039-twenty-counts.tsv) ·
[Note and checks](../../downloads/twenty-open.zip)

**There are 97,374,548 known callings from rounds.** In 48,549,436 of
them the same fifteen letters appear twenty times. In the other
48,825,112 they appear nineteen times. In those, the join splits the
twentieth passage. All twenty are present before the join.

The number counts different strings of 839 plains and bobs, with
reversal separate. Each visits all 5,040 rows once, including initial
rounds. Each stops at `2143765`. That last fact holds for any true
non-closing bobs-only 5,039 from rounds at a six boundary by the [short proof](../overview/5039-finish.txt).
The unrestricted number of callings is open. But [any twelve of
the twenty groups of six starts](#a-converse-without-assuming-the-catalogue)
already force a bobs-only 5,039 into this count, even with the calls
and order left open.

[Sixty plains and the twenty passages](../../pdf/sixty-plains.pdf) gives
another way to obtain these twenty. Put `BPB` on each side of
Wren's fifteen letters. This gives a word of 21 letters that can
replace a different 15, adding one six from each of twenty-four
little blocks for every four replacements.

[From twenty blocks to 391 bobs](../../pdf/qsets.pdf) constructs the same
table of first-four counts in four lines. The [small calculation](qsets.md#the-small-calculation-on-the-starts)
explains why every example needs at least nine Q-sets bobbed in
full. [Check the entire distribution from the 394](../../downloads/check-394.zip)

## Use the two 5,002s already in print

From [the 393 or the 462](../../pdf/three-join.pdf), take the 834 letters
**after** joining the three blocks. Read the following in order.

~~~text
BBPB   letters 1 to 833   BP
~~~

Put `3.1.3.1.3` before each letter and once more at the end. P makes
sevenths and B makes fifths. The 393 gives 397 bobs and the 462 gives
466. Start at `7143562` to get the twenty starting rows shown below.
For a 5,039 from rounds just ring the same letters from rounds.

Here is why both work. From `7143562` we have `3215476` at change 26,
rounds at 29 and `2351746` at 5,027. This reproduces 5,001 consecutive
changes of the original round block. Only the plain from `2351746`
to `3215476` is absent. The 26 rows before and the twelve after those
5,002 rows are exactly the missing 38.

A **different 394** from the one on page 2 of the note uses just
two excerpts of the 393, letters 3–805 then 138–173, both inclusive.
For the same twenty starts begin at `4261357`. It shares 4,998
individual moves with the 393. The first 4,823 are consecutive.
[Check all three directly from the printed letters](../../python/open_from_pdf.py)
with `python3 -B python/open_from_pdf.py` and Poppler’s `pdftotext`.

## Try two examples

Write $T$ for `PBBBBPBPBPBBBBP`. From a six start, ring `3.1.3.1.3`
before each letter and once again at the end. P makes sevenths and B
makes fifths. That gives 95 changes and **96 rows**, including the
start. The passage contains sixteen six starts.

* Take the [394-bob calling](../../callings/open-5039-394.txt) and start it at
  `6314527` instead of rounds. The very first 96 rows form a $T$.
  From its last row `4136257` a plain brings up `1463527`, the
  beginning of the second $T$. There are ten such pairs.
* In the [424](../../callings/open-5039.txt) from rounds, count rounds as row 0.
  Ring a bob after change 5,039. It takes you back to `1234756`,
  the row at 2,520. Follow on from there. Rows 4,986–5,039 and
  2,520–2,561 give the missing 96. Rename the bells throughout by
  `1234567` to `1325476`. This $T$ begins at `4162537`.

The [391](../../callings/open-5039-391.txt) and the [printed 394](../../callings/open-5039-394.txt) are different joins of the
same 192 and 4,848. In the 391 take rows 150–191 followed by 0–53,
again with a bob at the break. To obtain the 394, take rows
150–191, 0–149, 4,722–5,039, 192–4,721 in that order. Make a bob
at each join and rename the first row `4527136` to rounds.

The printed 394 has a second split. Replace the plain at six 810 by
a bob and put a bob in the gap. This gives a 4,860 with 386 bobs
and a 180 with ten. Their lengths and costs agree with the blocks
behind the 393. Their longer callings differ even up to rotation
and reversal.

Here are the starts to use for comparing the four callings. A single
change of names aligns **all 1,920 rows** in the twenty passages.

| Bobs | Start for comparison | Intact | Split | Position of break in $T$ |
|---:|:---:|---:|:---:|:---:|
| 391 | `5126374` | 19 | `6314527` | 7th call |
| 394 | `6314527` | 20 | — | — |
| 406 | `1364725` | 20 | — | — |
| 424 | `1325476` | 19 | `4162537` | 9th call |

All 1,520 of the 391-bob words split a passage. The least number
of bobs with twenty intact is 394, with 1,000 choices. Both minima
are within the count below. [The same 250 pairs of round blocks](decision-sets.md#the-250-pairs-behind-the-two-minima)
supply all of both groups. See [the four strips](../../pdf/decision-sets.pdf)
for the example above.

## Two sets of ten

[Wren observed](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2026-December/027367.html) that the twenty starting rows in the
[two round 5,002s](../5002/three-join.md) have the symmetries of a pentagon.
Put **1, 2, 6, 3, 4** round its corners. Write `abcde` for a reading
from any corner in either direction. Each reading supplies two rows.

| Reading | `abdc5e7` | `adceb57` |
|:---:|:---:|:---:|
| `12634` | `1236547` | `1364257` |
| `26341` | `2643517` | `2431657` |
| `63412` | `6314527` | `6142357` |
| `34126` | `3421567` | `3216457` |
| `41263` | `4162537` | `4623157` |
| `43621` | `4326517` | `4261357` |
| `36214` | `3612547` | `3124657` |
| `62143` | `6241537` | `6413257` |
| `21436` | `2134567` | `2346157` |
| `14362` | `1463527` | `1632457` |

The ten relabellings preserve each column. Checking all 5,040
permutations gives no others preserving their union. Ring $T$
and a plain from `abcdefg` and you get `cdabefg`. This pairs the
rows within each column. A bob instead gives `cdabfge`.

There is a way to find both columns in
[Philip A B Saddleton’s 10,080](https://complib.org/composition/44142)
[rung in 2005](https://lists.ringingworld.co.uk/pipermail/ringing-theory_bellringers.org/2005-August/013685.html).
Rename `1234567` to `1642357`. Count from the published start of
each X or Y, just before its first call.

| Part of the calling | After this many changes | First example | Second example |
|:---:|:---:|:---:|:---:|
| X, 348 changes | 151 and 247 | `3421567` | `2134567` |
| Y, 660 changes | 199 and 451 | `2346157` | `4261357` |

In $(XY)^5(YX)^5$ every passage occurs twice. X supplies the first
column and Y supplies the second. In the [two open extents made from
the peal](../two-extents/saddleton-pair.md) each passage appears once in each half.
The two Ys in contact in the middle present no difficulty. From
the [unit description](../two-extents/saddleton-pair.md#reading-saddletons-x-and-y),
$X=CUU$ and $Y=CVV$. A $T$ starts at the beginning of U and 48
changes into V. Thus $156-5=151$ and $156+48-5=199$, allowing for
the five changes by which the published opening is later.

Three earlier open extents also have all twenty intact. Use the
[specified cuts](../two-extents/saddleton-pair.md#earlier-open-extents) and ring their
839 letters from `1236547` for [Saddleton](https://complib.org/composition/35002),
`7214536` for [Weeks](https://complib.org/composition/87549) or
`1236754` for [Ovenden](https://complib.org/composition/165714).

## Why the join can spoil only one

At a six start `abcdefg`, both P and B give a row beginning
`caeb`. Call that ordered front a *joint*. There are three possible
sources and three destinations at a joint. The two legal choices and
the third possibility F are

~~~text
P   caebgdf
B   caebdfg
F   caebfgd
~~~

F is the formal link from the finish of an open extent to the
opening row. We leave it unrung. It follows from the
[endpoint proof](../overview/open-extent.md#why-every-failed-finish-is-the-same)
that the gap always sits at a joint. If a legal call could close a
true 5,039 we would have a peal.

Count the first four bells in order at the 840 starts. The
[34 known patterns](../overview/count-patterns.md) are the different tables
of these counts from
[Claude’s sixty kinds](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt)
up to renaming and reversal. On these patterns the
[open extent calculation](../overview/open-extent.md#counting-the-words)
leaves just **kind 6**. Every calling comes from two separate true
round blocks. Exchange two destinations at a joint visited by both
blocks, changing one call and leaving the other as the gap.

For the following checks we can generate kind 6 directly. Take one
copy of every C, U and V from Saddleton, giving the 5,040 different
rows, and choose a plain at every unit exit. Swap the names 1 and 2 to
make the starts even. This gives a cover with ten independent
four-six exchanges and twenty independent choices between three
plains and three bobs at a full joint. This last choice is a Q-set.
Renaming `1234567` to `6142357` takes these even starts to the
pentagon names above.

* There are $2^{10}=1,024$ sets of 840 starts. Their intersection
  has 800 starts and their union 880. Try $T$ from **every** start
  in the union. Require only that the next fifteen starts stay in
  the union. Exactly the twenty above work. The 320 starts involved
  are in the intersection. Thus the join cannot create any extra $T$.
* All 300 calls inside those twenty passages are forced in every
  setting of the starts. They use 260 joints. At the forty joints
  used twice, the calls are 1 and 6 or 10 and 15 of the **same**
  passage. The two calls are on the same round block.
* A join alters two links at a single joint, one in each block.
  At most one can be internal to a $T$. A join at a full joint
  alters none of them.

At a double joint the old calls must agree for a successful join.
At a full joint each cut is obtained twice, once from the three
plains and once from the three bobs. Count it at the plains only.
See the [proof by the possible matchings](../overview/open-extent.md#counting-the-words).

For the count, retain the sixty sources at full joints and follow
each possible exit to the next such source. Store the bob cost
and the identity of every intervening six. For each of the
$2^{20}$ Q-set choices follow this permutation of sixty objects.
If it has two cycles, try all legal cuts between them. A cut at
two bobs saves two bobs. A cut at two plains costs one. Use 72
representatives of the 1,024 sets of starts, weighting each by
its orbit size. Reversal preserves the cost and changes the index
$j$ of a split to $16-j$.

| Outcome | Callings from rounds |
|---|---:|
| All twenty intact | 48,549,436 |
| Split at call 3 or 13 | 7,987,028 |
| Split at call 4 or 12 | 14,227,104 |
| Split at call 7 or 9 | 26,610,980 |
| **Total** | **97,374,548** |

The count visits 37,655,176 pairs of blocks and gives 973,745,480
labelled paths at one naming of the table. Exactly ten even changes
of name preserve this table. They act freely on paths with a
designated start. Dividing by ten therefore counts words from rounds.

## A converse without assuming the catalogue

Keep the sixteen starts belonging to **any twelve** of the
twenty passages, after one consistent renaming. Leave their order
and all the calls open. Even with this freedom every possible
5,039 is one of the 97,374,548 just counted. This is a conditional
result. An unknown design might have fewer of the specified starts.

Take the six starts to be even. For each ordered back four we must
choose exactly one of the three possible starts. The six rows
covered by these alternatives are the same. There are 840 such
classes. At every joint, the chosen sources and destinations must
have the same size. Of the

$$
\binom 30^2+\binom 31^2+\binom 32^2+\binom 33^2=20
$$

pairs of subsets, seventeen have a legal matching. The other three
are singletons requiring F. At most one such exceptional joint is
allowed. A double always has a legal matching, and a triple has two.

The [case generator](../../python/twenty_rule.py) uses the twenty symmetries of
these groups of starts, ten forward and ten including reversal. It
checks the action on every arrow. The 125,970 subsets give 6,356 cases.
The [search](../../cpp/twenty_rule.cpp) answers one question in each case.
**Can any table other than the two specified ones occur?** Its only
constraints are the 840 classes, the 840 joints, at most one
exception and the specified starts. Thus it also tests possible
covers with many blocks.

At a class or joint keep all allowed local selections. Delete
those inconsistent with any decided start. Whenever all selections
agree about another start, decide it. If only forbidden
singletons remain at one joint, delete all forbidden singletons
elsewhere. An empty list is a contradiction. A branch can also
stop when every joint already forces the count of one reference
table. Otherwise try the inclusion and exclusion of an undecided
start. A trial leading to a contradiction or a reference table
can be discarded immediately. The choice of which start to try
first affects only the time.

The run with 1,000 probes per choice visited 354,745,010 nodes.
The greatest branching depth was 220. No third table survives.
Here is how to finish the check without
taking any assertion about either table on trust.

1. For a fixed table, group the starts according to the first three
   bells in cyclic order. There are 70 groups. Each has twelve back
   fours, with three possible front rotations at each. For the
   three back fours having a particular bell in fifths, the outgoing
   counts at `caeb` give the multiset of rotations. Try all orderings
   of these four multisets. Keep only those giving the required
   incoming counts at `abcd`. There are at most two choices per
   group for either table.
2. At a singleton, some pairs of choices for its two groups would
   require F. Force each such pair in turn, deleting the restriction
   at that joint only. The restrictions at the other singletons
   force a contradiction for all 160 such pairs in table 6 and
   all 300 in table 4. With no exception, try each group choice in
   turn and eliminate any forcing a contradiction. The program
   checks that all remaining combinations are allowed.
3. In table 4 the thirty binary choices all leave twenty separate
   round blocks of 162 changes. From each of our twenty starts the
   word `PBBBBPBPBPBBBBPBPBPBBBBPBPB` returns to its start.
   Every arrow on these circuits is forced. A single join cannot
   bring them together.
4. In table 6 the ten remaining choices are exactly the exchanges
   used in the count. All the ordinary matchings have already been
   considered. At a double a matching using one F can be uncrossed
   uniquely, and at a triple it can be uncrossed in either direction.
   Either operation splits one circuit into two. There is no
   one-block ordinary setting. The count therefore includes every
   possible case.

## Repeat the checks

Use Python 3.10 or later and a C++20 compiler. Leave assertions on.
The first three commands check the examples and count all paths
in the family. The fourth verifies the two tables without searching
for others. The final commands prove the converse from scratch.

~~~sh
python3 -B python/twenty_open.py
c++ -O3 -std=c++20 cpp/twenty_open.cpp -o count20
python3 -B python/twenty_open.py --solver ./count20
python3 -B python/twenty_rule.py
c++ -O3 -std=c++20 cpp/twenty_rule.cpp -o rule20
python3 -B python/twenty_rule.py 12 --solver ./rule20 --probes 1000
~~~

For a shorter check, replace 13 by 17 in the final command. That
covers 57 representatives of 1,140 subsets. To check against
published rows, the optional argument `--history folder` to
`twenty_open.py` uses the files for 44142, 35002, 87549 and 165714
in the [historical checks](../two-extents/saddleton-pair.md). The independent
comparison with the catalogue uses `--kinds kinds60.txt`.
