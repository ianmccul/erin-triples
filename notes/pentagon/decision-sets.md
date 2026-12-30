# How close is a 5,039 to a round 5,002?

[Four-page note](../../pdf/decision-sets.pdf) · [An example with 393 bobs](../../callings/5002-match-393.txt) ·
[Compare the rows](../../data/decision-rows.tsv) · [Proof and checks](../../downloads/decision-sets.zip)

Take any of the **97,374,548 known bobs-only 5,039s**. After one
renaming, you can find a round 5,002 agreeing with it on at least
**818 of the 834 calling positions**. Count a match only when exactly the
same row is followed by the same plain or bob. The order can change.

You can also find a round 5,002 with at least **4,986 of its 5,002
individual changes** in the 5,039. A change means the same row
followed by the same next row. The choice of 5,002 can depend on
which question you ask.

Both bounds are sharp. For **66** of the 5,039s the most possible
is 818 calling positions. For **156** the most possible is 4,986 changes.
These maxima allow any true round 5,002 at the usual starting point,
including a possible undiscovered design. On the 5,039 side the
question of other designs [remains open](../overview/open-extent.md).

## The four strips in the 391 and 394

Take [the 391](../../callings/open-5039-391.txt) from `5126374` and
[the 394](../../callings/open-5039-394.txt) from `6314527`. P makes sevenths
and B makes fifths. Begin with `3.1.3.1.3`, repeat it between
successive letters and finish with it. Number the calling positions from 1.
The printed 391 has plains at 25, 32 and 787. Leave them out to
get four strings of letters.

| Strip | Letters in the 391 | Rows including both ends | First row | Last row |
| --- | ---: | ---: | --- | --- |
| X | 1–24 | 150 | `5126374` | `3641257` |
| Y | 26–31 | 42 | `6314527` | `1562347` |
| Z | 33–786 | 4,530 | `5126437` | `3641725` |
| T | 788–839 | 318 | `6314275` | `1562473` |

~~~text
391 bobs     X  P  Y  P  Z  P  T
394 bobs     Y  B  X  B  T  B  Z
~~~

Each strip begins and ends with `3.1.3.1.3`. All 5,040 rows are kept.
Only the three joins change. So the callings have 5,036 directed
changes in common, the most possible since three extra bobs must
be new. After renaming each first row back to rounds, the two
strings are precisely the printed ones.

## The 250 pairs behind the two minima

Write $U$ for `PBBBBPBPBPBBBBP`. Take a round 192 with
calling `U P U P` and a round 4,848 with 373 bobs on the remaining
rows. There are 20 bobs in the 192, so 393 altogether. This is
the count for **two separate circuits**. There is a different 393
in the next section.

What can be done with these two circuits? Pick a bob in each.
If a plain in place of one takes us to the row immediately
after the other, we have a 391. Start just after the first bob,
go round to the plain, continue through the second circuit and
finish just short of the second bob. The two bobs have become
a plain and the gap. Similarly a pair of plains can give a bob
and the gap, making a 394.

| Pairs of circuits | Joins per pair giving a 391 | Joins per pair giving a 394 |
| ---: | ---: | ---: |
| 230 | 6 | 4 |
| 20 | 7 | 4 |
| **250** | **1,520 words altogether** | **1,000 words altogether** |

The [table](../../data/four-joins.tsv) counts reversal separately. The 1,520
are **all** the 391s in the [known family](twenty-open.md).
Each has nine intact pairs `U P U` and one further intact $U$.
The 1,000 are **all** its 394s with twenty intact passages. Each
has ten intact pairs. Another 3,780 at 394 have one passage split.

### Using the table

Each row gives the starts of the short (S) and long (L) circuits,
the 808 letters of L and the possible joins. Read `S23/10` as
“start just after 23 on S, change 23 when you reach it, go in
just after 10 on L, omit 10”. For `L170/9` the first number
counts on L, the second on S. This uses sixes, numbered from 1.
Letters alone suffice to recover the words from rounds.

**Pair 60** starts the two circuits at `1463527` and `1236475`.
The printed 391 is `S23/10`. It has exactly four rearrangements
that recover all twenty passages by changing only three joins.
At the indicated plains cut as on page 1, keep each strip the
right way round and make bobs between them.

