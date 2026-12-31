# Combining the eleven marks

[Wren's argument on one page](../../pdf/three-bells.pdf) ·
[Check all 1,024 lists](../../downloads/combined-marks.zip)

**Out of 1,024 ways to combine the marks, just eleven work.**
They are the original six marks by a bell and five by a pairing.
Wren found this and gave the hand argument for three marked bells.
The independent check here uses forced choices followed by two
small searches. No catalogue of count tables is assumed.

Take all 5,040 rows of Erin Triples in **one or more round blocks**
of whole sixes, using only plains and bobs. Every join has to work.
In particular we do not allow the gap that would close a 5,039 on
paper. The starts, calls and counts need have no symmetry.

## What is being combined?

Use the even six starts with 7 in sixths. Keep the 60 starts where
[the eleven versions](../../data/pairing-rotations.tsv)
agree. At each of the other 60 back fours there are two possible
rotations outside Wren's five.

Use a row `abcde7g` of the column headed Five. At the variable back
fours one mark says either **yes** for `bcade7g` or **no** for
`cabde7g`. Pick any selection of the eleven marks. Use yes where an
odd number of the chosen marks say yes, and no everywhere else among
these 60 decisions. Picking nothing gives 60 noes.

* For a bell mark the answer is yes for `a` or `e`. Picking several
  bells therefore gives yes if exactly one of `a` and `e` is marked.
  Complementing the marked bells makes no difference.
* For a pairing mark it is yes when the partner of `b` is `d`, `e`
  or `g`. Exactly three of the five pairings say yes at each decision.
  So picking all five pairings in addition to a set of bell marks
  reverses every one of its variable decisions.

There is a simple count of the different lists. Because of
complementation we can leave bell 6 unmarked. That gives at most
`32 × 32 = 1,024`. The following argument shows that all are distinct.

## Why the count is exactly 1,024

Use the [six pentagons](../../notes/pentagon/four-looks.md).
There is one decision for each ordered pair of different bells
`e,a`, the centre and the corner. It is used twice, once going round
each way. Compare that decision with the one with centre and corner
interchanged.

A bell mark gives the same answer both ways. A pairing mark gives
the same answer if it pairs these two bells together, and opposite
answers otherwise. To see this, put the three pairs in the cyclic
order of the [five little cycles](../../notes/pentagon/four-looks.md#a-second-way-to-read-a-pairing).
From the centre's pair we colour its partner and both members of
the next pair.

Suppose a selection gives **no** everywhere. For every pair of bells
the number of selected pairings **other than** the one containing
the pair must be even. Hence the five pairing marks are either all
selected or all left out. Selecting all five would require the bell
marks to separate every pair of bells. This is impossible even on
three bells. With no pairing selected the bells must be all alike,
hence all unmarked by our convention.

If two selections gave the same list, taking the marks belonging
to just one of them would give no everywhere. We have proved that
the two selections must be identical.

There is also a quick test for membership in this family. First the
two directions at a corner must agree. Then compare each ordered
pair of bells with its reverse. The disagreements must be constant
on the three pairs of each pairing, with an even number of the five
pairings disagreeing. Reverse the decisions indicated by those
pairing marks. This leaves a symmetric answer on each edge between
two bells.

Now every triangle must have the same parity of yeses. A set of
marked bells cuts either zero or two edges of every triangle. All
five pairing marks together reverse this parity. Conversely, if
necessary reverse every answer to make all triangle totals even.
Leave 6 unmarked and mark each bell linked to 6 by a yes. The
triangles containing 6 then give exactly the required answers on
every remaining edge. This proves the test both ways.

## Why 40 classes?

There are 60 even renamings fixing the five as a system. A set of
marks fixed by one of these is a union of cycles, separately on
the six bells and on the five pairings. Count complementary sets of
bells just once. There is no extra case where a renaming takes a
bell set to its complement. Each renaming has odd order or fixes
at least one bell.

| Order | How many | Cycles on bells | Cycles on pairings | Lists fixed by each |
|---:|---:|---:|---:|---:|
| 1 | 1 | 6 | 5 | 1,024 |
| 2 | 15 | 4 | 3 | 64 |
| 3 | 20 | 2 | 3 | 16 |
| 5 | 24 | 2 | 1 | 4 |

For example each renaming of order two fixes
`2^(4−1) × 2^3 = 64` lists. The average number of fixed lists gives
the number of classes by Burnside's lemma.

~~~
(1,024 + 15 × 64 + 20 × 16 + 24 × 4) / 60 = 40.
~~~

## Where the other 1,013 fail

A renaming carries the whole question to another labelling. We
impose no symmetry on a solution.

| Test | Classes | Lists |
|---|---:|---:|
| Contradiction from forced choices only | 34 | 991 |
| Contradiction after trying the three starts of one six | 2 | 11 |
| Opposites of the eleven known versions | 2 | 11 |
| Actual examples | 2 | 11 |

Thus **after trying at most one six, the only lists left are the
eleven and their opposites**. Here an opposite reverses just the
60 variable decisions.

At each back four choose one of the three even starts. These give
the same six rows in different orders. From `abcdefg` a plain goes
to `caebgdf` and a bob to `caebdfg`. At each front four, called a
joint, match the starts that lead there to those that start there.
There are 17 possible selections of rows at a joint. There is one
empty choice, six ways to take one on each side, nine ways to take
two and one way to take all three.

Strike out any local choice that disagrees with something already
known. If every remaining choice takes a particular start, put it
in. If none takes it, rule it out. Repeat at back fours and joints.
An empty list of local choices is a contradiction.

Of the eleven lists in the second line of the table, one has no
marks at all. Try the back four `1236`. The three possibilities
`4571236`, `5741236` and `7451236` all lead to contradictions by
the rule above. The other ten lists each mark three of the five
pairings. For `16 25 34`, `14 23 56` and `13 26 45`, try `2154`
instead. Again all three options fail. Renaming covers the other nine.

The two remaining searches use the same rules, trying further
rotations as needed. In our run the opposite of a bell mark took
1,557 search nodes and the opposite of a pairing mark took 22,760.
Both failed. We have also checked all 38 exclusions by a separate
SAT encoding with independently checked proof traces.

The two sets of [example blocks](../../data/mark-blocks.tsv)
give the bell mark 5 in 54 blocks and the pairing mark `15 24 36`
in 28. Ringing every change and renaming the bells gives all eleven
positive answers.

## Wren's proof by hand for three marked bells

Mark 1, 2 and 3. We can test whether a row with 7 in sixths is on
the list without writing down the whole list. Turn the first three
until the pairing of firsts with thirds, seconds with fourths, and
fifths with sevenths is in Wren's five.

~~~
15 24 36     16 25 34     14 23 56     12 35 46     13 26 45
~~~

Call the resulting row `abcde7g`. Find the pairing containing
`ab`. If it also contains `ce`, and exactly one of `a,e` is marked,
use `bcade7g`. In every other case use `cabde7g`.

1. The four starts below are on the list. In each case the bob
   would require a different turn of a six already settled. So
   all four are plain.

   | Start | Bob would give | Already chosen | Plain gives |
   |---|---|---|---|
   | `5346271` | `4523671` | `5243671` | `4523167` |
   | `4156273` | `5421673` | `4251673` | `5421367` |
   | `2516473` | `1245673` | `2415673` | `1245367` |
   | `2316574` | `1253674` | `5123674` | `1253467` |

2. The first row of each line below is excluded by one of the
   plains just found. Each later row can be reached by a bob from
   the preceding row, or by a plain from a row with 7 in sixths
   missing from the list. Thus each whole line is out.

   ~~~
   5243167  →  4512367  →  1435267  →  3124567
   4251367  →  5432167  →  3514267
   2415367  →  1234567
   ~~~

3. Of the three starts with `4567` at the back, only `2314567`
   remains. A bob would give `1253467`, which already has a
   predecessor in step 1. So we must go plain to `1253746`.
   Now look **backwards from `2314567`**. A plain would have
   to come from `3426175`, missing from the list. Its predecessor
   must therefore be `3425167` by a bob.

4. That excludes `2345167`. The argument of step 2 now excludes
   `4213567` and then `1452367`.

5. From `1354267` both `5123746` and `5123467` are ruled out by
   the two starts beginning `1253`. We already lost `3514267`
   in step 2. So this six must start from `5134267`.

6. The only two ways to reach it are a bob from `1452367`, just
   excluded, and a plain from `1456372`, missing from our list.
   There is no way in.

The 60 renamings carry `123` to **ten** of the twenty triples. The
other ten are their complements, which give exactly the same lists.
That proves the assertion for every choice of three bells.

## Scope

The construction covers every combination of the eleven marks.
The 60 common rows are fixed, and the 60 other decisions are
linked. The calculation leaves open what happens if those other
decisions can be made freely, or if we drop the common rows.
The [test of all thirty corners](paired-directions.md) allows
all choices that agree in the two directions at each corner.
[Keep just the sixty](common-sixty.md) allows a third choice
and gives eleven more lists if the missing pairings may return.

## Checks

Run the following with Python 3.10 or later, with assertions enabled.

~~~sh
python3 -B python/three_bells.py
python3 -B python/combined_marks.py
~~~

The first checks Wren's argument line by line. The second counts
the lists and classes, proves the first two lines of the results
table and rings the positive examples. For the two remaining
classes the [download](../../downloads/combined-marks.zip)
contains two proofs that can be checked directly with
`python3 -B python/check_marks.py` in the extracted directory.
Alternatively run both searches from scratch with the same code as
for the [symmetry of the starts](../../cpp/start_symmetry.cpp).

~~~sh
g++ -std=c++20 -O3 -DERIN_ALL_SUFFIXES cpp/start_symmetry.cpp -o starts
python3 -B python/combined_marks.py --solver ./starts
~~~

Wren supplied the construction, the 1,024 and 40 counts, the
eleven survivors and the argument for three bells. The verification,
the counts by stage of elimination and the printable version of
the argument are our own.
