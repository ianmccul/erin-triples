# Keep just the sixty

[One-page rule](../../pdf/common-sixty.pdf) · [Seven examples](../../data/common-blocks.tsv) · [Checker](../../python/common_sixty.py) · [Download](../../downloads/common-sixty.zip)

**Yes, there are other lists.** Wren asked whether we could keep just
the 60 starts where the eleven versions agree and do something else
on the other 60. Once we allow the five missing pairings back in,
there are **eleven more** versions on the known tables.

The easiest way to make another list is to **leave the other 60
rows alone** in the reference column. This alone works on tables
3 and 5. Five further versions occur on table 31 and five on
table 32. We have rung [complete examples](../../data/common-blocks.tsv)
of all seven tables involved.

[Five fixed questions](five-questions.md) distinguish the 22 lists.
Four suffice if you choose the last one as you go.

These examples cover all 5,040 rows of Erin Triples in separate
round blocks of whole sixes, with plains and bobs only. There is
no missing join. They are examples of lists of six starts, and
give no new peal in one block.

In fact [none of these 22 lists](two-thirties.md) can occur in
a bobs-only peal or a true 5,039. For a marked bell just twenty
of the 120 starts force two separate 30s. [Looking both ways](paired-thirties.md)
also gives restrictions on any further list that could give a peal.

## Three ways to get exactly 22

1. Keep the 60 common starts. On the
   [34 known tables](../overview/count-patterns.md)
   the only possible lists of all 120 starts with 7 in sixths
   are the 22 below. This allows any choices at the other 60.
2. Keep the same 60 common starts. Without assuming any table,
   let the other starts be decided by a single marked bell or
   pairing in the broad sense below. Again exactly the same
   22 lists work.
3. Keep the same 60. Ask only that [some nonidentity renaming](repeat-starts.md)
   preserves the 120 starts with 7 in sixths. This allows arbitrary
   choices on each orbit. The same 22 lists work, regardless of
   any symmetry of the other 720 starts.

