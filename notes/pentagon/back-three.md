# Ten of Philip Saddleton's groups

[Two-page note](../../pdf/back-three.pdf) · [All thirty tallies](../../data/back-three.tsv) ·
[How to get the pentagon](../../pdf/six-bobs.pdf) · [Programs and callings](../../downloads/back-three.zip)

**Count the bobs with 5 and 7 both in the back three just before the
call. Divide by three and ignore the remainder.** For the known
5,039s and Weeks's round 5,002s in the names below, that gives the
number of fully bobbed Q-sets. If there is a remainder it is just
one, the bob at the join.

| Start | Length | Bobs | With 5 and 7 | Fully bobbed Q-sets |
|---|---:|---:|---:|---:|
| `5126374` | 5,039 | 391 | 27 | 9 |
| `6314527` | 5,039 | 394 | 28 | 9 |
| `1325476` | 5,039 | 424 | 36 | 12 |
| `1234567` | 5,002 | 468 | 51 | 17 |
| `1234567` | 5,002 | 393 | 30 | 10 |

The five corners of Wren's pentagon are `1 2 6 3 4` in order. The
other two bells are 5 and 7. On renaming the starting row to
rounds, rename these bells too. In the 424-call 5,039 for instance
they become **4 and 6**. At 5,002 we start with the first calling position
at rounds. In this direction the short group is at the end.

## The odd bob in the 394

From `6314527`, the twenty-eight bobs in question have
twenty-eight **different** orders of the back three. Only `572` and
`725` are missing. Compare the rows before the calls with `3641`
in front.

| Six | Row | What comes next |
|---:|:---:|---|
| 32 | `3641257` | Bob |
| 810 | `3641572` | Plain |
| 840 | `3641725` | End of the touch |

Make all three plain and the 5,040 rows fall into a 192 with 20
bobs and a 4,848 with 373. Make all three bobs for a 180 with 10
bobs and a 4,860 with 386. The bob at 32 is the odd one out when
we undo the join to three plains. The 391-call 5,039 leaves out all
three orders. In the 393-call 5,002 each of the thirty orders occurs
**exactly once at a bob**.

## Why the rule works

