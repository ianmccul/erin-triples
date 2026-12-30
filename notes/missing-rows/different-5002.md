# Changing the 38 rows left out of a 5,002

**We can ring 36 of the 38 with exactly the same start and finish
as Richard Weeks.** That is the best possible in this position.
Start one change earlier in the six and we can ring **all 38**.
Both callings use 393 bobs. Both come from the same circular
ringing, with a different row called rounds.

[Print both callings and the proof](../../pdf/different-5002.pdf) ·
[Compare the omitted rows](../../data/5002-missing.tsv) ·
[Check every row](../../python/different_5002.py)

[Two 420s](../../pdf/move46.pdf) give the same change of omissions by moving
just 46 bobs. [Their callings](move46.md) are different even allowing
rotation and reversal.

[Rotating the letters](rotate-calls.md) while keeping the short
group at the finish cannot give the reversed list, for any true
5,002. At Weeks's counts all ten other cuts that close are false.

[One 393](../../callings/5002-course25-393.txt) and Weeks reach `2165734` together at
change 2,100. [Exchanging finishes](../../pdf/both-ways.pdf) at this or any
other meeting between the two families cannot give new omissions.
[Check the 1,362 rows](../repetition/both-ways.md) · [Download the package](../../downloads/both-ways.zip)

## With the usual start