**A 23rd list remains open.**
It would need a new count table and no such symmetry.
The [circle test](repeat-starts.md#a-circle-tells-us-the-bell-names)
identifies the common sixty directly from the starts.

## Write them down

For each back four with 7 in sixths take the even reference row
`abcde7g` whose pairs `ac bd eg` make one of Wren's five. This
is the column headed [Five](../../data/pairing-rotations.tsv).

~~~
15 24 36     16 25 34     14 23 56     12 35 46     13 26 45
~~~

Turn the front three **zero, one or two times**.

| Turns | Start |
|---:|---|
| 0 | `abcde7g` |
| 1 | `bcade7g` |
| 2 | `cabde7g` |

Find the pairing containing `ab`. If it also contains `cg`,
always take **2**. These are the 60 common starts. If the pairing
contains `ce`, use one rule throughout the remaining 60.

| Rule | Turns on the remaining 60 | Lists | Pairings used | Tables |
|---|---|---:|---:|---|
| Leave alone | Always 0 | 1 | 15 | 3, 5 |
| Mark a bell | 1 if the bell is `a` or `e`, otherwise 2 | 6 | 10 | 7 |
| Mark a pairing | 1 if `b` goes with `d`, `e` or `g`, otherwise 2 | 5 | 10 | 27, 30 |
| Mark a pairing | 0 if `b` goes with `d`, 1 if it goes with `e`, otherwise 2 | 5 | 11 | 31 |
| Mark a pairing | 0 if `b` goes with `d` or `e`, otherwise 2 | 5 | 15 | 32 |

A pairing mark is any of Wren's five. In the last three lines
look up the partner of `b` in the **marked** pairing. This may
differ from the pairing used to find the reference row.

For example take `1236574`. The pairing containing `12` contains
`35`, so the rule matters. Mark `16 25 34`. The partner of 2 is
5, in fifths. Tables 27, 30 and 31 give `2316574`. Table 32 gives
`1236574` itself. Now mark `13 26 45` instead. The partner of 2 is
6, in fourths. This time tables 31 and 32 both give `1236574`,
while 27 and 30 still give `2316574`.

The first line differs from selecting no marks in
[Wren's combination rule](combined-marks.md).
No marks there means two turns throughout, which fails.
Here zero turns brings back all five of Wren's pairings.

## Why insisting on ten changes the answer

The common 60 use each of the ten other pairings **six times**.
They already supply all ten. Every zero on the variable rows adds
one of Wren's five. A turn of one or two never adds one, since it
keeps `eg` but changes its companions in the pairing. So requiring
exactly ten is precisely the requirement to allow just one or two
turns on all the variable rows.

That leaves the original eleven among the 22.
[The two ways round a corner](paired-directions.md)
shows that any further list giving ten must disagree between the
two directions at some corner. The two directions are free in the
first calculation here. On any table a rule [reading only two
places](position-rules.md) and omitting the five can give only
the original eleven.

## First check, using the 34 tables

For each ordered front four `q`, let `n(q)` be its number of
appearances at a six start. The same number of sixes must lead
there. The 34 columns of [counts](../../data/first-four-counts.tsv)
give 8,301 labelled tables under all renamings. An odd renaming
includes reversal, changing `abcd` to `badc` before relabelling.

* Each specified start must be present. The two other turns of
  its front three must be absent. Use this at both ends of a
  joint. A compulsory row requires the count to be at least one.
  An excluded row requires it to be at most two. These simple
  bounds leave **113 tables**.
* At a back four take one of the three turns. At each front
  four take one of the 17 selections of starts on the two sides
  that can be joined by plains and bobs. Keep only those with
  the prescribed count on each side. If all remaining selections
  agree about a row, act on that information. Continue until
  nothing more is forced. This eliminates another 80 tables.
* On the remaining **33 tables** every one of the 120 starts is
  now forced. Ring the seven examples and apply the 60 even
  renamings preserving Wren's five. These give exactly the 33
  tables and their prescribed starts.

Here is the duplication. Table 3 occurs once and table 5 in six
labellings, all with the same list. The six labellings of table 7
give six lists. Tables 27 and 30 occur five times each and give the
same five lists. Tables 31 and 32 give five different lists each.

## Second check, allowing any count table

For a marked bell take **any function** of its place in the
reference row. There are six possible places and three choices
at each, giving `3^6 = 729` rules. For a marked pairing take any
function of the place occupied by the partner of `b`. It has
five possible places, giving `3^5 = 243` rules.

All choices of the bell are equivalent by renaming and so are
all choices of pairing. There are three constant rules shared
between the two families. This gives `729 + 243 − 3 = 969` tests.
The checker verifies the orbits directly. With all the different
names there are `3 + 6 × 726 + 5 × 240 = 5,559` lists.

| Result | Classes | Lists |
|---|---:|---:|
| Fail by forced choices | 912 | 5,252 |
| Fail on completing the other 720 sixes | 52 | 285 |
| Work | 5 | 22 |

The 52 searches took 24,674 nodes in our run. They start only
with the 120 prescribed rows and the rules for the joins. The
numbers in the known tables are never used to discard a case.
Both checks allow the other 720 starts and the calls to have
no symmetry at all.

## Check the examples and the counts

Use the [download](../../downloads/common-sixty.zip)
with Python 3.10 or later and a C++20 compiler. From a fresh
extraction run `bash verify.sh`. The equivalent commands are

~~~sh
g++ -std=c++20 -O3 -DERIN_ALL_SUFFIXES cpp/start_symmetry.cpp -o starts
python3 -B python/common_sixty.py --solver ./starts
~~~

Use `python3 -B python/common_sixty.py --examples` just to ring
the blocks and check the rules. With no options the program also
checks all 8,301 tables and the forced cases of the second test.
Only the last 52 searches need C++.

Each line of `data/common-blocks.tsv` gives a table number, the
first row of a round block and one letter per six. Read all lines
of a single table together. P is a plain, B a bob. The checker
rings `3.1.3.1.3` followed by 7 for a plain or 5 for a bob.
It tests that each block comes round to its own start and
that the set of blocks gives every row exactly once.