[Saddleton's groups of twelve](../singles/bob-clock.md#exactly-where-the-extra-bob-is)
are usually named by the bells in fourths, sixths and sevenths at
the start of a six, taken in cyclic order. At the row before the
calling position the same three bells are in fifths, sevenths and sixths.
Thus a group can equally well be named by the **reverse** cyclic
order of the last three bells before the call. We use that order
throughout the table.

There are ten groups containing 5 and 7, two for each remaining
bell. Allow the gap at the end of a 5,039 as one of the 840
calling positions. For a given first four in order, up to three rows are
possible just before the call. The last three bells come in the
three cyclic orders. If all three calls are bobs we count one
fully bobbed Q-set.

The [row check](../../python/back_three.py) finds exactly the same 120 such rows
with 5 and 7 at the back at **both lengths**. More precisely, take
the first-four counts of the 394 at length 5,039, and Weeks's
counts and omissions at 5,002. The following facts hold throughout
these two families.

1. Each group has two fronts occurring three times, two occurring
   twice and two occurring once. This accounts for $6+4+2=12$ rows.
   All twenty full Q-sets are here.
2. At each of the 120 rows a plain followed by `3.1.3.1.3` would
   give a row certain to be used. Taking all these plains gives each
   required destination once. A front with one or two rows must
   therefore be all plain in a closed cover. With two rows,
   interchanging their destinations gives a bob and a forbidden
   link. With three rows the two legal choices are all plains or
   all bobs.

Thus in a closed cover the three bob counts in each of these ten
groups are equal to the number of its fully bobbed Q-sets.
[Opening the cover](qsets.md#the-twenty-exits) affects at most one
group. If it is one of the ten, the join replaces two plains by a
bob and a gap. This description includes a join at a full Q-set,
which we choose to undo to three plains.

**The least of the three bob counts in each group gives the number
of fully bobbed Q-sets there.** Sum those ten minima. Equivalently
divide the grand total by three and ignore any remainder.

## One 192 per group

Write U for `PBBBBPBPBPBBBBP` and ring `3.1.3.1.3` before every P or B.
U and a plain take `abcdefg` to `cdabefg`. Ringing U P U P comes
round in 192 changes. The two rows just before the plains finish
with exactly the same three bells. Here are the [twenty exits](six-bobs.md)
in pairs by their first four bells. Each row of this table comes
from one 192. The [full table](../../data/back-three.tsv) includes all five
callings above.

| Back three before the call | Fronts at the two exits | 394 | 424 | 468 | 393 |
|:---:|:---:|:---:|:---:|:---:|:---:|
| `517 175 751` | `3264 6432` | `1 1 1` | `2 2 2` | `2 2 2` | `1 1 1` |
| `527 275 752` | `3146 4631` | `1 1 1` | `1 1 1` | `2 2 2` | `1 1 1` |
| `537 375 753` | `1624 2416` | `1 1 1` | `1 1 1` | `2 2 2` | `1 1 1` |
| `547 475 754` | `2361 6123` | `1 1 1` | `1 1 1` | `2 2 2` | `1 1 1` |
| `567 675 756` | `1342 4213` | `1 1 1` | `1 1 1` | `2 2 2` | `1 1 1` |
| `571 715 157` | `3462 6234` | `1 1 1` | `2 2 2` | `1 1 1` | `1 1 1` |
| `572 725 257` | `3641 4136` | `0 0 1` | `1 1 1` | `2 2 2` | `1 1 1` |
| `573 735 357` | `1426 2614` | `1 1 1` | `1 1 1` | `1 1 1` | `1 1 1` |
| `574 745 457` | `2163 6321` | `1 1 1` | `1 1 1` | `2 2 2` | `1 1 1` |
| `576 765 657` | `1243 4312` | `1 1 1` | `1 1 1` | `1 1 1` | `1 1 1` |

In a 5,039 one 192 at most can be separate before the join. Every
other one must have a bobbed exit, with all three members of its
Q-set bobbed. In Weeks's round 5,002 all ten 192s must be opened.
Thus the least numbers of fully bobbed Q-sets are nine and ten.
At the minimum in a 5,002 there is one per group. This proves the
observation about all thirty orders for **every one of the forty
393-call 5,002s** with Weeks's counts and omissions.

## When do we know the design?

**Update.** The [twenty full Q-sets alone](twenty-fronts.md) suffice
for a 5,039. Requiring the other twenty fronts as well gives the
shorter independent calculation below.

Here is a converse **allowing an unknown design** at 5,039. Take a
true bobs-only 5,039 encompassing all the rows, starting at a six
boundary. Try any five bells round a pentagon. Count the rows just
before each plain or bob, including the final row as well.

Look at an order of four corners. Of these, two are near neighbours
of the missing corner and the other two are farther away. Write N
for near, F for far. If the missing corner is 2 on `1 2 6 3 4`, N
means 1 or 6 and F means 3 or 4.

* For **each** order F N F N, require three occurrences. These
  are twenty Q-sets. There is no condition on which are bobbed.
* For **each** order N F N F, require at least two occurrences.
  These are the same fronts after swapping places 1 and 2, 3 and 4.

For instance `3146` must be there three times and `1364` at least
twice. **These forty requirements force all 840 first-four
counts** by exhaustive computation. The 5,039 belongs to the
[97,374,548 already counted](qsets.md). In particular the second
set of twenty orders occurs exactly twice each. F N N F occurs once
per order and the other three patterns never occur. A single round
5,040 could not meet the forty requirements, since leaving out its
last change would give such a 5,039.

### Checking the converse

Rename so that the rows before calling positions are even. The names of
the two remaining bells can be assigned in either order to obtain
this parity. The 840 calling positions have distinct ordered back fours.
The [weight argument](qsets.md#the-twenty-exits) shows that even
at the gap the usual front must be respected.

Treat the 2,520 even rows as possible rows before the calls. At
`abcdefg` a plain and five more changes give `bdafcge`. A bob and
five give `bdaecfg`. Group the three sources with front `abcd`
and the three destinations beginning `bda` with `c` in fifths.
Their selected subsets must have equal size. Each source can reach
two destinations. Across all groups permit at most one singleton
source paired with its unreachable destination, allowing the gap.

Each of the twenty triples fixes three sources and three
destinations. These give 120 distinct rows. Exclude all other rows
with the same back fours. At each of the twenty doubles just one
side is down to two possibilities. Both are required. This fixes
another forty rows. For example, of the sources with front `1463`,
`1463257` has been eliminated, leaving `1463572` and `1463725`.

Keep each remaining local subset consistent with the choices already
made. Propagate any bit on which all surviving choices agree. If the
gap is compulsory at one group, disallow it at every other. Branch
both ways on unresolved bits. A branch ends on a contradiction or
when every count is forced to agree with the table from the 394.
The [search](../../cpp/forty_fronts.cpp) takes 32,701 nodes and 19,573,976
trials. It finds no other table. There is no test of connectivity
in this search. The callings within the resulting table are
[counted separately](qsets.md#the-small-calculation-on-the-starts).

## A test with successive bobs

With the same names as above, take every **BB** and write down the
bells in sixths and sevenths immediately before the first of the two
bobs. In the two families the list contains **all thirty ordered
pairs on bells 1 to 6 and none with 7**. The 7th is therefore
recognisable without knowing the pentagon.

Here is why 7 cannot occur. Three successive pre-call rows at a
double bob take the form

~~~text
abcdefg      bdaecfg      debcafg
~~~

If `f` is 7 the [five pairings](sixth-place.md) at the first
and third rows are `ac bd eg` and `bd ce ag`. They are different
and share `bd`, impossible in that collection. If `g` is 7, read
the internal changes backwards and use the pairings at the other
end of the six. They are `ab ce df` and `de ab cf`, sharing `ab`.
At 5,002 the pre-call rows with 7 in sevenths are a subset of those
in the longer family. The last calling position before the short finish is
forced plain, so no double bob is lost across the short group.

Conversely there are forty runs of four bobs in the twenty Us
before the join. Each keeps its ordered pair at the back, giving
three BBs. The list of forty pairs contains every ordered pair
on 1 to 6 once, and those containing 5 twice. At most one of
the 300 internal calls of the Us is altered by the join. Even
deleting one letter of a run of four leaves two consecutive bobs
on one side of the cut. All thirty pairs still occur.

## Checking the figures

Use Python 3.10 or later. No extra Python modules are needed.
The [first program](../../python/back_three.py) reads the five callings and
checks the table. It uses the intersection and union of all 1,024
sets of starts for the 5,039 and the row constraints for Weeks's
counts and omissions. For the open family, the check on the cuts
of the Us is in [check_394.py](../../python/check_394.py).

~~~sh
python3 -B python/back_three.py
python3 -B python/check_394.py
~~~

The converse also uses a C++20 compiler. Keep assertions enabled.

~~~sh
g++ -std=c++20 -O3 cpp/forty_fronts.cpp -o forty
python3 -B python/forty_fronts.py ./forty
~~~
