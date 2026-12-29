# What does the order of the comparison flips tell us?

The [email's comparison](../overview/exact-parts.md) changes its answer exactly
240 times in a cover, for any two bells. Instead of counting flips,
count how often a flip of one comparison comes **before** a flip of
another in the same block. Take the parity of the answer.

There is a particularly simple quantity behind these counts.

> Count the six starts at which the smallest of the first four bells
> leads. Its parity $\sigma$ stays the same however the bells are
> numbered. It equals the sum of the order tests for disjoint pairs.
> It is also the [only possible additional additive parity condition](../counting/mixed-lattice.md)
> for covers in which every block contains a plain and a bob.

There is **one other** independent, relabelling-invariant additive
parity of the starts. Call it $\tau$. Count starts in which the first
four bells, ranked from smallest to largest, read **1324 or 4231**.
The order tests cannot recover it, even allowing the counters to
take the calls into account. If the additive tests themselves can
weight the individual calls, the parity of the number of bobs is
the only further independent invariant.

These are statements about sums of weights, up to additive constants.
The parity of the number of blocks is a [quadratic function](../block-parity/pair-sign.md).
The calculation here does not settle its value in an arbitrary cover.

## Four bells in front

Let $n_{abcd}$ count starts with prefix $abcd$ and put
$\nu_{abcd}=n_{abcd}\bmod 2$. By joint balance the same count is
obtained by taking the prefix **after** each six. Fix a four-set $S$.
Among the 24 starts with precisely these four bells in front, count
the ones led by one specified member. Call the parity $p_S$.

**Each of the four choices gives the same bit.** Second place gives
it too. To see this, split the 24 possible prefixes into even and odd
orders relative to $abcd$. On either side put the count in entry
$M_{ij}$ if the last two letters of the prefix are $i,j$. These
[matrices](../block-parity/split-sign.md#the-local-identity) have zero diagonal and
row and column sums three. In the even orders the totals led by $a,b$
are respectively

$$
 M_{cd}+M_{db}+M_{bc}, \qquad M_{dc}+M_{ca}+M_{ad}.
$$

Their sum modulo two is the sum of rows $b,d$ and columns $a,d$,
hence zero. The same argument works on the other side, by interchanging
$c,d$. Permuting the letters gives the assertion for any pair of
leaders. Exchanging positions one and two exchanges the two sides
without changing the matrix rule. Each letter occurs six times in
each of positions three and four, so its first and second totals
also agree in parity. For this last step use the 18 occurrences of
that letter among the front **three**, with a different fourth bell
on each of the three sets of six.

Consequently $\sigma=\sum_S p_S$. For each bell $a$ we also have

$$
                   \sum_{S\ni a}p_S=0.
$$

Indeed $a$ is fourth 120 times. Each next fourth bell was second,
and each next second bell led, so each of those totals is 120 too.
The 35 bits have rank 29. These seven relations, of rank six, are
all the relations.

For the other invariant there is a useful expression in the
[asymmetry coordinates](../block-parity/split-sign.md). For each four-set in increasing
order $a<b<c<d$, take the crossing partition $ac|bd$. Then

$$
       \delta=\sum_{a<b<c<d}\Delta_{ac|bd}=\sigma+\tau,
 \qquad \Delta_{ij|kl}=\nu_{iklj}+\nu_{lijk}+\nu_{ilkj}+\nu_{kijl}.
$$

The equality of the sums is checked by binary elimination below.
To see the invariance directly, interchange two adjacent labels $i,j$.
Only four-sets containing both matter. On each such set the change
of crossing partition contributes $\Delta_{ij|kl}$, because the
three bits sum to zero. Their sum over $\{k,l\}$ vanishes by the
[pair equations](../cubes/face-rank.md#the-21-dimensional-calculation-used-twice).
There the equation omits a seventh letter. The terms involving that
letter sum to zero by the triple equation. This proves invariance
under any change of the order used to rank the letters. The checker
also verifies the effect of reversing the ringing.

## The time order of two comparisons

For an ordered pair of bells $a,b$ write $C_{ab}(r)=1$ if $a$ beats
$b$ at start $r$. Positions increase in strength in the order
$3,1,2,4,5,6,7$, except that fifths beats sevenths. Write $d_{ab}$
for the change in the bit over the six. It is one on the following
pairs of positions and zero elsewhere, with either call.

$$
                   15,\quad 25,\quad 35,\quad 45,\quad 47,\quad 57 .
$$

For two different unordered pairs $e,f$ let $T_{e,f}$ count,
modulo two, choices of a flip of $e$ strictly before a flip of $f$
**in the same block**, summed over blocks. A comparison flips an
even number of times in each closed block. Thus one can start the
block anywhere, and

$$
                   T_{e,f}=\sum_{r\text{ selected}} C_e(r)d_f(r).
$$

In fact the parity of earlier flips is the current comparison plus
its initial value, whose contribution vanishes. Either orientation
of each pair works. Also $T_{e,f}=T_{f,e}$ because simultaneous
flips occur 96 times for overlapping pairs and 24 times for disjoint
pairs. For example the six edges above give twelve overlapping
and three disjoint pairs of edges per six, with 105 possibilities
for each type among the bells.

### Disjoint pairs

Define $E_{ab|cd}$ as the parity of starts having $\{a,b\}$ first
and $\{c,d\}$ next, in either order within each pair. Then

$$
 \boxed{T_{ab,cd}=p_{abcd}+E_{ab|cd}
       =\nu_{bcda}+\nu_{bdca}+\nu_{dabc}+\nu_{cabd}.}
$$

Here a subscript on $p$ denotes a set. Thus the sum of the three
order tests on a four-set is $p_S$, since the three $E$ bits sum to
zero. This gives $\sigma$ from all 105 disjoint comparisons. One
may even omit a specified bell, reducing the number to 45.

The same equation gives a way to compute the asymmetry term in
the [block sign](../block-parity/split-sign.md#the-local-identity) by time order.
Since the three $\Delta$ bits on a four-set also sum to zero,

$$
                       \alpha=\sum_{ab|cd} T_{ab,cd}\Delta_{ab|cd}.
$$

### Overlapping pairs

For three distinct bells $a,b,c$ we have

$$
              \boxed{T_{ab,ac}=\sum_{d\notin\{a,b,c\}}p_{abcd}
                          = h(a,b,c)\pmod2.}
$$

Here $3h$ is the [oriented difference](three-shift.md#a-rule-for-all-covers)
in places 1, 3, 4. Modulo two it is simply the number of starts
with that set of three bells in those places. The choice of the
common letter does not matter. These very same 35 parities control
[the change of sign](../cubes/orbit-rectangles.md#comparing-two-signs) between
covers with the same rectangle tests.

## Proof of the order formulas

For disjoint pairs consider the 240 suffixes on which $cd$ flips.
On 192 of these $a,b$ are not both in the front three. Their
comparison is then fixed by the suffix. Interchanging their names
pairs off the suffixes, giving 96 wins. On the other 48 suffixes
write $x$ for the third front bell. Here $C_{ab}$ is the bit
“$x$ leads” plus a constant depending on the cyclic order of the
front three. The two cyclic orders occur equally often, so the
constant contributes 24. We need only count starts with $x$ leading.

If $x$ is $c$ or $d$ the other of these two bells must be fifth.
Use the next prefix, recalling that $abcdefg$ becomes $caeb\ldots$.
This part contributes

$$
             \nu_{bcda}+\nu_{acdb}+\nu_{bdca}+\nu_{adcb}.
$$

For each other $x$ order the two remaining letters $y,z$ to make
$xab cdyz$ even. At a start $xab\ldots$ the last four letters are
an even order of $cdyz$. The flip of $cd$ occurs precisely when
neither is sixth. On the twelve orders the indicator of this event
modulo two is

$$
             [d\text{ fourth or fifth}]+[z\text{ fourth}]+[y\text{ fifth}].
$$

For $xba\ldots$ exchange $y,z$. The contributions of the last two
brackets cancel in groups

$$
              \nu_{xabz}+\nu_{axzb}+\nu_{zbax}+\nu_{bzxa}.
$$

These are the transpose pairs on two opposite edges of one matrix,
so their parities agree. More explicitly the orders $x,y,z$ cycle
as $x$ varies, and the first two terms come from $x$ and the last
two from $z$.

The bracket involving $d$ contributes

$$
       \nu_{xabd}+\nu_{xbad}+\nu_{bxda}+\nu_{axdb}=\Delta_{ab|xd}
$$

by the same opposite-edge rule. The sum over $x$ outside $abcd$
is $\Delta_{ab|cd}$ by the triple equation. Adding to the earlier
four terms leaves the claimed four-count expression. To get
$p_S+E_{ab|cd}$, compute $p_S$ using leader $b$ and use the two
corner totals
$n_{bcad}+n_{abcd}+n_{cabd}=n_{bdac}+n_{abdc}+n_{dabc}=3$.

For $ab,ac$ the fixed comparison on the 216 suffixes where $a,b$
are not both in front gives 140 wins, by counting the listed flip
positions. The other 24 require $c$ fifth. The cyclic constants
give twelve, leaving $\sum_d(\nu_{bdca}+\nu_{adcb})$ from starts
with the third front bell $d$ leading. On each four-set this differs
from $p_S$ by

$$
                   \nu_{acbd}+\nu_{badc}+\nu_{bcad}+\nu_{abdc}.
$$

This last identity follows by adding rows $a,c$ and columns $b,c$
of the even matrix to the expression using leader $a$. On summing
over $d$, each pair of consecutive terms cancels by the equality
of prefix counts before and after a six. The equality to $h$ is
also verified directly on the binary equations in the checker.

## A version using the actual changes

Within each change read its three adjacent swaps from the front
to the back. For each partition into two pairs count occasions
when a crossing of one pair of bells occurs before a crossing of
the other pair in the same block. As with the comparison flips,
choose either pair to be first. The two orders give the same
parity since each pair crosses an even number of times in a block
and we have put all swaps in strict order.

**The sum over the 105 partitions is again $\sigma$.** The individual
bits give different information from the comparison tests. These
physical crossing bits have rank 99, compared with 85 for disjoint
comparison flips. For this calculation one can use the current
relative order of two bells just before each crossing of the other
two. The initial relative order cancels in each block. For instance,
at a swap of $a,b$, count inversions $x,y$ disjoint from $a,b$ with
$x>\max(a,b)$. This always uses the pair containing the largest
of the four for the earlier crossing. Adding these bits over one
six gives an explicit weight for each of the two calls. The finite
identity check below uses the two weights directly.

## The two odd values of the leader test

Here are the values on all [34 known count patterns](../block-parity/local-sign.md#what-the-census-check-establishes).
Changing the starts or the calls at fixed counts has no effect.

| $\sigma$ | $\tau$ | Patterns | Examples |
| ---: | ---: | ---: | --- |
| 0 | 0 | 21 | 23, 33 |
| 0 | 1 | 11 | 6, 29 |
| 1 | 0 | 1 | 14 |
| 1 | 1 | 1 | 11 |

In the last two cases, mark the **complementary triples** of the
four-sets with $p_S=1$. In the supplied labelling both give

~~~text
126   134   157   235   247   367   456
~~~

Each pair belongs to exactly one of these seven triples. They form
a Fano plane. Each of the 21 pairs occurs in the last two places
of exactly one common forced block of five bobs at those counts.
The order of the pair stays fixed throughout this 30. In kind 11
the ordered tails are

~~~text
12 13 17   23 24 26   34 35 37   41 46 47   51 52 54   61 63 65   72 75 76
~~~

The pairs in kind 14 are the reverse of these. Reading each pair
as an arrow, the three pairs on every marked triple form a directed
triangle. For instance the first line of the plane has
$1\to2\to6\to1$ in kind 11.

Let $s$ count plain courses made entirely of singleton joints.
By the [leader agreement calculation](../block-parity/rear-pairs.md#three-bits)
the table also yields, on these known patterns,

$$
                   C+R=s=\sigma(\sigma+\tau)\pmod2 .
$$

So $\sigma$ alone cannot predict the sign, even in the two Fano
examples. Kind 14 has three such courses and kind 11 has none.
The other known source of odd parity, including kind 50, has both
invariants zero. Whether an odd $\sigma$ **forces** a separate
block of bobs outside the catalogue is open.

## Proofs by binary elimination

Use bits $X_r$ for the even starts. For differences take zero sum
on each suffix and equality of source and target totals at each
joint. These 1,680 equations have rank 1,589. To check an affine
identity it suffices to check the all-ones vector, which has odd
sum on every suffix, and then show that the difference of the
two linear forms is in the equation span. The checker does this
on all 105 partitions and all 105 overlapping pairs. The
[integer lattice result](../counting/mixed-lattice.md) shows that the affine
span is attained by actual covers. In detail the signed flow
lattice has rank 1,771 and is saturated as an integer kernel,
and the binary flow space below has the same dimension. Projection
onto starts drops 840 free choices.

**Invariant dimension.** Take a basis of the 931-dimensional
homogeneous space. For $g=(123)$ and $(1234567)$ form $x+gx$
for each basis vector $x$. These permutations generate all even
relabellings. The resulting span has rank 929. Thus only two
independent tests modulo constants can be invariant. Both displayed
tests survive, including under an odd relabelling combined with
reversal. The checker verifies independence and these three actions.

**Allowing calls.** Let $Y_r$ be the outgoing bob bit. The outgoing
plain bit is $X_r+Y_r$. With $D=P^{-1}B$, replace joint balance by

$$
              X_{Pr}=X_r+Y_r+Y_{D^{-1}r}.
$$

At fixed $X$ the freedom is one bit per joint, toggling three bob
bits there. Even relabellings act transitively on the joints. Any
invariant must therefore change by the same amount on toggling any
one bit. Subtract the total bob parity if that amount is one.
The test now depends on $X$ alone. This proves the stated dimension
three with calls.

**The order tests available.** For two binary counters $u,v$ let
$dv$ denote the change in $v$ over one six. The chronological count
is the sum of $u\,dv$. Use the [basis for additive counters](additive-counters.md).
For the call-independent counters one need only use the 21 comparisons
and the extra integral counter reduced modulo two. Any cyclic tail
function and its increment depend only on the suffix. In the other
order use the identity

$$
               u\,dv+v\,du=d(uv)+du\,dv .
$$

The first term on the right sums to zero and the second is fixed
by the suffixes. With call-dependent increments the same argument
leaves only extra weights on the call at each suffix. Conversely,
for suffix $defg$ take the ordered tail indicators for $efg$ and
$dfg$. The product of the first indicator and the increment of the
second is precisely the bit for a bob on this suffix.

The resulting ranks, always modulo the flow equations, are as follows.

| Tests accumulated | Rank |
| --- | ---: |
| Ordinary comparisons | 85 |
| Include the extra integral counter | 105 |
| Include ordered tail counters | 790 |
| Include physical crossing orders and simultaneous crossings | 915 |

The last row adds the 105 crossing tests and, for each of the six
changes, the 105 counts of two disjoint pairs swapping simultaneously.
Thus reversing the convention for ordering simultaneous swaps at any
of the six changes is allowed. Even at this last stage adjoining
$\tau$ increases the rank by one. This is a limitation on **linear
combinations** of the tests.

## Reproduce

Use the standard library with Python 3.10 or later. The first run
checks the identities, ranks and both Fano examples directly from
[seven example covers](../../data/additive-blocks.txt). The second adds the
table using the [pinned data](../../README.md#reproduction).

~~~sh
python3 -B python/comparison_order.py
python3 -B python/comparison_order.py "$data"
~~~
