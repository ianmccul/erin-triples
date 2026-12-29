# Five pairs determine the sign

A peal of bobs-only Erin Triples would be one round block on all 840
sixes. Let $k$ count the blocks of any cover and $X_r$ indicate selection
of the even starting row $r$. We can read the parity of $k$ directly
from five counts of pairs of starts.

For each selected $r=abcdefg$, look for the following second starts.
Add one when the second start is selected. In the fourth line count
each unordered pair just once, for example by taking the lexicographically
smaller row first.

| Count | Second start | Places | Interpretation |
| --- | --- | --- | --- |
| $z$ | `caebfgd` | `3152674` | The excluded successor $Fr$ |
| $u$ | `bcafegd` | `2316574` | Two adjacent outgoing slots |
| $v$ | `bcadgef` | `2314756` | Two adjacent incoming slots |
| $l$ | `ecbdafg` | `5324167` | Complementary choices at the same slot |
| $m$ | `ecbfagd` | `5326174` | Complementary choices at successive slots |

**Theorem.** Every cover satisfies

$$
                 \boxed{k\equiv z+u+v+l+m\pmod 2.}
$$

Let $\alpha$ count the oriented rear triples at which the matrix of
joint counts is asymmetric modulo two. The last two counts have sum
congruent to $\alpha$. Thus the same test is $k\equiv z+u+v+\alpha$.
There is no need to resolve any Q-set or trace any cycles.

## What would complete the proof?

