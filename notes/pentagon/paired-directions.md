# The two ways round a corner

[Twelve drawings on one page](../../pdf/paired-directions.pdf) ·
[Surviving classes](../../data/paired-directions.tsv.xz) ·
[Reproduce the calculation](../../downloads/paired-directions.zip)

**Give each of the thirty corners its own choice. Just eleven of
the 1,073,741,824 lists can be completed.** These are the same
eleven that Wren found among the
[1,024 combinations of marks](../../notes/pentagon/combined-marks.md).

The question is about all 5,040 rows of Erin Triples in one or more
round blocks of whole sixes. Use plains and bobs only. Every join
must work. The result assumes no list of count tables and no
symmetry of the starts or calls.

## The question

Look at the 120 even starts with 7 in sixths. Use the column
[Five](../../data/pairing-rotations.tsv)
as a reference. For a given back four its entry is the unique
even row `abcde7g` with `ac bd eg` one of these pairings.

~~~
15 24 36     16 25 34     14 23 56     12 35 46     13 26 45
~~~

We want to **omit these five pairings**. Turn the front three of the
reference row in one of the two ways, leaving its back four alone.

| Answer | New start |
|---|---|
| Yes | `bcade7g` |
| No | `cabde7g` |

Keep the 60 starts common to the eleven versions. They are the
no answers wherever the pairing in the five containing `ab` also
contains `cg`. At the other 60, it contains `ce`.

Now put just one condition on those other answers.
**Give the same answer whenever the first and fifth bells of the
reference row are the same, in the same order.** We do not require
the answers to come from a mark, or even from a combination of marks.

## An example

Put 5 in the middle of the pentagon `1 2 6 3 4`. Start from 1.
The two directions give two reference rows.

| Way round | Five | Yes | No |
|---|---|---|---|
| `1 2 6 3 4` | `1236574` | `2316574` | `3126574` |
| `1 4 3 6 2` | `1463572` | `4613572` | `6143572` |

Choose the two starts in either the yes column or the no column.
Make an independent choice at each of the five corners of each
of the [six pentagons](../../notes/pentagon/four-looks.md).
Each ordered pair of centre `e` and corner `a` comes up twice,
once in each direction. So we have `6 × 5 = 30` independent
choices and `2^30 = 1,073,741,824` different lists.

## The answer

Every list that extends to closed blocks obeys **one** of the
following two rules throughout.

* Pick a bell. Give a yes at its own centre and wherever it is the
  corner. One pentagon has five yeses and each of the others one.
  There are six ways.
* Pick one of the five pairings. At each centre give a yes at the
  corner paired with the centre and its two neighbours. Every
  pentagon has three consecutive yeses. There are five ways.

Thus in a twelfth list keeping the common rows and omitting the
five, **at least one corner must answer differently in the two
directions**. In fact [any rule reading two places](position-rules.md)
also gives only the original eleven. Whether a twelfth list exists
with no rule imposed is open.
If the five pairings may return, [keeping just the common
rows](common-sixty.md) gives eleven further lists on the known tables.

## How it was checked

| Stage | Labelled lists | Classes under renaming |
|---|---:|---:|
| All thirty choices free | 1,073,741,824 | 17,912,448 |
| After following forced choices | 1,483,928 | 25,193 |
| With complete blocks | 11 | 2 |

For the first line count cycles on the thirty ordered pairs.
The identity gives thirty. A renaming of order two fixes just
two bells, so it has two fixed ordered pairs and fourteen pairs
of interchanged questions. Orders three and five give ten and
six cycles respectively. A fixed list must be constant on each
cycle. Averaging the number of fixed lists over the 60 renamings
gives `(2^30 + 15 × 2^16 + 20 × 2^10 + 24 × 2^6) / 60` classes.

For each back four exactly one of the three possible even starts
must occur. They ring the same six rows in different orders. For
each front four there are three possible starts going into that
joint and three going out of it. There are 17 ways to choose
subsets that can be matched up using only plains and bobs.
The program works these out from the changes.

1. Go through the corners one at a time, trying both answers.
   For each answer put in both starts. Strike out every selection
   at a back four or a joint inconsistent with what is known.
   Anything on every remaining selection is compulsory. Anything
   on none of them is out. Continue until nothing more follows.
   If a back four or joint has no choice left, the whole branch
   fails. With `r` unasked questions that accounts for `2^r` lists.
2. The 60 even renamings preserving the five carry a list and
   its completions to another labelling. They act on the ordered
   pairs of bells. We check that the surviving lists are closed
   under this action, and take one representative of each class.
3. Two classes have [explicit examples](../../data/mark-blocks.tsv).
   Ring all 5,040 rows of each example, test the joins and check
   that renamings give just the eleven lists above.
4. For the remaining 25,191 classes fix the 120 starts and try
   to complete the other 720 sixes. At a trial six consider every
   remaining turn. A contradiction rules out that turn. A fact
   forced by all the turns can be used unconditionally. When
   choices remain, branch on a six, trying all its possibilities.
   No class has a completion. Our run visited 83,425 search nodes
   in this last step.

We repeated the first pass with two implementations. Both gave
the same 1,483,928 lists in the same order. We also repeated the
last pass with the harder searches run separately.
This is an exhaustive computation.

## Repeat the checks

Use [the download](../../downloads/paired-directions.zip)
with Python 3.10 or later and a C++20 compiler. Run `bash verify.sh`
in a fresh extraction, or run the commands below. No SAT solver
or other library is required.

~~~sh
g++ -std=c++20 -O3 cpp/paired_directions.cpp -o corners
g++ -std=c++20 -O3 -DERIN_ALL_SUFFIXES cpp/start_symmetry.cpp -o starts
python3 -B python/paired_directions.py --filter ./corners --solver ./starts
~~~

The [driver](../../python/paired_directions.py) runs the
[test of the colourings](../../cpp/paired_directions.cpp) and the
[test of the joins](../../cpp/start_symmetry.cpp).
The two options are independent. Omit `--filter ./corners` to use
the saved representatives without repeating the billion-list
enumeration. Omit `--solver ./starts` to skip the final searches.
With no options the program checks the arithmetic of the saved
classes and rings the positive examples.

The data file `paired-directions.tsv.xz` contains the 25,193
representatives in hexadecimal and the number of lists in each
class. Read bits from the low end in order `12, 13, 14, 15, 16,
21, 23, …, 65`, centre first. A set bit means yes. Each
representative has the least number among its images.
