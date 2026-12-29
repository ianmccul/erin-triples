# Where the plain courses break in Erin Triples

**Current proof status.** [Five pair counts](../block-parity/pair-sign.md) give the
parity of the number of blocks in any cover. To rule out a peal by
this route, prove that their sum is even whenever no plain course is
forced. The stronger [step-three pairing](../block-parity/heptagon.md) works on all 34
known count patterns. There is a [short local verification](../block-parity/paired-certificate.md)
and a [sharp degree bound](../counting/seven-degree.md) on one kind of certificate.
The [illustrated note](../../pdf/erin-boundary.pdf) explains the remaining gap.
[Additive weights on single calls](../counting/mixed-lattice.md) place a limit
on a linear approach. [Order tests on the comparison flips](../exact-parts/comparison-order.md)
recover one of the two invariant parities of the starts. There is
also a [test using four bits of the calling](../block-parity/call-words.md) that
would suffice for non-existence if both implications can be proved
for unknown covers.

Can the product that breaks a plain course also explain the sign of a cover?
**Yes, once the joint counts and product positions are fixed, block
parity is a constant plus the parity of a subset of the actual breaks.**
There is a [hand proof](../block-parity/cube-parity.md#the-affine-rule-by-hand) and
an algorithm using at most 84 break positions. An [exact comparison
rule](../block-parity/cube-parity.md#comparing-two-covers) locates the two ways to change
sign at fixed counts. If the products stay fixed, a change of sign
requires a rearrangement of eight sixes in a front cube.

**Two short lists of products each force odd parity and complete plain
courses.** Up to relabelling and reversal, they detect all 65,372,400 odd
start sets in the known count patterns. Neither test assumes any counts
or any symmetry. Whether together they catch every odd cover is open.

In the [34 known count patterns](#just-counting-the-products), simply
counting the nonzero products suffices. The number of blocks is odd
exactly when that count is **157, 159 or 210**. This check includes all
28,658,395,895,718 labelled start sets with those counts.

The known patterns are [closed under inclusion of product sets](../counting/product-inclusions.md).
At each step allow any new cover which only adds products or only
removes them. Even if the direction changes at every step, such a
sequence from any known pattern preserves the parity. From an odd
cover it also preserves three or twelve specific complete plain
courses. A new pattern has to lose at least nine common products
from each known pattern, thirteen for either pattern admitting odd
parity, and gain a star at a previously unstarred joint.

There is an important distinction between those products and the positions
where a plain can actually be avoided. Two [explicit covers](#two-covers-that-separate-the-data)
have exactly the same 48 such positions and the same 13 forced plain courses.
One has 58 blocks and the other 49. The [four-point calculation](#what-the-breaks-determine)
locates the ambiguity exactly. The [sign formula](#the-sign-from-the-positions-of-the-changes)
below uses just the positions where the selection changes along the plain
courses.

There are two extensions of the [two-part result](../overview/exact-parts.md#two-parts).
If an interchange of two disjoint pairs preserves the counts, product
positions and break positions, the number of blocks is even by the
[cube argument](../block-parity/cube-parity.md#a-symmetry-test-without-knowing-the-singleton-choices).
There is also a test using whole orbits.
Write $S$ for the 840 chosen starting rows. Suppose that after swapping
two disjoint pairs of bells the symmetric difference $S\triangle gS$
is an XOR of whole plain orbits and whole bob orbits. **Then the number
of blocks is even.** The same is true for a single transposition combined
with reading backwards. No symmetry of the calls is required. The proof
uses a finite calculation on linear spaces, independent of the census.

An [independent search](../starts/joint-parity.md) shows that a counterexample
must change the parity of at least 48 joint counts compared with each
known pattern. There is also a [bound on removing forced courses](#how-hard-is-it-to-remove-the-forced-courses)
when whole plain and bob orbits are discounted in real arithmetic.
The general conjecture that every odd cover has a plain course remains open.

## One product, three different roles

Use even six starts as in the [sign note](../block-parity/local-sign.md). A cover takes
one of the three starts for each ordered suffix $defg$, with the calls
making a permutation of the selected starts. For $r=abcdefg$ put

$$
 P r=caebgdf,\quad B r=caebdfg,\quad D=P^{-1}B.
$$

There are 360 plain orbits of length seven, 504 bob orbits of length
five, and 840 orbits of $D$ of length three. The latter are the source
sides of the joints. In one of them number $r_i=D^i r$ modulo three.
Relative to the target list $P r_i$, a plain stays at $i$ and a bob
goes to $i+1$. Write

$$
 s_i=X_{r_i},\qquad t_i=X_{P r_i},\qquad
 Z_i=X_{B r_i}X_{B^{-1}P r_i}=s_{i-1}t_{i+1}.
$$

Here $X_r$ records membership of $r$ in $S$. The table gives all
feasible cases up to cyclic shifts. Each two-digit entry is $s_it_i$.
An asterisk marks $Z_i=1$.

| Matching | Three positions in cyclic order |
| --- | --- |
| Empty | 00, 00, 00 |
| One plain | 11, 00, 00 |
| One bob | 10, 01, 00 |
| Two plains | 11, 11, 00∗ |
| Two bobs | 10, 11∗, 01 |
| One of each | 10∗, 01∗, 11 |
| Complete Q-set | 11∗, 11∗, 11∗ |

Consequently the starred positions split into three types.

* At **11**, a plain arc has both ends present and can be avoided.
  Call the set of these positions $Y$. It consists of one position per
  double-bob joint and all three positions of each complete Q-set.
* At **00**, the joint uses two plains. Both ends of the putative
  break are absent.
* At **10** or **01**, the joint is mixed. It contributes one star of
  each type. Thus the mixed term in the [local sign formula](../block-parity/local-sign.md#an-explicit-formula)
  is exactly the number of stars at 10, equivalently at 01.

In particular, the mixed term sees stars at changes of selection.
The only stars that can break a fully selected plain orbit are at 11.
All the breaks in $Y$ can be made at once by bobbing the complete Q-sets.

Let $z$ count the stars, $N_i$ the joints with $i$ selected sources and
$M$ the mixed joints. Two equivalent ways to compute the count are

$$
 z=\sum_r Z_r=N_2+3N_3+M=\sum_{u}X_u X_{Fu},\qquad F(abcdefg)=caebfgd .
$$

The first equality after the sum follows from the table. For the last
one take $u=D^{-1}r$, so that $Fu=Br$. This is the forbidden step at a
singleton joint. Thus $z$ counts the adjacent selected pairs along the
orbits of $F$, including pairs that cannot be used as calls.

## Two lists of products that force odd parity

Here is a positive result for the original product $Z_r$.
It suffices to specify positions where $Z_r$ must be **one**.
No test for zero is needed. The two implications are proved by finite
calculations in [product_tests.py](../../python/product_tests.py). They work for
any cover with these products, including any found in future.

To read the table, take all images of each seed row by the indicated
group of relabellings. Require $Z_r=1$ at every resulting row. The
generators are permutations of the bell names, in cycle notation.

| Test | Group generators | Seed rows | Products |
| --- | --- | --- | ---: |
| A | $(1234765)$ and $(237)(456)$ | 1425637, 1452367 | 42 |
| B | $(123)(567)$ and $(26)(37)$ | 1273645, 1364752, 1365724, 1532746 | 48 |

**Test A.** These 42 products alone force all 840 starts, the same as
kind 14. They force three complete plain courses, headed by 1475236,
1526374 and 1634725. Bobbing all complete Q-sets gives 79 blocks.
The supplied calling has 43. Every calling has odd parity.
All 42 required stars turn out to be of type 11.

**Test B.** These 48 products force 12 complete plain courses and
leave precisely 667,648 possible selections of starts. They include
both signs. To force odd parity too, require just **two more products**
at joint 1357, without taking any more images

$$
                     Z_{3714562}=Z_{3716524}=1 .
$$

Exactly 28,672 selections remain. All have odd parity.
None of the 50 products in this test is at a position in $Y$.
The first 48 stars comprise 24 at 00 and 12 each at 10 and 01.
The last two give another 10 and 01.

The 12 common plain courses are headed by

~~~text
1234756 1247635 1253746 1276435 1437256 1473652
1532674 1576234 1632475 1643275 1657342 1674352
~~~

### How to check both implications without any example file

1. Give each suffix its three possible starts. Give each joint its 17
   possible source and target selections from the table above, counting
   rotations. Remove joint states that lack any required star.
2. Each start bit appears on three lists, one for its suffix and one for
   each end of its two joints. When a bit is forced present or absent on
   one list, delete incompatible states on the other two. Repeat until
   stable.
3. Try a single surviving joint state provisionally and propagate as in
   step 2. Delete it only if this empties a list. Repeat these tests until
   no more states can be deleted. Every genuine solution survives.

At this point every joint has a fixed count. The figures are

| Test | Fixed starts | Two choices at a suffix | Empty | Single | Double | Complete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 840 | 0 | 168 | 525 | 126 | 21 |
| B | 696 | 144 | 108 | 636 | 84 | 12 |

The forced courses follow already by checking all seven plain arcs
against the remaining joint states. The groups used to specify the
tests place no symmetry requirement on the choices at undecided suffixes.

For B, join two undecided suffixes when varying their starts affects a
common joint. There are twelve separate components of four suffixes with
two choices apiece, and one of 96 suffixes with 163 choices. The checker
enumerates all choices within each component. The product is
$2^{12}\cdot163=667{,}648$. Changing one small component preserves the
sign by a direct count of cycles. These tests are independent because
different components change disjoint joints. At a joint affected by
one component every other start at that joint is fixed relative to the
component. Thus the destination permutation needed to switch it does
not depend on the other components.

### Where the odd sign comes from in B

Take the 12 images of joint 1357 under the group in the table. They
all have count two. None meets a variable of the twelve small components.
For each of the 163 choices in the large one, count the mixed joints
among these 12 and trace the blocks with every complete Q-set bobbed.

| Mixed among the 12 | Large-component settings | Number of blocks modulo two |
| ---: | ---: | ---: |
| 0 | 87 | 0 |
| 1 | 72 | 1 |
| 3 | 4 | 1 |

At each of the 12 joints, the corresponding two extra stars are present
exactly when that joint is mixed. Each particular joint is mixed in
seven settings, giving $7\cdot2^{12}=28{,}672$ start sets with that
pair of extra stars. The union over all 12 joints contains
$76\cdot2^{12}=311{,}296$ odd sets. The four triple cases are each
counted three times if one just adds the twelve counts.

### Scope of the two tests

The optional file check identifies the two forced count patterns with
the patterns of kinds 14 and 33. Conversely, in *every* selection for
either pattern, both factors of every required product for A or B,
respectively, are present. This is checked using the independent
[fixed-count enumeration](../block-parity/local-sign.md#what-the-census-check-establishes).
In B any odd choice has one of the 12 pairs of extra stars. A relabelling
in the group moves it to 1357 while preserving the first 48 tests.

Allow even relabellings and odd relabellings coupled with reading backwards.
If $R$ denotes the latter action on starts, the star at $r$ moves to
$R(Pr)$, since the plain is read backwards and the two factors in its
product trade places. The two count patterns have stabilizer orders 21
and 24 under these 5,040 actions. The total number of labelled odd start
sets detected is therefore

$$
             \frac{5040}{21}+\frac{5040}{24}\cdot311{,}296
             =65{,}372{,}400 .
$$

This is an exact description of what the tests detect and covers
all the odd start sets in the 34 known count patterns. A new odd
cover might avoid both tests. In particular, the tests give no reason
yet why every odd cover must exhibit one of these lists.

## Just counting the products

**Census theorem.** Suppose the joint counts are any of the 34 patterns
in the [60 examples](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt),
including relabellings and reversals. For every selection of starts
and every calling with those counts,

$$
 \boxed{\displaystyle k\text{ odd}\quad\Longleftrightarrow\quad
 z\in\{157,159,210\}.}
$$

| $z$ | Pattern represented by kinds | Labelled odd start sets | Forced plain courses, at least |
| ---: | --- | ---: | ---: |
| 157 | 33 and 49–59 | 61,931,520 | 12 |
| 159 | 33 and 49–59 | 3,440,640 | 12 |
| 210 | 14 | 240 | 3 |

The actual value of $z$ matters. For instance 210 gives odd parity,
and the counts of kind 27 admit $z=265$ with even parity. Multiplying
the rows by $2^{N_3}$ for the independent call choices gives
268,267,683,840 odd covers. Each is counted as a labelled set of
starts and a successor permutation, without choosing an initial six.

**Finite proof.** The [checker](../../python/product_counts.py) uses the
[complete enumeration at fixed counts](../block-parity/local-sign.md#what-the-census-check-establishes).
At a representative for each pattern it starts with independent
components of changes. Link two components when one product $X_u X_{Fu}$
can read a variable from each. Use the connected components of these
links as groups. All changes in $z$ now add over groups, as integers.
Each group has at most 163 settings.

Try each setting in one group at a time, leaving the other groups at
their original settings. Count actual cycles with the complete Q-sets
bobbed, and check the [quadratic formula](#the-sign-from-the-positions-of-the-changes)
as well. The marks of a change depend linearly on its bits modulo two.
For every pair of changes in distinct groups, check that their marks
pair to zero under the [polar form](#forgetting-whole-orbits). Thus
changes of sign exponent add modulo two. This step matters because
the sign formula can have interactions even when a product has none.

Combine the distributions of changes by adding the changes to $z$,
XORing the parity changes and multiplying multiplicities. Finally
multiply by 5,040 divided by the stabilizer order for the count
pattern. Among 28,658,395,895,718 labelled start sets, the bins in
the table are all the odd ones, and none of those three values occurs
for an even cover.

The [joint-parity calculation](../starts/joint-parity.md) gives a slightly wider
way to apply this result. If fewer than 48 joint counts differ in
parity from a known pattern, all the counts in fact agree.

## What the breaks determine

Here are two tests that use only the positions in $Y$. The implications
in this section require no assumption that the known patterns are
exhaustive.

For A it suffices to have the same 42 positions in $Y$. This is
equivalent to the original test because these 42 stars turn out to
be at 11. It fixes all 105 members of $Y$.

For B use the group of order 12 in the test table. Take the images
of the four rows

~~~text
1254376 1256347 1257364 1325746
~~~

to form $Y_0$ of size 48. Adjoin the images of 1524673 and 1527634
to form $Y_+$ of size 72. Then for **any** cover

$$
 \boxed{\displaystyle Y_0\subseteq Y\subseteq Y_+
 \quad\Longleftrightarrow\quad
 \text{the first 48 products of B are one}.}
$$

The 48 positions on the right are disjoint from all 72 on the left.
In particular the interval on the left forces the same 12 plain courses
and all 840 joint counts. Both inclusions are used in the proof.

**Checking the equivalence.** For the forward implication, the
[checker](../../python/break_sets.py) restricts the 17 joint states to respect the
two inclusions. It tries individual states of joints and suffixes and
propagates forced bits as in the product tests. An assumed state is
removed only on contradiction. If all 48 products are forced the
branch is finished. Otherwise, when no more states can be removed,
it branches on all surviving states of a single joint or suffix.
The choice by the number of affected lists only changes the search
order. This takes 129 nodes, with 1, 8, 43, 25, 32 and 20 nodes at
successive depths. No counterexample survives.

For the reverse implication, enumerate the settings already proved
complete for B. All 12 small components leave both $Y$ and every $Z_r$
unchanged, checked on the surviving states of the joints they touch.
The 163 choices in the large component give 163 distinct sets of
stars, with 144 common positions and 36 variable ones. Their sets $Y$
have intersection $Y_0$ and union $Y_+$. Here is the number of
different labelled sets $Y$ according to which block parities occur.

| Size of $Y$ | Only even | Only odd | Both |
| ---: | ---: | ---: | ---: |
| 48 | 0 | 0 | 1 |
| 50 | 12 | 12 | 0 |
| 52 | 36 | 36 | 0 |
| 54 | 32 | 24 | 0 |
| 56 | 6 | 0 | 0 |

Each of the 158 sets with just one sign permits 4,096 start sets. The
exception is $Y_0$, with 4,096 even and 16,384 odd start sets.

### Why the ambiguity occurs only once

Use the [four-point diagrams](../block-parity/local-sign.md#four-points-describe-this-whole-pattern).
Each point has at most one outgoing arrow. There are no loops and no
pairs of opposite arrows. At a given point there are three possible
incoming arrows. Each of their three pairs corresponds to a separate
joint, giving the 12 images of joint 1357.

Let $x,y$ record whether the two arrows are present. Write $o,a,b$ for
the three positions of this joint, in the order given by the list
`PAIRS` in [break_sets.py](../../python/break_sets.py). For instance for $0\to3$
and $1\to3$ the positions are 3712546, 3716524 and 3714562. The rule is

$$
 (Z_o,Z_a,Z_b)=\big((1-x)(1-y),x,y\big),\qquad
 (Y_o,Y_a,Y_b)=\big(0,x(1-y),(1-x)y\big),
$$

where $Y_r$ indicates $r\in Y$. The checker matches this table
bijectively to the 163 sets of stars, including their signs, using no
example file. If $d_i$ arrows enter point $i$, summing over the pairs
and using the parity check gives

$$
 z=156+\sum_i\binom{d_i}{2},\qquad
 |Y|=48+2\#\{i:d_i=1\text{ or }2\},\qquad
 k\equiv z\pmod2 \quad\text{in B}.
$$

An unequal pair reveals both bits in $Y$, including which one is one.
Thus the three bits at a point can be recovered unless they all agree.
Three incoming arrows use up all other sources and prohibit every
outgoing arrow from their destination. So if $Y\ne Y_0$, every
unresolved triple is 000 and the sign is the parity of the number
of points with two incoming arrows.

If $Y=Y_0$, the diagram is empty or all three arrows enter a single
point. These are the five possibilities. To determine the sign,
ask for the products at

~~~text
2631745 1567243 1523647 3712546
~~~

The empty diagram has a star at all four. Each of the four odd diagrams
loses exactly one. **Four individual product queries are necessary in
the worst case**, even with adaptive choices. Indeed each odd diagram
differs from the empty one at nine positions, and those four sets of
nine positions are disjoint. On the empty diagram any three answers
therefore leave at least one odd diagram possible.

## An exact separation of the two effects

Use this auxiliary permutation of the selected starts. At each joint
take every plain arc with both ends present. If this leaves an unmatched
source and target, pair them. There is at most one such pair. Let $k_0$
be the number of cycles of this permutation and $d$ the number of
double-bob joints, excluding complete Q-sets. Then

$$
                 k\equiv k_0+d\pmod 2 .
$$

Indeed, the two-bob row of the table is the only case where the
auxiliary permutation uses a forbidden arc. It connects the 10
directly to the 01 and leaves a plain at the intervening 11.
Swapping the two destinations gives the required pair of bobs.
This changes the sign once. Each complete Q-set can be changed by
an even 3-cycle.

Equivalently, let $W$ count the plain orbits wholly selected, $h$
count the cycles obtained by linking the remaining runs of selected
starts, and $t$ count complete Q-sets. If $k$ is the actual number
of blocks, then

$$
 \boxed{\displaystyle k\equiv W+h+|Y|+t\pmod2.}
$$

Here $k_0=W+h$ and $|Y|=d+3t$. The no-forced-course hypothesis says
that every one of the $W$ full orbits meets $Y$. It does not directly
give the parity of $h$.

### Two covers that separate the data

Take [the kind 33 example](../block-parity/local-sign.md#four-points-describe-this-whole-pattern).
Compare the empty arrow diagram with all three arrows into point 1.
The latter replaces 24 starts. In both cases choose bobs at all complete
Q-sets. The [checker](../../python/boundary.py) uses the actual labelled rows,
including the two ends of every joint on every forced course.

| Quantity | No arrows | $0\to1,\ 2\to1,\ 3\to1$ |
| --- | ---: | ---: |
| Full plain orbits $W$ | 26 | 20 |
| Remaining auxiliary cycles $h$ | 50 | 43 |
| Double-bob joints $d$ | 12 | 12 |
| Complete Q-sets $t$ | 12 | 12 |
| Positions in $Y$ | 48 | 48 |
| Mixed joints | 36 | 39 |
| Forced plain courses | 13 | 13 |
| Actual blocks | **58** | **49** |

The sets $Y$ agree exactly. The 13 forced courses agree exactly.
All selected sources and targets on their 91 joints agree, as do the
counts at all 840 joints. Even an arbitrary function of all those
data together cannot recover the sign. The full orbits that meet
$Y$ differ. The two covers both satisfy the conjecture.

Here is a direct recipe for the change from the supplied kind 33 starts.
At each of the four suffixes listed, swap the two prefixes in the first
column. For example, replace 1264735 by 6124735 and 6124357 by 1264357.

| Prefixes to interchange | Suffixes |
| --- | --- |
| 126 and 612 | 4735, 5374, 4357, 5743 |
| 156 and 615 | 3274, 7432, 3427, 7243 |
| 237 and 723 | 4516, 6154, 4165, 6541 |
| 267 and 726 | 1354, 5413, 1435, 5341 |
| 315 and 531 | 4627, 7264, 4276, 7642 |
| 375 and 537 | 2164, 6421, 2416, 6142 |

Only nine of the 2,520 values of $Z$ change. At each of three joints
two plains give way to a mixed pair. The old 00 star vanishes and
stars appear at 10 and 01.

| Joint | Old 00 star | New 10 star | New 01 star |
| --- | --- | --- | --- |
| 6125 | 1567243 | 1564237 | 1563274 |
| 7236 | 2675341 | 2674315 | 2671354 |
| 5317 | 3756142 | 3754126 | 3752164 |

In the [local sign formula](../block-parity/local-sign.md#an-explicit-formula), the
totals $(K,R,M)$ change from $(2032,184,36)$ to $(2032,186,39)$.
Only the last term changes parity.

There is a further obstruction to a simple correction term. In the
four covers obtained by independently inserting $0\to3$ and
$1\to3$, the same 13 courses and their joint states are fixed.
The four block counts with the complete Q-sets bobbed are
$58,52,52,49$. Their sum is odd, while every individual start occurs
an even number of times. Even after fixing those forced courses and
their joints, the sign still needs degree two in the start indicators.

## The sign from the positions of the changes

Mark a position $r$ whenever $X_r\ne X_{Pr}$. The set of marks is

$$
 U=S\triangle P^{-1}S .
$$

The start $r$ labels the position. A mark does not say which end was
selected. Every plain orbit has an even number of marks. Every joint
also has an even number, since $\sum s_i=\sum t_i$.

Order the 2,520 positions two ways. First concatenate the plain orbits,
in their $P$ direction. Then concatenate the joints, in their $D$
direction. Any group order and any head within each group may be used.
Let $I(U)$ be the number of inversions in changing between the two
orders on just the marked positions. Write $i(r)$ and $j(r)$ for the
zero-based positions **within** their groups of seven and three. Put

$$
 q(U)= I(U)+\frac{|U|}{2}+\sum_{r\in U}\big(i(r)+j(r)\big)\pmod2.
$$

**Theorem.** The number of blocks of any cover satisfies
$\boxed{k\equiv q(U)\pmod2}$. More generally, for any selected set
with a legal permutation of its starts, the permutation sign exponent
$|S|-k$ is $q(U)$.

### Proof by pairing the marks

Temporarily distinguish the two kinds of marks. A 01 starts a run
of selected positions just after the mark, and a 10 ends that run.
Make two lists of ordered pairs.

* Along each plain course, pair each 01 with the next 10. The forward
  distance is the length of the run of selected starts.
* At each marked joint, pair its unique 10 with its unique 01. The
  forward distance in the joint is one, except at a double-bob joint
  where it is two.

Alternating these two sets of pairs traces exactly the $h$ cycles of
the auxiliary permutation outside the wholly selected courses. Changing
from the first list to the second has sign exponent $h$. To see this,
reorder the pairs in each list to follow the cycles. Exchanging two
pairs is even. On each cycle the second list is a one-place rotation of
an even number of marks, which is odd.

Let $w_P,w_D$ count the pairs in the two lists that pass across the
chosen head, i.e. the first member occurs later than the second in the
linear order. The pairs are consecutive in their respective cyclic
orders of marks. Each wrap therefore costs one odd rotation to put
them in linear order. Hence

$$
          h\equiv I(U)+w_P+w_D\pmod 2 .
$$

The total length of the selected runs counted by the first list is
$|S|-7W$. Each wrap subtracts seven from the total displacement.
The total forward distance in the second list is $|U|/2+d$, and
each wrap subtracts three. Reducing modulo two turns differences of
positions into sums, so

$$
 \sum_{r\in U} i(r)\equiv |S|-7W-7w_P,\qquad
 \sum_{r\in U} j(r)\equiv |U|/2+d-3w_D .
$$

Now substitute into $k\equiv W+h+d$. Both $W$ and $d$ cancel,
giving $|S|+k\equiv q(U)$. Since $|S|=840$ for a cover, this proves
the formula. In particular, the marks can be read without their 01
or 10 labels. The ordering of the remaining runs carries the sign.

The checker also evaluates the local signs directly on all 128
plain-orbit words and all possible joint matchings, varies the heads
and the group orders, and checks the sign separately on the 2,584
individual blocks in the 60 examples.

One can even omit the positions within groups by counting inversions
of the **unmarked** rows. With $\Omega$ the set of all even rows,

$$
 q(U)=I(\Omega\setminus U)+I(\Omega)+\frac{|U|}{2}\pmod2.
$$

Indeed, the number of inversions involving a fixed row in the full
list has the parity of the sum of its two absolute positions. Summing
this over marked rows counts precisely the inversions between marked and
unmarked rows modulo two. The group offsets drop out, since each group
has an even number of marks. This also proves independence of the heads
and the group orders for arbitrary even incidence sets. Swapping two
groups changes both inversion counts by the same parity, and rotating
an odd list with an odd number of unmarked rows has even sign on both.

### Why the marks determine the starts

In fact, the marks uniquely determine any balanced selection of one
start per six. This part uses a small finite calculation.

On a plain orbit, choosing the first bit determines all seven bits.
The one-start equations modulo two give 840 equations in these 360
initial bits. Each suffix involves three distinct orbits. The matrix
has rank 352, leaving at most 256 candidates.

Suppose two distinct balanced selections give the same marks. They
complement each other on a nonempty union $Z$ of whole plain orbits.
At each suffix there are zero or two rows in $Z$. The 255 possible
unions comprise 120 of size 168 orbits and 135 of size 192 orbits.

Consider the common choices **outside** $Z$. At a suffix with two
rows in $Z$ the third must be absent. Elsewhere the common choices
sum to one. They must balance separately at every joint. Indeed,
adding the two integer balance equations gives twice the common
balance and a contribution from $Z$ that vanishes, because
$PZ=Z$. Divide by two before reducing modulo two. For each of the
255 unions the resulting linear system on the common choices contains
the contradiction $0=1$. This uses no singleton matching condition.

The function `recover(marked)` in [boundary_space.py](../../python/boundary_space.py)
implements reconstruction. It returns a balanced selection or `None`.
The [original matching test](../block-parity/local-sign.md#the-short-proof-of-locality)
is still needed for eligibility as a cover.

## Forgetting whole orbits

Work over $\mathbb F_2$. Put a vertex at each plain course and each
joint. The edge $r$ joins the two vertices to which it belongs.
Mark sets lie in the space of edge sets of even degree. Write

$$
 \omega(U,V)=q(U\triangle V)+q(U)+q(V).
$$

This is bilinear. Each inverted pair in the two orderings contributes
its two cross terms. The half-size term contributes $|U\cap V|$,
and the position sum contributes zero.

A set of five starts forming a bob orbit gives ten marks. Its
permutation is a 5-cycle, so these marks have $q=0$. They also pair
to zero under $\omega$ with **every** even edge set. For a direct
check, the coefficient at position $r$ in $\omega(U,\cdot)$ is

$$
 [r\in U]+\#\{\text{earlier marks in its plain orbit}\}
         +\#\{\text{earlier marks in its joint}\}\pmod2 .
$$

Whole earlier groups contribute zero. For a bob orbit the marks are
the pairs $(r,Dr)$ in the five joints it meets and the pairs
$(P^{-1}r,r)$ in its five plain orbits. Indeed $PDr=Br$.
The last two bells stay fixed under $B$, whereas an ordered pair of
last bells occurs at most once in any $P$-orbit or $D$-orbit. Start
each of those groups at the first of its pair. In each group only
the second mark has an odd number of preceding marks. Each of the
ten marks is second at exactly one of its two vertices. This cancels
the diagonal term. Changing a head can only add a multiple of the
even-degree equation. The checker verifies the vanishing for all
504 bob orbits as well.

Adding an entire plain orbit to the starts modulo two leaves $U$
unchanged. Adding an entire bob orbit changes $U$ as just described
and leaves $q$ unchanged. Thus the sign is a function of the class

$$
 [X]=X\bmod\mathcal O,\qquad
 \mathcal O=\operatorname{span}_{\mathbb F_2}
 \{\mathbf1_C:C\text{ is a whole plain or bob orbit}\}.
$$

This is an algebraic equivalence. The intermediate XORs need not give
valid covers. One can test membership in $\mathcal O$ by trying to
write the bit on every row as the XOR of a bit on its plain orbit
and a bit on its bob orbit.

[Which covers can coincide in this quotient?](../cubes/orbit-classes.md)
For any cover with known counts the starts are uniquely determined
by the class, with two exceptions. Kinds 2 and 3 give pairs, and
the 126 images of kind 10 constitute class zero. The calculation
allows any counts for the other cover.

### How many bits affect the sign?

The following ranks are from binary elimination in
[boundary_space.py](../../python/boundary_space.py).

| Space of marks | Dimension | After quotient by bob marks | Rank of $\omega$ |
| --- | ---: | ---: | ---: |
| All even edge sets | 1,321 | 818 | 818 |
| Also imposing the suffix equations modulo two | 923 | 734 | 650 |

The all-ones assignment to the 2,520 starts satisfies the one-start
equations **modulo two** and gives zero marks. It is therefore enough
to use the homogeneous equations when computing the second row.
The space of starts satisfying the homogeneous suffix and joint equations
has dimension 931. The eight-dimensional ambiguity before imposing
integer balance accounts for the drop from 931 to 923.

The radical of $\omega$ consists of the vectors that pair to zero
with everything in the space. The calculation checks that $q$ also
vanishes on the radical in each row. Successively splitting off pairs
with mutual pairing one gives Arf invariant zero in each case. In
particular on the 923-dimensional space the sign exponent can be
written as a sum of 325 products of independent pairs of binary
linear forms, after a change of coordinates.

There is a useful limitation here. Take only kinds 6, 12 and 25,
choosing bobs at complete Q-sets. All three avoid every plain course.
The dimensions of the affine span of their marks under even
relabellings are successively 809, 879 and **923**.
Thus any affine equation in the marks that holds whenever there is
no plain course already holds throughout the linear space, including
on the known odd examples. A proof using only extra linear equalities
on the marks cannot work.

## A symmetry obstruction for a peal

For an even relabelling $g$ act directly on starts. For an odd
relabelling use the last row of each six first, so that
$abcdefg\mapsto g(acbedgf)$. This second operation reverses the
direction of each block. Both operations preserve the collection
of whole plain and bob orbits.

**Theorem by finite linear algebra.** A peal cannot have
$[gX]=[X]$ for a double transposition, or for a single transposition
coupled with reversal. In fact every cover satisfying either test has
an even number of blocks. An ordinary exact two-part has $gX=X$ for
a double transposition, so it is a special case.

Here is the complete calculation. Since the all-ones vector belongs
to $\mathcal O$ and has no marks, replace $X$ by its complement to
use homogeneous equations. Take the 931-dimensional start space from
above. The 864 orbit indicators spanning $\mathcal O$ have rank 863.
Reduce $(1+g)x$ for each basis vector $x$ modulo this span, and take the
kernel of the resulting matrix. The quotient column below counts the
remaining dimensions after identifying vectors differing by $\mathcal O$.

| Relabelling | Kernel | Quotient | Polar rank there | $q$ identically zero |
| --- | ---: | ---: | ---: | --- |
| $(12)(34)$ | 565 | 368 | 0 | yes |
| $(12)$ with reversal | 567 | 370 | 0 | yes |
| $(12)(34)(56)$ with reversal | 569 | 372 | 2 | no |

For the first two rows the checker verifies $q=0$ on every basis
vector and $\omega=0$ on every pair. Quadraticity proves the same
on the entire kernel. Every relabelling of either type is conjugate
to the one tested by an even permutation. In the last row the linear
equations permit odd parity, including on a radical vector. Those
equations alone do not establish a cover.

In particular the group of **even** relabellings preserving $[X]$
for an odd cover has odd order, since every even permutation of
order two on seven bells is a double transposition.

**Sharp consequence.** This group $H$ has order at most 21. Hence
there are at least 120 distinct classes $[gX]$ under even relabelling.
Kind 14 has 43 blocks and 21 even relabellings fixing the actual starts,
so both bounds are attained.

Here is the group argument. A point stabilizer is an odd-order subgroup
of $S_6$, so its order divides 45. If it contains a 5-cycle, its number
of Sylow 5-subgroups divides 9 and is 1 modulo 5. Hence its subgroup of
order five is normal. The normalizer of a 5-cycle subgroup in $S_6$ has
order 20, so the stabilizer then has order five. Otherwise its order
divides nine.

If $H$ is intransitive it has a fixed bell, since its orbit sizes are
odd and seven cannot be split into two or more odd parts all at least
three. If transitive its order is seven times a point stabilizer order.
The number of Sylow 7-subgroups divides that stabilizer order and is
1 modulo 7, so again there is only one. The normalizer of a 7-cycle
subgroup in $S_7$ has order 42, giving the desired odd bound of 21.
Both normalizer counts follow by choosing an image of one moved bell
and a nonzero power of the cycle.

## How hard is it to remove the forced courses?

Here the differences of indicator vectors are over the **real numbers**.
This calculation is separate from equivalence by XOR. It gives
necessary inequalities for every cover, with or without any symmetry.

For a reference start set $S$ and another cover with starts $X$, allow
arbitrary real coefficients $a_C$ on plain orbits and $b_L$ on bob orbits.
Write the residual as

$$
 e_r=X_r-S_r-a_{C(r)}-b_{L(r)} .
$$

There is one specific collection $\mathcal F$ of forced plain courses
for each reference family. Let $m$ be the number of the $7|\mathcal F|$
reference plain arcs that are absent from the new calling. Then

$$
 \boxed{\displaystyle \sum_r |e_r|\ \ge\ \frac{K}{G}\,m .}
$$

| Reference | Distinguished courses | $K$ | $G$ | Lower bound on $\sum_r \lvert e_r\rvert$ for no plain course |
| --- | ---: | ---: | ---: | ---: |
| 13 | 24 | 4 | 3 | 32 |
| 14 | 3 | 21,078 | 8,697 | 8 |
| 33 and 49–59 | 12 | 11,299,043,520 | 11,998,520,640 | 12 |

The references include every setting of the specified joint counts in
the [census check](../block-parity/local-sign.md#what-the-census-check-establishes).
Each row is stated in the labelling of its first named example.
Transport the inequality along relabellings and reversal to use another
labelling. A cover with no plain course must lose at least one arc of
each course in $\mathcal F$. The final column rounds up $K|\mathcal F|/G$
even when the coefficients are real, as shown below. Each insertion or deletion of one
start costs one unit. A replacement costs two. In particular, if
$e=0$ even with real coefficients, **all the listed plain courses
survive**.

To justify rounding, add a common uniform random $\theta\in[0,1)$ to
all the $a_C$ and all the $-b_L$, then round each down. At a given
row the difference of those two integers equals either the floor or
the ceiling of $a_C+b_L$ and its mean is $a_C+b_L$. Since $X_r-S_r$
is an integer, absolute deviation from it is linear between these
two neighbours. Therefore the expected total absolute deviation after
rounding is exactly the original total. Every rounded assignment obeys
the integer lower bound, so its mean obeys the same bound.

### Checking the certificates

For each reference the [integer table](../../data/boundary-weights.txt) supplies
a score $g_r$ and a potential $v_r$ for every possible start. It uses
even relabellings to compress the data. The group generators and a head
whose images give $\mathcal F$ are in [boundary_weights.py](../../python/boundary_weights.py).
The maximum absolute score is $G$. The scores sum to zero on every
plain orbit and on every bob orbit.

For each suffix $s$ take the minimum $l_s$ over its six possible arcs
$r\to t$ of

$$
 g_r+v_r-v_t+K[\,r\text{ lies on a course of }\mathcal F
                         \text{ and } t=Pr\,] .
$$

In a cover the potential terms telescope. The sum of the minima is
therefore at most $g\cdot X+K(7|\mathcal F|-m)$. The checker verifies
that the sum equals $g\cdot S+7K|\mathcal F|$ for the references, and
that all possible reference choices at any given suffix have equal
score. Thus

$$
 K m\le g\cdot(X-S)=g\cdot e\le G\sum_r |e_r|.
$$

The weights were found by linear programming and recovered in exact
arithmetic. The certificate only needs integer sums and minima.
The reference scores $g\cdot S$ for 13, 14 and 33 are respectively
$-1512,-1643733,-2591038616832$.

This reasoning cannot replace real sums by XORs. An XOR of two
overlapping orbits differs from their integer sum by twice their
intersection. The score may see that intersection.

## Reproduce

Use Python 3.10 or later, with assertions enabled, and the
[pinned input](../block-parity/local-sign.md#reproduce) for the checks on the known
examples. No solver or third-party package is required.

```sh
python3 -B python/product_tests.py "$data"
python3 -B python/break_sets.py
python3 -B python/product_counts.py "$data"
python3 -B python/boundary.py "$data"
python3 -B python/boundary_space.py "$data"
python3 -B python/boundary_weights.py "$data"
```

Only `product_counts.py` and `boundary.py` require the data argument.
Omitting the data from the others still checks the product implications,
the interval and four queries, the uniqueness and symmetry results,
and the universal transition inequalities. The
[cube calculation](../block-parity/cube-parity.md#reproduce), the
[inclusion and omission searches](../counting/product-inclusions.md#reproduce)
and the [joint-parity search](../starts/joint-parity.md#reproduce) have their
own instructions. The latter two use small C++20 helpers.
