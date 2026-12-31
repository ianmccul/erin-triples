# Which 5,039s have at least three symmetries?

[Eight drawings on two pages](../../pdf/open-symmetries.pdf) · [Numbers for every drawing](../../data/5039-shapes.tsv) · [Check the count](../../downloads/open-symmetries.zip)

**Exactly 4,156,428 callings from rounds.** They use 656 different sets of
840 six starts. The least number of bobs is **397**, attained by 1,376
callings. This count is exhaustive even if there are undiscovered designs
of Erin Triples.

Here a 5,039 starts at rounds at a six boundary. Count rounds as the
first of 5,040 different rows. Use only plains and bobs and finish
with `3.1.3.1.3`. We count different words of 839 calls from rounds,
keeping a reversed word separate if it differs.

Test the **set of starts**. An even renaming must give the same 840
rows, in any order. For an odd renaming, first turn every six round,
replacing its start `abcdefg` by its last row `acbedgf`. The identity
counts as one symmetry. We ask nothing of the order of ringing, the
position of the gap or the symmetry of the calls.

If we count **only renamings without reversal**, the answer for at
least three symmetries is **280,576** callings on **56** sets of
starts. They need at least **415** bobs, with 736 at that minimum.

## Why a new design cannot add to these numbers

A group of at least three symmetries contains a nonidentity even
renaming. If it contains two different odd renamings, just compose
one with the inverse of the other.

**That even renaming moves every ordered four.** If it fixed four
bells, it would cycle the other three. Take the four fixed bells
as an ordered back four. The three possible starts of that six are
obtained by rotating the front three. The renaming cycles these
starts, yet just one must occur. This is impossible.

Now consider the missing call. From `abcdefg`, plain and bob lead
to `caebgdf` and `caebdfg`. Call `caeb` the joint. At each joint
compare the starts leading there with the starts beginning there.
The 839 actual calls match all these rows except for one unused
source at the end and one unused destination at the beginning.

1. If the two unused rows belonged to different joints, there would
   be exactly one joint with a spare source. The renaming would have
   to fix it. So they belong to the same joint.
2. If a legal plain and bob matching were impossible there, this
   would be the **only** such joint. Again the renaming would have
   to fix it. Thus a matching is possible, even if it means altering
   another call there.

