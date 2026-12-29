# What the omitted sixes do to the additive tests

For the [possible omissions](near-extent.md) at 5,002, 5,004 and
5,010, can a comparison like the one in the email give a further
obstruction? We can even let a different counter be chosen for
each list and leave its increments **unconstrained on every
missing six**.

**Result.** All 184 lists at 5,002 survive. The same holds for all
1,680 at 5,004 and 2,688 at 5,010. Allowing the increment to depend
on the call, as well as the six, gives exactly the local tests on
the last three bells below. These permit 390 bobs on every list
at 5,002. They also permit much smaller numbers. Existence of a
round block would require consistency of the actual starts.

A counter is any function $L$ of even starting rows into an abelian
group. On a used ordinary six the difference $L(Pr)-L(r)$ must be
independent of the rotation of the front three, and likewise for
$L(Br)-L(r)$. At 5,002 the short start is fixed to rounds. There
is no requirement of independence there.

## How many assignments pass?

Call an assignment a choice of plain or bob at each **used suffix**,
including the short group. The order of the sixes is unspecified.
Count plains with the variable $z$. Put

$$
\begin{aligned}
 A&=1+64z^3+216z^6+64z^9+z^{12},\\
 B&=1+48z^3+108z^6+16z^9,\\
 C&=4z+72z^4+72z^7+4z^{10},\\
 D&=16z^2+108z^5+48z^8+z^{11}.
\end{aligned}
$$

For **each** list at the corresponding length the following
polynomial counts precisely the assignments passing all the tests.
The last column gives the possible numbers of bobs in steps of three.

| Changes | Polynomial | Total per list | Bobs |
| ---: | --- | --- | ---: |
| 5,040 | $A^{70}$ | $346^{70}$ | 0 to 840 |
| 5,010 | $A^{65}B^5$ | $346^{65}173^5$ | 10 to 835 |
| 5,004 | $A^{64}C^3D^3$ | $346^{67}76^3$ | 3 to 825 |
| 5,002 | $A^{64}B^2C^2D^2$ | $346^{68}38^2$ | 6 to 828 |

For a cyclic rear triple $T$, index its three rotations by $i$ in
cyclic order. Write $a_i$ and $b_i$ for the numbers of missing
suffixes $defg$ with $dfg$ and $efg$ respectively equal to rotation $i$.
Write $p_i$ for the plains on used suffixes with $dfg$ in that
rotation. A bob leaves $dfg$ as the ordered last three and a plain
gives $gdf$. The short group has the same property. Thus a tally
for each ordered tail balances exactly when

$$
           4-a_i-p_i+p_{i+1}=4-b_i .
$$

