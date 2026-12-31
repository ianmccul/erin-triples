# What eight pairings tell us

[Two-page illustrated note](../../pdf/eight-pairings.pdf) · [Solver results](../../data/eight-pairings.tsv) · [Checking package](../../downloads/eight-pairings.zip) · [The earlier sixth-place test](sixth-place.md)

**A bobs-only 5,040 in one round block would have to give at least
eight different pairings for every bell.** If a bell gives exactly
eight, there is a unique set of five of the kind found by Wren
with a striking property. **All five occur, or all five are absent.**
There are just three possibilities up to renaming the bells. Whether
any of them can actually occur remains open.

A further restriction is now known. [Five or ten when the starts
have a symmetry](fewer-pairings.md) rules out eight and nine
if any nonidentity even renaming preserves the 840 starts.

## What to look for in the rows

Take the row immediately before each plain or bob. Keep the rows
with the same bell in sixths, say the 7th. Pair firsts with thirds,
seconds with fourths and fifths with sevenths. Thus `2416375` gives
`12 46 35`. The order within or between the pairs makes no difference.
Count that **pairing** just once, however many rows give it.

Do the same for each bell in turn. The test is for plains and bobs
only, with these conventions.

* In a true **5,039** from a six boundary, count the final row
  where the missing call would go. The initial row counts towards
  the 5,040 different rows.
* In a round **5,040**, start at a six boundary and leave off the
  last change. This gives just such a 5,039. **The 840 rows used in
  the test are unchanged.** So every restriction proved this way
  for a 5,039 applies to a peal too. Reversal gives the test at
  the other end of each six.
* In a round **5,002** start at a calling position at rounds and
  finish with `3.1.3`. A separate search gives the same restriction
  at exactly eight.

