# Wren’s five or the other ten

[Illustrated note](../../pdf/five-or-ten.pdf) · [All 476 tests](../../data/pairing-tables.tsv) · [Compare the rows](../../data/pairing-rotations.tsv) · [Checking package](../../downloads/five-or-ten.zip)

**On the 34 known tables of Erin Triples, whenever a bell gives
ten or fewer different pairings, they are either Wren’s five or
exactly the other ten**, after a change of bell names. In each
case the table even determines all 120 rows used in the test.

This holds for **plains and bobs only**. The extent may be in
several round blocks. We also allow the one bad join that might
be needed to close a 5,039 on paper. We have made no assumption
that the [34 tables](../overview/count-patterns.md) exhaust the
possibilities.

With [a nonidentity even symmetry of the 840 starts](fewer-pairings.md)
the five-or-ten conclusion now holds without assuming any count table.

Finding **8, 9 or 12** pairings for even one bell, at either end
of a six, would identify a **new table**. The [earlier
test](sixth-place.md#could-it-be-six-or-seven) already excludes
six and seven without assuming a table. The counts that do occur
on the 34 are 5, 10, 11, 13, 14 and 15.

## What to count

Use the 840 rows immediately before the calls. In a true 5,039
from a six boundary include the final row where the missing call
would go. Alternatively use all 840 six starts. Test these two
lists separately.

Hold one bell in sixths, say the 7th, leaving 120 rows. In each
one pair firsts with thirds, seconds with fourths, and fifths
with sevenths. Thus `2416375` gives `12 46 35`. Count different
pairings, ignoring order within and between the three pairs.

There are fifteen pairings to choose from. [Wren’s five](sixth-place.md)
use all fifteen **pairs of bells** once between them. Put 5 at
the centre of the pentagon `1 2 6 3 4`. Pair it with each corner
in turn and reflect the other four bells across that line.

| Wren’s five | The other ten | The other ten (cont.) |
|:---:|:---:|:---:|
| `15 24 36` | `12 34 56` | `14 26 35` |
| `16 25 34` | `12 36 45` | `15 23 46` |
| `14 23 56` | `13 24 56` | `15 26 34` |
| `12 35 46` | `13 25 46` | `16 23 45` |
| `13 26 45` | `14 25 36` | `16 24 35` |

In the ten, each pair of bells occurs twice. We can recover the
pentagon system simply by writing down the five pairings missing
from the list.

## Where the ten occur

Here are the only cases giving ten or fewer, in the original names
of the [count columns](../../data/first-four-counts.tsv). Each column
says how often every ordered front four occurs at a six start. It
leaves the actual starts and the calling to be chosen.

| Table | Bell in sixths | Where to look | Pairings | Times each occurs among the 120 rows |
|---:|:---:|---|---:|---|
| 4 | 5 | Either end | 5 | 24 each |
| 6 | 5 | Either end | 5 | 24 each |
| 7 | 5 | Either end | 10 | Five occur 10 times and five occur 14 times |
| 27 | 5 | Six starts | 10 | 12 each |
| 30 | 4 | Six starts | 10 | 12 each |

Reversing exchanges the two ends. Table 6 is the one giving the
[97,374,548 open extents](qsets.md). Tables 7, 27 and 30 give
examples of the ten in **sets of separate round blocks**. On these
tables [3,690 changes](other-ten-blocks.md) is the longest possible
block. Hence none of these examples gives a 5,039 or a peal.

[A pentagon and a square](pairing-drawings.md) give the choices
of all 840 starts on these tables and explain the 1,153 sets
preserved by a particular double swap.

## Write down all eleven versions

Change the names so that the bell in sixths is 7, the five used
or omitted are those above, and the 120 rows are even. There are
60 ways to do this in each case. All give the same set of 120 rows
for the five. For the ten there are **eleven different sets**.
Here is a rule for writing down every one of them.

Take the [120 rows for the five](../../data/pairing-rows.tsv) and
write any one as `abcde7g`. The last four bells stay put. The two
other even rows with this back four are `bcade7g` and `cabde7g`.
We have to choose between them.

Find the pairing in Wren’s five containing `ab`. It cannot contain
`eg` since that pair is already used in `ac bd eg`.

* If it contains `cg`, use **`cabde7g`**. This settles the same
  60 rows in all eleven versions.
* If it contains `ce`, use the mark chosen below to decide between
  the two rotations. **Keep the same mark for all 60 decisions.**

| Choose one mark | Use `bcade7g` when… | Otherwise | Where found |
|---|---|---|---|
| One of the six bells | The marked bell is `a` or `e` | `cabde7g` | Table 7 |
| One of Wren’s five pairings | In that pairing the partner of `b` is `d`, `e` or `g` | `cabde7g` | Tables 27 and 30 |

For example `1243576` gives `ab = 12`. In `12 35 46` the 4 is
paired with 6, so this is the `cg` case. Every version gives
**`4123576`**.

Now try `1236574`. In the same pairing the 3 goes with 5, so this
is the `ce` case. Marking bell 1 or 5 gives **`2316574`**. Marking
any of the other four gives **`3126574`**. If we mark the pairing
`15 24 36`, the partner of 2 is 4, here in sevenths, so we use
**`2316574`**.

[Compare all eleven columns](../../data/pairing-rotations.tsv).
Two different columns agree on 88 rows, except that two columns
marked by pairings agree on 84. No row in the eleven occurs in
the original column for the five.

## How far the result goes

We have $34\times2\times7=476$ tests, one for each table, end
and choice of bell. The counts below are exact for each test.
A test may have more than one possible answer as the starts vary.

| Possible number of different pairings | Tests |
|:---:|---:|
| 5 only | 4 |
| 10 only | 4 |
| 11 only | 4 |
| 13 only | 4 |
| 14 only | 43 |
| Either 14 or 15 | 21 |
| 15 only | 396 |

Only tables 11, 23 and 33 have a test where the **number** can
vary. The tests count one bell at a time. This says nothing about
whether different answers for different bells can be chosen
independently.

There is a separate [test at exactly eight](eight-pairings.md)
which makes **no assumption on the table**. Its three candidates
are still open. If any is realised even in separate legal blocks,
the calculation here shows that its table will be new. This
34-table calculation concerns full extents. It does not apply to
the 5,002 with its short group.

## A finite check starting with just the counts

### Make 70 small lists

At each of the 840 back fours, choose one of the three even
starts. They differ by rotating the first three bells and give
the same six rows. For `abcdefg` the next six starts after a plain
or a bob are `caebgdf` and `caebdfg`. The forbidden one at this
joint is `caebfgd`. In each case the first four are `caeb`. The
[weight argument](qsets.md#the-twenty-exits) gives the same first
four across a gap.

Group the sixes by the cyclic order of the front three bells.
Each of the 70 groups has twelve sixes. For a particular fifth
bell there are three back fours in the group. The outgoing
counts tell us how many times to use each of the three rotations
there. Try these in every order, at most six ways. Combine
the choices for the four possible fifth bells. Keep only the
fillings meeting the incoming counts as well. This gives at most
$6^4$ trials in each group. See also [the earlier description
of the groups](../block-parity/paired-certificate.md#from-a-count-vector-to-independent-choices).

### Remove impossible fillings

At a joint used twice, any two sources can be matched to any two
destinations. At a joint used three times take all plains. So
only a joint used once can force an illegal match.

Allow no exception, or excuse one specified joint used once.
For each filling keep a list of which of these permissions are
still possible. Suppose a filling chooses a source and every
remaining filling at the other end chooses its forbidden partner.
For that permission the filling is impossible, unless this is
the excused joint. Do the same from destination to source. If
a group has lost all its fillings for a permission, strike out
that permission everywhere. Repeat until nothing changes.

This cannot remove a genuine solution. Its filling at the other
end supplies the required partner at each unexcused joint.
On tables 3, 4 and 25 we also try each remaining filling in turn
and run the same test. If every permission fails, that filling
can be removed.

### Read off rows and check both bounds

A start in **every** remaining filling of its group is forced.
One in **none** is unavailable. For all eight tests giving five
or ten pairings, the lists already force the 120 rows. We try
all changes of name taking the chosen bell to 7 and giving even
rows. We keep those putting the five used or omitted in Wren’s
names. Comparing the resulting sets with the rotation rule gives
exactly the columns above.

For 451 of the 476 tests the forced rows already give every
pairing still available. For the remaining 25 there are at most
four undecided pairings per test. Try each subset of these by
excluding every filling that would add an unwanted pairing.
For a negative answer we require a contradiction or the loss
of a required pairing even with the permitted gap.

For every positive answer we find actual starts **without** an
exception, ring the sixes, check all 5,040 rows and match the
calls at each joint. Thus allowing the gap changes none of the
possible answers. Across the 476 tests there are 503 distinct
answers when the actual set of pairings is recorded for each
test. A single example can witness many answers.

## Reproduce the calculation

Use Python 3.10 or later and the standard library. From the
repository root, or the unpacked [checking package](../../downloads/five-or-ten.zip), run

~~~sh
python3 -B python/pairing_tables.py
~~~

The [program](../../python/pairing_tables.py) needs just the
[34 columns of counts](../../data/first-four-counts.tsv) as
input. It regenerates and compares both output tables. In the
[476 tests](../../data/pairing-tables.tsv) the columns for forced
and available rows record intermediate bounds. The last two
columns give the final answers. The [rotation table](../../data/pairing-rotations.tsv)
is sorted by the common back four.
