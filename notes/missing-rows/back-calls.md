# Which 38 rows were missed?

For the usual start in bobs-only Erin Triples we can recover all
38 omissions using just six tallies. [Read the four-page proof](../../pdf/back-calls.pdf)
or [download the note, program and tables](../../downloads/back-calls.zip).

Look at each of the 834 calling positions, including the opening plain.
Count only crossings within the back three at that change.
A plain exchanges the bells in fifths and sixths. A bob exchanges
the bells in sixths and sevenths.

| What to count | Weeks or the printed 393 | The other 393 |
| --- | ---: | ---: |
| 2 exchanging with 4 | 40 | 41 |
| 2 exchanging with 5 | 41 | 40 |
| 2 exchanging with 6 | 37 | 39 |
| 2 exchanging with 7 | 39 | 37 |
| 2 in sixths before the calling position | 117 | 120 |
| `13` minus `31` in fourths and fifths before the calling position | +1 | +1 |

In any true round 5,002 at this starting point the first four
numbers are **37, 39, 40 and 41 in some order**. Against the
treble and third the second always scores 40 each. The bell it
meets 37 times is the one that makes a place at **120 calling positions**.
The others each make one at 119. In particular the sixth in the
printed 393 makes sevenths at 59 plains and fifths at 61 bobs.

All six wholly missing groups have that special bell in the back
two. For Weeks and the first 393 this puts the sixth in the back
two on every missing row. On reversing the letters the seventh
takes this role. Only `1325476` and `3124567` are common to both
lists. In general, if the special bell were 4 or 5, those two rows
would be exceptions.

## A shorter test for either of these two sets

Count the crossing in the direction indicated, with the first bell
moving out and the second moving in. Count the ordered pair in
fourths and fifths immediately before each calling position. All 834
calling positions count, including plains.

| Crossings at the back | Fourths and fifths | Forced omissions |
| --- | --- | --- |
| 7 out over 4, 21 times | `53` occurs 19 times | Weeks's set |
| 5 out over 6, 21 times | `14` occurs 19 times | The other set |

These tests apply to **any** bobs-only round 5,002 with the usual
start and finish. They impose no counts or conditions on the
individual calls.

## What the tallies determine

The [balance rules](../other-designs/near-extent.md) leave 184 candidate lists.
[The table](../../data/back-calls.txt) gives the six tallies and the six
missing labels in each case. No two lines have the same tallies.
Some lists might never occur. The examples above are a reversal
pair under the change of names described in [the note on different
omissions](different-5002.md). The existence of an inequivalent
list remains open.

To see why the crossing counts can be predicted, let the last four
bells immediately before a calling position be $defg$. Write down $ef$
and $fg$. Cross out the pair that actually exchanges. The unused
pair is precisely the pair in fourths and sixths before the next
calling position, in that order. This holds across rounds as well. Thus an
ordered pair's total is its number of occurrences as $ef$ plus its
number as $fg$ minus its number as $df$. The full set of 840
labels would contribute 20. Subtract the contributions of the six
missing labels. This gives the totals without knowing a single call.

## To check

Use Python 3.10 or later. The [program](../../python/back_calls.py) needs only
the standard library. The first command checks the 184 candidate
lists, the two short tests, every input in the permitted ranges,
and both directions of the 393 and of Weeks's 468.

~~~sh
python3 -B python/back_calls.py
python3 -B python/back_calls.py --counts 40 41 37 39 117 1
python3 -B python/back_calls.py --counts 41 40 39 37 120 1
python3 -B python/back_calls.py --table
~~~

The two middle commands print all 38 rows. To test a complete
calling, put just the 834 letters `P` or `B` in a file with any
whitespace and run `python3 -B python/back_calls.py --word letters.txt`.
That command checks the actual ringing as well. The program can
be used on its own for the tally and word inputs.