| Cut the printed 391 at | New order | Join on pair 60 |
| --- | --- | --- |
| 9, 32, 533 | T Z Y X | `L511/32` |
| 9, 32, 563 | Y X T Z | `S32/541` |
| 25, 32, 757 | T Z Y X | `L735/16` |
| 25, 32, 787 | Y X T Z | `S16/765`, the printed 394 |

### Getting the 250 pairs without a catalogue

The [short search](../../python/four_joins.py) starts from just the 840
pre-call rows in the 391 including the gap. In the two closed
circuits, match the sources and destinations at each joint as
described below. There are 366 fixed bobs. With all twenty free
triples plain there are ten separate 192s with calling `U P U P`.
The two exits at the ends of the two $U$s in each 192 lie at
different triples, accounting for all twenty.

To reach 393 we must turn nine triples to bobs. Leaving two
192s untouched would give at least three circuits, including
the rest. So choose one 192 to leave alone and one of the two
exits at each other 192. Of these $10$ times $2^9=5,120$ choices
exactly 250 leave the rest in one circuit.

Two changes of name preserve this set of 840 rows, the identity
and `6243517`. The latter exchanges the 250 in pairs. Keep one
of each pair and read each in both directions. No change of name
takes the reversed set back into the original set. The program
checks the circuits, makes the joins and tests the words for
duplication after starting from rounds. Their numbers agree with
the independent totals for the full family.

### All ways of keeping 5,036 changes

All 391 bobs and all 4,200 internal changes must be kept to
reach 5,036. This also keeps the 840 pre-call rows including
the gap, as each is the end of five consecutive internal changes.
Consider the joint containing the gap. The 391 comes from
crossing two bobs. In every case this joint has just two active
rows, one with the gap and one with a plain. This is checked
directly in the search.

* **Move the gap.** It must get a bob. Therefore its companion
  plain must also become a bob to occupy the two destinations.
  This restores the two original circuits at that joint. The two
  other plains lost must be at a single joint, since the number
  of sources and destinations at each joint is fixed. One becomes
  a bob and the other the new gap. This gives exactly the four
  joins above on each pair. There are $1,520$ times $4=6,080$
  matches.
* **Keep the gap.** Three plains become bobs. To keep the same
  destinations this requires a whole Q-set. Try each one and
  check whether we still have one path. Success just exchanges
  the two middle strips, giving X Z Y T. Every 391 has between
  two and five such changes of calling, giving 5,760 matches with
  3,644 different 394s. The printed 391 allows four. The cuts
  are 41/167/252, 56/237/363, 507/590/746 and 522/731/814.

Thus **4,644 of the 4,780** known 394s can be reached from a
391 with three changes of join. The two kinds of rearrangement
are distinguished by whether the split passage is repaired.

## The same 393 serves both

**Generated by Erin5002 · After Richard Weeks**

Use [this 393](../../callings/5002-match-393.txt) from `3645271` in the same
bell names as the strips above. It is a different calling from
[the first 393](../../callings/5002-393.txt). Begin with the first letter,
put `3.1.3.1.3` between letters and finish with `3.1.3`. The
[first 2,855 changes of the 394](../../python/four_strips.py) are changes
1,028–3,882 of this 5,002.

| Against the 393 | Same pre-call row | Same row and letter | Same individual change |
| --- | ---: | ---: | ---: |
| 391 | 832 | 821 | 4,989 |
| 394 | 832 | 824 | 4,992 |

For the first number count only rows at which a call is made.
Both open callings have the same 840 rows immediately before
calling positions if we include the final row at which the call is
missing. Of the 834 rows of the 393, only its opening `3645271`
is absent. In the 391 the gap is at `1562473`, in the 394 at
`3641725`. Both occur at calling positions of the 393. This accounts for
$834-1-1=832$.

[The full comparison](../../data/decision-rows.tsv) gives the positions and
letters. Each line is a single row in the common bell names.
A blank means that the row is missing at calling positions, a dash the
final gap. There are eleven different letters among the 832
in the first comparison and eight in the second. The 393 attains
the best possible values for all three columns in each comparison.
For matching calling positions the 394 has exactly one best choice of
a 5,002 and its starting row. The 391 has two. All use 393 bobs.

## Why 833 is the most possible

Suppose the first and last calling positions of a round 5,002 both agree
with the 5,039. The last calling position followed by `3.1.3` brings up
the opening row of the 5,002. These three changes are always present
after a calling position in the 5,039, even after its last one. So the
opening row occurs four changes after that calling position and also at
another calling position. The calling positions are six changes apart and the
5,039 is true. This is impossible.