So these very starts can be rung in complete round blocks. That
lets us use the [classification with three or more symmetries of
the starts](../../notes/exact-parts/start-symmetry.md).
It includes groups of order four with only two even members.
Every answer has one of the 34 known tables of front-four counts.
[None gives a single peal](../../notes/block-parity/heptagon.md#proof-for-all-known-count-patterns).

Consequently the last call cannot take us straight to rounds.
Close the gap temporarily with the forbidden link. A legal repair
swaps two destinations. With two sources there is only one other
matching. With three, the two legal permutations differ by a
three-cycle, and a permutation with exactly one forbidden link
is a transposition away from them. With only one source there
would be no repair. The swap splits our one circuit into **two
round blocks**.

[Only table 6 admits two blocks](../../notes/overview/two-blocks.md#why-the-count-covers-all-34-patterns)
among the 34. This brings us into the
[97,374,548 already counted](../../notes/overview/open-extent.md#counting-the-words).
It is the reason that the figures with at least three symmetries
are final. The two rows with fewer symmetries below still depend
on the design.

## Find the eight drawings

On [Wren’s pentagon](../../notes/pentagon/ten-lines.md)
put `1 2 6 3 4` round the rim. A line means changing four of the
six starts. The ten lines are independent. There are 1,024
drawings, of which only the blank one fails to give a 5,039.

A nontrivial rotation preserves only the rim, the star, both, or
neither. The rim and star give the same shape on allowing reversal.

For the remaining possibility keep 1 at the top and step round the
star instead of the rim. The order becomes `1 6 4 2 3`. Thus the
other corners go `2 → 6 → 4 → 3 → 2`. Take whole groups of lines.

| Group | Lines | What to draw |
|:---:|:---|:---|
| A | `12 13 14 16` | All four lines from 1 |
| B | `26 46 34 23` | The four steps of the cycle |
| C | `24 36` | The two remaining lines |

Each nonempty proper choice of A, B and C gives one shape with
four symmetries. There are five choices of the corner to hold
fixed. Two different fixed corners would give a nontrivial rotation,
which cannot preserve a proper selection of the three groups.
All ten lines together have all twenty symmetries.

| Drawing | Shape | Symmetries | Sets from rounds | Callings | Fewest bobs |
|:---|---:|---:|---:|---:|---:|
| C | 5 | 4 | 100 | 48,748 | 397 |
| A | 14 | 4 | 100 | 175,596 | 409 |
| B | 22 | 4 | 100 | 412,240 | 409 |
| Rim or star | 43 | 10 | 36 | 12,352 | 415 |
| A and C | 48 | 4 | 100 | 1,263,272 | 421 |
| B and C | 49 | 4 | 100 | 625,744 | 421 |
| A and B | 69 | 4 | 100 | 1,350,252 | 433 |
| All ten lines | 71 | 20 | 20 | 268,224 | 445 |
| **Total** | | | **656** | **4,156,428** | **397** |

The numbers refer to the [71 shapes and their callings](../../callings/ten-lines.html).
The drawing printed for a shape may use a different corner.

## Where the rest of the 97 million go

Here are the figures for **all** the known callings. A drawing uses a
fixed set of bell names on the pentagon. Starting at a different cut
and renaming to rounds may give a different set of 840 starts.

| Even | Including reversal | Shapes | Drawings | Sets from rounds | Callings |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 36 | 720 | 14,400 | 71,014,272 |
| 2 | 2 | 27 | 270 | 5,322 | 22,203,848 |
| 2 | 4 | 6 | 30 | 600 | 3,875,852 |
| 10 | 10 | 1 | 2 | 36 | 12,352 |
| 10 | 20 | 1 | 1 | 20 | 268,224 |
| **Total** | | **71** | **1,023** | **20,378** | **97,374,548** |

In particular, all 1,520 of the known 391-bob words have just two
symmetries. Any 5,039 outside the 97,374,548 has **at most two**
symmetries of its starts, even counting reversal.

## Repeating the count

The [Python program](../../python/open_symmetries.py)
builds the drawings and verifies their symmetries. For each shape
it works out the paths between the sixty sources at full Q-sets.
The [C++ counter](../../cpp/open_symmetries.cpp)
tries the $2^{20}$ settings of the Q-sets. When there are two
cycles it counts every usable swap between them. A double with
two plains costs one extra bob. With two bobs it saves two.
At a triple the two descriptions of a cut agree, so count it
only from the three plains.

Each drawing has 140 possible cuts at doubles and 60 at triples,
each with its own starting row. Some cuts never work. Each counted
word and each successful set of starts from rounds occurs ten
times with the pentagon labels. The ten even renamings preserving
the table act freely because no change of bell names can fix the
starting row. Conversely two labelled results giving the same
starts from rounds must differ by a renaming preserving the table.
This explains the division by ten for both columns.

Use Python 3.10 or later with assertions and a C++20 compiler.

~~~sh
python3 -B python/open_symmetries.py
c++ -std=c++20 -O3 cpp/open_symmetries.cpp -o count
python3 -B python/open_symmetries.py --solver ./count
~~~

The first command rebuilds the input and checks the saved results.
The last command repeats the enumeration. Each line in
[the raw results](../../data/5039-shapes.txt)
gives the shape number, the number of two-block settings for one
drawing, 200 counts by possible cut, then 30 counts by bobs from
391 to 478 in steps of three. Shape zero is blank. The program
also checks the earlier totals by number of bobs and by number
of lines. The package repeats the count on table 6. The general
exclusion uses the separate published classifications linked above.
