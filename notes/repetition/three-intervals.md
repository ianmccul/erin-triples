# Two alterations cannot rescue a three-part plan

**Take any 280 calls of Erin Triples and write them out three times.
A bobs-only peal would have to differ from the result in at least
three positions.** The plan can be false and its first part can end
anywhere. The two alterations can be in different places in their
respective parts.

The calculation uses the [independent exclusion of exact three
parts](../exact-parts/start-symmetry.md#the-three-part-case). The additional search
never has to follow more than **30 of the 280 planned sixes**.

In fact the two alterations can even use the formal third successor
$F$. Hence any [open 5,039](../overview/open-extent.md) at six boundaries that
visits every row must differ from the first 839 calls of such a plan
in **at least two places**. Closing the gap formally would cost at
most one extra alteration. To see why a single alteration is impossible
even with $F$, give $P,B,F$ the values $0,1,2$. Their sum over the
840 calls must be [zero modulo three](../overview/open-extent.md#which-of-the-three-occurs),
as it is in the unaltered plan.

## Two cuts

Use suffixes $defg$ to name the sixes. The plan allows just the
first two of
$$
       P(abcdefg)=caebgdf,\quad B(abcdefg)=caebdfg,\quad
       F(abcdefg)=caebfgd.
$$
Rotate the actual calling and plan together so the alterations come
at calls $k$ and 840, numbered from one, with $1\le k\le420$.
Write $H$ for the initial row and $g$ for the relabelling taking $H$
to the result of ringing one planned part. We take $H$ even.

Use composition from right to left. Since a change of call cycles
three bells, the actual starts are those of the plan for the first
$k$ starts and their images under a 3-cycle $D$ for the remainder.
Restoring just the last call would give $Dg^3 H=C H$ where $C$ cycles
the last three bells of $H$. Use even relabelling to put $C=(576)$.
Thus $D=Cg^{-3}$. There are 72 possible rows $H$.

Put $\tau=Cg^{-1}$. Consider the three suffixes of a given column
of the plan, one from each of the three copies. Write $s$ for its
suffix in the first planned part and number the columns from one.
The table gives the actual suffixes, writing a relabelling for its
action on $s$.

| First alteration | First interval $X$ | Suffixes for $X$ | Suffixes for the remaining interval $Y$ |
| --- | --- | --- | --- |
| $k\le280$ | First $k$ columns | $1,Dg,\tau$ | $D,Dg,\tau$ |
| $k>280$ | First $k-280$ columns | $1,g,\tau$ | $1,Dg,\tau$ |

Each orbit of $\langle g,C\rangle$ on suffixes must have size
divisible by three. Try all 2,520 even $g$. The 3-cycle condition on
$D$ leaves 423, or 26 up to conjugation by the 36 even permutations
commuting with $C$. The orbit test leaves 18.

* In two cases $g$ is a single 3-cycle disjoint from $C$. The 24
  suffixes fixed by $g$ are preserved as a set by $D$. Columns there
  have a repetition, yet no other columns can supply those suffixes.
* In two cases $g$ has order six. A comparison of just three bells
  will exclude these.
* In fourteen cases $g$ is a pair of 3-cycles. Here $D=C$ and
  $g^3=1$. Each $g$-orbit on suffixes has size three.

## The comparison for order six

Allow both parities of starting row. Both cases can then be labelled
so that
$$
 g=(123)(45)(67),\quad D=(475),\quad \tau=(132)(475).
$$
For each orbit of $\langle g,C\rangle$, partition the suffixes into
triples by the table. Try every triple containing the least uncovered
suffix, then continue on the remainder. If $k\le280$ the orbit
containing `4567`, of size twelve, has no partition.

Suppose $k>280$. Let $A$ be the row between $X$ and $Y$ in the planned
part. The 3-cycle $D$ acts on the rear of $gA$, so the rear set of
$A$ is the support of $g^{-1}Dg=(456)$. Thus the rear sets of
$H,A,gH$ are $567,456,467$. All three rows have bells 1, 2, 3 in
the first four places.

Use the comparison of the [two-part argument](../overview/exact-parts.md#two-parts).
Let $K$ count how many of 1 and 2 beat 3 in this comparison.
Write $[ijk]$ for the indicator that the rear three bells have that
cyclic order. For $j=4,5,7$ put
$$
     b(j)=[12j]-[13j]+[1j2]-[23j].
$$
Use these two counters modulo three on the **planned** starts.
$$
 L_X=K-b(4)+b(5)-b(7),\qquad L_Y=K+b(4)-b(5)-b(7).
$$
Each increment depends only on the suffix. This follows from the
[comparison and tail identities](../exact-parts/additive-counters.md) and is also
checked on all 5,040 initial rows, for both successors.

For every partition on a single orbit the total of the increments
of $L_X$ on its $X$ columns is zero, and so is the total for $L_Y$
on its $Y$ columns. The small checker verifies the two sums for
each of the following partitions, without combining different orbits.

| Size of orbit | Number of orbits | Partitions per orbit |
| ---: | ---: | ---: |
| 12 | 2 | 6 |
| 12 | 8 | 24 |
| 36 | 20 | 120 |

The correction terms all vanish at $H,A,gH$. Telescoping gives
$K(H)=K(A)=K(gH)$ modulo three. But the comparisons within the
first four places are a strict total order. The rank of 3 among
$1,2,3$ in $gH$ is the rank of 2 in $H$, necessarily different
from that of 3 in $H$. The three ranks are distinct modulo three.

## The discrepancy for order three

If $k\le280$ the last two copies are both relabelled by $C$ at every
column. Two columns from the same $g$-orbit would both take two of
the same three suffixes under that common relabelling. Therefore one
planned part visits all 280 orbits once. Repeating the plan gives a
true exact three-part with return $g^3 H=H$, already excluded.

Assume now $k>280$, with $r=k-280$ between 1 and 140. As above $A$
is the planned start after $r$ calls. Its image $gA$ has rear set 567.
Let $\lambda(s)$ be one if $s$ occurs among the first $k$ unaltered
starts and zero otherwise. Write $v(s)$ for the number of visits to
$s$ in all 840 **planned** starts, less one. Then
$$
 v(gs)=v(s),\qquad v(s)=\lambda(s)-\lambda(Cs).
$$
Indeed the planned visits in the remaining interval become actual
visits at $Cs$, contributing $1-\lambda(Cs)$ to the planned count at
$s$. Thus $v$ takes values $-1,0,1$ and sums to zero on every
$C$-orbit. It is nonzero somewhere, since otherwise the plan gives
a true exact three-part.

In one planned part a $g$-orbit has $1+v$ visits. Each $X$ visit at
$s$ supplies both $s,gs$ before the alteration, and each $Y$ visit
supplies just $s$. In the altered interval each $Y$ visit supplies
two of the same three relabelled suffixes. There is room for at most
one visit of each kind. Consequently the possibilities are exactly
the following, up to cyclically rotating the three entries together.

| $v$ | Planned $X$ visit | Planned $Y$ visit | $\lambda$ on $(s,gs,g^2s)$ |
| ---: | --- | --- | --- |
| $-1$ | None | None | 000 |
| $0$ | $s$ | None | 110 |
| $0$ | None | $s$ | 100 |
| $1$ | $s$ | $g^2s$ | 111 |

In particular, for $v=0$ the three bits cannot all agree. If
$v(s)=0$ and $v(Cs)$ is nonzero, $\lambda(s)=\lambda(Cs)$ is forced,
one for a positive successor and zero for a negative one.

### Finding all possible discrepancies

The binary support of $v$ must have even sum on every $C$-orbit.
Solve these linear equations over the field of two elements with
one unknown per $g$-orbit. For each nonempty support the two nonzero
terms on an affected $C$-orbit must have opposite signs. Assign all
signs subject to this rule. Reject a zero vertex if its three bits
are forced equal by the preceding test.

In eight of the fourteen cases this alone forces $v=0$.
The check is separate for each orbit of $\langle g,C\rangle$.
In four cases the sizes are 3 and 9, in the other four 12 and 36.
At most sixteen binary supports arise on any of these orbits.

For the last six cases add 91 integer equations. Take the 70 cyclic
tail indicators, the 20 comparisons apart from the pair 12, and
half the sum of all 21 comparisons after subtracting one. For
each counter the increment $\delta(s)$ depends only on the suffix
and sums to zero over the 840 suffixes. As the full unaltered plan
closes, even if false, it gives
$$
                      \sum_s v(s)\delta(s)=0 .
$$
Use these equations modulo two as well as over the integers.
For a binary support, connect the two active vertices of each
affected $C$-orbit. Check that the graph is bipartite and try both
signs independently on every connected component.

## Checking planned paths

For each remaining $v$ use two sets of binary variables, indicating
the planned starts of $X$ and of $Y$. At each suffix take at most one
of the three possible rotations per interval. Use the table for
$v$ and also require $\lambda(s)-\lambda(Cs)=v(s)$ for each $s$.

Select one of the 72 possible heads $H$ and one of the 72 possible
cuts $A$. The three lists for $H,A,gH$ are disjoint in these six
cases. For the two paths the sets of incoming targets must be
$$
                 X-H+A,\qquad Y-A+gH.
$$
Here $X,Y$ denote the sets of planned starting rows. The head
belongs to $X$ and the cut to $Y$. The suffix of $gH$ occurs in
the second copy before the alteration, hence cannot occur in the
first part. At each joint in each interval, give the outgoing
starts and the incoming targets the usual [17 possible patterns](../exact-parts/start-symmetry.md#direct-test-of-a-group).
Only ordinary plains and bobs are used in the plan.

For each local table remove entries that disagree with a fixed bit.
An empty table kills the branch. Force every bit on which all the
remaining entries agree, and repeat. After these deductions try
every surviving head. Follow both ordinary successors, never
repeating a suffix. At each possible cut try entering $Y$ and also
continuing $X$ if its length will not exceed 140. At every step
require the next row to be selected in that interval. These are
necessary conditions. A path reaching a possible finish would
stop the checker with an error.

| $g$ as the image of `1234567` | Binary dimension | Nonzero signed vectors | Survive initial tables | Admit a head | Prefixes visited | Longest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `1356274` | 16 | 5,324 | 246 | 191 | 819,627 | 30 |
| `1357246` | 16 | 5,324 | 246 | 200 | 807,669 | 28 |
| `1456723` | 16 | 5,324 | 246 | 193 | 824,207 | 29 |
| `1457632` | 16 | 5,324 | 246 | 187 | 811,687 | 28 |
| `2546137` | 22 | 506 | 18 | 12 | 1,616 | 11 |
| `2563147` | 22 | 506 | 18 | 14 | 1,617 | 11 |

No search reaches 280. The lengths are for prefixes meeting all
these necessary tests. They do not bound an ordinary true touch.

## Reproduction

The first Python command checks the classification, order-six
counters, small orbits and binary dimensions. The second also
enumerates the large supports, signs and paths. The solver uses
[the common table code](../../cpp/interval_tables.hpp). No example data are
used. The exact three-part ingredient has its [own reproduction
commands](../exact-parts/start-symmetry.md#reproduction).

~~~sh
python3 -B python/three_intervals.py
g++ -O3 -march=native -std=c++20 cpp/three_intervals.cpp -o /tmp/erin-three
python3 -B python/three_intervals.py /tmp/erin-three
~~~
