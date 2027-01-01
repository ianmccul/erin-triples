# Draw any part of Wren’s pentagon

[Draw on the pentagon online](https://ianmccul.github.io/erin-triples/ten-lines.html) · [Illustrated note](../../pdf/ten-lines.pdf) · [Choosing the exits](../../pdf/ten-exits.pdf) · [Download the interactive pentagon](https://raw.githubusercontent.com/ianmccul/erin-triples/main/callings/ten-lines.html) · [All 284 callings](../../data/ten-lines.tsv) · [Complete ZIP](../../downloads/ten-lines.zip)

Put **1, 2, 6, 3, 4** round a pentagon. Draw any of its sides and
diagonals. As long as you draw at least one line, you can have all
four of the following on that drawing.

| Erin Triples | One line | Two lines | All ten | Minimum with $e$ lines |
|---|---:|---:|---:|---:|
| Open 5,039, bobs only | 391 | 397 | 445 | $385+6e$ |
| Peal with two singles, same bell in sixths at both | 392 | 398 | 446 | $386+6e$ |
| Peal with two singles, same bell in sevenths at both | 393 | 399 | 447 | $387+6e$ |
| Round 5,002 after Richard Weeks | 393 | 399 | 447 | $387+6e$ |

The figures count **bobs**. The two peals use two ordinary `567`
singles in addition. Every extra line costs six more bobs. It makes
no difference which line.

This is a result about **one design**, table 6 of [Claude’s 34
tables](../overview/count-patterns.md). It includes all the
[97,374,548 known open callings](../overview/open-extent.md) and
the [10,023,942 two-single peals](../../two-singles.md) in the
existing count. The 5,002 is at Weeks’s start, counts and omissions.
Other designs remain possible. The bobs-only round 5,040 remains open.

The drawing specifies the **starts of the sixes**, allowing a change
of bell names and reading backwards. The open extent and the two peals
can use exactly the same starts, reading each six from the same end
when we compare them. For the 5,002 there is one fixed alteration to
the list after putting the drawing in a suitable position.

## Draw all ten without lifting the pencil

Start at 2 and follow

**2 – 6 – 3 – 4 – 1 – 6 – 4 – 2 – 3 – 1 – 2**.

Stop after **any** line. There is a 5,002, a 5,039 and a peal of
each sort. Go one line further. All four still work. In each of
the four recipes the Q-sets and the cuts stay exactly where they
were. We do not even need to turn the drawing.

For instance, stop at the first 1. You have drawn 26, 36, 34 and
14. The open 5,039 has 409 bobs. The peals have 410 and 411, and
the 5,002 has 411. Now add the diagonal 16. All four figures go
up by six.

The walk uses the list of ten Q-sets below for the 5,002 and
**rule B** for the other three. For these particular choices 121
drawings work as they stand. Start with 26. Of the $9!=362{,}880$
orders for adding the rest, 575 stay on that list all the way.
If we insist on a continuous walk, there are 132 ways to draw
all ten lines starting 2 to 6 and another 132 starting 6 to 2.
**Only the walk above works at every step** with these fixed choices.

## Try it

Save [ten-lines.html](../../callings/ten-lines.html) and open it
locally, or open it from the extracted ZIP in `callings`. Select a
line by clicking on it or by choosing its pair of bells. The first
row of buttons gives the sides and the second the diagonals. Choose
a length, then copy, save or print its calling. The slider follows
the walk. The page rings the letters from rounds and checks the rows
locally.

A drawing with a single line is the one underlying the
[393 on Complib](https://complib.org/composition/175562). With all
ten lines we have the starts of [Richard Weeks’s original
468](https://complib.org/composition/124721). Use its very same
starts and change seven fully bobbed Q-sets to plain to save 21
bobs, giving **447**. There are 74 ways to choose those seven.
One is `3124 3216 3612 4623 6142 6314 6413` in the naming below.
The remaining saving of 54 in the minimum comes from erasing nine
lines.

The page gives one minimum calling for each shape and length.
Its 393 uses a different selection of Q-sets from the published 393.
Its 447 also uses a different selection from the example just given.
The reason for that choice comes below.

## What a line does

Use [Wren’s pentagon](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2026-December/027367.html)
in the order above. The other two bells are 5 and 7. Start with
[twenty round blocks](qsets.md#a-way-to-build-the-table-from-four-round-blocks).
They have 360 bobs altogether.

~~~text
U = PBBBBPBPBPBBBBP
V = PPPBPPBPPPPBBPPPPPBPPBPBPB
R = V read backwards
~~~

Ring these four lines, and repeat them from all five rotations of
the names on the rim. Ring `3.1.3.1.3` before each letter. P makes
sevenths and B makes fifths.

| Start | Word | Changes |
|---|---|---:|
| `6314527` | U P U P | 192 |
| `1623547` | R R | 312 |
| `6142357` | U P U P | 192 |
| `1325476` | V V | 312 |

Each line of the drawing exchanges the starts of four sixes.
These are the only changes of start needed. For example, drawing
the side **26** makes these substitutions.

| Original | Replacement |
|---|---|
| `4751236` | `5471236` |
| `4753612` | `5473612` |
| `5471623` | `4751623` |
| `5473261` | `4753261` |

The back four stay put. Rotating the front three gives the same
six rows in another order.

Here is the rule at any corner $a$. Look for starts with $a$, 5 and
7 at the front in some order, a neighbour of $a$ in fourths and
a non-neighbour on the rim in fifths. There are eight. Use just
the four having one of the two indicated prefixes.

| Line drawn | Prefixes to exchange |
|---|---|
| The diagonal joining the two neighbours of $a$ | $a57$ and $57a$ |
| The side joining the other two corners | $a75$ and $5a7$ |

For 26 the corner is 4, with neighbours 1 and 3. This explains
the `475` and `547` above. The ten groups of four sixes are disjoint.
There are **800 unchanged starts and 40 which may move**.

As in the [check from the 394](qsets.md#why-nine-and-why-391), the
$2^{10}$ choices give all the possible starts on this table, even
allowing one bad match to close an open 5,039 on paper. At an ordinary
joint the starts tell us which calls to make. At a full Q-set we have
three plains or three bobs to choose from. Leave them all plain for
now. Every line then adds six bobs, giving $360+6e$.

### Why the blank drawing fails

Take the five rotations of the first two blocks above as one half
and the rest as the other. Each half has ten blocks. Each full
Q-set lies within one half. Turning three plains into three bobs
cycles three destinations. This is two interchanges, so the number
of blocks stays even in each half. At least four blocks survive.
The [open join](qsets.md#why-nine-and-why-391) needs two. The
[two-single argument](../../two-singles.md#why-392-is-the-minimum-in-case-2)
also excludes the empty drawing. For Weeks’s 5,002 the line 26
is compulsory in the specified position.

## Why 71 shapes?

Turning or reflecting the pentagon gives ten ways of changing the
names on the rim. Reading backwards as well lets us step round
the **star** instead of the rim. For instance, keeping 1 at the top
takes `12634` to `16423`. This exchanges sides and diagonals.

Number the corners 0 to 4 round the rim. The twenty maps are
$i\mapsto ai+b$ modulo five with $a=1,4,2,3$ and $b=0,1,2,3,4$.
For $a=2,3$ first turn every six round. Its new start is its last
row `acbedgf` in place of `abcdefg`. Fourths and fifths exchange
places and the two rules for prefixes exchange roles. The map
therefore carries each drawn line to the line joining the new
names of its ends. The checker tries every permutation of the
seven bells. Exactly these twenty preserve the table.

Count the drawings fixed by each map. The identity fixes 1,024.
Each of five reflections has six orbits on lines and fixes 64 drawings.
Each of four nontrivial rotations fixes four drawings. Each of ten
maps stepping round the star has three orbits and fixes eight.
Averaging gives

$$
\frac{1024+5\times64+4\times4+10\times8}{20}=72.
$$

Discard the blank drawing. This recovers the **71 sets of starts**
in the [open extent count](../overview/open-extent.md#from-one-example-to-the-whole-count).
Just [eight shapes](open-symmetries.md) give every 5,039 with at
least three symmetries of its set of starts.
For example, the rim and the star alone are the same shape. We keep
the geometry of the pentagon when comparing two drawings. Arbitrary
permutations of its five corners would identify too many of them.

## One list of ten Q-sets

Name a Q-set by the first four bells immediately **after** each
of its calls. Bob these ten in full. Leave the other ten plain.

~~~text
1364  1463  1632  2134  2346  3124  3612  4162  4261  4326
~~~

**For every one of the 71 shapes we can make a 5,002 with this
one list.** Try the twenty positions of the drawing. Use a position
containing the side 26. In forming the 5,002 replace these seven
starts by the one short group starting at `3215476`.

~~~text
1325476  1372456  3215764  3514276  4751362  5437162  7143562
~~~

This reverses the [restoration of the seven starts](../5002/join-limits.md#from-the-5002-back-to-the-two-blocks).
Ring `3.1.3` at the short group, bringing up rounds, then a plain.
The printed calling from rounds begins with that plain at change
one. Put `3.1.3.1.3` between letters and finish with `3.1.3`.

The nine exchanges at [Weeks’s counts and omissions](../overview/weeks-5002.md#precisely-what-is-minimal)
are exactly the nine lines other than 26. Every one of the 512
drawings containing 26 admits a round block with exactly ten
fully bobbed Q-sets. The ten separate 192s must all be opened,
so ten is best. The price is $363+6(e-1)+30=387+6e$.

There are 1,024 choices of one Q-set from each pair of exits
from the 192s. The list above works in **216 positions** and
reaches all 71 shapes. It is the **only** choice to do so.
The choice in the 393 on Complib works in 160 positions and
reaches 63 shapes. These figures refer to the same fixed way of
naming Q-sets and shortening the extent.

### Pick the exits by eye

At each corner of `1 2 6 3 4` make two four-bell entries.

1. From the corner read **one step back, two back, one forward,
   two forward**. Measure each step from the same corner.
2. Copy that entry, swapping its first and third bells.
3. **Keep 6 off the lead.** If an entry begins with 6, exchange its
   two halves.

For instance at 2 we read `1463`. The second entry would be `6413`,
so replace it by `1364`. Only one other entry needs changing.

| Corner | First entry | Second entry |
|:---:|:---:|:---:|
| 1 | `4326` | `2346` |
| 2 | `1463` | `6413` → `1364` |
| 6 | `2134` | `3124` |
| 3 | `6241` → `4162` | `4261` |
| 4 | `3612` | `1632` |

Why halves? In the original 192s, U followed by a plain takes
`abcdefg` to `cdabefg`. The two available exits therefore have
names `abcd` and `cdab`. At corner $h$ the first entry belongs
to the 192 with `5h7` behind at these two starts and the second
to the one with `h57`. This can be read directly from the two
starting 192s and their rotations.

### Five drawings force the ten exits

Here is a small test for uniqueness. Keep one Q-set at each 192.
Start with all 1,024 lists. Each drawing may be put in any of
its positions containing 26. Retain a list if at least one
position gives a single round 5,002. Keep the lists surviving
**all tests so far**.

| Drawing | Shape | Positions to try | Lists left |
|---|---:|---:|---:|
| One line | 1 | 1 | 40 |
| All ten | 71 | 1 | 18 |
| The rim | 43 | 1 | 7 |
| Two triangles sharing a corner, `4134` and `4264` | 48 | 3 | 2 |
| All lines except `24` and `36` | 69 | 4 | **1** |

The [one-page sheet](../../pdf/ten-exits.pdf) shows the five
drawings. The survivor is the list above. Trying every four of
the 71 shapes always leaves at least two lists. Five is therefore
the shortest test of this sort. This establishes uniqueness.
To establish that the list works everywhere the program still
checks all 71 shapes.

The other survivor after the two triangles is interesting in its
own right. It works for **69 of the 71 shapes**, missing only
65 and 69. Get it directly from Weeks's 468 by leaving these
seven fully bobbed Q-sets plain.

~~~text
1236  1632  3124  4623  6142  6314  6413
~~~

It is the only one of the 74 direct reductions to 447 to reach
as many as 69 shapes. The list for all 71 uses one fully bobbed
Q-set, `2134`, which Weeks left plain.

## One 5,039 and two peals on the same starts

Keep the **full** list of 840 starts. We may use a different
position of the drawing from the one used for 5,002.
Take the ten Q-sets above and leave **one** of them plain.
The following two rules suffice. Try A in all twenty positions,
then B if necessary. Stop when all three tests work.

| What to use | Rule A | Rule B |
|---|---|---|
| Q-set to leave plain | `3612` | `4261` |
| Six whose final bob is omitted | `1352467` | `5314267` |
| Six whose bob becomes a plain | `1356472` | `5316274` |
| First row of the open 5,039 | `5143672` | `1523674` |
| Two sixes to cut at plains for sevenths | `2465317 6325417` | `4261357 6341257` |

1. **Open 5,039.** With the nine Q-sets bobbed the aim is a 192
   and a 4,848. Join them by the two changes of call in the table.
   Check that all 840 sixes are visited. Count the first row and
   stop at the gap. On renaming the first row as rounds the finish
   is `2143765`.
2. **Same bell in sixths.** In this open calling from rounds,
   require the plain from `1234657` to `2143567` to come before
   the plain from `1234765` to `2143675`. Write the calling as
   $X$ P $Y$ P $Z$, each piece including its final five internal
   changes. Ring $Y$, single, $Z$ backwards, bob, $X$ backwards,
   single. [Why the order matters](../../two-singles.md#which-391s-work).
3. **Same bell in sevenths.** Go back to the 192 and the 4,848.
   Cut them at the two plains in the last line of the table. Start
   immediately after the first plain, go round that block to the cut,
   make a single, ring the other block backwards and make a single
   to close. The two cut plains have gone.

Rule A gives the open extent and the peal with the bell in sevenths
on all 71 shapes. It gives all three callings together on **66**.
Rule B supplies the remaining **five**. Both rules use the same
eight fully bobbed Q-sets and differ in the ninth.
Where there is a choice, the interactive page gives priority to
the continuous walk, then to using the same position for the
5,002 as for the longer callings.

### Why these prices are best

The 192s are there with all full Q-sets plain, whatever the drawing.
To have only two blocks we must open at least nine of them. That
costs at least 27 bobs. The open join saves at most two bobs.
The open extent therefore costs at least $360+6e+27-2$.

In the [five possible cases for two singles](../../two-singles.md#the-five-cases-on-kind-6),
two leave a separate 30. In the case with the same bell in sixths,
only one of the ten 192s can be disturbed by the cuts themselves.
The cuts save one bob. At least $360+6e+27-1$ bobs remain necessary.
In the two cases with the same bell in sevenths, undoing the singles
gives two plains and a pair of blocks. This needs at least
$360+6e+27$ bobs. The constructions attain all three bounds.

## Counts and checks

[Numbers by how many lines are drawn](../../data/ten-line-counts.tsv)
give both the full counts and the numbers attaining the minima in
each row. The 5,002s use the printed direction and start. The 5,039s
are distinct words from rounds with reversal counted separately.
The two-single peals are counted up to rotation, relabelling and
reversal. The totals therefore answer different counting questions.

For example, there are **22,372** open words on a single line,
of which 1,520 have 391 bobs. All ten lines give **268,224**
open words, of which 2,208 have 445 bobs.

Use Python 3.10 or later with assertions enabled. No other packages
are required. From the root of the repository or the extracted ZIP
run

~~~sh
python3 -B python/ten_lines.py
python3 -B python/ten_lines.py --lines 12 26 36
~~~

The [program](../../python/ten_lines.py) checks the choices of starts,
the group, the 512 sets of starts and 1,024 selections of Q-sets
for the short block, and the two rules above. It counts the successful
orders of drawing lines by adding up the counts for all possible
last lines. The continuous walks are listed separately by trying
each unused line at the current corner. It rings every change
of all 284 examples, checks the two positions of the singles and
compares the [letters](../../data/ten-lines.tsv) with the offline page.
The last table regroups the published totals for [5,002](../../data/5002-qsets.tsv),
[5,039](../../data/5039-qsets.tsv) and [two singles](../../data/peals-by-bobs.tsv)
using the price of each exchange and each bobbed Q-set.
At the gap of a 5,039 the cost changes by $+1$ or $-2$. These differ
modulo six, so the number of lines is determined by the number of bobs
and the number of fully bobbed Q-sets.

The line construction and checks were developed with Codex from
Wren’s pentagon, the count table in [Claude’s
catalogue](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt)
and Richard Weeks’s 5,002.
