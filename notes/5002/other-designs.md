# Two other ways to cover 5,002 rows

[Four-page note with the callings](../../pdf/other-designs.pdf) ·
[Plain text](../../callings/other-designs.txt) · [Inputs and checks](../../downloads/other-designs.zip)

**Both examples use 5,002 distinct rows of Erin Triples. Both require
separate blocks.** One needs at least 32, the other at least 30.
Each of the two arrangements below uses 438 bobs. Neither gives a
single round 5,002. No change of starting point, change of bell names
or reversal can turn the two designs into one another or into
[Richard Weeks's 5,002](https://complib.org/composition/124721).
The minimum numbers of blocks already distinguish all three.

| Example | From rounds | Other blocks | Total | Minimum blocks |
| --- | ---: | --- | ---: | ---: |
| A | 1,816 | Four 396s, twenty-six 60s and a 42 | 5,002 | 32 |
| B | 1,918 | Four 396s and twenty-five 60s | 5,002 | 30 |

Ring each line in the [file](../../callings/other-designs.txt) from its own starting
row. The first change is a decision, `P` for 7 or `B` for 5. Follow each
decision with `3.1.3.1.3`. On the line from rounds only, finish with
`3.1.3` after the last decision. All the 60s use `BBPBP` twice. The
396s use one 22-letter calling three times, forwards or backwards,
with the starting point adjusted. The 42 is a plain course.

## The design and its six missing tallies

Before every decision tally the first four bells in order. There are
834 readings and 840 possible orders. The **design** here specifies
these 840 counts and the six entirely missing groups, with rounds at
the short group. It leaves the starting rows of the ordinary sixes
and all the calls free. The other two missing rows are `1325476`
and `3124567`.

| Example | Missing labels | Rename 1234567 as |
| --- | --- | --- |
| A | `1724 2547 3124 5246 6324 7654` | `1236457` |
| B | `1426 2564 3126 4756 5267 7326` | `1237465` |

Use the last column on both the labels and the readings. It takes
both lists to `1726 2467 3126 4265 5326 7546`. The short group now
falls in different places in the two examples. The integer tables
in this common labelling agree. Put one extra tally against each
of the following six orders.

~~~text
3152   3127   5341   1734   7415   4573
~~~

These [six additions](../other-designs/near-distance.md) restore the totals at the
corners, giving 840 readings altogether. They make no promises about
whether the 5,040 can actually be rung.

| How many readings of one order? | 0 | 1 | 2 | 3 | Odd |
| --- | ---: | ---: | ---: | ---: | ---: |
| Weeks | 261 | 344 | 215 | 20 | 364 |
| A or B | 243 | 383 | 191 | 23 | 406 |
| After the six additions to A or B | 240 | 384 | 192 | 24 | 408 |

In the [previous 156 examples](../../data/near-counts.txt), making the corresponding
six additions gives the counts of an actual full cover in every case.
The new table **cannot be rung as a full cover**, even in several blocks.
The final test below shows why. With reversals, A and B add four
tables to that earlier sample. This is a comparison with that sample,
without a claim of historical priority or a classification of all
possible 5,002s.

## A recipe with three full covers

The [two starting examples](../../callings/mark-seeds.txt) are full covers X and Y
of 5,040 rows, each in 50 blocks. They are kinds 2 and 27 from
[Claude's collection](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt),
turned to the convention of a decision first. X keeps the names.
For Y, swap 2 with 3 and 4 with 6.

Make a third cover Z by taking **Y backwards with 2 and 6 exchanged**.
Count the first four places before decisions. In each of X, Y and Z
mark the orders whose count is odd. The numbers of marks are 360,
480 and 480.

Keep an order if **one or all three** of X, Y and Z mark it. This
gives exactly the 408 marks of the restored table. Reversal is easy
to check because the first four bells `abcd` become `badc` at either
decision. Start at the other side of the decision and exchange the
two names. The program rings the three covers in full before comparing
all 840 entries.

This rule gives the parities. To obtain A and B we still have to
remove the extra six marks, solve for actual counts and match the
sixes. The [other search with two inputs](../other-designs/near-mixtures.md) kept
each parity on which the two inputs agreed. The three-input rule
can change one of those agreements.

[All triples of patterns](../starts/three-marks.md) give exactly ten ways to
produce these 408 marks with the names fixed. The example above
is one of two using kinds 2, 27 and 27.

## Why 32 and 30 are exact

Read backwards from a pre-call row `abcdefg`. Its label is `defg`.
After the five internal changes and the decision, the two possible
rows are `caebgdf` and `caebdfg`. At rounds use three internal
changes, giving `2351746` or `2351467`. Thus the next first four
places are determined before choosing the call. Call the current
four the entry and the next four the exit.

Group the starts by the 70 cyclic orders of the first three bells.
For instance `123` covers `123`, `231` and `312`. Each group ordinarily
has twelve labels. At each label choose one of its three rotations,
omitting absent labels and insisting on rounds at the short group.
First match the prescribed entries by assigning the three rotations
among the labels with the same fourth bell. Keep only fillings that
also match the exit counts.

At an order of four bells the two calls between the three possible
sources and the three possible targets exclude just one partner per
row, all different. With two selected on either side a matching
exists and is unique. With all three there are two matchings. With
one there might be none. Hence only singleton orders can make two
otherwise suitable fillings incompatible.

For A and B the 70 lists of fillings have sizes one, two and five
with multiplicities 34, 29 and 7. Remove a filling if it has lost
all partners in another list. Temporarily fix one choice and repeat.
An empty list proves that choice impossible. After these tests there
are 52 fixed groups and 18 independent choices of two. Check every
remaining pair directly.

Each binary choice changes four starts and redirects eight arrows
on labels. There are also 23 choices at complete groups of three
matches. All 41 choices act on disjoint sets of sources and disjoint
sets of targets. This accounts for $2^{41}$ routings in each case.

Trace the arrows untouched by the choices. A has 26 complete 60s
already, B has 25. Contract the remaining fixed paths to their
endpoints. Join two choices in a diagram whenever one can lead
to the other. The diagram has five components.

| Component | Settings | Least blocks | Ways to attain that minimum |
| --- | ---: | ---: | ---: |
| Each of four 396s | 64 | 1 | 2 |
| Remaining 1,858 in A | 131,072 | 2 | 73 |
| Remaining 1,918 in B | 131,072 | 1 | 2 |

This table comes from testing every setting in each component.
The independent minima add. They give $26+4+2=32$ in A and
$25+4+1=30$ in B. The numbers of routings attaining these minima
are $2^4\times73=1,168$ and $2^4\times2=32$. Of those, 96 and 16
respectively attain the least number of bobs, 438. The longest
possible single circuit in either design is 1,828 in A and 1,918
in B.

## The 256 tests at 5,040

Repeat the local calculation after adding the six tallies, using
only whole sixes. Delete any option with no partner at a neighbouring
group, until the lists stop shrinking. There are 32 fixed lists,
30 lists of two and eight lists of four. Eighteen of the binary
choices have no effect on any other group.

The eight lists of four sit at the corners of a cube. Join each
pair on the same line of this table, using the indicated two-way
choice as well as the direct compatibility test.

| Black corner | White corner | Two-way choice |
| --- | --- | --- |
| 123 | 127 | 125 |
| 123 | 163 | 153 |
| 123 | 234 | 235 |
| 167 | 127 | 157 |
| 167 | 163 | 165 |
| 167 | 467 | 567 |
| 274 | 127 | 275 |
| 274 | 234 | 254 |
| 274 | 467 | 457 |
| 346 | 163 | 356 |
| 346 | 234 | 345 |
| 346 | 467 | 465 |

Each edge permits eight of the sixteen pairs of choices at its ends.
The twelve two-way choices are distinct. Set the black corners in
$4^4=256$ ways. For each white corner choose its best option against
the three black neighbours. The white choices are independent, so
the four scores can be added.

| Best edges satisfied out of 12 | Black settings |
| ---: | ---: |
| 8 | 28 |
| 9 | 152 |
| 10 | 76 |
| 11 or 12 | 0 |

There is always a conflict, even if one edge test is dropped. This
proves the failure of this particular restoration. It leaves the
general 5,040 question open.

## Check it

The [Python program](../../python/other_designs.py) uses just the standard library.
Put it beside [the two covers](../../callings/other-designs.txt) and
[the two inputs](../../callings/mark-seeds.txt). The first command rings the two
5,002s. The second also proves the minima, checks the three full
covers and repeats the 256 tests. Use Python 3.10 or later with
assertions enabled.

~~~sh
python3 -B python/other_designs.py --ring-only
python3 -B python/other_designs.py
~~~
