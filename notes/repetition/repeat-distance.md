# How nearly do the callings repeat?

**The closest known open extent differs in 37 places from a repeated
420-call plan.** The closest round 5,002 in Weeks's family is 74
alterations away from a repeated 417-call plan. At each length the
same closest example also maximizes the number of consecutive calls
that match exactly between halves.

The [single-disagreement test](half-short.md) for a 5,002 allows
all joint counts. It leaves only lists missing both a label starting
`13` and one starting `31`.

These are exhaustive comparisons on the [97,374,548 open words from
rounds](../overview/open-extent.md#counting-the-words) at the 34 known patterns
of counts, and [2,670,882 round callings](../overview/weeks-5002.md#precisely-what-is-minimal)
with the omissions and counts of Weeks. They need not be the records
on unknown patterns. The [long interval test](long-repeat.md)
has no restriction on counts. A [comparison in opposite directions](reverse-runs.md)
uses the same census to find much longer stretches of agreement.

## Two examples

[The first word](../../data/repeat-calls.txt) has 436 bobs. Begin the open extent
at rounds. Ring `3.1.3.1.3` followed by a seventh for `P` or a fifth for
`B`, and ring just `3.1.3.1.3` after the last letter. The 5,039 changes
including all the sixes finish at `2143765`. In the comparison with
the second half, the 37 actual differences are at calls

~~~text
  3   4   7   9  10  12  24  26 335 342 344 345 346
349 353 357 358 359 360 361 363 365 366 367 368 370
374 375 380 381 389 392 397 398 399 401 404
~~~

There are **308 consecutive calls** from 27 to 334 which agree
with calls 447 to 754. That is 1,848 changes rung twice. The
second passage is obtained by interchanging 2 with 3 and 4 with 6.

| Passage | Before the first call's six | After the last call |
| --- | --- | --- |
| Calls 27–334 | `4362517` | `2416375` |
| Calls 447–754 | `6243517` | `3614275` |

Only this word and its reverse attain 37. The most economical open
extents, with [391 bobs](../../callings/open-5039-391.txt), need at least 131
differences between halves.

[The fifth word](../../data/repeat-calls.txt) is a round 5,002 with 432 bobs.
Start with `3.1.3.7` for the **first** `P`, then use the ordinary
six for each of the remaining 833 letters. This is the reverse
direction to the printed [393-bob table](../../pdf/5002-393.pdf). Exactly one
of the 2,670,882 words attains the minimum 74. Two passages of 1,662
changes agree after swapping 1 with 6 and 3 with 4.

| Passage | Before the first call's six | After the last call |
| --- | --- | --- |
| Calls 47–323 | `3641572` | `7416352` |
| Calls 464–740 | `4136572` | `7361452` |

Even if all the calls had matched, the short group would still break
an exact repeat of the **changes**. The comparison here is of the
letters alone.

## The records for each prime

At 5,039 split the 840 positions into equal parts and leave the
last call blank. At 5,002 split the 834 letters, short call first.
At each position within a part choose the majority letter across the
parts, ignoring the blank. A tied column can be settled either way.
The smaller of the numbers of plains and bobs is the cost of that
column. The sum of these costs is the least number of changes of
call to make the word periodic. There is no truth requirement on
the plan. It suffices to check prime numbers of copies since any
composite number of copies can be grouped into a prime number.

The last column counts consecutive positions where **all** parts
match. For that column discard the whole position of the gap or
short group, so that all the calls counted are on complete sixes.
This is a separate maximum over all words for the indicated length.
The 139-copy test has only five ordinary positions to compare and
we give just the distances.

| Changes | Copies | Period | Least differences | Words attaining | Fewest bobs among these | Least differences at minimum bobs | Longest exact section |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5,039 | 2 | 420 | **37** | 2 | 436 | 131 | 308 |
| 5,039 | 3 | 280 | 85 | 2 | 439 | 150 | 124 |
| 5,039 | 5 | 168 | 88 | 4 | 448 | 201 | 42 |
| 5,039 | 7 | 120 | 204 | 2 | 421 | 232 | 6 |
| 5,002 | 2 | 417 | **74** | 1 | 432 | 187 | 277 |
| 5,002 | 3 | 278 | 113 | 1 | 471 | 157 | 91 |
| 5,002 | 139 | 6 | 339 | 1 | 471 | 384 | — |

The 40 minimum 5,002s use 393 bobs. Among just those words, a
three-part plan comes closer than a two-part one, 157 versus 187.

## How the count is obtained

The [two-block census](../overview/two-blocks.md#counting-kind-6) gives 72
representative settings of the ten exchanges. Their multiplicities
sum to $2^{10}$. For each, test all $2^{20}$ ways to call the
Q-sets. First contract the paths between Q-set sources. When two
circuits remain, recover their lengths, calls and starting positions.
At a double with two identical calls, or a full joint with three
plains, take sources $x,y$ in different circuits where $x$ can take
the destination of $y$ by changing call. Exchange the destinations.
The other arc becomes forbidden. Start just after that arc and
stop just before it. Using just the all-plain parent at a full
joint [avoids duplicates](../overview/open-extent.md#counting-the-words).

The [scan](../../cpp/repeat_distance.cpp) constructs 68,206,688 open words
before restoring multiplicities, 973,745,480 afterwards. Relabelling
preserves the word. Reversal reverses it, preserving each statistic
in the table. As in the open census, divide by ten to count from
rounds since there are 252 labelled copies and 2,520 even relabellings.

For a round 5,002, test the [two possible insertions](../other-designs/near-extent.md#how-special-is-the-link-to-the-5039)
in both directions of each open word. With $V$ of length 833 the
two patterns are

| Open word | Round 5,002, short group first |
| --- | --- |
| `PB` $V$ `BPBB` | `P` $V$ |
| `PP` $V$ `PPBB` | `B` $V$ |

Only the first pattern occurs. The scan counts 53,417,640 hits.
The list of open words is closed under reversal, so testing both
directions multiplies each count by two even for representatives
obtained by reversal. Divide by twenty in total, giving 2,670,882.

To see that this is exactly the Weeks family, take its words in the
short-first direction. Their omitted suffixes and short call are the
same, so all admit this insertion. Inserting the seven fixed starts
in place of the one short start changes the joint counts in a fixed
way. Thus the expanded counts are the same as in the [Weeks
example](../overview/weeks-5002.md#relationship-to-the-open-extent), those of
kind 6. Each such word occurs in the scan. The insertion is
injective since the 833 letters are retained. Finally the independent
count at Weeks's counts is also 2,670,882, proving equality.

## Verification

[repeat-calls.txt](../../data/repeat-calls.txt) gives one closest example from
each line of the table. Each header gives the number of letters,
copies, bobs and differences. Join the lines of letters below it.
The first command checks each example, including all its individual
rows, without the original census data. The full test uses the
[pinned census](../../README.md#reproduction).

~~~sh
python3 -B python/repeat_distance.py
g++ -O3 -march=native -std=c++20 cpp/repeat_distance.cpp -o /tmp/erin-repeat
python3 -B python/repeat_distance.py "$data" --solver /tmp/erin-repeat
~~~