Each solution contributes $\prod_i\binom{4-a_i}{p_i}z^{\sum_i p_i}$.
There is no omission at most triples, giving $A$. At an affected
triple there is just one omitted input and one omitted output.
Identical slots give $B$, the two other relative positions give
$C,D$. The [description of the lists](near-extent.md#the-possible-lists)
or the [checker](../../python/short_counters.py) gives the exponents in the table.
These equations suffice for all ordered-tail counters, including
the cyclic ones.

## The comparisons telescope too

Here is a short check of all 21 comparisons at once. Write a bell
letter for its unit vector and $W$ for the sum of the seven vectors.
Use $x\wedge y=-y\wedge x$ to record a gain of $x$ against $y$.
The vector of comparison increments at $abcdefg$, under either call, is

$$
              W\wedge e + e\wedge f + d\wedge g .
$$

In the comparison order $c,a,b,d,e,f,g$, the bob brings $e$ to
the beginning. Correct for the reversed comparison between fifths
and sevenths at each end. The plain gives the same effect. The
four-change group from rounds adds the correction
$(1+3)\wedge 2$, as the front comparison order after it begins
$5,2,3,1$ in place of $5,3,1,2$.

The sum for the full 840 suffixes is zero. It remains to show the
sum on the omitted suffixes equals the short correction if present
and zero otherwise. Equality of the multisets of $[dfg]$ and
$[efg]$ implies equality of the sums of the oriented triangles
$d\wedge f+f\wedge g+g\wedge d$ and their counterparts using $e$.
Consequently

$$
  2\sum(e\wedge f+d\wedge g)=\sum(d+e)\wedge(f+g).
$$

For five missing suffixes the last two bells form the same unordered
pair throughout. Their sum is $W-\sum d$, with $\sum d=\sum e$,
so the total comparison gain vanishes.

For six missing suffixes use the notation of the
[omission proof](near-extent.md#5004). One letter $t$ is always
in the last pair, the other is $\tau(d)$, and $e=\pi(d)$. The part
involving $t$ cancels $\sum W\wedge e$ since $\sum d=\sum e=W-t$.
Twice the remaining sum is
$\sum_d(d+\pi(d))\wedge\tau(d)$.
At 5,004 use $\pi=\tau^2$ and reindex to cancel the terms in pairs.
At 5,002 write it as

$$
\begin{aligned}
 &(2+v)\wedge u+(u+k)\wedge v+(v+2)\wedge k\\
 &\qquad +(1+3+k+1+3+u)\wedge 2=2(1+3)\wedge 2 .
\end{aligned}
$$

All of this arithmetic takes place over the integers. In particular
the halved-sum counter $C_*$ also has zero total increment, before
taking values in any other group.

## Why missing suffixes cannot supply another counter

We now show why it is legitimate to use the classification of
[all 231 parameters](../exact-parts/additive-counters.md) even though the equations
were only imposed on the used ordinary sixes.

For $r=abcdefg$, write $Rr=bcadefg$. For either call $c$ put

$$
  D_c(r)=(L(cr)-L(r))-(L(cRr)-L(Rr)),\qquad D_{p-b}=D_p-D_b .
$$

The desired equations on each suffix say that all these differences
are zero. Two identities valid for **any** function $L$ let us
recover them. In the following expressions a subscript $p$ or $b$
denotes a plain or bob. First,

$$
    D_{p-b}(1234567)+D_{p-b}(1236574)+D_{p-b}(1237546)=0 .
$$

The two sets of successors agree by rotation. For the second
identity take the six even relabellings $G$ that permute $3,4,5$,
possibly interchange $1,2$, and fix $6,7$. Sum the following
expression over them, acting on every displayed row.

$$
\begin{aligned}
 &-D_{p-b}(1347526)+D_{p-b}(3126457)\\
 &-D_p(3142765)-D_p(3145672)+D_b(3142657)+D_b(3145726).
\end{aligned}
$$

The result is zero. Direct substitution cancels the coefficient
of every $L(r)$. The checker does this with formal integer
coefficients. Both identities can themselves be relabelled by
any even permutation.

1. If one suffix in a translated identity remains unknown, that
   identity gives an equality on a pair of front rotations at the
   unknown suffix. It concerns one of the plain increments, bob
   increments or their difference.
2. Equality on two different pairs gives equality on all three.
   Establish this for any two of the three quantities and the
   third follows. Reinstate the equations on this suffix and repeat.

At 5,010 and 5,004 test the four and two representatives up to even
relabelling. All six recover every equation. At 5,002 erase the
six omitted suffixes and also `4567`. Of the 184 lists, 180 recover
every equation. The remaining four all leave the same three
suffixes `2467`, `4567`, `6574`.

Here the row `3152467` has no role in any permitted transition.
Its own suffix is omitted. Its predecessors would be a full bob
from `1234567` or a plain from `1236574`, both unavailable. The
actual short group misses it too. At `4567` the identities already
give equality of all three plain increments and equality of
plain-minus-bob on `2314567` and `3124567`. Set $L(3152467)$ to
make the bob increment from `1234567` equal to the other two.
This restores `4567`. The same tests now restore both remaining
suffixes. So in all cases we have a full counter, with the same
values on every row used by the problem.

This proves completeness of the tests in the table. If the counter
also has to give equal increments for both calls, each ordered
triple $dfg$ occurs on a used ordinary six. Thus the ordered-tail
part must be cyclic, and the 91-parameter classification applies.

## A consequence for integer balance

For any assignment in the table, choose one arc per assigned call,
using any allowed front rotation. Form the vector of arrivals minus
departures on all even rows. Work in the free abelian group on those
rows modulo the differences between the three possible arc vectors
for each used ordinary suffix and each call. The image of a unit
row vector in this quotient is itself a counter of the required
kind. Its total change is therefore zero.

Equivalently one can balance the rows **with signed integer
multiplicities**, keeping each suffix's totals for plains and bobs
unchanged and using no omitted suffix. This permits cancelling
positive and negative copies even of a call with total zero.
Nonnegative multiplicities and a single circuit remain substantive
requirements.

### Verification

Run `python3 -B python/short_counters.py`. The test needs no example file
and uses no numerical solver.
