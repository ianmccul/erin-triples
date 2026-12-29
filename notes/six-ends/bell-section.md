# When one bell never occurs third or fourth at an even joint

Let $w_b$ be the number of even joint counts at names with bell $b$
third or fourth. The [gap theorem](bell-gap.md) leaves the possibility
$w_b=0$. Some covers have this property. The [two-bell test](../starts/mixing-parities.md#a-restriction-on-every-cover)
shows that at most one bell can have it. We may call that bell the
treble.

**Theorem by exhaustive search.** If $w_1=0$, every cover needs
**at least 20 separate round blocks**. If the number of blocks is
odd, at least **39** are needed. Both bounds are attained.

There are exactly **819 labelled vectors** of all 840 joint counts
in this case. They come from 23 of the 34 known patterns. On the
480 names containing the treble, just 403 tables pass the internal
tests below. They form ten orbits. A completion search allowing
arbitrary new starts, joint counts and calls excludes any further
answers.

## Why 403 tables suffice on one side

A front cube collects the twelve sixes with the same cyclic order
of the three front bells. Its edges are indexed by ordered pairs of
different outside letters in fifths and fourths. The rotation of the
front three gives an edge one of three colours. The counts of these
colours at the eight corners are the incoming and outgoing joint
counts. See [the cube description](../block-parity/cube-parity.md#comparing-two-covers).

Split the cubes into 30 containing the treble and 40 without. Of the
840 joint names, 240 are internal to the first side, 240 go between
the two sides and 360 are internal to the second side.
The hypothesis makes every crossing count odd. At the corner on
the side without the treble the three counts are all crossings and
sum to three. Thus all crossing counts are **one**.

Each of the 30 cubes has eight
crossing slots, one at each corner. Each of the 40 has six,
three each at two corners.

With these counts set to one, allow changes to the all-ones
parity vector only at the 240 internal joints of the first side.
The corner sums and colour totals give 15 free binary coordinates.
This is the whole space on the first side. Any solution there
extends to a solution of the linear equations alone by setting
all counts on the second side to one.

For each of the 32,768 possible parity vectors on the first side
use all colourings of each of its 30 cubes. Require equal integer
counts at each internal joint and a permitted pair if the count is
one. At a crossing require one, deferring the test of its partner.
This leaves 317 parity vectors. To list the integer tables as well,
branch on a slot wherever both counts are still possible. At each
fixed table, one legal filling suffices as a witness. Reconstructing
the full set of fillings later allows all the choices again.

The result is 403 distinct tables on the 480 names. When storing
a table it is enough to give the 360 outgoing entries on the 30
cubes. Together these contain all internal entries and one half of
the crossings. The other half are all one. Use even relabelling and
odd relabelling with reversal, in both cases fixing the treble.
The 720 actions give the following orbits. Cases are numbered in
lexicographic order of their least outgoing table.

| Case | Tables in orbit | Even internal entries | Known completions per table | Search for further counts |
| ---: | ---: | ---: | ---: | --- |
| 0 | 6 | 240 | 54 | None |
| 1 | 60 | 192 | 1 | None |
| 2 | 120 | 144 | 0 | None |
| 3 | 6 | 240 | 0 | None |
| 4 | 120 | 96 | 0 | None |
| 5 | 15 | 96 | 0 | None |
| 6 | 15 | 96 | 20 | None |
| 7 | 30 | 48 | 0 | None |
| 8 | 30 | 96 | 0 | None |
| 9 | 1 | 0 | 135 | None |

The first four columns use the front calculation and the reference
vectors. The last column requires the completion search. For example,
the calculation for case 9 covers **every** choice of odd counts on
the 480 names. At every corner in the first 30 cubes there are three
odd counts adding to three, so the entries must all be one. There
is no constraint on the other 360 counts beyond the rules of Erin.

## How to check completions

For a fixed table form the following 710 finite lists of choices.
All local matchings are described in [the sign note](../block-parity/local-sign.md#the-short-proof-of-locality).

| Number | Choice |
| ---: | --- |
| 30 | A filling of one front cube with the prescribed counts |
| 80 | One of six permutations at a crossing corner on the second side |
| 240 | A rotation of the front three at one remaining six |
| 360 | One of 17 allowed subsets of starts at a remaining joint |

The first three lines select exactly one start at each suffix.
The second line is possible because the three sixes at that corner
must use each colour once. Its sixes have the treble in fourths
or fifths. Those in the third line have it in sixths or sevenths.

Each remaining joint must agree on its six membership bits with the
choices on the first three lines. Require both implications for each
bit. For a prescribed singleton, internal or crossing, forbid the
simultaneous presence of a start and its forbidden target. All of
these constraints forbid a subset of choices at one list together
with a subset at a second list. They are sufficient because doubles
and full joints always have legal matchings.

Whenever every surviving choice in one list implies a deletion in a
second list, carry it out. A trial fixes a choice and propagates its
consequences. Failed trials exclude that choice. A deletion made in
every trial on a list is compulsory. Otherwise branch on all remaining
choices of an undecided list. One can ignore a front list when every
remaining choice is compatible with all surviving neighbours.

A branch can stop as known once **all 360 remaining counts** have
unique values and these agree with one of the reference completions
of this very table. This step never presumes the counts determine
the starts or that a cover exists in the branch. Existence for the
known counts follows separately from the examples.

### Reducing the repeated work

* In cases 5, 7 and 9, assign all front lists first and project their
  consequences to the 80 crossing lists. This leaves 552, 4,100 and
  61,440 assignments. Their orbits under the table stabilizer number
  17, 221 and 114. In case 9 the 114 representatives give just two
  distinct collections of remaining crossing choices. The impact of
  the assigned front lists on every later choice is completely
  determined by those restrictions.
* In case 6, assign only the six front lists of size twelve. Of the
  4,384 assignments surviving propagation, 4,096 leave $2^{24}$
  choices in the Cartesian product of the 30 front lists. Take the
  union separately in each list across those 4,096 assignments and
  search the resulting larger product of size $2^{36}$. Keep all
  original constraints. The group of 48 symmetries preserves that
  product. One orbit of 16 crossing lists now admits at most two
  choices per list. To check this, try the other four choices
  together for each list and propagate to a contradiction. The
  $2^{16}=65{,}536$ binary assignments form **1,516 orbits**.
  Search one representative of each. Group the remaining 288 front
  assignments into 16 orbits under the same stabilizer.
* In case 3, order the pairs of choices at two specified crossing
  corners. For each possible pair forbid every image of any earlier
  pair under the stabilizer. For any solution consider the earliest
  pair attained among all its images. A solution exhibiting that pair
  survives these exclusions. Recognition of the reference counts is
  invariant under the stabilizer.

The split at depth 8 for case 0 produced 493 subproblems and
4,362,972 further search nodes, including 54 recognitions. At depth
9 the 36 inputs for case 3 produced 78,330 subproblems. All
72,901,944 further nodes were checked without finding any completion.
For case 6 the 1,516 plus 16 roots took 312,588 initial nodes to
split at depth 6. The 125,432 subproblems took a further 32,698,098
nodes with 23 recognitions and no new counts. A given known vector
can be recognized in more than one branch.

## From the 819 vectors to a sharp bound

Multiply the second and fourth columns of the table and add.
The answer is $6\cdot54+60+15\cdot20+135=819$. The
[fixed-count census](../overview/two-blocks.md#why-the-count-covers-all-34-patterns)
proves that the starts with those 23 patterns are exhausted by
35 of the 60 kinds. In each kind the independent switches preserve
block parity. The [minimum calculation](../overview/exact-parts.md#checking-all-60-minima)
gives 20 in kinds 23 and 24 and more in the remaining 33 kinds.
The smallest odd minimum is 39 in kind 56.

There is another sharp bound here. The 23 patterns have **at least
144 even counts** among the 840 joints. To check it, count all zeros
and twos in each pattern. The minimum is attained by kind 15, with
bell weights $0,48,48,48,48,48,48$. The other 34 kinds with a zero
weight have at least 192 even counts.

For a specified bell, including all labellings, the exact totals are

| Block parity | Start sets | Choices including calls |
| --- | ---: | ---: |
| Even | 4,084,541,615,616 | 7,427,925,827,570,153,362,440,961,536 |
| Odd | 9,338,880 | 38,252,052,480 |

In detail, a kind with $e$ independent exchanges, $q$ complete
Q-sets and stabilizer order $h$ of its union of possible starts
accounts for $(5040/h)2^e$ labelled sets. Its calls multiply that
by $2^q$. The exceptional bell is unique, and relabelling acts
transitively on the bells. Divide the totals by seven for the table.
The [census checker](../../python/two_blocks.py) verifies the counts, parities
and minima.

Consequently in **any cover with fewer than 20 blocks**, including
a hypothetical peal, every bell has $w_b>0$. The [positive gap](bell-gap.md)
then gives $w_b\ge30$ for every bell. Summing and using the evenness
of the number of even counts gives at least 106 such joints. The
144 bound above extends the 106 conclusion to covers of any size.

## Reproduction

Use the [pinned examples](../block-parity/local-sign.md#reproduce), Python 3.10
or later and C++20 with assertions. The first command in Python
includes the calculation of the 403 tables. The remaining searches
are much longer. The `--emit` option writes the split inputs for
separate workers.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/parity_search.cpp -o /tmp/erin-front
g++ -std=c++20 -O3 -march=native cpp/bell_search.cpp -o /tmp/erin-bell
python3 -B python/bell_section.py "$data" /tmp/erin-front /tmp/erin-bell --cases 1 2 4 5 7 8 9
python3 -B python/bell_section.py "$data" /tmp/erin-front /tmp/erin-bell --cases 0 3 6 --jobs 4
python3 -B python/two_blocks.py "$data" --census
~~~

[The driver](../../python/bell_section.py) verifies a filling of every table,
computes its stabilizer and constructs the completion problems.
[The first solver](../../cpp/parity_search.cpp) uses the
[common colouring tables](../../cpp/parity_domains.hpp). The
[completion solver](../../cpp/bell_search.cpp) uses the 710 lists directly.
