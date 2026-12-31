# Sixty circles give all the eights

[One-page construction](../../pdf/sixty-circles.pdf) · [Check the correspondence](../../python/pairing_circles.py) · [Why eight matters](eight-pairings.md)

Sit six bells round a table. There are **60 different circles**,
ignoring where we start and which way round we go. With Wren's
five fixed, these give exactly the **60 possible sets of eight
pairings** in the earlier calculation that single out those five.
The other five choices of system give another 300 sets.

This is a correspondence between drawings. Which sets, if any,
can actually be rung in an extent of Erin Triples remains open.

## How to do it

Use Wren's five pairings, or any system of five that between them
use each pair of bells once.

~~~
12 35 46     13 26 45     14 23 56     15 24 36     16 25 34
~~~

Take alternate edges of the circle. This splits it into two
pairings, say `P` and `Q`. How many of these are in the five?

| In the five | How to select the eight | Example circle | Type |
|:---:|---|:---:|:---:|
| One, say `P` | Take the five. Add the three other pairings outside the five that share no pair with `P`, leaving out `Q`. | `154236` | A |
| Both | Take the five. Add the three pairings which use a pair from `P` and a pair from `Q`. | `125346` | B |
| Neither | Cross out the five and both `P` and `Q`. Take the remaining eight. | `153426` | C |

Draw just the pairs occurring **once** in the eight different
pairings. In A and C you get back your circle. In B join the
alternate seats instead. You get two triangles. The examples give
exactly [the three sets pictured earlier](eight-pairings.md#the-three-possibilities).

For example, in `125346` the alternate edges give `12 35 46` and
`16 25 34`. To go with `12` the only disjoint pair in the other
three is `34`. This gives `12 34 56`. Doing the same for `35`
and `46` gives `16 24 35` and `13 25 46`. The pairs occurring
once are the sides of `145` and `236`.

## Why this gives every set just once

Every pair of bells occurs in three of the fifteen possible
pairings. One of them belongs to the five. Call the other ten
pairings outsiders.

**One in the five.** The four outsiders disjoint from `P`
partition the twelve pairs outside `P`. To see this, take any
such pair `ab`. Of the three pairings containing it, one belongs
to the five. One uses the unique pair of `P` clear of `a` and `b`.
Only the third is an outsider disjoint from `P`. Leaving out `Q`
therefore leaves exactly `P` and `Q` occurring once.

**Both in the five.** Each edge of `P` can be combined with just
one edge of `Q`. The third pair joins opposite seats. The three
added pairings therefore use all six sides and all three diameters,
once each. The pairs left single form the two triangles. The
only two of the five with no triangle side are `P` and `Q`. A pairing
uses either two triangle sides or none. There are six sides,
so exactly three of the five use any.

**Neither in the five.** Each pair occurs twice among the ten
outsiders. Removing `P` and `Q` leaves just the six sides of
the circle occurring once.

Thus in each case we can recover the circle. By the
[uniqueness of the system](eight-pairings.md#the-three-possibilities)
we can also recover the five from the eight, even if we were not
told which five we started with. We have produced `6 × 60 = 360`
different sets. The direct count gives just 360 sets with every
pair occurring once or twice.

## Why five counts tell you the circle

[Claude mentioned a six-person seating problem](https://github.com/ianmccul/erin-triples/issues/3#issuecomment-8245753734).
Colour the pairs of bells by the five pairings of the system. Keep
only the **five counts** of colours among the six edges, remembering
which count belongs to which colour. This determines the circle.
It even works if we allow two triangles in place of a circle.

To see why, name each outsider by the **two colours it misses**.
It uses three distinct colours, since two pairs of the same colour
would force the third. Each name belongs to exactly one outsider.
Indeed two specified colours make a circle. Off that circle we
have the two triangles and the three diameters. A pairing there
uses all three diameters or one diameter and a side from each
triangle. These are four possibilities. Three belong to the five,
leaving just one outsider.

Two outsiders are disjoint exactly when their names have a colour
in common. For each missed colour its four outsiders partition the
twelve remaining pairs, as in A. This accounts for six disjoint
outsiders for each outsider, three for each of its two missed
colours. There can be no more. Eight pairings are disjoint from
any given pairing, since six others share one of its three pairs.
For an outsider, two of those eight are in the five.

| Counts in decreasing order | How to recover the drawing, keeping the colour names | Number |
|---|---|---:|
| 3, 3, 0, 0, 0 | Use the two colours scoring three. | 10 |
| 3, 1, 1, 1, 0 | Use the colour scoring three and the outsider named by the three and the zero. | 20 |
| 2, 2, 1, 1, 0 | Name each outsider by the zero and one of the two ones. Use those two outsiders. | 30 |
| 2, 2, 2, 0, 0 | Make a circle of the two zero colours. Join alternate seats to get the triangles. | 10 |

The first three lines account for the 60 circles. In the last
line the two zero colours go entirely between the triangles, so
the alternating seats necessarily recover them. This gives all
70 ways of drawing two edges at each bell without repeating an edge.

## If only the six single pairs are known

Every circle occurs as the single pairs of **five** sets of
eight, two of type A and three of type C. Every pair of triangles
occurs in **six** sets of type B.

In fact there is exactly one system containing both alternating
pairings of a given circle. The remaining three pairings must each
use one diameter, since taking all three diameters together would
leave just the two triangles. That gives a unique completion.
Each pairing belongs to two systems, so two further systems contain
one of the alternating pairings and three contain neither. For two
triangles each system gives one answer by the last line of the table.

The [checker](../../python/pairing_circles.py) compares these
constructions with all choices of eight of the fifteen pairings.
Run `python3 -B python/pairing_circles.py` from the repository root.
