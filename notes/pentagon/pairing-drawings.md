# Where the 1,153 come from

[Two pictures](../../pdf/pairing-drawings.pdf) · [Sixty round blocks](../../data/table-27-blocks.tsv) · [All their starts](../../data/table-27-starts.txt) · [Make a drawing](../../python/pairing_drawings.py) · [Download](../../downloads/pairing-drawings.zip)

Take a complete set of round blocks in bobs-only Erin Triples.
Suppose the starts with 7 in sixths give
[the ten pairings outside Wren's five](five-or-ten.md).
How many sets of **all 840 six starts** are unchanged by
interchanging 2 with 4 and 3 with 6 together?

**On the known tables the answer is 1,153.** Draw a pentagon and
a square and the number comes out as `64 + 64 + 1,024 + 1`.

The starts are all even rows. The blocks between them cover every
row exactly once. We allow separate round blocks and require no
symmetry of the calls. A set of starts counts once however many
ways there are of joining it up.

For the longest possible round block on these three tables, draw
just the rim. It gives [3,690 changes with 251 bobs](other-ten-blocks.md)
and 25 short blocks to complete the extent.

## What the swap fixes

At each start `abcde7g` write `ac bd eg`. We want all ten pairings
other than these five.

| Name | Missing pairing | After the swap |
|---|---|---|
| Mark | `15 24 36` | Mark |
| A | `16 25 34` | B |
| B | `13 26 45` | A |
| C | `14 23 56` | D |
| D | `12 35 46` | C |

On the [34 known tables](../overview/count-patterns.md)
the ten occur on tables 7, 27 and 30. The [rule for a mark](five-or-ten.md#write-down-all-eleven-versions)
specifies all 120 starts with 7 in sixths. On table 7 we mark
a bell, so only 1 and 5 stay put. On 27 and 30 we mark a pairing,
so only `15 24 36` stays put. The drawings below decide the rest
of the 840 starts.

### Two pentagons give 64 each

Put 5 in the middle and `1 2 6 3 4` round the rim. Draw or leave
out each of the ten lines joining pairs of corners. The swap
reflects the drawing about the line through 1 and the centre.
The lines `24` and `36` are fixed individually. The other eight
make four pairs. Six choices, giving 64 drawings.

Putting 1 at the centre instead gives another 64. The two sets
of 120 starts differ, so there is no overlap.

### A square gives 1,024

Use A, B, C and D as points. Between any two we may draw an
ordinary line, an arrow in one direction, an arrow in the other
direction, or any combination of the three. That gives six lines
and twelve arrows, all independent.

* AB and CD are fixed. The remaining four lines make two pairs.
* No arrow stays put. Even the arrow from A to B becomes the
  arrow from B to A. So there are six pairs of arrows.

That makes ten choices, giving 1,024 drawings on table 27.
The square is just a convenient way to show this swap. For
the full group on the four points, picture a tetrahedron.

### The last one

Table 30 has the same 120 starts as table 27 with the same
pairing marked. But it has a different count table and no free
choices of starts. It contributes one more.

## What changes when a line is drawn?

One line or arrow changes four six starts together. Here is
AB in the labelling used by the program.

| Back four | Without AB | With AB |
|---|---|---|
| `3264` | `1753264` | `5173264` |
| `6432` | `1756432` | `5176432` |
| `3426` | `5173426` | `1753426` |
| `6243` | `5176243` | `1756243` |

Try AB and CD together with the arrows from A to C and B to D.
The swap preserves these four choices. They give
[60 round blocks](../../data/table-27-blocks.tsv)
covering all 5,040 rows. The [840 starts](../../data/table-27-starts.txt)
are listed in back-four order. Use Python 3.10 or newer, with
assertions enabled.

~~~sh
python3 -B python/pairing_drawings.py --table 27 --take A-B C-D 'A>C' 'B>D' \
    --starts my-starts.txt --blocks my-blocks.tsv
~~~

Use new filenames. Omit `--take` and its arguments to see the
available lines. At a Q-set with a free choice the example program
uses plains. On tables 27 and 30 there are no such choices.

## Count any symmetry, without counting twice

Now allow **any nonidentity even change of names** preserving
all 840 starts. Keep 7 as the bell we examine, and keep Wren's
system, either present as the five pairings or missing to leave
the other ten. In this count a change of names may move any bell
in principle. In fact the other six bells give all fifteen
pairings, even on the starts common to every drawing for the
chosen column. So the change of names has to fix 7 and preserve
the system.

| Table | Pairings | Drawing | Copies | Symmetric per copy | Sets | Up to even renaming |
|---:|---:|---|---:|---:|---:|---:|
| 4 | 5 | 30 arrows on six bells | 1 | 986,104 | 986,104 | 33,186 |
| 6 | 5 | 10 lines on five bells | 6 | 304 | 1,824 | 64 |
| 7 | 10 | 10 lines on five bells | 6 | 304 | 1,824 | 64 |
| 27 | 10 | 6 lines and 12 arrows | 5 | 3,184 | 15,920 | 564 |
| 30 | 10 | No choices | 5 | 1 | 5 | 1 |
| **Total** | | | | | **1,005,677** | **33,879** |

The six copies choose a centre. The five copies choose a pairing.
Different copies have different front-four counts. For the other
ten alone the result is **17,749 sets, or 629 up to even renaming**.
Across all seven choices of bell and six choices of system, the
five lines of the table account for `42 × 1,005,677 = 42,238,434`
labelled sets. The uniqueness of the bell and system prevents any
double counting across the 42 choices.

### The pentagon

For one centre the group has five reflections and four nonidentity
rotations. Each reflection fixes 64 drawings. Any two reflections
generate the full group. A nonidentity rotation already forces us
to treat all five sides alike, and all five diagonals alike.
These four drawings have all ten symmetries. So there are
`4 + 5 × (64 − 4) = 304` symmetric drawings. The other 300 come in
classes of five, giving `4 + 300 / 5 = 64` classes.

This count uses even changes of names only. Table 6 also occurs in
the [open 5,039 count](open-symmetries.md), where reading backwards
is allowed as well.

### The four points

The group consists of the twelve even permutations of A, B, C and D.
There are three double swaps. Any two together fix 64 drawings,
since the lines go in three pairs and the arrows in three groups
of four. These are fixed by the third swap as well. The three swaps
account for `3 × 1,024 − 2 × 64 = 2,944` drawings.

There are four cyclic groups of order three, according to which
point stays put. Each fixes 64 drawings. Two different such groups,
or one together with a double swap, generate the full group. Just
four drawings have all the symmetries, treating every line alike
and every arrow alike. Add `4 × (64 − 4)` for **3,184** altogether.

### The six points

On table 4 take all thirty arrows from one bell to another among
1 to 6. Use the group of 60 even renamings preserving the five
pairings. A double swap fixes two arrows, the arrows between the
two bells it leaves alone. No other nonidentity renaming fixes
an arrow.

A subgroup of size `s` containing `j` double swaps therefore
has `(30 + 2j) / s` orbits of arrows, by averaging fixed arrows.
Any drawing fixed by the subgroup selects entire orbits.
Starting with the largest subgroup, subtract the drawings
already counted for groups properly containing it.

| Group size | Groups | Double swaps per group | Arrow orbits | Drawings with exactly that group, per group |
|---:|---:|---:|---:|---:|
| 60 | 1 | 15 | 1 | 2 |
| 12 | 5 | 3 | 3 | 6 |
| 10 | 6 | 5 | 4 | 14 |
| 6 | 10 | 3 | 6 | 62 |
| 5 | 6 | 0 | 6 | 48 |
| 4 | 5 | 3 | 9 | 504 |
| 3 | 10 | 0 | 10 | 948 |
| 2 | 15 | 1 | 16 | 64,872 |

For example, each subgroup of order five lies in one subgroup
of order ten. Of the 64 drawings it fixes, 14 have precisely
that larger group and two have the whole group. That leaves 48.

Multiply the last column by the second and add to get 986,104.
For the number up to even changes of names, divide each contribution
by `60 / s` before adding.

## How the drawings were checked

The [program](../../python/pairing_drawings.py) works directly from
the [first-four counts](../../data/first-four-counts.tsv).
At each back four, choose just one of the three starts. At each
front four, try the specified number of starts and the same number
of predecessors in all combinations. Keep a combination exactly
when its two sides can be matched by plains and bobs.

Make all forced choices. If a trial leads to a contradiction, the
opposite choice is forced. In what remains, the two trials at
one undecided row force opposite answers on the same eight rows,
selecting four of them each way. This gives the exchanges.

Every possible filling has been retained. To see that the exchanges
are independent, check each back four and front four once more,
trying all settings of just the exchanges which touch it. Every
setting passes. These local checks suffice because the matchings
at different front fours can be chosen independently.

Finally take all even renamings fixing the column. For each group
of exchanges carried into one another, match one exchange to a line
or arrow fixed by precisely the same renamings. None of these
renamings interchanges its two settings. Carry the correspondence
round by renaming and check it on every exchange and every renaming.
Thus a drawing has exactly the symmetries of the starts it gives.
The assignment of particular lines to particular exchanges need
not be unique.

~~~sh
python3 -B python/pairing_drawings.py
~~~

This repeats the counts and produces a digest of all 1,153 sets
in the first question. For each pair of back fours interchanged
by the swap, keep the earlier back four. Read these 420 back fours
in order and record which of the three even starts occurs, numbered
0, 1 and 2 in increasing order. Sort the 1,153 strings, append a
newline to each and take SHA256.

~~~
6c1c1ea37efb44562068d8b84f6606a3fd518fb55e1a08a009ad7644e3e8427a
~~~

This is a calculation on five count tables. The [test without
assuming a table](fewer-pairings.md) proves that ten pairings
must have this shape when the starts have an even symmetry.
Whether a different table can add to the 1,153 is a separate question.