Hence 833 is an upper bound in any design. To attain it one must
omit the first or the last calling position and keep all the others. From
one matching calling position the next pre-call row is determined by the
letter and `3.1.3.1.3`. By truth the next match has to follow
immediately. All 833 therefore come in a single run.

For every [Weeks-family](../overview/weeks-5002.md) 5,002 in the direction of
the original, take the 834 letters $w$. There is a 5,039

~~~text
BBPB   letters 1 to 833 of w   BP
~~~

Starting from `7143562` gives the same bell names as the 5,002
from rounds. [The added rows](twenty-open.md#use-the-two-5002s-already-in-print)
are the missing 38. This construction is injective because the
final P of $w$ is known. It also works backwards. The reversed
open words begin PB and the forward ones begin BB. This accounts for
$2\times2,670,882=5,341,764$ words. The independent maximum calculation
below finds exactly this number with 833 matches.

## Matching the rows alone

The following table distinguishes two conventions. The first column
allows the missing call of the 5,039 to count as a position. The
second counts just the 839 positions where a P or B is made. At this
stage we disregard the letters.

| Best with final row | Best without final row | 5,039s from rounds |
| ---: | ---: | ---: |
| 834 | 834 | 5,042,666 |
| 834 | 833 | 92,153,404 |
| 833 | 833 | 26,592 |
| 833 | 832 | 151,886 |

Here is the small calculation behind the table. In common names with
Weeks, the 1,024 possible sets in [kind 6](twenty-open.md) have
800 pre-call rows in common. Make ten independent choices between
two sets of four to supply the remaining 40. One of the 1,024
settings gives no open extent. The two sides at one choice are

~~~text
A    4572316   4576132   5742163   5746321
B    4572163   4576321   5742316   5746132
~~~

Take A and delete six of the 800 common rows

~~~text
7415326   4573126   5341726   3152467   3127546   1734265
~~~

This gives exactly the 512 possible sets in the forward Weeks
family. The six rows are the four extra positions at the beginning
and two at the end of the construction above, including the gap.
All 512 give single blocks, from 180 to 15,746 callings per set.
[The independent pairing calculation](../../python/five_pairings.py) recovers
the very same sets without starting from the 5,039s.

Their intersection has size 798. Try all 2,520 renamings preserving
the parity of the pre-call rows. Exactly ten place those 798 rows
inside the union of 880 long rows. Every other renaming loses at
least 170. Each of the ten fixes the side of one of five choices,
two renamings per choice. When it fits, the other nine choices
can match. A wrong choice loses four rows.

Repeat with the 5,002 read backwards. Now ten renamings put 797
of the 798 rows into the union and the others lose at least 171.
In each of the ten there is one extra pre-call row, the new opening.
The choice constrained is one of the other five. The only setting
with neither a forward nor a reverse fit is the one with no open
extent. To count actual calls, subtract one if the final row is
in the short set and take the best fit over the available renamings.

There is also a short route to excluding an unknown 5,002 from
these row maxima. When one bell is in sixths, pair places 1 with
3, 2 with 4 and 5 with 7. The known 5,039 sets give just five
pairings for the distinguished bell. At most two extra rows can
add at most two pairings. The [seven-pairing result](sixth-place.md)
then applies. The following check of the stronger question about
the letters also suffices on its own.

## How the maxima are checked

### Which 5,002s have to be considered?

Use common bell names in which the rows immediately before calling positions
are even. Renamings of the opposite parity cannot match calling positions.
Nor can they match internal changes. The place made by an internal
change is fixed by the parity of the row before it.

If a short calling agrees on at least 818 calling positions it can have
at most 16 ordinary six starts outside the long family's union.
Indeed a pre-call row specifies the start of its six by undoing
`3.1.3.1.3`. For 4,986 common changes the same bound holds since
at most $5,002-834=4,168$ of them can be internal. To prove either
maximum it is therefore enough to check all 5,002s within that bound,
provided every 5,039 reaches the stated bound.

We ran the [nearby-start calculation](../other-designs/near-families.md) again for
this union alone, built from the [Saddleton calling](../two-extents/saddleton-pair.md).
Use all 184 possible lists of omissions and all 2,520 positions of
the short start without symmetry reductions. Forty lists of omissions,
short start and outside starts survive the local matchings. Only
twenty have a connected graph of possible transitions. All are Weeks
in one direction or the other. This check uses no assumption of
completeness for the 34 known patterns.

### Counting the letters

The [first program](../../python/decision_sets.py) forms all the sets of rows.
Group the sources of the calls by the order of their first four
bells. The plains and bobs from these three sources lead to the
same three potential destinations. Match the active sources to
the active destinations. In these data each match is unique except
at twenty full Q-sets, each with three plains or three bobs.
The short group at rounds is entered as if at `3124567` and left
at `1234567`.

The [circuit search](../../cpp/decision_sets.cpp) joins paths at the sixty
free rows. For 5,002 retain just single circuits. For 5,039 retain
the two-circuit settings and cross two links in different circuits.
One link changes its letter and the other is the gap. At a triple
use the all-plain parent to avoid duplication. The [proof of this
enumeration](../overview/open-extent.md#counting-the-words) also explains the
factor of ten for the ten equivalent renamings of a labelled open
path. We obtain 37,655,176 two-circuit settings and 973,745,480
labelled paths. The number of words from rounds is 97,374,548,
counting reversal separately.

For the [comparison](../../python/decision_score.py) use just the 136 representatives
of the 1,024 settings under the ten forward renamings. Every eligible
placement of a short set carries its twenty free triples into the same
twenty triples. Compare the 774 fixed short letters separately.
Keep the actual correction at the gap. A gap at a double removes
one letter and changes the other, so it can add at most one match.

At a fixed short set make a table indexed by the $2^{20}$ possible
choices at the triples. Put zero at each single circuit and infinity
elsewhere. At each bit replace the pair of entries $a,b$ by
$\min(a,b+1),\min(b,a+1)$ using the old entries on the right.
After twenty passes each entry is the fewest bits to change to
make a single circuit. A differing bit loses three letters. At a
triple containing the gap, one P and one B remain. Either short
choice loses two, so try both values of this bit and add two.

### Counting the individual changes

At each ordinary six the three lead changes and three thirds form
an oriented six-cycle. The five internal changes leave out just the
change from the pre-call row. So two such sixes share five changes
when that row is the same and four otherwise. In the short group

~~~text
3215476   2314567   2135476   1234567
~~~

only the internal change from `2314567` can be absent in the long
six. This gives a cost independent of the Q-set choices. Add it
to the number of lost calling positions and minimise again. For the two
comparisons in the example, all 4,168 internal changes agree.

[Counts by bobs](../../data/decision-counts.tsv) · [Best calling positions against best
individual changes](../../data/decision-steps.tsv) · [88 examples](../../data/decision-extremes.tsv)

The examples include all 66 callings at 818, the six at 819,
the eight 391s reaching 828, and the eight 394s reaching 831.
For these the checker also rings each calling in full and directly
compares individual short settings without using the distance table.

## Reproduce

Use Python 3.10 or later and C++20 with assertions enabled. The
first command checks the printed example and the four strips with
only the Python standard library. The rest repeat the exhaustive
calculations. The distance table needs about 512 MiB.

~~~sh
python3 -B python/four_strips.py
python3 -B python/four_joins.py
python3 -B python/four_joins.py --example 60 S16/765
d=$(mktemp -d)
g++ -std=c++20 -O3 -march=native cpp/near_families.cpp -o "$d/near"
python3 -B python/decision_sets.py --near "$d/near" --limit 16
python3 -B python/decision_sets.py --input "$d/in"
g++ -std=c++20 -O3 -march=native cpp/decision_sets.cpp -o "$d/sets"
"$d/sets" "$d/patterns" <"$d/in" >"$d/counts"
python3 -B python/decision_sets.py --audit "$d/counts" --all-names
python3 -B python/decision_score.py --input "$d/compare"
g++ -std=c++20 -O3 -march=native cpp/decision_score.cpp -o "$d/score"
"$d/score" "$d/patterns" <"$d/compare" >"$d/scores"
python3 -B python/decision_score.py --audit "$d/scores" "$d/counts" "$d/patterns"
~~~

In the last calculation the default cutoff of 20 is a speed
setting. The audit requires that every word found a match within
16 losses. A smaller search through 14 losses gave the same counts
through 14 and left 72 words to resolve. Checking only the printed
examples is much quicker than verifying completeness.
