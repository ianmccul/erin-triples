# Twenty-one blocks become one

[Two-page illustrated note](../../pdf/marks-and-lines.pdf) · [Seven 234s](../../data/4410-lines.tsv) · [Lengths and callings](../../data/4410-steps.tsv) · [Download](../../downloads/marks-and-lines.zip)

Here is a way of making the [four 4,410s](four-4410s.md)
of bobs-only Erin Triples on table 11. It also explains why there
are so few. The useful observation is that **putting three marks
in the wrong places makes a complete 234**. It does so whatever
else we choose, even before the three rings have been settled.

## From 21 blocks to 9, then 3, then 1

Table 11 specifies how often each ordered front four occurs at
a six start. These counts require 21 separate blocks of five bobs.
Set the 21 thirties aside throughout. We want the other 4,410
changes to go round in one block.

The [original calculation](four-4410s.md#what-do-the-places-stand-for)
gives 28 independent choices, each with two settings.

* Twenty-one take the form of arrows at seven places on each
  of three rings, A, B and C. A pair of arrows facing each
  other means an extra 30. To avoid this each ring must go
  consistently forward (F) or backward (B).
* Seven are places we can mark on a circle. Marking one changes
  nine starts and adds six bobs. The places are numbered 1 to 7.

For example FBB means A forward, B and C backward.
[The two choices of start](../../data/4410-starts.tsv)
are given for every six. A dash in the last column means that
the first start is compulsory. In this table there is a unique
way to join up the starts once we have chosen them.

Begin with all the rings going the same way and no marks.

| Directions and marks | Blocks | Lengths in changes | Bobs |
|---|---:|---|---:|
| FFF or BBB, unmarked | 21 | Seven 162s, seven 180s and seven 288s | 378 |
| Reverse A | 9 | 1,176 and 1,218, with the seven 288s untouched | 378 |
| Mark 1 | 3 | 288, 1,752 and 2,370 | 384 |
| Add mark 3 | 1 | 4,410 | 390 |

Reversing A changes 28 starts, four for each place on the ring.
Mark 1 takes in both the long blocks and six of the seven 288s.
Whichever way the rings went to begin with, mark 3 joins the
last three blocks.

With BFF we may finish with mark 2 instead. With FBB we may
add mark 5 after 1 and 3. Trying that with BFF would break
the long block into a 132, a 1,674 and a 2,604.

## One word gives seven separate 234s

Use `P` for `3.1.3.1.3.7` and `B` for `3.1.3.1.3.5`.
Try this from the first row.

| Mark | Start | Calls | Next start |
|---:|---|---|---|
| 1 | `2735164` | `BBPBBBBPBPPPP` | `4213567` |
| 3 | `4213567` | `BBPBBBBPBPPPP` | `7451362` |
| 4 | `7451362` | `BBPBBBBPBPPPP` | `2735164` |

Ringing the three lines checks that the block comes round.
Why is it **forced**? Each of its 39 joins can be checked separately.
At a front four list the sixes leading to it and those starting
there. At most two of the 28 choices can be relevant, one on
either side. Try both settings of each. Every possible selection
has a unique matching by plains and bobs.

For example the first bob takes `2735164` to `3217564` whenever
place 1 is marked. The last plain in the first line takes
`2346175` to `4213567` whenever place 3 is marked. All eleven
joins in between occur in every setting. The next two lines
work in just the same way. Thus exactly six joins have a condition,
each of them the presence of one mark. **Marks 1, 3 and 4 suffice
on their own.** The test applies to all `2^28` settings.

Renaming `1234567` to `4765321` shifts the marks by one. There
are seven versions of the block, all using the same word, on
[seven disjoint sets of 234 rows](../../data/4410-lines.tsv).
They require the following triples of marks.

~~~
134   245   356   467   571   612   723
~~~

These are the seven lines of a Fano plane. Each pair of points
is on one line and two lines meet in one point. The points
here label the places to mark.

A set of marks for a 4,410 cannot contain a line. Equivalently,
the unmarked places must meet all seven lines. Two points meet
only five lines. Three meet them all if they are on a line,
and meet just six otherwise. Hence we may mark at most four
places. With four marks the three unmarked places must be a line.

## Three further obstructions

If all three rings go the same way, a separate 162 is inevitable.
It takes no notice of any of the seven marks. Rotate the rings
in the other cases so that A is the odd one out. Renaming by
`1375642` cycles A, B, C and doubles the distances between marks
modulo seven. With BFF there are two more useful obstructions.

| Rings | Required marks | Length | Start | Calls |
|---|---|---:|---|---|
| FFF | None needed | 162 | `7461253` | `BPBPBBBBP` three times |
| BBB | None needed | 162 | `7651243` | `BPBBBBPBP` three times |
| BFF | 1 and 4 | 132 | `6241357` | `PPBPBBBBPBBBPBBBBPBPPP` |
| BFF | 1, 2 and 3 | 264 | `5721346` | `PPPBBPBBBBPBPPBBBPBBBBPBPBPBBBBPBPPPPBBBBPBP` |

Again every join is forced, whatever other marks we add.
We can move the indicated marks round the circle together.

## Just fourteen trials

Up to shifting the marks round the circle, the line condition
leaves no marks, one single mark, three pairs, four triples and
one set of four. In BFF, barring a pair three places apart
leaves only two kinds of pair. It also leaves only one kind of
triple, three consecutive marks, which the 264 rules out.

| Marks | BFF | FBB |
|---|---|---|
| None | Nine blocks | Nine blocks |
| 1 | Three blocks | Three blocks |
| 12 | **4,410** | 252, 324, 3,834 |
| 13 | **4,410** | **4,410** |
| 14 | Ruled out | 786, 1,482, 2,142 |
| 123 | Ruled out | 252, 252, 1,014, 1,188, 1,704 |
| 124 | Ruled out | 678, 786, 924, 1,008, 1,014 |
| 125 | Ruled out | 324, 582, 3,504 |
| 135 | Ruled out | **4,410** |
| 1235 | Ruled out | 756, 1,626, 2,028 |

For each of the fourteen cases [the table of checks](../../data/4410-steps.tsv)
gives a shortest block outside the compulsory thirties. Ring it
to see why the others fail. These are the
[four successful callings from rounds](../../callings/four-4410s.txt).

## Recovering the two starting arrangements

Each of the four answers has 21 versions on the given table.
Choose which ring is the odd one out, then shift the marks any
of seven ways. Here is a way back to the beginning from any
one answer.

Lay out its 21 versions. For each six, identified by its back
four, use the start chosen by the majority. Each ring takes
the majority direction in fourteen versions out of 21. A particular mark
occurs in six versions if there are two marks and in nine if
there are three. So every mark loses and the rings all go the
same way. We have reconstructed the original 21 blocks, with
the same compulsory 30s as before. The majority differs from
each version at exactly 46 starts for the first three callings,
and 55 for the fourth.

## Checking

From a fresh extraction of the [download](../../downloads/marks-and-lines.zip)
use Python 3.10 or later with assertions enabled.

~~~sh
python3 -B python/four_4410s.py
python3 -B python/marks_and_lines.py
~~~

The first program obtains the choices from the counts, tests the
1,024 settings after settling the rings, and checks the four
callings. The second tests the conditions for every join in each
obstruction, compares the loops before and after the alterations,
rings the fourteen cases and checks the majority calculation.
Only the standard library is needed.
