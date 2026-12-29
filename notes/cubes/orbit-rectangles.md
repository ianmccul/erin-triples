# The 1,260 rectangles

Use four potential six starts at a time. The first test is

~~~text
1234567     4627153
4523167     1274653
~~~

Make every even relabelling. There are 1,260 different sets of
four. For each set write down one bit, the parity of the number
of its rows used as six starts.

**Theorem by finite computation.** If all 1,260 bits are zero in
a cover, the ringing must split into **60 plain courses and 84
blocks of five bobs**. There is exactly one such design up to
even relabelling. It has 126 labelled images. This calculation
uses no catalogue of covers.

In particular a peal must have some rectangles with **one or
three** selected starts. There must be an even number of such
rectangles, since every possible start belongs to two of them.

There is a connection with [the order of comparison flips](../exact-parts/comparison-order.md#overlapping-pairs).
Suppose two covers give the same list of bits. Then the two
covers give the same parity for the number of starts with any given
three bells in places **1, 3 and 4**. Call these 35 parities $h_T$.
If they all vanish, the covers have the same block parity too.
In general [the rule below](#comparing-two-signs) gives the exact
correction to the sign. A [separate calculation](rectangle-places.md)
shows how to distinguish the starts using one additional list of
120 rows.

## Where the rectangles come from

Let $P$ and $B$ take an even start to the next start under a plain
or a bob. Make a bipartite graph with a vertex for each of the 360
plain courses and for each of the 504 bob orbits. Each of the 2,520
even rows is an edge between the two orbits containing it.
The graph is simple and connected.

The rectangles are precisely its four-cycles. Reading the example
clockwise, take five plains, two bobs, five plains and two bobs to
return. To check completeness, for each pair of plain courses
choose two distinct bob orbits that meet both. This gives exactly
the indicated orbit of rectangles.

Let $X_r$ be the selection bit at $r$. Work first over the field
of two elements. Call $X$ balanced if at each of the 840 joints
the two sides have equal sum modulo two. This is a six-edge
condition. Put $D=P^{-1}B$, so a joint consists of the sources
$r,Dr,D^2r$ and their three plain targets. We have yet to impose
either a matching or one start per suffix.

Let $O$ be the [space of sums of whole orbits](orbit-classes.md#excluding-further-starts).
Equivalently, give a bit to each vertex and write the sum of its two
endpoint bits on each edge. Its dimension is $360+504-1=863$.
All sums of this form vanish on the rectangles and satisfy balance.

## The missing fourteen bits

For a triple $T$ of bell names define a vector $Z_T$ by
$$
 Z_T(r)=[T\text{ occupies }236]+[T\text{ occupies }237].
$$
Within a specified set of places the order is immaterial. These
vectors are balanced and vanish on all rectangles. For a short
check, take the six rows of the joint through rounds, or the four
rows at the top of this page. List the two triples in each row.
Every triple occurs evenly. Relabel.

**Every balanced vector vanishing on rectangles belongs to**
$$
                   O+\langle Z_T:T\subset\{1,\ldots,7\},\ |T|=3\rangle.
$$

Here are the rank calculations and a way to read the extra bits.
The 1,260 rectangle tests have rank 1,259. Including the joints
raises it to 1,643. This leaves $2520-1643=877$ dimensions,
fourteen more than the whole orbits supply.

Take four plains then a bob, three times. The six corners are

~~~text
1234567   6745231   4627531   3175624   7361524   2415367
~~~

A whole-orbit sum vanishes on these six edges. For $Z_T$ the
answer is one precisely when $T$ contains one member from each of
the pairs $13,24,67$. For instance $124$ misses the last pair,
whereas $126$ meets all three. The relabelled tests give all
105 matchings of three disjoint pairs. Form the binary matrix
$M$ with these 105 rows and 35 columns, entering a one for each
such transversal. It has rank fourteen. This accounts for every
remaining dimension and proves the assertion.

Thus for two balanced vectors with identical rectangle lists,
sum their difference on the six corners of each of these tests.
This gives $M e$ where
$$
                      X+Y=\sum_T e_T Z_T\pmod O .
$$
Solve for any $e$. Only fourteen independent tests and fourteen
independent columns are needed.

## Comparing two signs

Use $q(X)$ for the [quadratic sign](../six-ends/boundary.md#forgetting-whole-orbits)
on the marks $U_X(r)=X_r+X_{Pr}$. On a cover it gives the parity
of the number of blocks. Write $\omega(X,Y)=q(X+Y)+q(X)+q(Y)$.

There is a useful direct rule for this pairing. Split $X_r=p_r+b_r$
into plain and bob contributions with
$X_{Pr}=p_r+b_{D^{-1}r}$. This is possible over the binary field
by balance, choosing $b$ successively round each joint. Then
$$
 \omega(X,Y)=\sum_r p_r U_Y(r)=\sum_r(p_r+p_{P^{-1}r})Y_r .
$$
For an actual cover use the actual plain and bob arcs. The coefficient
of $Y_r$ records whether the two calls either side of $r$ differ.

To see the formula, list all rows first in plain-course order and
separately in joint order. In the polar form of the shuffle and
half-weight terms, the coefficient at $U_Y(r)$ is $U_X(r)$ plus
the two sums of $U_X$ before $r$ in these orders. The first sum
telescopes to $X_r$ up to a constant per course. Since
$U_X(r)=b_r+b_{D^{-1}r}$, the second telescopes to $b_{D^{-1}r}$
up to a constant per joint. Both constants drop out on pairing with
$U_Y$. What remains is $X_{Pr}+b_{D^{-1}r}=p_r$.

For $Z_T$ take $p_r$ to indicate $T$ in $156$ or $236$. Its
coefficient in the second sum is therefore the indicator of
$$
                          147,\quad 156,\quad 236,\quad 237.
$$
Call the parity of this count on $X$ the bit $d_T(X)$. For any
two triples $\omega(Z_T,Z_{T'})=0$. Indeed each combination of
two specified place sets occurs evenly. For intersection size
$i$ the count, when possible, is
$i!(3-i)!^2(1+i)!/2$, always even. Also $q(Z_T)=0$. The values
are equal by relabelling, and all 35 vectors sum to zero since
each row occurs twice. As $q$ vanishes on $O$ and $O$ pairs to
zero, it vanishes on the entire 877-dimensional space above.
This already proves even block parity when all rectangles vanish.

On a full cover $d_T(X)=h_T(X)$. The checker subtracts the
indicator of $134$ from the displayed four indicators and reduces
it against the 840 binary joint and 840 binary suffix equations.
The remainder is zero. The all-ones vector checks the affine
constant since every suffix has three possible starts. In particular
this very same quantity gives the time-order parity for flips of
two comparisons sharing one bell.

All the $d_T$ vanish on $O$ and all the $Z_{T'}$, so they are
fixed by the rectangles. The promised comparison is
$$
              \boxed{\quad q(X)+q(Y)=\sum_T e_T h_T(X)\quad}
$$
for two covers with the same rectangle list. Any expression $e$
as above gives the same answer by bilinearity.

The 35-bit vectors are in the row space of $M$, since any relation
among its columns gives a sum of $Z_T$ in $O$. Even on the binary
joint and suffix equations alone their rank is fourteen. The
possible weights in this linear space are as follows.

| Ones | 0 | 8 | 12 | 14 | 16 | 18 | 20 | 22 | 24 | 28 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vectors | 1 | 105 | 630 | 2,640 | 4,235 | 3,360 | 3,388 | 1,680 | 315 | 30 |

At weight eight the triples are the eight transversals of one
matching. At weight 28 the seven omitted triples form a Fano plane.
The table is an upper list. A vector in it need not occur in a cover.

## Signed rectangles

If instead we keep the alternating **integer** sum round each
rectangle, no extra bits are needed. For any two integer-balanced
selections with the same signed answers, their difference is an
integer sum of whole orbits. In particular the signs agree.

Here is also a check that finds exactly what happens at powers of
two. Let $A$ have rows the 1,260 alternating sums followed by the
840 signed joint balances. The rank modulo two is 1,643. Choose
fourteen independent columns of $M$, with corresponding vectors
$Z_i$. Extend the binary column space of $A$ by the fourteen
integer vectors $AZ_i/2$ reduced modulo two. The rank rises by six.

Each of the eight dependencies now gives a lift
$L=\sum e_i Z_i+2v$ with $AL$ divisible by four. Here $v$ comes
from the original columns in the dependency. Adjoin the eight
$AL/4$ reduced modulo two. All eight are independent modulo the
previous columns. This last reduction allows both $4v'$ corrections
and twice any $Z_i$ in the lift.

The resulting 1,657 columns independent modulo two also give
1,657 independent rational columns in the image of $A$. Whole
orbits already supply 863 independent kernel vectors. Thus they
span the rational kernel. An integer vector of edge labels in that
kernel has integer vertex labels too. Normalize the first vertex
to zero and propagate across the connected graph.

Equivalently, of the fourteen extra binary directions eight lift
modulo four and none survive modulo eight. This gives a modular
test of equality of classes. In a cover the signed answers range
only from $-2$ to $2$.

The [reflection calculation](signed-reflection.md) shows that in a
cover with an odd number of blocks the signed answers have a symmetry
group of odd order. In particular no reversal can preserve them.
The [calculation for odd orders](signed-cycles.md) then gives the
same symmetry group as that of the starts. For a peal this group
would be trivial. [All covers with nonzero signed answers](signed-twice.md)
also have the same symmetries in the answers and the starts.

## Checking the zero list on covers

The $2^{14}$ possible vectors $M e$ fall into 31 orbits under
even relabelling. The checker builds them by adding the 35 columns,
then takes images under all 2,520 relabellings. For each representative
require
$$
 X_r=u_{C(r)}+v_{L(r)}+\sum_T e_T Z_T(r)
$$
modulo two, with one vertex label fixed to zero. Require one chosen
row per suffix. At a joint impose the 17 possible selections, or
instead use separate arc variables requiring exactly one entering
and one leaving arc at a selected row and none elsewhere. All 30
nonzero representatives are infeasible.

Here is the complete design for the zero representative. Use
the group of order 20 generated by the following two relabellings,
written as the images of `1234567`.

~~~text
1365472   2164537
~~~

Take the images of the following plain courses and bob orbits,
specified by one start each.

| Calls | Representatives |
| --- | --- |
| Seven plains | `1235647`, `1236457`, `1245367` |
| Five bobs | `1234675`, `1243576`, `1245736`, `1256347`, `1263754` |

There are 60 and 84 distinct orbits respectively. Their 840
starts cover all 840 suffixes. No joint is full, so these calls
are forced. This is kind 10 in the [orbit census](orbit-classes.md#class-zero).
It has 126 images, including its reversal with an odd relabelling.
Of these 42 have rounds as a start. Every solution in class zero
can be relabelled to have that property. Require rounds, forbid
those 42 assignments, and the last query is infeasible too.

## Reproduction

[orbit_rectangles.py](../../python/orbit_rectangles.py) uses Python 3.10+
with assertions enabled. The first command needs only the standard
library. The other two use `python-sat==1.9.dev27`.

~~~sh
python3 -B python/orbit_rectangles.py
python3 -B python/orbit_rectangles.py --zero
python3 -B python/orbit_rectangles.py --zero --arcs --solver kissat404
~~~
