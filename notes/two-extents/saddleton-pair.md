# What survives of XY?

[Four-page note](../../pdf/saddleton-pair.pdf) · [Two orders](../../callings/10080-two-paths.txt) ·
[Calling from rounds](../../callings/10080-reordered.txt) · [Far calls](../../data/10080-reordered.tsv) ·
[Cut list](../../data/10080-cuts.tsv) · [Note, callings and checks](../../downloads/saddleton-pair.zip)

**Eight complete Xs and one Y survive. The Y is flanked by X on both
sides.** The original five-part repetition disappears. There is a
different symmetry which explains both the two open extents and the
fact that there are just two ways of making the rearrangement.

The restriction here matters. Keep every individual change of
[Philip A B Saddleton’s 10,080](https://complib.org/composition/44142),
with the same names on the bells and the same row on either side. A
change which occurs twice must still occur twice. Ask for a round block
which splits into **5,039 changes, one join, 5,039 changes, one join**,
with every row once in each open passage. This is a rearrangement.
The published peal itself has no such cut.

[From Saddleton to Weeks](../../pdf/from-xy.pdf) follows the same units into
a round 5,002. Keep 5,000 of its moves from the 10,080. The other
two cut out the 38 missing rows. [The construction and limit](../5002/from-xy.md) ·
[All 160 callings](../../data/5002-closest.tsv) · [Checks](../../downloads/from-xy.zip)

## Six pieces you can put together

Start at `1325764` and read version I from the top. Each length counts
rows in the piece. It is also the number of changes including the one
joining on to the next piece. Bob counts here **exclude** that join.

| Piece | Rows | First row | Last row | Bobs inside | Join in I | Join in II |
|---|---:|---|---|---:|:---:|:---:|
| 1 | 1,260 | `1325764` | `3152746` | 119 | P | B |
| 2 | 3,084 | `1325476` | `3152674` | 278 | B | P |
| 3 | 696 | `1325647` | `3152467` | 68 | P | B |
| 4 | 192 | `1325647` | `3152467` | 20 | B | P |
| 5 | 504 | `1325476` | `3152674` | 46 | P | B |
| 6 | 4,344 | `1325764` | `3152746` | 396 | B | P |

| Version | First open extent and join | Second open extent and join |
|---|---|---|
| I | 1 P 2 B 3 **P** | 4 B 5 P 6 **B** |
| II | 3 B 2 P 1 **B** | 6 P 5 B 4 **P** |

The numbers name the pieces and the letters are single changes.
P makes sevenths, B makes fifths. Version II reverses the order of
the three pieces in each half. Ring every piece forwards. The six
joining calls change over, so the old move from each end row
still occurs once each way. Both versions give **466 and 463 bobs**
in the two open extents. The extra bob at one of the joins brings
the total to 930.

The first three pieces between them contain all 5,040 rows, and so do
the last three. A passage begun at any one of the two indicated cuts
and relabelled to start at rounds ends at `2143765`. A plain would give
`1234675`, a bob `1234756`. Neither closes the extent by itself.

The [printed 10,080](../../callings/10080-reordered.txt) rotates version I to start
at rounds just before a calling position. Rounds recurs at 6,108 and 10,080.
The openings in that print are after changes 4,843 and 9,883. Continue
through the end and back to the beginning as necessary.

## Reading Saddleton’s X and Y

In [Philip Earis’s account of the peal rung on 13 August 2005](https://lists.ringingworld.co.uk/pipermail/ringing-theory_bellringers.org/2005-August/013685.html)
the calling is `(XY)⁵ (YX)⁵`. X takes 58 sixes and Y takes 110.
The first part ends are `4512367` and `3451267` respectively. Each
half comes round in five parts. The complete 1,680 calling positions are
one-part.

Separate the common and differing stretches into three units. To
avoid confusion with the six pieces above, C, U and V below are
**unit types**. Each unit starts immediately after a calling position and
finishes just before its exit. Ring `3.1.3.1.3`, then the first
call shown, another `3.1.3.1.3`, and so on, ending with
`3.1.3.1.3`. The single call at the exit depends on what follows.

| Type | Rows | Internal calls | P leads to | B leads to |
|---|---:|---|:---:|:---:|
| C | 156 | `PBPBBPPBPBBBBPPPPBPBBPPBP` | V | U |
| U | 96 | `PBBBBPBPBPBBBBP` | U | C |
| V | 252 | `PPBBPBPBPBBBBPBPBPBBBBPBPBPPBBPBPPPPBBBBP` | C | V |

**X is CUU, Y is CVV**, both going on to C. The last call of
X is therefore B and of Y is P. Count the actual calls when
looking for X or Y. For example a CVV followed by a further V would
have the wrong last call for Y.

Here is the entire new composition in that notation. Use the table
of exits within each piece and the specified single changes between
the pieces.

| Rows | Units |
|---:|---|
| 1,260 | `VVVVV` |
| 3,084 | `CVCUUCVVCUUCVCUUCVC` |
| 696 | `UCUUCU` |
| 192 | `UU` |
| 504 | `CUUC` |
| 4,344 | `VCUUCVCUUCVCVVVVVCVCUUCV` |

In the 3,084 read `CV · CUU · CVV · CUU · CVCUUCVC`. The middle
three groups give the intact **XYX**, 226 calling positions or 1,356
changes. Number calling positions from the start of the 466-bob passage.
It occupies calling positions 279–504 in I and 185–410 in II. Both have
four Xs in each open extent. Neither 1,680-letter word has a
shorter period or a reflection, even allowing a rotation.

## The pentagon

Place 1 to 5 around a pentagon. A position means a vertex and a
direction of travel, so there are ten. Write `abcde` starting where
you stand and reading *against* your direction of travel. The next
vertex ahead is `e`. At that position the entrance to each unit
and its effect on the position are as follows.

| Unit | Entrance | New position | What you do |
|---|---|---|---|
| C | `acbed76` | `edcba` | Step forward and turn round |
| U | `acbe6d7` | `baedc` | Step back and turn round |
| V | `acbe76d` | `eabcd` | Step forward and keep going |

The position reached is independent of the exit call. The exit
determines which unit you ring next at that position. For instance,
at `12345` the three starts are `1325476`, `1325647` and `1325764`.

U twice undoes itself. Thus X acts like C, and Y acts like U.
XY moves two places forward, YX two places back. That gives the
two opposite five-part structures in 2005.

At each position, C, U and V contain 156 + 96 + 252 = 504 rows.
Across all ten positions **the thirty units partition the extent**.
This is a small direct row check. The original peal uses each named
unit twice, once with each exit. In the first half it uses the ten
Cs and ten Us once each, but five Vs twice each, all facing the
same way. In the second half it doubles the other five Vs. This
accounts for 5 × 252 = 1,260 rows duplicated and as many missing
in either half. Rotating the start by five changes to the printed
rounds gives the same count of 3,780 distinct rows. Trying every
cut gives at most 4,128 in 5,040 consecutive rows.

In either new half all ten positions of **each** type appear once.
That is why it works.

## Why those are the only two orders

At a position there are three incoming units and three outgoing
units. The possible connections in the exit table make a hexagon.
To use all three arrivals and departures once each there are just
two matchings, all plain or all bob. The other half must take the
opposite matching, since each directed join occurs once in the peal.

The only exception is the position H where the first open passage
starts. It needs just two arrivals there. Each other position needs
three, so its final unused exit also points to H. The second passage
therefore starts at H as well. We can name the bells so that H is
`12345`.

**Why cut at unit entrances?** Within a unit every row after the
first has only one possible predecessor. If a passage started at
such a row, its predecessor would have to appear last in that
passage, since any earlier appearance would repeat the start.
The second passage would then start at the very same row. That
would give an ordinary 5,040 completing a circuit through all
thirty units. The next argument also rules this out.

**Follow C and U alternately.** Both are reversible moves on the
positions. They give this single ring, opened out at H.

```
   H   C   1   U   2   C   3   U   4   C   5   U   6   C   7   U   8   C   9   U   H
 12345   54321   45123   32154   23451   15432   51234   43215   34512   21543   12345
```

A bob passes straight through from C to U or U to C. A plain
arriving by U sends you straight back by U. Consequently an odd
position set plain and a later even position set plain trap a
circuit between them. Choose the nearest such pair. All intervening
positions must be bob, so a U travels back and forth and never
escapes. The other passage rules out **both** ends being bob for
the same reason.

In particular 1 must differ from each of 2, 4, 6 and 8. And 8
must differ from each of 1, 3, 5 and 7. That forces alternation
at the first eight positions. V visits the five odd positions in
a cycle. If all five were bob, that would be a separate 1,260.
This fixes the ninth call, too.

```
Position       1 2 3 4 5 6 7 8 9
466 bobs       P B P B P B P B B
463 bobs       B P B P B P B P P
```

For an ordinary closed extent there would be no H to break the
ring. V would require a plain on each side, odd and even, to break
both five-V circuits. Reading cyclically gives the same trapped
passage. This excludes closure **with this set of directed moves**.

Now trace the two lines from the three entrances at H, stopping
when H is reached. They give exactly the six pieces in the first
table. Of the three pieces on either line, the one beginning with C
must come between those beginning with U and V. There is no direct
U–V connection. Choose which end to start from. The two calls
already used at H then force the other half. This gives I and II.

There are ten choices of H in the original bell names. With the
start of the round block immaterial this gives twenty different
named circuits, two up to renaming. The two callings are still
different on allowing reversal.

## Moving as little of the original as possible

The 60 calling positions at unit exits are distinguishable by their ordered
pairs of rows. Each occurs just once. In version I with H at `12345`,
twenty have a different next such calling position in circular order. Each
of those twenty disjoint gaps must contain a cut. Taking whole
units does it in exactly twenty as the [cut list](../../data/10080-cuts.tsv)
shows. Number units 1–60 in `(CUUCVV)⁵(CVVCUU)⁵`, with unit 1
starting five changes before the initial rounds. The entry for
units 59–4 goes through the end of the original peal.

Six of the twenty named answers take twenty cuts and the remaining
fourteen take twenty-four. The six-piece description relates the
two *new* orders to one another. It takes twenty cuts to get from
the *rung* order to the first of them.

## Earlier open extents

An open extent of Erin Triples with bobs only already occurs in
[Philip Saddleton’s 5,070](https://complib.org/composition/35002),
[posted on 14 August 2017](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2017-August/026613.html).
Read cyclically, starting with the row after change 2,857 and
ending at change 2,826. In the same unit names its 475-bob passage
reads `(UC)⁴ U (UC)⁵ V⁵ C V⁵`. It has the same first and last
rows as the first passage in II. **Just nine moves differ.**
Make the three bobs at each of the fronts `2453`, `4125` and
`1342` plain. Follow the new connections. This gives the 466-bob
passage of II, keeping 5,030 original moves.

[Richard Weeks’s 5,040](https://complib.org/composition/87549)
has a jump from `3152674` to `1325476` at change 5,035.
Omitting it gives 5,039 ordinary changes with 469 bobs.
[Michael E Ovenden’s 5,070](https://complib.org/composition/165714)
gives another example with 451, starting at change 5,065.
In each of the 5,070s there is just one such cut. The other 31
changes are `7 (31313 5)⁴ 31313 7`.
[Pullin’s 10,080](https://complib.org/composition/63805) has at
most 4,176 distinct rows in any 5,040 consecutive rows.

Compare the 840 rows immediately after a calling position in an open
extent, including the starting row. Allow every renaming and
both directions, requiring identical counts for every first
four. The best agreement with Saddleton’s 840 six starts is

| Passage | Shared starts |
|---|---:|
| Saddleton 475 and Weeks 469 | 840 |
| Ovenden 451 | 828 |
| [424 bobs](../../callings/open-5039.txt) | 820 |
| [406 bobs](../../callings/open-5039-406.txt) | 812 |
| [391 bobs](../../callings/open-5039-391.txt) | 804 |

So the idea has a precedent. The last three callings differ from
those earlier examples. No claim of priority is needed.

## Reproduce the checks

Use Python 3.10 or later with assertions enabled. No third-party
packages are required.

```sh
python3 python/saddleton_pair.py
```

The [checker](../../python/saddleton_pair.py) constructs all rows, checks the
two routes independently against the original ordered changes,
tries every starting position, tests the pentagon rule and
enumerates paths on the thirty units. With H fixed there are
80 possible open passages from U and 80 from V. From either start
the counts for 463, 466, 469, 472 and 475 bobs are 5, 20, 30, 20
and 5. Only two from each start give a complementary passage.
Add `--write` to regenerate the four calling and cut files.

For the optional [historical checks](../../python/erin_history.py) download
the public Complib row data to a fresh folder.

```sh
mkdir rows
for id in 44142 35002 87549 165714 63805
do
    curl -fsSL "https://api.complib.org/composition/$id/rows" -o "rows/${id}rows.json"
done
python3 python/saddleton_pair.py --rows rows/44142rows.json
python3 python/erin_history.py rows
```

The first check compares all 10,081 rows with the published peal.
The second checks the five sources and the three local open extents.
