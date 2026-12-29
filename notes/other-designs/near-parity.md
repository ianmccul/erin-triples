# A joint parity test for improving the 5,002

For a true round 5,002 put the [four-change short group](near-extent.md)
first, starting at rounds. Include its start when counting the first
four bells of each of the 834 groups. Let $n_q$ be the number with
first four bells $q$. These joint counts may be 0, 1, 2 or 3.

Compare the [Weeks calling](../overview/weeks-5002.md) in this convention with
any of the 8,301 labelled vectors of counts of the known 5,040
covers. Wherever their counts have the **same parity**, keep just
that parity. At all other joints allow any count. Thus agreement
between zero and two allows either zero or two. Change the starting
rows, omissions and calls freely subject to these conditions.

**Result.** In every one of the 8,301 comparisons the only counts
and omissions capable of giving a single round 5,002 are Weeks's
own. Hence **393 bobs is still the minimum under this test**.
Reading the entire block backwards gives the corresponding result
with the other direction of Weeks's calling.

This differs from the [test of nearby starts](near-families.md).
Here there is no condition on how many starting rows agree with
either example. The general minimum is still open.

## The extra case

One other set of counts and omissions does give a collection of
round blocks or, equivalently, a path through the short group together
with separate circuits. It has 234 zero counts, 378 ones and 228 twos.
Its parity differs from Weeks's at **444 joints**. It arises for a
single comparison with kind 11. The missing suffixes are

~~~text
1542 2754 3142 5647 6342 7264
~~~

Every choice of starts and calls at these counts has the following
30-change circuit of five consecutive bobs.

~~~text
1234756  →  3172456  →  7341256  →  4723156  →  2417356  →  1234756
~~~

In fact 19 circuits are forced. To check this put the three possible
even starts at each whole suffix and just one at the short group.
List every set of matches at each joint with the count specified.
Remove impossible choices and require every start present in all
remaining choices. Repeat both at suffixes and at joints. This
leaves 959 possible starts, 709 compulsory ones and 544 fixed
transitions. Following the latter gives the 19 circuits.

## Why only 140,483 tests are needed

Use the [front cubes](../starts/joint-parity.md). For a cyclic front triple
there are twelve edges $(e,d)$ on the four other bells, with $e\ne d$.
The three rotations of the front triple are the colours. Each colour
occurs at an outgoing corner $e$ and an incoming corner $d$ once for
each edge carrying that colour. The resulting counts are joint counts.
A normal cube imposes eleven binary equations.

* At each of the eight corners the three counts add to three.
* For each of the three colours the total over the incoming corners
  is the total over the outgoing ones.

An omitted suffix removes an edge, toggling the right side of the
two corner equations. For the short group the incoming start is
`1234567`. Its plain and bob are the ordinary successors of `3124567`.
These are two colours at the same edge of the same cube. Toggle the
two corresponding colour equations. This correction stays the same
throughout the test.

Write $A$ for the resulting $770\times840$ binary matrix and $b_M$
for the right side for omission list $M$. Let $p$ be Weeks's vector of
parities and $M_0$ his list. For the chosen 5,040 vector let $D$ be
the indices where its parity differs from $p$. Eliminate columns in
$D$ to find all $z$ satisfying

$$
                 Az=b_M+b_{M_0},\qquad z_q=0\quad(q\notin D).
$$

Use $p+z$ as the new parity vector. The homogeneous dimension varies
from zero to fourteen. For each of the 184 omission lists eliminate
duplicate parity vectors before the integer checks.

| Step | Count |
| --- | ---: |
| Comparisons times lists | 1,527,384 |
| Consistent systems | 11,729 |
| Parity vectors with multiplicity | 247,408 |
| Distinct pairs of list and vector | 140,483 |
| Of these with Weeks's list | 76,828 |
| Different lists reaching the integer check | 22 |
| Pairs admitting matches | 2 |

## The integer checks

The [common solver](../../cpp/parity_domains.hpp) tries every colouring of a
front cube, classifying by the parity at its 24 slots. For the cubes
with omissions insert a dummy edge of colour zero at each missing
position. Give the short group its incoming colour at both ends.
That tells us which ordinary list of colourings to use. Restrict the
colours at all these special edges, then delete the dummy edges and
change the outgoing colour of the short group. Recalculate the actual
counts and check all 24 parities.

At each joint the source and target slots must give the same integer
count. If it is one, they must avoid the forbidden pair. At all
other counts an allowed match exists. The solver propagates these
conditions, branches on counts if necessary, then on forbidden
singleton pairs. In particular it checks the **integer** counts on
the parity vector of Weeks, excluding only his own vector of integer
counts. With 162,199 search nodes the only further answer is the
case above. Checking its parity a second time with those counts
excluded closes that branch in one node. The Python checker verifies
a witness at the exceptional counts and the 19 forced circuits
independently. At Weeks's counts the [minimum calculation](../overview/weeks-5002.md#precisely-what-is-minimal)
allows every possible setting.

## Reproduction

Use Python 3.10 or later and the [pinned data](../block-parity/local-sign.md#reproduce).
Keep assertions enabled. The Python script checks the right side from
the actual rows of Weeks's composition. It constructs the parity vectors
and passes them to [the C++ checker](../../cpp/near_parity.cpp) via a temporary file.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/near_parity.cpp -o /tmp/erin-punctured
python3 -B python/near_parity.py "$data" /tmp/erin-punctured
python3 -B python/check_393.py
~~~