Reverse the order of the 834 letters in [our 393](../../callings/5002-393.txt).
The new first fourteen are `PPPBPBPPPBBPPP`. Make sevenths at the
first change, just as in [Weeks's 5,002](https://complib.org/composition/124721).
Use `7` for each plain and `5` for each bob with `3.1.3.1.3` between
letters. Finish `3.1.3`.

[Full calling with end rows](../../callings/5002-reversed.txt) ·
[Calling grid for the usual Complib settings](../../data/5002-reversed-complib.tsv)

Together with Weeks, this gives **5,038 distinct rows**. The two
left out by both are `1325476` and `3124567`.

**Why these two?** In any 5,002 with a calling position at change one,
the last three changes must be `3.1.3`. Read back from rounds.
The final piece, completed in imagination by `1.3`, is

~~~text
3215476  2314567  2135476  1234567  |  1325476  3124567
~~~

The 833 complete sixes between the first and last calls each take
six consecutive rows under the alternating internal changes `3` and
`1`. These two changes break the 5,040 rows up into disjoint sets
of six. Starting anywhere in one of the sets and going either way
visits the whole set. A complete six containing either of those
last two rows would therefore repeat the four already rung.
So both are necessarily absent, whatever the calls. Reversing the
letters attains the bound.

To see why reversal works, write the original changes as `A 313`.
The row after `A` is `3215476`. Starting there, go backwards through
`A`, then backwards through the final `313`. Rename that new start
to rounds. The changes are exactly the reversed letters with the
same five internal places between them, followed by `313`.
The renaming interchanges 1 with 3, 4 with 5 and 6 with 7.

The corresponding [two finishes of length 5,078](../two-extents/join-10080.md)
ring every row and repeat precisely the 38 that were missed.
With the right finish for each list we get every row twice in
10,080 changes.

## One change earlier

Keep all 834 letters in the original order. Move just the last `3`
to the front. Make thirds from rounds, make sevenths at change two
and finish `3.1` after the last plain. The calls are now at changes
2, 8, 14, …, 5,000. The last three rows are `3124567`, `1325476`,
`1234567`.

[Full calling with end rows](../../callings/5002-earlier.txt)

This puts rounds at the old `2135476`. Interchange 1 with 2, 4
with 5 and 6 with 7 in every old row. The old missing set and
its image are disjoint. There are **4,964 rows in common** and
**every one of the 5,040 occurs in at least one**. The pair is
two separate round blocks, each of 5,002. This does not produce
a single round 5,040.

## Two changes earlier

Move the final `1.3` to the beginning. This choice recovers 32
of the original omissions and keeps all the music figures Weeks
quotes. [Calling and proof](../../pdf/music-5002.pdf) ·
[All four lists](../../data/5002-four-lists.tsv) · [Change numbers](../../data/5002-row-check.tsv)

## All four positions

Here are the numbers of omissions in common. Read the letters
forwards in this table. Reversing the whole sequence of changes
gives the very same set of rows. That is why the last column
also describes the reversed letters at the usual starting point.

| Before the first call | After the last | None | `3` | `1.3` | `3.1.3` |
| --- | --- | ---: | ---: | ---: | ---: |
| None | `3.1.3` | 38 | 0 | 6 | 2 |
| `3` | `3.1` | 0 | 38 | 2 | 6 |
| `1.3` | `3` | 6 | 2 | 38 | 0 |
| `3.1.3` | None | 2 | 6 | 0 | 38 |

The figures also hold for Weeks's 468 bobs and all 40 minimum
callings at the [specified omissions and counts](../overview/weeks-5002.md).
The usual version and its reverse each have 31 different course
callings including the short final course.

For any true 5,002 at the usual start, the six omissions shared
with the version two earlier are exactly the one wholly missing
group with 1, 2 and 3 in front. According to [how 4 and 5 sit
in that group](music-5002.md#the-six-that-decides-it), the table
above applies or each entry of 0 becomes 6 and each 2 becomes 8.

## Recognising the missing set from just two rows

Take **any** true bobs-only 5,002 with a calling position at the first
change and the usual end. The [rules on whole omitted sixes](../other-designs/near-extent.md)
give the following test.

| If neither of these rows is rung | The missing set must be |
| --- | --- |
| `3451726` and `1745326` | Weeks's |
| `1543627` and `3654127` | The reverse above |

Read the block backwards from the final rounds. The short group now
begins at rounds and each even row labels a six by its last four
bells. Only two of the 184 candidate lists omit `1726` and only two
omit `5326`. Here are all the lists with either one missing.

~~~text
1426  2764  3126  4576  5326  7265
1726  2467  3126  4265  5326  7546
1726  2567  3126  4326  5264  7456
~~~

Only the middle line has both. The second test follows by exchanging
1 with 3, 4 with 5 and 6 with 7. These are tests of the set of rows.
They do not identify the calling. Each of the 184 candidates has
at least one such identifying pair of sixes.

We can also identify the omitted rows [by counting the crossings
at the back](../../pdf/back-calls.pdf) at the 834 calling positions. For example, if
7 moves out over 4 there 21 times and `53` occurs 19 times in fourths
and fifths immediately before a calling position, the omissions must be
Weeks's. [All 184 lists and how to test them](back-calls.md)

The 184 lists fall into **exactly 92 classes under all possible
renamings**. The reason is short. A renaming preserves the partition
into sixes. There is just one class with two rows omitted, so it
must preserve the pair `1325476` and `3124567` as a set. Preserving
the first row fixes every bell. Exchanging the two is precisely the
renaming for reversal. It takes each list to a different one.

The [checker](../../python/missing_sets.py) also verifies this by renaming the
38 individual rows. Among the 184 lists, the possible numbers of
omissions shared with Weeks are as follows.

| In common | 2 | 8 | 14 | 20 | 26 | 38 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Candidate lists | 153 | 25 | 2 | 2 | 1 | 1 |

In particular at least **12 missing rows** must change if any do.
We know 36 can change, the sharp upper bound. A [four-tick test](../../pdf/first-four.pdf)
at the front can tell which list we have, without seeing the back
bells. The [comparison of every pair of lists](first-four.md)
also gives restrictions independent of the joint counts.

The [other compact 393](../../callings/5002-second-393.txt) is also a different
circular calling from the original. It uses 31 different course
callings and the same omissions as the simple reverse.
[Which 38 were left out?](opening-calls.md) gives examples moving
the fewest bobs within the two families. The [join of two identical
2,520s](../../pdf/splice-5002.pdf) gives the second set directly.

Even without knowing the starting position we can
[recover the 38 from just one stroke](../../pdf/odd-places.pdf). On changes
2, 4, …, 5,002 read places 4, 5 and 6. The six triples occurring
fewer than ten times give the whole list. [All four cases](odd-places.md)

Changing the missing rows requires changing something in the
[first seven courses of Weeks](../../pdf/course-prefix.pdf). All
[21,218 finishes with that opening](../5002/course-prefix.md) have
exactly the same 38 omissions.

## What is still open

The **sets of omissions** here are related by reversing or moving
the start and renaming bells. They therefore answer the question for
actual rows with bells numbered as rung. A second example
**inequivalent under these operations** would be a further result.
The omission rules leave [92 pairs of lists](../other-designs/near-extent.md#the-possible-lists),
including the pair used here. Those tests give necessary conditions
only. The [search near the known families](../other-designs/near-families.md)
and the [comparison of pairs of families](../other-designs/near-mixtures.md)
found only the Weeks pair capable of a single round block.

Changing the omitted rows of Weeks or the 393 requires
[at least six bells to change their work](two-lines.md).
This holds for all four starting positions in either direction.

## Reproduce

Run in the project directory, with Python 3.10 or later.

~~~sh
python3 -B python/different_5002.py
python3 -B python/different_5002.py --all
python3 -B python/missing_sets.py
python3 -B python/different_5002.py --rows reverse
python3 -B python/different_5002.py --rows earlier
~~~

The basic check needs just [the original 393](../../callings/5002-393.txt)
and [this program](../../python/different_5002.py). It reconstructs all four
starts and reads the reversed calling in the usual position.
The last two commands each include the opening and closing rounds.
