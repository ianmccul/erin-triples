# One bell and the 1,260 rectangle tests

Write down the [rectangle parities](orbit-rectangles.md) of a cover.
Then choose **one bell in any one place** and keep the 120 selected
six starts on which it is in that place.

**These data determine all 840 starts of any odd cover.** For
arbitrary covers the only exceptions are the [kind 2 and kind 3
pairs](orbit-classes.md#how-to-find-the-partner). Even those can
occur only when the chosen place is the lead, fourths or fifths.

This is a finite calculation on two unrestricted covers. The result
with the [whole orbit class](../block-parity/same-place.md) known is used only after
handling the extra fourteen binary directions lost in passing to
rectangles. As there, different choices of calls can remain at
complete Q-sets.

## Differences of the two lists

Relabel so that the specified bell is the treble. Let $z$ be the
symmetric difference of the two starting sets. Impose zero sum
modulo two on every rectangle, on both sides of each joint taken
together and on each suffix. Set $z_r=0$ whenever the treble is
in the specified place. The dimensions by elimination are

| Treble fixed | No place | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Rectangles | 211 | 50 | 13 | 13 | 50 | 50 | 18 | 18 |
| Whole orbits | 197 | 45 | 4 | 4 | 41 | 41 | 4 | 4 |

Reversal with an odd relabelling fixing the treble exchanges 2
and 3, 4 and 5, and 6 and 7. It preserves the rectangle tests as
a set. We need four cases.

At every suffix either no row changes or exactly two do. In the
second case the third row is absent from **both** covers. This
gives a quick necessary test on individual joints. Given the six
change bits at the joint and the flags saying which of their
suffixes change, try the 17 possible joint selections for the
first cover. Forbid the absent third rows and require toggling
the difference to give another of the 17 selections.

## Reducing the larger spaces

**Treble leading.** Project the 50-dimensional space to the 360
rows with the treble second. These bits also give the changes in
thirds on those same suffixes. The projection has rank 45. The
[1,440 restrictions at the front](../block-parity/same-place.md#when-the-leaders-agree)
leave 370 projected possibilities. Each has $2^5$ lifts, giving
11,840 candidates. Precisely 370 are sums of whole orbits.

**Treble fourth.** Project to the 360 rows with the treble leading.
There are ten independent bits. The $2^{10}$ possibilities have
22 orbits under even relabellings fixing the treble. Omit the
zero case, already treated under leading. Omit the all-ones case
too, since each cover has only 120 treble-leading starts.

For each of the remaining 20 representatives choose one lift
$v$. The freedom left is the 40-dimensional space for agreement
both in the lead and in fourths. Elimination shows that it vanishes
also in fifths and is determined by its projection to the 360
rows with the treble second. The change at each corresponding
row with the treble third is the same as at the second-place row
**in the residual space**, with the contribution of $v$ still
to add.

At any joint whose target prefix contains the treble, the treble
is in the first five places on all six rows. The difference on
the entire suffix of each row is therefore known from $v$ and at
most one of the 360 variables. Evaluate the local test above for
each assignment of these at most six variables, forbidding each
failure by one clause. Include the linear dependencies on the 360
bits. Nineteen projections now have no solutions. The remaining
one, of weight 180 and orbit size six, gives 40 solutions.

## Testing the two covers

For seconds and sixths simply take every nonzero vector in the
corresponding space. At all places skip the sums of whole orbits,
recognized by the six-corner tests in the
[rectangle calculation](orbit-rectangles.md#the-missing-fourteen-bits).
The remaining searches have the following sizes.

| Place | Candidates outside the whole orbit span | Queries after relabelling |
| --- | ---: | ---: |
| 1 | 11,470 | 94 |
| 2 | 8,176 | 56 |
| 4 | 240 | 40 |
| 6 | 262,128 | 894 |

At a fixed difference $z$ use the [simultaneous cover test](../block-parity/same-place.md#testing-both-covers-at-once)
on $X$ and $X+z$ with the actual selection constraints on suffixes
and joints. One can alternatively impose independent arc choices
for each. Swap the covers if necessary to put one specified row
of $z$ in the first. Every query fails. Thus any surviving difference
is a sum of whole orbits, where [the earlier theorem](../block-parity/same-place.md)
gives the exceptions stated above.

## Reproduction

Use [rectangle_places.py](../../python/rectangle_places.py) with Python 3.10+
and `python-sat==1.9.dev27`, keeping assertions enabled. Only the
earlier whole-orbit step needs the [pinned data](../../README.md#reproduction).

~~~sh
python3 -B python/orbit_rectangles.py
python3 -B python/same_place.py "$data"
python3 -B python/rectangle_places.py
python3 -B python/rectangle_places.py --arcs --solver g42
~~~