At a start $r$ the allowed successors are $Pr=caebgdf$ and $Br=caebdfg$.
A course of seven plains is forced if all seven starts are selected
and at each of them at least one of $Br,B^{-1}Pr$ is missing. The
[forced-course criterion](local-sign.md#exactly-when-a-plain-course-is-forced)
is exact.

**Missing implication.** Suppose there is one selected start at every
six, the incoming and outgoing counts agree at every joint, every
singleton pair is allowed, and no course is forced. Prove

$$
                         z\equiv u+v+\alpha\pmod2.
$$

This would make $k$ even. A peal has $k=1$ and cannot contain a
separate seven-six block. The [heptagon conjecture](heptagon.md) would
give more, namely $z-H\equiv u+v+\alpha$ even when courses are forced.
Neither assertion follows just from the five-pair formula, and both
remain open in general. With six sixes missing there is
[a counterexample to the corresponding implication](../other-designs/near-sign.md)
on 834 sixes, showing why the use of the full extent matters.

A [separate count of leader agreements](rear-pairs.md) splits
the sign into three bits. They exhaust the independent pair tests
in a common rear table that vanish on 17 explicit unforced covers
and their reversals.

The partner used in $m$ also specifies a bob in the
[three-joint test](pentagon.md). The latter detects the same individual
contributions as the heptagons on the 34 known patterns.

## Three counts at a rear triple

Use the [two tables](local-sign.md#an-explicit-formula) at each oriented
rear triple $T$. At $r=abcdefg$ the outgoing table at $[dfg]$ has
colour $b$ in row $e$, column $d$. The incoming table at $[efg]$ has
colour $c$ in row $d$, column $e$. Read columns in cyclic order. A
rainbow row uses all three colours, a double row uses exactly two.

Let $C$ count rainbow rows reversed relative to the cyclic front order,
on both sides. Let $M$ count double joints using one plain and one bob,
and let $N_i$ count joints of size $i$. The [cyclic sign calculation](local-sign.md#a-version-that-uses-only-cyclic-orders)
gives $k\equiv\alpha+C+M$. An empty, singleton, pure double, mixed
double or full joint contributes respectively $0,0,1,2,3$ selected
forbidden pairs. So $z\equiv M+N_2+N_3$.

* The term $u$ compares outgoing slots $d\to f$ in the same row,
  asking that the colour advance from $b$ to $c$ around $[abc]$.
  On a rainbow row this gives three for an aligned row and zero
  for a reversed one.
* The term $v$ compares incoming slots $e\to g$ in the same row.
  The slots now go backwards while the colour goes forwards from
  $c$ to $a$. This gives three for a reversed rainbow and zero for
  an aligned one.
* A cyclic word with a repeated pair has one step in each direction
  between distinct colours. Each double row contributes one and
  each constant row zero. Double rows occur $2N_2$ times in total.

There are $280-N_2-N_3$ outgoing rainbows. Thus
$u+v\equiv C+N_2+N_3$, and adding $z$ gives $C+M$.

## The complementary choices

Fix $T$ and use $\nu_{ij}=n_{ij}\bmod 2$ for the outgoing matrix on
the four outside bells. Its diagonal is zero and its row and column
sums are one modulo two. Put $s_{ij}=\nu_{ij}+\nu_{ji}$.
The graph with edges $s_{ij}=1$ has even degrees and an even number
of edges. It is empty or a four-cycle, so opposite edges agree.

An outgoing choice $e\to b$ from $abcdefg$ can be paired with
$a\to c$ from the fourth or fifth line of the table. The orientation
of $(e,b,a,c)$ is fixed by $T$ and evenness of the row. Exchanging the
two directed pairs preserves that orientation. For any two occurrences
of these complementary choices the slots may agree, giving one unordered
pair in $l$, or differ, in which case exactly one of the two slots is
the successor of the other, giving one in $m$.

Thus $l+m$ at $T$ is a sum over three partitions of the four letters.
Each partition $ij|kl$, in the chosen orientation, contributes

$$
     \nu_{ij}\nu_{kl}+\nu_{ji}\nu_{lk}
        =s_{ij}(1+\nu_{ij}+\nu_{kl}).
$$

This vanishes in the symmetric case. Otherwise two partitions contribute.
Changing the chosen orientation adds one on each of those two and
does not affect the sum. Label the two active partitions $12|34$ and
$13|24$. Use the same orientation on both, represented by $(1,2,3,4)$
and $(1,3,4,2)$. Their combined contribution is

$$
 \nu_{12}+\nu_{34}+\nu_{13}+\nu_{42}
      =(1+\nu_{14})+\nu_{14}=1,
$$

using row 1, column 4 and $s_{24}=1$. This proves $l+m\equiv\alpha$
and completes the theorem.

## Why the singleton condition matters at every position

There is a balanced selection with **no complete plain course**, odd
five-pair sum and a single illegal joint. At joint `4516` its only
source is `5647123`. The two allowed successors are `4516372` and
`4516723`, but its only target is `4516237`. This is $Fr$.
Its counts are

| $z$ | $u$ | $v$ | $l$ | $m$ | $\alpha$ |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 299 | 320 | 320 | 196 | 364 | 60 |

This is selection 2 in [the test data](../../data/pair-probes.txt). To obtain it
from the supplied kind 8 replace four starts as follows.

| Remove | Add |
| --- | --- |
| `4513276` | `5143276` |
| `4516723` | `5146723` |
| `5143762` | `4513762` |
| `5146237` | `4516237` |

The permutation obtained by allowing that one forbidden transition and
bobbing complete Q-sets has 20 blocks. At an illegal singleton $z$
counts an extra pair. This explains the change of sign when a forbidden
transition is used. The selection is **not a cover**.

An even relabelling moves `5647123` to any prescribed even row.
All the other conditions are unchanged. Hence dropping even one of
the 2,520 individual tests forbidding a particular singleton pair
invalidates the proposed implication. This statement concerns the
unanchored test, before any symmetry breaking.

Also, selection 1 has $\alpha=29$ and selection 4 has $\alpha=27$.
Both satisfy one start per six and exact integer balance. The fact
that $\alpha$ is even on every known count pattern cannot be inferred
from those two conditions alone.

## How much of the joint parities enters the asymmetry term?

On a four-set $S$ the two orientations of the complementary rear triple
give two edge patterns. Index each pattern by the three partitions
of $S$ as follows. For $ad|bc$ choose the order $abcd$ even relative
to increasing order, and put

$$
 A_{ad|bc}=\nu_{abcd}+\nu_{badc},\qquad
 B_{ad|bc}=\nu_{acbd}+\nu_{cadb}.
$$

Here the subscripts on $\nu$ are joint names. There are four even
choices of the ordered letters with that same partition in positions
$14|23$. They just swap or complement the pair of outside letters
used for each edge test. Thus both values are well-defined. Each
of $A,B$ on $S$ consists of three bits summing to zero, and represents
one of the two asymmetry graphs, with permuted coordinates.

Write $A_S,B_S$ for the first two coordinates and $D_S=A_S+B_S$.
If $w(x)$ is one for a nonzero two-bit vector and zero otherwise,
then $w(x)=x_1+x_2+x_1x_2$ and

$$
   \alpha\equiv\sum_S \bigl(w(D_S)+[A_S,D_S]\bigr),\qquad
   [x,y]=x_1y_2+x_2y_1 .
$$

The difference $D$ is exactly the $\Delta$ of the
[rank computation](../cubes/face-rank.md#splitting-the-eight-dimensions-of-h).
It ranges over a 21-dimensional space. The full pair $(A,B)$ has
dimension 91, verified by binary elimination in [pair_sign.py](../../python/pair_sign.py).
Thus $A$ is arbitrary for fixed $D$. In particular $\alpha$ is affine
for fixed $D$ and zero if $D=0$. Its polar rank is $2\cdot21=42$,
since the determinant pairing is nondegenerate on the 70 coordinates
and $D$ is restricted to a 21-dimensional subspace.

Equivalently the asymmetry correction to $z+u+v$ uses exactly **21
products** of linear forms on this binary space. To construct them
choose coordinates $d_i$ for $D$, expand the displayed expression,
replace $d_i^2$ by $d_i$, and group each monomial by its first $d_i$.
The rank gives the matching lower bound. The [204 products](../cubes/face-parity.md)
concern the larger correction to $z$ alone. A [second factorisation](split-sign.md)
computes $\alpha$ with at most seven tests after either factor is known.

## How short can a pair formula be?

Consider all fixed even place permutations $g\ne1$. Count distinct
unordered pairs $\{r,rg\}$ with both starts selected. Identifying
$g$ and $g^{-1}$ leaves 1,312 functions before imposing any constraints.
An optional additive constant costs nothing in the following tests.

* For the extension of the sign by the [mark formula](../six-ends/boundary.md) to
  one start per six and exact integer balance, five terms are necessary.
  The five-term formula agrees on the whole 931-dimensional binary
  space after complementing the start indicators. Complementing does
  not change the counts modulo two on this space. Each pair graph
  is regular, has an even number of edges, and a selection has even size.
* For actual covers, at least three terms are necessary. On the known
  families three suffice, for example $z+u+v$, since $\alpha$ is even
  there. We do not know whether three suffice for all covers.

The lower bound of five uses just the four balanced selections in the
data file and changes in at most two front cubes at once. Every
replacement uses the same corner counts, so any two replacements
on distinct cubes can be made simultaneously. Record the vector of
all pair counts for the base, the change on replacing one cube, and
the mixed difference on replacing two. Such tests are necessary for
any proposed formula. The mixed difference is bilinear, so bases of
the change spans suffice for it. At the single-cube stage any subset
of the actual replacements already gives necessary tests.

For the second bound use instead the 34 known count families, all
settings in each independent component, and mixed differences between
components, also allowing reversal. These tests suffice *on these
families* since terms have degree at most two and the components
have disjoint supports. The check finds exactly four triples without
an additive constant, identifying functions that agree on all these
covers. Each contains the forbidden-pair function.

In either calculation a column is the list of results for one pair
type, reduced to independent tests. Store all sums of at most two
columns. A formula with at most four terms exists on these tests
exactly when a stored sum plus the desired result is also stored.
For the bound of three it suffices to check direct membership.
The distinction between the two domains is essential.

## Reproduction

Use Python 3.10 or later with assertions enabled. The first two tests
are independent of any external file. The third uses the four selections
stored here. The optional last two also use the
[pinned examples](local-sign.md#reproduce).

~~~sh
python3 -B python/pair_sign.py
python3 -B python/pair_minimum.py --probes-only
python3 -B python/pair_minimum.py
python3 -B python/pair_sign.py "$data"
python3 -B python/pair_minimum.py "$data"
~~~

Each selection in [pair-probes.txt](../../data/pair-probes.txt) has 70 integers,
one per cyclic front triple in lexicographic order. Write each integer
in base three, least significant digit first. Its twelve digits select
rotations of that triple, in lexicographic order of the two distinct
outside bells in places 5 and 4. The remaining two places are fixed by
evenness. The checker rebuilds all 840 rows and recomputes the counts.
