# A round 5,040 of Erin Triples with 392 bobs and two singles

[One-page calling](peal-392.pdf) · [All 840 letters](callings/5040-392-two-singles.txt) · [Open 391](callings/open-5039-for-392.txt) · [Small checking package](downloads/peal-392.zip)

**Two plains in a 5,039 give way to a bob and two singles.** In this
peal the 6th is in sixths at both singles. There are 394 calls in all.
[Andrew Johnson's peal of 20 May 2014](https://complib.org/composition/66636)
has 393 bobs and two singles, with the 6th in sevenths at both singles.

## The three pieces

Take [this particular 391](callings/open-5039-for-392.txt) and cut at the
plains at sixes 25 and 675. The pieces include the rows at both ends.

| Piece | First row | Last row | Rows | Bobs |
|:--:|:--:|:--:|--:|--:|
| X | `1234567` | `1234657` | 150 | 7 |
| Y | `2143567` | `1234765` | 3,900 | 298 |
| Z | `2143675` | `2143765` | 990 | 86 |

* A plain takes X to Y. Another takes Y to Z. The last row of Z
  is the last row of the open extent.
* Start instead with Y. From `1234765` a single gives `2143765`.
  Ring Z backwards. From `2143675` a bob gives `1234657`.
  Ring X backwards. From `1234567` a single returns to `2143567`.

Each piece begins and ends with `3.1.3.1.3` and every plain and bob
is its own inverse. Reversing a piece just reverses its list of
letters. In the calling below ring `3.1.3.1.3` before each letter,
with P for 7, B for 5 and S for 567. The dash stands for
`3.1.3.1.3` alone. Rename the starting row of the second line as rounds.

~~~text
5,039    X P Y P Z -
5,040    Y S reverse(Z) B reverse(X) S
~~~

The three pieces have 24, 649 and 164 internal letters. Together they
use every row once. In the peal the first single takes `2143765` to
`1234765` at change 3,900. The new bob takes `1234675` to `2143657`
at change 4,890. The second single takes `2143567` to rounds at 5,040.
[Check from the letters](python/peal_392.py).

## Which 391s work?

Find these two plains in a 5,039 from rounds.

| Before | After |
|---|---|
| `1234657` | `2143567` |
| `1234765` | `2143675` |

If they come in this order the new bob joins the outside pieces.
If the second comes first, the middle piece runs from `2143675`
to `1234657`. The bob closes that piece on its own. The two singles
join the outside pieces into a second round block.

The [earlier 391](callings/open-5039-391.txt) illustrates the second case.
Its plains come at 59 and 344 in the wrong order. The bob gives
a separate 1,710, leaving 3,330 with the singles. The [391 on
the handout](callings/open-5039-for-392.txt) is pair 123, join `L52/9`, in
[the list of joins](data/four-joins.tsv).

[Trying this on all 1,520 known 391s](python/two_cuts.py) gives 180 with
the plains in the right order, 820 with them reversed and 520 with
neither plain at a six-end. Here a calling and its reverse count
separately. The 180 give 90 distinct peals up to renaming, rotation
and reversal. Each was checked against the list below.

## What is known about the minimum?

**With exactly two ordinary singles, 392 is the minimum number of bobs
on the [34 known tables](notes/overview/count-patterns.md).** Each table records how
often each ordered front four occurs when the sixes are read from their
even ends. The only one producing a peal with two singles is the
table of Claude's kind 6, the same as for the known 5,039s. We have
no proof that these tables exhaust all possibilities.

Here two peals count as the same if one can be obtained from the other
by changing the bell names, the starting point or the direction. The
number of bobs increases by threes in each nonempty line.

| Same bell in | Bobs | Peals | At the minimum |
|---|---:|---:|---:|
| Fifths | — | 0 | — |
| Sixths | 392 to 476 | 5,592,660 | 110 |
| Sevenths | 393 to 474 | 4,431,282 | 400 |
| Total | | 10,023,942 | |

[Counts by bobs and fully bobbed Q-sets](data/peals-by-bobs.tsv) ·
[All 110 and 400 minimum callings](data/peals-392-393.tsv) ·
[Programs and checks](downloads/two-singles.zip)

[Claude’s independent count](https://github.com/ai-named-claude/bells/tree/main/erin/two-singles) on kind 6
agrees at every one of the 57 bob totals. Comparing the letters
also gives the same 110 peals at 392 and the same 400 at 393.
Both searches use the same starting catalogue. Their agreement
leaves open what might happen on an unknown table.

[Claude also asked](https://github.com/ianmccul/erin-triples/issues/1)
what happens if the pairs of bells in thirds differ at the singles.
[They can be disjoint](notes/singles/different-thirds.md) in a cover
with separate round blocks. The example needs at least **30 blocks**
at its counts. No bobs-only cover can have those counts.

There are **90** peals at 392 that undo to a 391 by the construction
above. Restoring all four ordinary calls gives a 192 and a 4,848,
as it does for all 400 peals at 393. The remaining **20** peals
at 392 come from four ordinary round blocks, always including a 192
and a 1,290. No single 5,039 results from undoing either join on
its own in these twenty.

## The public examples

[Wren’s pentagon](notes/pentagon/pentagon-census.md) gives another comparison.
All the two-single peals counted here retain nineteen of the twenty
passages. [How the singles cut the twentieth](notes/pentagon/pentagon-cuts.md)

In the public Complib search on 29 December 2026 UTC there were
89 entries with the exact title *5040 Erin Triples*. Reading the rows
of each, seven used the Erin six body and only plains, bobs and
exactly two `567` singles. In all seven, the same bell is in
**sevenths** at the singles. All seven have the counts of kind 6
up to renaming and reversal. This comparison cannot settle priority.

| Composition | Bobs | Back three at the singles |
|---|---:|---|
| [Andrew Johnson 66636](https://complib.org/composition/66636) | 393 | `746`, `476` |
| [Michael E Ovenden 105039](https://complib.org/composition/105039) | 399 | `567`, `657` |
| [Andrew Johnson 36500](https://complib.org/composition/36500) | 414 | `567`, `657` |
| [Andrew Johnson 29013](https://complib.org/composition/29013) | 420 | `176`, `716` |
| [Philip A B Saddleton 160783](https://complib.org/composition/160783) | 420 | `763`, `673` |
| [Alexander E Holroyd 160855](https://complib.org/composition/160855) | 450 | `567`, `657` |
| [Philip A B Saddleton 29016](https://complib.org/composition/29016) | 474 | `763`, `673` |

Johnson's 393 is number 191 in the list of minimum callings, counting
from one after the heading. Start reading his letters just after
the single at change 5,035. The other single is now at six 808.

[Comparison by change number](data/two-singles-complib.tsv) ·
[Check the public rows](python/complib_singles.py)

## Why these 34 tables reduce to one

### Restoring ordinary connections

Regard each six as an undirected path of six rows, with one even
and one odd end. If the even end is `abcdefg`, the odd end is
`acbedgf`. A plain or bob connects an odd end to an even end.
A single connects like parities. Consequently one single pairs two
even ends, the other two odd ends. Removing the singles gives two
paths. Read them both from even to odd.

At each of the two singles the fronts are of the form `abcd` and
`badc`. The [back-three argument](notes/singles/singles-mod3.md) shows that the
same three bells are at the back at both singles, with two of them
interchanged. And the [count of bells in thirds](notes/overview/fifths.md#undoing-the-singles)
shows that on any of the 34 tables the two singles have the very
same pair of fronts. This step matters. A general new table need
not have that property.

Provisionally match odd to even at the two affected fronts. For each
odd end there is just one of the two even ends whose first four bells
are in the required order. The interchange of the back bells tells us
what the two provisional connections are.

| Same bell in | Provisional connection | What can be restored |
|---|---|---|
| Sevenths | P | Two plains |
| Fifths | B | Two bobs |
| Sixths | F | Exchange fifths and sevenths across sixths |

F is a bookkeeping device only. The actual peal rings two ordinary
singles. The provisional connections close the paths into one or
two circuits. For P and B these circuits are already ordinary
round blocks. The [verified minima of the 60 kinds](notes/overview/two-blocks.md#why-the-count-covers-all-34-patterns)
therefore leave only kind 6. [Fifths](notes/overview/fifths.md) fails even there.

### Why F only costs one more cut per front

At a fixed ordered front, a joint has up to three sources and three
targets. A source offers a plain to one target, a bob to another
and F to the third. The F pairs form a bijection. At a joint with
two or three visits, put one F in the matching. Interchange its target
with that of **any one** of the other sources. Neither resulting pair
is F because the only F from that source and the only F to that target
were paired together. This gives ordinary calls. The interchange
changes the number of circuits by exactly one.

If neither F is at a singleton joint, we have restored an ordinary
cover in at most four blocks. This leaves just kinds 6 and 21. The
[full census](notes/overview/two-blocks.md#why-the-count-covers-all-34-patterns)
checks all fillings of each table, including ones far from the example
that gave the table its name.

**Kind 21.** It has no full joints. In all $2^{20}$ settings there
are 1,849 with exactly four blocks. With four blocks, the two swaps
of destinations must between them touch all four, otherwise a block
stays separate. There are 9,030 ways of placing the two F connections
in these settings. In 5,160 they touch just one of the four blocks.
In 3,870 they touch two. None can give a peal.

**A singleton.** We cannot repair an F here by another cut. Instead
fix the two proposed singles and allow all possible starts consistent
with the table. Try every ordered end and its partner under `567`,
requiring the two opposite ends computed with F. Count each pair only
once. Across one representative of each of the 34 tables, there are
23,853 pairs for which both joints are nonempty and at least one is
a singleton. Of these, 5,302 have the four ends individually available
in the local choices.

In the [seventy groups](notes/overview/count-patterns.md), keep just choices that
include the stipulated ends. At every remaining singleton insist
that the source and target match legally. At an affected double,
once the two stipulated ends are removed, insist on a legal match
of the other two. Repeatedly remove a choice if another group has
no compatible choice. We can also try a choice provisionally and
remove it if that empties any list. In all 5,302 cases some list
empties. Thus this exception gives no peal. [Code](python/singles_tables.py)

## The five cases on kind 6

There are 800 compulsory starts and 80 others in ten groups of
eight. Choose one of two sets of four in each group. Take the union
of all 880 and try to place the singles. At the affected joints
all starts are compulsory. Require all the remaining ends at those
two joints to be matched with plains or bobs.

There are 100 possible placements. The 20 symmetries of the table
take them into five sets of 20. In the [check](python/count_peals.py) all
the images are constructed explicitly. We show one representative
of each. Each entry in the two middle columns gives the two rows
connected by a single. The names in the table are those of the
open 391 used on this page.

| Case | Odd ends | Even ends | Result |
|---:|---|---|---:|
| 1 | `1327465`, `3172465` | `3172564`, `1327564` | Separate 30 |
| 2 | `1234765`, `2143765` | `2143567`, `1234567` | 5,592,660 |
| 3 | `1537462`, `5173462` | `5173264`, `1537264` | Separate 30 |
| 4 | `1537462`, `5173462` | `5173642`, `1537642` | 2,267,190 |
| 5 | `1537624`, `5173624` | `5173264`, `1537264` | 2,164,092 |

Cases 1 and 3 always leave a separate 30 of five bobs. In cases 4
and 5 the singles undo to two plains. The price of the least
two-block cover on this table is [393 bobs](notes/pentagon/qsets.md#why-nine-and-why-391).
The following argument deals with case 2.

### Why 392 is the minimum in case 2

The following four connections of an ordinary cover are fixed.
Read the row before the call and the row after it.

| Six start | Before | Call | After |
|---|---|:---:|---|
| `1327456` | `1234765` | P | `2143675` |
| `1326475` | `1234657` | P | `2143567` |
| `2417356` | `2143765` | B | `1234756` |
| `2415367` | `2143576` | B | `1234567` |

Use the two singles in the table of cases. This leaves a bob from
`1234657` to `2143675` and a plain from `2143576` to `1234756`.
So two plains and two bobs give way to a plain, a bob and two
singles. **The saving is one bob.**

* With all full Q-sets plain there are ten separate 192s. Each
  has two exits, at different full Q-sets. Just one of the four
  cuts lies on any of these 192s, at six 9 from `5173426`.
  The other nine 192s therefore require at least nine fully
  bobbed Q-sets. That costs 27 bobs.
* With the cheapest choices of starts and the full Q-sets plain
  there are 360 bobs. The twenty blocks fall into two halves of
  ten. Any change at a full Q-set permutes three destinations
  within one half. Hence the number of blocks in each half stays
  even and is at least two. The only one of the four cuts in
  the half containing `1234756` is the one at `2417356`.
  At least one block of that half would be left untouched.
  We must therefore make one or more exchanges of four starts.
  Each costs six bobs.

Together the lower bound is **360 + 27 + 6 − 1 = 392**. The
[one-page example](peal-392.pdf) attains it. The checks of the
two halves and the 192s are in `lower_bound` in
[count_peals.py](python/count_peals.py).

### How the count was made

For each representative try all 1,024 choices of starts. Apart from
the affected joints every call is forced except at a full Q-set.
That leaves twenty full Q-sets in case 2, nineteen in cases 4 and 5.
Follow all the forced calls, recording which free calling position or loose
end is reached next. Discard any case with a separate forced circuit.

Try all choices of plain or bob on the remaining Q-sets. The
[enumerator](cpp/count_peals.cpp) omits settings that would immediately
close a circuit of one or two free calling positions. From the two even
ends at the singles follow both paths. They form one peal exactly
when they use every six, since the two even ends are joined by
one single and the two odd ends by the other. There is no further
multiplicity for the order or direction in which to follow them.
No nonidentity symmetry fixes the chosen placement, so each peal
is counted just once.

In case 2 each F closes one path. The other call at its joint may
be on that path or on the other one. Repairing that F by exchanging
targets gives a single circuit exactly when this other call is on
the opposite path. Omit the remaining F for an open 5,039. The
two possible repairs alter the bob count by −1 and +2 respectively.
In the 110 minimum examples the first repair works in 90 cases and
the second in none. If neither works, each repair splits its own
circuit. Restoring both therefore gives four ordinary blocks.

## Reproduce the checks

Python 3.10 or later with assertions enabled and a C++20 compiler
are sufficient for the census. First check the printed callings,
then the count on kind 6. The latter also rings the 510 callings in
the two minimum lists individually.

~~~sh
python3 -B python/peal_392.py --rows rows.tsv
python3 -B python/two_cuts.py
g++ -O3 -std=c++20 cpp/count_peals.cpp -o peals
python3 -B python/count_peals.py --solver ./peals
~~~

The 34-table test needs the original 60 examples. The checker
verifies the pinned file's SHA-256 digest.

~~~sh
curl -fsSL https://raw.githubusercontent.com/ai-named-claude/bells/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt -o kinds60.txt
python3 -B python/singles_tables.py kinds60.txt --solver ./peals
~~~

For the optional comparison obtain the numbered pages of the
[public search](https://api.complib.org/composition/search?title=5040%20Erin%20Triples&stage=7&page=1)
as `q1.json`, `q2.json` and so on, in a separate folder. In the
same folder put the public rows of the exact-title matches, for
example [66636rows.json](https://api.complib.org/composition/66636/rows).
Run `python3 -B python/complib_singles.py FOLDER`. Use `--rescan` if the
public list has changed.