The [earlier test](sixth-place.md#what-the-test-proves) shows why
eight matters. Seven or fewer for even one bell puts a 5,039 among
the 97,374,548 already counted. None of them comes round with a
plain or bob. At 5,002 the same bound forces Weeks's design or its
reverse.

## The three possibilities

Put 5 at the centre of Wren's pentagon `1 2 6 3 4`. Pair 5 with
any corner and reflect the others in that line. Doing this five
times gives the first five entries of A and B below. Between them
they use every pair of the six bells once. Call any such collection
of five a **system**.

| A · All five present | B · All five present | C · All five absent |
|:---:|:---:|:---:|
| **`12 35 46`** | **`12 35 46`** | `12 34 56` |
| **`13 26 45`** | **`13 26 45`** | `12 36 45` |
| **`14 23 56`** | **`14 23 56`** | `13 24 56` |
| **`15 24 36`** | **`15 24 36`** | `13 25 46` |
| **`16 25 34`** | **`16 25 34`** | `14 25 36` |
| `12 34 56` | `12 34 56` | `14 26 35` |
| `13 25 46` | `13 25 46` | `15 23 46` |
| `14 26 35` | `16 24 35` | `16 23 45` |
| Hexagon `1542361` | Triangles `1451` and `2362` | Hexagon `1534261` |
| 120 labelled sets | 60 labelled sets | 180 labelled sets |

Draw a line for each pair occurring in just one of the eight
different pairings. For instance `12` occurs twice in A, whereas
`15` occurs once. The lines give the hexagons and triangles in
the table. The [drawings](../../pdf/eight-pairings.pdf) use the
same bell names.

The unique object is the **system of five**. Its centre can be
chosen in six ways. There is no inference of fivefold symmetry
of the calling. Indeed, a five-cycle of the six bell names fixes
no pairing, since it moves the partner of the fixed bell. A set
invariant under it would have size divisible by five.

## Where the computer comes in

Each ordered back four occurs once immediately before a call,
including the gap at 5,039. See [why all fifteen pairs must be
covered](sixth-place.md#why-five-is-the-least-possible). With 7 in
sixths, a given pair occurs in fifths and sevenths eight times,
in two orders with four choices for fourths. At 5,002 only six
back fours are missing, so even there every pair is covered.

There are fifteen possible pairings, and 1,380 ways to take eight
of them covering all fifteen pairs. In 1,020 of these, **some pair
occurs in three different pairings**. The following searches rule
out all 1,020. They make no assumption about the 34 known tables.

* **5,039 and 5,040.** Holding 7 fixed, even renamings of the
  other bells reduce the 1,020 to six cases. The [test on six
  starts](../../python/pairing_open.py) uses reversal as in the
  [earlier calculation](sixth-place.md#the-calculation-at-5039).
  Choose one even start per back four. At each joint, match the
  selected sources to the selected destinations. Allow several
  circuits and at most one exceptional joint where the only
  selected source has just its forbidden destination, to allow
  for the gap. All six cases fail even with that freedom.
* **5,002.** The short group fixes the names at rounds. The
  [second test](../../python/pairing_sat.py) keeps all seven
  choices of bell and all 1,020 labelled sets for each. It
  allows the [184 possible lists of omitted back fours](sixth-place.md#the-calculation-at-5002)
  and several circuits. All 7,140 cases fail.

These are computational exclusions by a SAT solver. The results
table records the answers and the checks below reproduce the
cases. It does not contain formal proofs of unsatisfiability.

## Why one system stands out

The rest can be seen by hand. Every pair appears once or twice
in the eight pairings. Each bell has five partners, so its eight
appearances split as $1+1+2+2+2$. Thus every bell has two neighbours
along pairs used once. On six bells that gives either a hexagon
or two triangles.

**There are six systems.** Two pairings with no pair in common
form a hexagon. The unused edges are two triangles with three
corresponding vertices joined across. Each remaining pairing must
use at least one of those three links. There are three pairings
left, so each takes one link and the only possible remaining edge
in each triangle. The completion is unique.

Each pairing has eight possible partners sharing no pair, four
per completion. Thus every pairing belongs to two systems and
there are $15\times2/5=6$ systems. Every two systems share at most
one pairing. There are fifteen pairs of systems and fifteen
pairings, so every two share exactly one.

**Draw the systems as six points.** Each line joining two points
now stands for a pairing. Colour it green if present and orange
if absent. A pair of bells such as `12` occurs in three pairings,
and exactly once in each system. So its three lines join up the
six points in pairs. Different pairs of bells cannot give the same
three lines, since two specified pairs occur together in at most
one pairing. This accounts for all fifteen ways of joining up
the six points in pairs. Each way uses both colours.

**Some point has all five lines the same colour.** Suppose instead
that every point sees both colours. If U has just one green line
UV, choose an orange line VW and then a green line WX. We can do
this by assumption, and X differs from U. A green line joining
the two remaining points would complete UV and WX in green.
An orange one would complete UX and VW in orange. Both are
impossible. The same argument works with the colours exchanged.

So each point has two lines of one colour and three of the other.
There are $6\times2\times3=36$ pairs of unlike lines meeting at
a point. Each way of joining up the six points in pairs gives
another two pairs of unlike lines. These disjoint pairs are
counted once each, since two disjoint lines determine the third.
That makes $36+30=66$ pairs of unlike lines, but there are only
$8\times7=56$.

**Only one point can do this.** Two of the same colour would
need nine lines of that colour. Two of different colours would
disagree on their common line.

Remove that point. If it was green, the remaining three green
lines must meet pairwise. Two disjoint ones would leave a third
green line to complete them through the removed point. Thus the
three make a star (A) or a triangle (B). If the point was orange,
the remaining two orange lines must meet (C). The respective
counts are $6\times5\times4$, $6\times10$ and $6\times5\times6$.
The checker also verifies that even renamings suffice within
each class.

## A consequence for the rows

At 5,039 or 5,040, the eight pairings **fix 48 of the 120 rows**
with the chosen bell in sixths, even before the joins are tried.
Take any of the six pairs used once, in fifths and sevenths.
The pairing is forced. Fourths determines seconds and parity
settles firsts and thirds. There are eight such back fours for
each of the six pairs. Each of the other 72 back fours has two
local choices, which may constrain one another.

The 48 forced rows give a way to distinguish the patterns by eye.
Group them by their pairing and count the rows in each group.

| Pattern | Sizes of groups of forced rows |
|:---:|:---|
| A | 24, 8, 8, 8 |
| B | 16, 16, 16 |
| C | 16, 8, 8, 8, 8 |

For example, in A the pairs `15`, `24` and `36` each occur
just once, all in the same pairing. Consequently **every one of
the 24 possible rows giving that pairing must occur**. In B,
each of three pairings contains two of the pairs used once.

In A and B the 48 forced rows all belong to the 120 given by the
system of five on its own. In C **none** of the 120 rows can agree
with that system. At 5,002 at least 42 of the 48 forced positions
remain, since at most six back fours can be lost.

## Checking the result

Use Python 3.10 or later from the repository root or unpack the
[checking package](../../downloads/eight-pairings.zip).

~~~sh
python3 -B python/eight_pairings.py
~~~

This uses only the standard library. It generates the pairings,
the six systems, the sets of eight, their classes under even
renaming and the forced rows. It checks that the [results
table](../../data/eight-pairings.tsv) contains exactly the
required tests, with no duplicate, missing or inconclusive cases.

To run the SAT searches again, install `python-sat` and run

~~~sh
python3 -B python/eight_pairings.py --rerun 5039 >open.tsv
python3 -B python/eight_pairings.py --rerun 5002 >short.tsv
{ cat open.tsv && tail -n +2 short.tsv; } >both.tsv
python3 -B python/eight_pairings.py --results both.tsv
~~~

The searches can take many hours. For a single bell at 5,002
add e.g. `--bell 3`. The `index` is zero-based in the lexicographic
list of covering sets. Bit zero in `mask` denotes `12 34 56`, the
first pairing in lexicographic order. At 5,002 the [bell
renaming](../../python/pairing_supports.py) is undone before
interpreting the mask. The weight counts represented labelled
sets. The solver's conflict counts and CPU times may vary with
test order and machine.
