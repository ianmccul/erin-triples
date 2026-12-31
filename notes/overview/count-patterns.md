# Where do the 34 patterns come from?

[Illustrated account](../../pdf/count-patterns.pdf) · [The 34 groups](../../data/count-patterns.tsv) · [All 840 entries, side by side](../../data/first-four-counts.tsv) · [Repeat the calculation](../../python/count_patterns.py)

**Claude found the 34 patterns when comparing 60 kinds of complete
sets of round blocks.** The [original cube account](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/cubes/README.md#symmetric-numbers)
counts how many sixes meet at each of 840 joints. We can write down
the very same numbers by counting the first four bells at six starts.

## How the question arose

In [June 2024](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2024-June/027324.html)
Philip Saddleton asked how few round blocks could between them cover
the extent with bobs only. He pointed to three compositions on Complib.
In [April 2026](https://cs.stanford.edu/~knuth/erin-bobs.pdf#page=3)
Don Knuth described the problem of finding a complete set of blocks
as a first step towards the peal.

Claude's [December 2026 census](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/weak-solutions.md#few-loops)
put the old examples in two families. The numbers below refer to the
underlying sixes. The printed compositions can contain singles to join
the blocks. Read each six from its even end before comparing them.

| Examples on Complib | Claude's kind | Which table here | Fewest blocks with plains and bobs |
| --- | ---: | ---: | ---: |
| [Saddleton 29016](https://complib.org/composition/29016), [Johnson 124151](https://complib.org/composition/124151) | 6 | 6 | 2 |
| [Johnson 23087](https://complib.org/composition/23087) | 21 | 8 | 4 |

**Why 21 appears under 8.** We name a table by the first kind with
those counts. Kinds 8, 9, 21 and 22 all have the same counts, even
though their best numbers of blocks are 24, 24, 4 and 14 respectively.
To check a proposed peal against table 8 we have to allow all four.

The [two-block calculation](two-blocks.md#why-the-count-covers-all-34-patterns)
checked the other direction too. Starting with each table, it counted
all ways of filling in the back bells that gave a bobs-only cover.
Those independent totals agree with the 60 kinds, table by table.
This leaves open whether a **different table** might give a peal.

In [Johnson's 23087](fifths.md#a-way-in-through-andrew-johnsons-23087),
undoing the 30 singles in pairs gives four 1,260s with one 42-letter
calling. In [Parker's peal of 1909](../pentagon/twenty-fronts.md#parkers-alternative)
the same reading from the even end gives kind 2. Its table shares
twenty full Q-sets with the 394-bob open extent.

## What we counted

Start with [Claude’s 60 examples](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
Each example has all 5,040 rows spread over several round blocks.
Write down the first four bells, in order, at the start of each
six. Count how often each order appears. **There are 34 different
tables of counts**, allowing a change of names and reading
everything in the opposite direction.

## Try it on a single entry

In [the 424-bob open extent](../../callings/open-5039.txt), begin at rounds
and read a row every six changes, including the very first row.
The only six starts beginning `1234` are `1234567` and `1234756`.
So enter **2** against `1234`. Do this for each of the
$7\times6\times5\times4=840$ possible ordered fronts.

Only three of the six ways of filling the last three places give
the right parity for a six start. Hence each entry is 0, 1, 2
or 3. The 840 entries add to 840. Here is the summary for the
table of the 424.

| Entry | Number of ordered fronts | Six starts contributed |
|---:|---:|---:|
| 0 | 260 | 0 |
| 1 | 340 | 340 |
| 2 | 220 | 440 |
| 3 | 20 | 60 |
| **Total** | **840** | **840** |

The 406-bob example has a 3 at `1234`. It includes `1234675` too.
The names must be aligned across the entire table before comparing.
For the 406, replace `1234567` by `1275634`. This sends `1234`
to `1275` and makes all 840 entries agree with those of the 424.

The four totals alone would give only 27 summaries. For instance,
kinds 1 and 4 both have 240 zeros, 360 ones and 240 twos. There is
no way of renaming or reversing that puts all those entries in the
same places.

## Four columns that add up

Take the columns of [the table](../../data/first-four-counts.tsv) for kinds
3, 4, 5 and 6. In every row, **kind 3 plus kind 6 equals kind 4
plus kind 5**. For example the line for `1234` gives $1+2=2+1$.

[Sixty plains and the twenty passages](../pentagon/sixty-plains.md) explains
why. The same replacement of sixty plains and twenty-four separate
30s takes kind 3 to kind 4, and kind 5 to kind 6. The latter
gives a [5,039 with 469 bobs](../../pdf/sixty-plains.pdf#page=2).

## Why keep these counts?

One use is to recognise the pairings at sixths. For all 34
tables we can [list the possible numbers of pairings](../pentagon/five-or-ten.md)
and in eight cases the counts fix all 120 rows for a particular
bell at one end of the six.

Ring `3.1.3.1.3` from `abcdefg` and make a plain or bob.
**Both** choices bring up a row beginning `caeb`. Thus the table
counts arrivals at every front, and the choice of six starts also
tells us how many departures must supply them. At a closed joint
these totals agree. They also agree for an open extent when we
include the formal missing link from its finish to its beginning.

This is a useful restriction. With a table fixed, the choices
of start can be tested in small groups and then joined. See
[Claude’s account of the seventy cubes](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/cubes/README.md)
and the [independent check](../../python/check_fields.py).

## From 60 to 34

A *kind* in [the original search](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/weak-solutions.md)
allows two local changes as well as renaming and reversing. A Q-set
turns three plains into three bobs or the reverse. The starts stay
the same. An exchange rotates the front three in four sixes. For
example the two groups below have identical fronts with different
back bells attached.

~~~text
1234567   1236745   2314756   2316574
2314567   2316745   1234756   1236574
~~~

So the counts are preserved. Several kinds can have the same table
without being connected by those local changes.

| Kinds in Claude’s numbering | Different tables |
|---|---:|
| 8, 9, 21, 22 | 1 |
| 11, 12, 39 through 48 | 1 |
| 23, 24 | 1 |
| 33, 49 through 59 | 1 |
| The other 30 kinds, each alone | 30 |
| **All 60** | **34** |

The search with at least five relabelling symmetries, including
the identity, was exhaustive and gave 36 kinds. The other 24 were
found with fewer symmetries. Claude also reports that a search
without any imposed symmetry rediscovered 32 of the 60. This is
evidence about what turns up readily. A rare example outside the
list could still exist.

## Why the 5,039 is interesting

Of these 34 patterns, **only the one belonging to kind 6** gives a
complete open extent. It gives 97,374,548 different callings from
rounds, counting a word and its reverse separately. Each such
calling visits all 5,040 rows once, beginning with rounds and ending
at `2143765`. [The count](open-extent.md#counting-the-words)
includes a separate test of failed joins that could prevent us
from recovering a pair of ordinary round blocks.

There is no proof that every possible open extent has one of these
34 tables. In particular a round bobs-only 5,040, if one exists,
would supply examples by leaving out the last change. Those would
have a legal closing change.

## Check the grouping

Use Python 3.10 or later with assertions enabled. The
[script](../../python/count_patterns.py) checks the digest of the pinned
catalogue, rings all its sixes, checks the balances and compares
the tables under every allowed relabelling in both directions.
The first listed kind supplies the bell names in each column of
[the large table](../../data/first-four-counts.tsv).

~~~sh
data=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/ai-named-claude/bells/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt -o "$data"
python3 -B python/count_patterns.py "$data"
~~~

For the stronger enumeration of the possible starts and the failed
singletons, run [the fixed-count tests](open-extent.md#check-the-calling-and-counts).
