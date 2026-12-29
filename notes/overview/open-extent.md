# A complete extent in 5,039 changes of Erin Triples

Start at rounds at the beginning of a six. Ring the
[calling](../../callings/open-5039.txt) with 424 bobs and 415 plains, then the last
`3.1.3.1.3`. The sequence contains every one of the 5,040 rows exactly
once, including the initial rounds. It finishes at `2143765`.

This is a **true, complete, non-round block**. An extent describes
the set of rows. A round block returns to the initial row. See the
[CCCBR Framework for Method Ringing, sections D and J](https://framework.cccbr.org.uk/edition2/fundamentals.html).
The bobs-only 5,040 returning to rounds remains open.

| Change number | Row |
| ---: | --- |
| 0 | `1234567` |
| 2,520 | `1234756` |
| 2,998 | `1234675` |
| 5,034 | `2417356` |
| 5,035 | `4213765` |
| 5,036 | `4127356` |
| 5,037 | `1423765` |
| 5,038 | `1247356` |
| 5,039 | `2143765` |

A final bob would repeat change 2,520. A plain would repeat change
2,998. To get to rounds would require swapping places 1 and 2,
3 and 4, and **5 and 7**. The last exchange jumps over sixths.

The [415-bob example](../round-blocks/reverse-halves.md) joins two 2,520s having
opposite callings and includes [413 calls followed after a short
break by their reverse](../repetition/reverse-runs.md). This is the longest
possible pair of disjoint passages in opposite directions.

## Earlier examples and the 10,080

There is an [open extent inside Saddleton’s 2017 5,070](../two-extents/saddleton-pair.md#earlier-open-extents).
The 10,080 rung in 2005 has no such cut. [Rearranging its individual
moves](../../pdf/saddleton-pair.pdf) gives two open 5,039s, with 466 and
463 bobs, joined by a plain and a bob. [Both orders](../../callings/10080-two-paths.txt) ·
[Reproduce the checks](../../downloads/saddleton-pair.zip)

## The twenty passages

[Pairing the bells around the 7th](../pentagon/sixth-place.md) gives another
way of recognising the known callings. A new 5,039 would need
at least eight pairings for each bell in sixths.

[See Wren’s pentagon](../../pdf/twenty-open.pdf) and the [twenty starting
rows](../../data/5039-twenty.tsv). Among the 97,374,548 callings below, 48,549,436
keep all twenty passages intact. In the rest, including the 424,
one is split. Even if the calls and order are left free, the six
starts in [any twelve of the twenty](../pentagon/twenty-open.md#a-converse-without-assuming-the-catalogue)
force a bobs-only 5,039 into this count. There is a [394 with ten intact pairs](../../callings/open-5039-394.txt).
A [short recipe](../pentagon/twenty-open.md#use-the-two-5002s-already-in-print)
converts either of the printed 5,002s into an open extent.

[Four callings](../../callings/erin-5039-callings.txt) · [Proof and programs](../../downloads/twenty-open.zip) ·
[Short proof of the last row](5039-finish.txt)

[Sixty plains and the twenty passages](../../pdf/sixty-plains.pdf) constructs
a 5,039 from four blocks totalling 4,320 changes and twenty-four
separate 30s. Its [469-bob calling](../../callings/open-5039-469.txt) splits into
a 1,260 and a 3,780. [The proof](../pentagon/sixty-plains.md) ·
[Complete set of 676 joins](../../data/sixty-joins.tsv) · [Checks](../../downloads/sixty-plains.zip)

## Another 5,039 with 33 fewer bobs

[The 391-bob calling](../../callings/open-5039-391.txt) uses 448 plains. It reaches
`1425763` at change 2,520 and finishes at the same `2143765` as the
first example. A further bob would repeat change **192**. A plain
would repeat change **3,352**. It is a complete open extent. For the
shorter calling that **returns** to rounds, see the
[5,002 with 393 bobs](weeks-5002.md).

There is a simple split in the 391. Replace the plain at six 32 by
a bob, and put a bob in the final gap. The following two true blocks
cover all 5,040 rows.

| Start | Changes | Bobs | Calling |
| --- | ---: | ---: | --- |
| `1234567` | 192 | 20 | `PBPBBBBPPPBBBBPB` twice |
| `1234756` | 4,848 | 373 | Letters 33–839, then a bob |

At six 32, a bob brings the short block round. Changing it to a
plain takes us to the first row of the long block. Omitting its
closing bob keeps that row from recurring. The saving is two bobs
relative to the separate blocks. In the open version the 223 calls
at sixes 391–613 repeat exactly at 615–837.

[The count below](#the-34-known-count-patterns) gives 1,520 open words
from rounds at 391 bobs, with none cheaper among the 34 known count
patterns. That restriction is essential. A global minimum is unknown.

[Cut the 391 at plains 25, 32 and 787](../../pdf/decision-sets.pdf). Reorder
the four strips and insert bobs to get the printed 394. Every known
391 has [exactly four ways](../pentagon/decision-sets.md#the-250-pairs-behind-the-two-minima)
of doing this to keep all twenty passages intact.
[The joins](../../data/four-joins.tsv) · [Proof and checks](../../downloads/decision-sets.zip)

[From twenty blocks to 391 bobs](../pentagon/qsets.md) gives the lower bound
on the known design by counting the ten 192s and separating two
halves of 2,520. The [new count](../../downloads/check-394.zip) recovers the
distribution by bobs and [fully bobbed Q-sets](../../data/5039-qsets.tsv)
using only the 394. [Three-page note](../../pdf/qsets.pdf)

## A 406 with two splits

The [406-bob calling](../../callings/open-5039-406.txt) reaches `1234756` at 2,520
changes and `1234675` at 4,848. Make the halfway and closing calls
both bobs to separate two 2,520s. Alternatively make the 808th and
closing calls both plains to separate a 4,848 and a 192.
[The halfway count](../round-blocks/row-partitions.md#the-minimum-at-halfway)
gives 361,218 words with an equal split on the known patterns,
including 312 at 406 bobs and none cheaper.

## Where the 424-bob calling comes from

Take the [two disjoint 2,520s](../../callings/two-covers.txt#L23) with common
420-letter calling $W$. Number the letters starting at 1. The first
block A starts from rounds and the second B from `1564237`.

1. Start B immediately after its 307th call, at `1234675`. Ring calls
   308 to 420, then 1 to 306. In place of the bob at 307 use a
   plain. That takes the six starting at `2416375` directly to rounds.
2. Continue into A. Ring calls 1 to 419 and just the five internal
   changes of its last six.
3. Relabel the whole sequence to start from rounds. This sends
   `1234675` to `1234567` and the original rounds to `1234756`.

In the following expression both endpoints of an interval are included.

$$
         W_{308:420}\ \ W_{1:306}\ \ P\ \ W_{1:419}
         \quad\text{followed by the last five changes.}
$$

All rows of B precede all rows of A. The two original bobs at the cuts
have become one plain and one omission. Hence $426-2=424$ bobs.

## Why every failed finish is the same

**Endpoint theorem.** Ring 5,039 legal changes from rounds, starting at
a six boundary. Suppose all 5,040 rows are distinct. Let $b$ count the
bobs in the 839 completed sixes. There are just three possibilities
before imposing the outstanding non-existence question.

| $b\bmod3$ | Last row | Change required for rounds |
| ---: | --- | --- |
| 0 | `2143657` | Plain |
| 1 | `2143765` | Jump between fifths and sevenths, with 1–2 and 3–4 also exchanged |
| 2 | `2143576` | Bob |

Only the middle line is known to occur. The result concerns every
possible 5,039 with the stated hypotheses. It uses no census.

### Recovering the first four bells

For the calculation, append a trial plain after the 5,039th change.
The result need not be new. Each of the 840 sixes has contributed
its six rows before the last change of that six. These groups partition
the rows. Their even starts use each ordered suffix $defg$ exactly
once. See [the six partition](exact-parts.md#the-common-idea).

Give the places these weights, in order.

$$
\begin{array}{c|rrrrrrr}
 \text{Place}&1&2&3&4&5&6&7\\ \hline
 \text{Weight}&3&2&4&1&0&0&0
\end{array}
$$

In one six the start $abcdefg$ goes to $caebgdf$ or $caebdfg$.
So each bell in the front four loses one unit, the bell in fifths
gains four and the other two are unchanged. The weights simply count
down along the path $5\to3\to1\to2\to4$ after entering third place.

Take any bell. It occurs 120 times in fifths and 480 times in the
first four, since it occurs 120 times in each of the last four.
Its total change of weight is

$$
                       4\cdot120-480=0 .
$$

Thus the trial result has the first four bells in their original
places, because their weights are distinct and nonzero. Only the
back three can move. The row after the trial is even, so the back
three are a cyclic rotation of `567`. Undoing the trial plain leaves
exactly the three last rows in the table.

With [ordinary singles as well](../singles/six-finishes.md) the front four are
still forced. All six permutations at the back are now possible,
including two new non-closing ends. [Proof and callings](../../pdf/six-finishes.pdf)

[Compare Plain Bob Triples](../singles/plain-bob-ends.md). Pairing the
treble-leading rows gives a similar restriction with the usual
bob. One extra type of lead end can make hundreds of finishes
possible.

### Which of the three occurs?

[Wren’s scores and Saddleton’s proof](../singles/bob-clock.md) give the rule
directly and locate the extra bob among the seventy groups of twelve
sixes.

Close the list of six starts formally with whichever of the three
moves gets back to the beginning. Write $P,B,F$ for plain, bob and
the forbidden third move. The last one is used only for bookkeeping.

$$
  P(abcdefg)=caebgdf,\quad B(abcdefg)=caebdfg,\quad
  F(abcdefg)=caebfgd .
$$

Fix a cyclic order $T=[dfg]$ of three bells. Among sources with this
$T$ there are four choices of $e$ at each of the three values of $d$.
The destinations have suffix $bxyz$ where $[xyz]=T$. Again each
value of $x$ occurs four times. Number the members of $T$ cyclically
modulo three. Moving from $d$ to $x$ adds $-1,0,+1$ at $P,B,F$
respectively.

The sum of these increments is zero modulo three, so the numbers of
plains and forbidden moves at $T$ are congruent. As the three counts
sum to twelve, the number of bobs is congruent to both. This holds
at each of the 70 cyclic triples, hence also in total.

* Closing by a plain leaves $b$ bobs and no $F$, so $b\equiv0$.
* Closing by a bob gives $b+1\equiv0$, hence $b\equiv2$.
* A forbidden finish leaves $b$ bobs and one $F$, so $b\equiv1$.

In our example the triple $[567]$ has seven plains, four bobs and
the gap. At all 69 other triples the two call totals are multiples
of three.

**Equivalent problem.** To prove non-existence of the bobs-only
5,040, it suffices to prove that every such open 5,039 has
$b\equiv1\pmod3$. Conversely, deleting the last change of a bobs-only
5,040 would give a counterexample to that congruence. The endpoint
theorem proves this equivalence. It does not prove the congruence.

### Starting inside a six

If the first row is at position $i$ in a six, where $1\le i\le5$
and position 0 denotes a six start, the 5,040 rows comprise
$6-i$ rows at the beginning, 839 whole classes and $i$ rows at
the end. Both fragments have to fill the one remaining class.
Within it the internal changes follow a directed hexagon, with
thirds made at even positions and lead at odd positions. The
two fragments are disjoint intervals covering that hexagon.
Consequently the missing internal change is exactly the one
that returns to the starting row. A failed finish can therefore
occur **only at a six boundary**. The related
[calculation for shorter round blocks](../other-designs/near-extent.md) allows
arbitrary start and finish positions.

## Two consequences without any search

### A single exceptional adjacent change cannot help

At a six boundary the table proves the assertion. Even if all the
other calls are free, the only adjacent finishes are exactly the
allowed ones.

What if the exception is inside a six? All 5,039 ordinary changes
are odd permutations, so the exception would have to be odd too.
Choose the parity convention in which all six starts are even.
The other 839 intact sixes use 839 whole classes of rows. The six
rows containing the exception must be precisely the remaining class.

Within one such class the even rows have suffix $defg$ and the odd
rows have suffix $edgf$. An adjacent change between them swaps
4–5 and 6–7. It must also swap either 1–2 or 2–3. These are exactly
the two internal changes `3` and `1`. To avoid immediately repeating
a row they must alternate. Any four prescribed members of
`3.1.3.1.3` force the fifth. This proves that **one genuine exception
anywhere cannot give a round extent with adjacent changes**. The
[two-change constructions](two-blocks.md#joining-the-same-two-blocks-with-two-changes-outside-the-rules)
attain two.

### The word cannot repeat exactly up to the gap

Suppose the first 420 calls are followed by their first 419 repeated,
then just the five internal changes. Append the same 420th call as in
the first part. Let $g$ be the relabelling carrying rounds to the start
of the second part. Its square is the effect of the two identical
words. The weight argument makes $g^2$ fix all first four bells.

Since the two halves partition the sixes, $g$ interchanges their
sets of sixes, so it has even order. If $g^2=1$, $g$ interchanges
two disjoint pairs of bells. Otherwise $g^2$ rotates bells 5, 6, 7.
Then $g$ preserves those three as a set, acts there by a 3-cycle,
and on the other four by a double transposition. In either case
$g$ swaps some pair $x,y$ and an odd power of $g$ is an involution
exchanging the two halves and swapping $x,y$.

By the [comparison test in the email](exact-parts.md#two-parts)
the involution pairs up the 240 flip sixes of $x,y$ across the two
halves. Exactly 120 flips in the first half leave their comparison
unchanged. But $g$ swaps the bells, a contradiction. Thus even the
open extent needs a difference between the two 419-call strings.

### How near to an exact part?

Compare the 839 calls with the first 839 letters of a shorter word
repeated to fill 840 positions. The word may be false. These are
lower bounds on the number of actual calls that must differ.

| Number of copies | Least number required | Argument |
| --- | ---: | --- |
| Divisible by 5 or 7 | 3 | [Three alterations](../repetition/three-alterations.md) |
| Divisible by 3 or 4 | 2 | [Three parts](../repetition/three-intervals.md) and [four parts](../repetition/four-parts.md#a-gap-at-the-finish) |
| 2 | 2 | Comparison above and the [five-bell calculation](../repetition/five-bells.md) |

Where more than one row applies, take the stronger bound. To see the
last line, compare calls 1 to 419 with 421 to 839. The plan may copy
call 420 at the gap for free. Suppose the two strings disagree just
once. An ordinary closing call would give a round 5,040
[within two letters of a repeated half](../repetition/five-bells.md), already excluded.
With the formal third successor the [same reduction](../repetition/two-departures.md#one-formal-call)
forces two fixed bells in identical places 420 sixes apart.
All [4,392 remaining cases](../repetition/five-bells.md#what-the-solvers-found)
are unsatisfiable. Thus even among the calls actually rung there
must be at least **two** differences.

On the [known count patterns](../repetition/repeat-distance.md) the exact minimum
is 37 for two copies. The same example gives 308 successive
agreements half an extent apart. There is also a
[bound without any restriction on counts](../repetition/long-repeat.md).

## When can the gap be undone?

Complete the path formally by $F$. The source and target have the
usual joint name, the ordered prefix of the target. The counts at
every joint now balance. Look at the joint of the gap.

* **Two sources.** The unique legal matching interchanges the
  destinations of the two sources. This splits the circuit into two
  legal round blocks.
* **Three sources.** There is one plain, one bob and one $F$.
  Changing to all plains leaves one edge fixed and swaps two
  destinations. So does changing to all bobs. Each gives two legal
  blocks.
* **One source.** There is no alternative matching at that joint.
  The chosen starts cannot support a legal cover.

The distinction between the first two cases and the third is
important. A path need not come from a legal cover by definition.

### The 34 known count patterns

[Where the 34 come from](count-patterns.md) ·
[The grouping of the 60 kinds](../../data/count-patterns.tsv) ·
[All the counts](../../data/first-four-counts.tsv)

For these patterns [the singleton calculation](../../python/open_singleton.py)
excludes the last case. It fixes the integer counts of the path and
does **not** assume that its starts support an ordinary cover.

For a proposed failed singleton $r\to Fr$, insist on both starts
in the [front-cube lists](../block-parity/paired-certificate.md#from-a-count-vector-to-independent-choices).
Remove just this joint from the list of compatibility tests. Apply
arc consistency and singleton arc consistency at the others. It
suffices to test one position per orbit of the count stabilizer.
Reversing an arc exchanges its ends before reversing the individual
sixes.

Of 2,326 positions up to these symmetries only 24 survive. Make a
directed graph of possible transitions on the 840 suffixes. Use
the prescribed $F$ and otherwise allow either call between any
two possible starts, even if the starts cannot occur together.
A spanning path with its formal closure requires strong connectivity.
Only two tests survive, both at count pattern 8.

For these two, group the remaining variable front cubes by the
singleton constraints linking them. Enumerate the compatible choices
inside each group. Both tests give 20 binary choices affecting disjoint
joints, plus two larger groups.

| Failed source | Choices in the larger groups | Cases | Largest reachable set of sixes |
| --- | --- | ---: | ---: |
| `4712356` | 4 and 4 | 16 | 420 |
| `5243167` | 8 and 4 | 32 | 420 |

Fix the two larger choices. There are no full Q-sets. Since the
binary changes affect disjoint joints, the union of **all** possible
arcs is obtained by taking one base choice and flipping one binary
choice at a time. Even in this union no vertex reaches more than
420 suffixes. Thus neither position gives an open extent.

### Counting the words

It follows that every open extent on these counts is obtained by
crossing two destinations in a [two-block cover](two-blocks.md).
Conversely, choose two sources at one joint in different blocks.
Interchange their destinations. Exactly one new edge must be $F$,
so cut immediately there and begin the word at its target. At a
double this works for two plains or two bobs. At a mixed double it
produces two forbidden edges and fails. At a full joint either
original setting works.

There are 37,655,176 two-block covers at one labelling of pattern 6.
The [cycle traversal](../../cpp/two_blocks.cpp) gives the following numbers
of successful choices of cuts. Each cover contributes between 10
and 136. Equal-length pairs contribute between 80 and 136.

| Original calls at joint | Cuts | How many to count |
| --- | ---: | ---: |
| Two plains | 264,903,720 | All |
| Two bobs | 535,686,800 | All |
| Three plains | 173,154,960 | All |
| Three bobs | 173,154,960 | None, already counted under three plains |

A gap at a full joint reconstructs both original settings, so the
last two rows give the same paths. This leaves 973,745,480 paths.
There are 252 labelled copies of the count pattern. Exactly one of
the 2,520 even relabellings of a labelled path starts it at rounds.
The calling then determines the entire path. Consequently the number
of distinct words **from rounds** in these families is

$$
       973{,}745{,}480\cdot252/2520
           =\boxed{97{,}374{,}548}.
$$

The bobs range from 391 to 478 in steps of three. Of the words,
1,520 have 391 bobs and 7,956,808 have 424 bobs. Identifying a word with its reverse gives
48,687,274 classes. Indeed a word fixed by reversal would give an odd
relabelling with reversal of order two preserving its counts. Its
square fixes the initial row. All odd elements of this count
stabilizer have order four.

These totals are restricted to the known integer counts. The
endpoint theorem and both consequences above are unrestricted.

## Check the calling and counts

The first script uses just the selected calling, with
[391](../../callings/open-5039-391.txt), [394](../../callings/open-5039-394.txt), [406](../../callings/open-5039-406.txt) or [424](../../callings/open-5039.txt)
bobs. It checks all 5,040 rows, both possible repeats and the weights.
For the last three commands use the [pinned data](../block-parity/local-sign.md#reproduce).

~~~sh
python3 -B python/open_5039.py
python3 -B python/open_5039.py --bobs 391
python3 -B python/open_5039.py --bobs 394
python3 -B python/open_5039.py --bobs 406
python3 -B python/open_5039.py --details
python3 -B python/open_5039.py --rows
python3 -B python/open_singleton.py "$data"
g++ -std=c++20 -O3 -march=native cpp/two_blocks.cpp -o /tmp/erin-blocks
python3 -B python/two_blocks.py "$data" --census --solver /tmp/erin-blocks --save /tmp/erin-spectrum.txt
~~~

The `open` lines in the saved table give the number of bobs followed by
separate totals at doubles and at full joints, for one labelling. The
`cuts` and `chance` lines refer to all pairs, equal pairs and 4,860 plus
180 pairs respectively, numbered 0, 1 and 2.
