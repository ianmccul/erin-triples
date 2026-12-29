# Two changes to a five-part or seven-part calling cannot suffice

Take any word of 168 plains and bobs, and repeat it five times.
Or take a word of 120 and repeat it seven times. **Changing any two
letters, even at unrelated positions in the 840, cannot give a true
round 5,040 of Erin Triples.** This also holds with fewer changes.
The word being repeated need not itself give a true part or have
a specified part end.

The proof is by hand. It extends the [average of bell labels](../overview/exact-parts.md#five-and-seven-parts)
from the ringing-theory post. A change of call permutes three bells.
For seven parts the **other four** supply all the information needed.
For five parts one case needs a little Euclidean geometry.

A [further finite calculation](three-alterations.md) excludes three
alterations for both five and seven copies. The checks below for one and two
alterations stand independently of that calculation.

Two consequences are worth separating.

* A 5,040 with **any** proper period and just **one** altered call
  is impossible. Group the copies to have a prime number $p$ of parts.
  For $p=5,7$ use this theorem. For $p=3$ the bob total would cease to be
  divisible by three. For $p=2$ cut immediately after the alteration.
  The first 419 letters of each half would agree, contrary to the
  [open-extent argument](../overview/open-extent.md#the-word-cannot-repeat-exactly-up-to-the-gap).
* Even an [open 5,039](../overview/open-extent.md) using all 5,040 rows must differ
  from each of these five- or seven-part plans at **two or more**
  of the 839 calls actually rung. The missing step could be filled
  formally by one of the three successors below. This would use at
  most one additional alteration. The proof permits the third successor
  at an alteration.

The full result is now **at least three alterations for every proper
period**. For an even number of copies group them into halves and
use the [two-interval reduction](two-departures.md) and the
[five-bell calculation](five-bells.md). For an odd number use a prime
divisor, either [three](three-intervals.md), five or seven. There is
a [separate proof for four parts](four-parts.md) which also applies
to an [open extent with one alteration](../overview/open-extent.md#how-near-to-an-exact-part)
among the 839 calls.

## What a change of call can move

At the even start $abcdefg$ the ordinary successors and a third,
formal successor are

$$
 P=caebgdf,\qquad B=caebdfg,\qquad F=caebfgd .
$$

They differ by cycling the last three letters. An extent requires
one start with each ordered suffix $defg$. Ringing a fixed word
commutes with every relabelling of the bells. Accordingly, after
altering a letter the subsequent rows differ from the original ones
by a single 3-cycle of **labels** until the next alteration.

Write $p=5$ or $7$. Rotate the proposed word and the actual calling
together so that an alteration is the last call of the whole. Relabel
the starting row to rounds. Let $g$ take rounds to the row after one
unaltered copy. Thus the unaltered copies start at $1,g,\ldots,g^{p-1}$
in permutation notation. The permutation $g$ is even since a six
contains six odd changes.

Let $C$ be the row we would reach at the finish if we restored just
the last call. Since the actual finish is rounds, $C$ cycles bells
5, 6, 7 in some order. Write $D$ for the 3-cycle introduced by the
earlier alteration, or the identity if there is none. With products
acting from right to left we have

$$
                              D g^p=C .
$$

## Why the unaltered copies must return to rounds

Put $G=\langle g,C\rangle$, which also contains $D$. For each fixed
position in a copy, all $p$ actual suffixes lie in one orbit of $G$.
Indeed they have the form $g^i s$ or $Dg^i s$ for the suffix $s$
in the first unaltered copy. Every orbit size must therefore be a
multiple of $p$. Hence $p$ divides the order of $G$.

Suppose the order of $g$ were prime to $p$. Then $g$ would be a
power of $g^p=D^{-1}C$, so $G=\langle D,C\rangle$.

* For $p=7$ the two 3-cycles move at most six bells between them.
* For $p=5$ they must together move at least five bells. Disjoint
  3-cycles generate a group of order nine. If their supports meet
  in just one bell, $D^{-1}C$ is a 5-cycle, contradicting the
  assumption on $g$.

Thus $g$ has order divisible by $p$. On seven bells an even permutation
with this property is a single $p$-cycle. Consequently $g^p=1$ and
**$D=C$**. This already excludes one alteration. With two alterations
the actual list of starts is obtained by applying $C$ to just one
interval of the unaltered list.

## The discrepancy of the unaltered list

Let $v(s)$ be the number of occurrences of suffix $s$ in the full
unaltered list, less one. We know two things even if the list is false.

$$
       gv=v,\qquad v+Cv+C^{-1}v=0.                         \tag{1}
$$

The first follows from the $p$ copies. The second holds because
the alteration preserves the total on each $C$-orbit, and the actual
list uses every suffix once. Here a permutation acts on functions by
$(gv)(s)=v(g^{-1}s)$.

Label the moving bells modulo $p$ in the order of $g$. Our counter
at each start is the average of the labels of the moving bells in the
first four places. Each step replaces $d$ by $e$ in that set. Let its
increment be $\delta(defg)$. It depends only on the suffix, and
$\delta(gs)=\delta(s)$. On a single unaltered copy the total increment
must be **one**, since $g$ adds one.

Each $g$-orbit $O$ on suffixes has size $p$. At any $s\in O$ the
number $1+v(s)$ counts how many times the first unaltered copy visits
$O$. Therefore we must have

$$
                 1=\sum_O(1+v(s))\delta(s)=\sum_O v(s)\delta(s)
                 \quad\bmod p.                          \tag{2}
$$

The constant term cancels by pairing suffixes $defg$ and $edfg$,
which interchanges the two averages. This also proves the unaltered
case directly. With no changes the return forces $g^p=1$ and truth
forces $g\ne1$, so $v=0$ is impossible by (2).

## Seven parts

All seven bells move, so $\delta=(e-d)/4$ using the labels modulo
seven. The four bells outside the support of $C$ still occur in every
specified ordered pair of fourth and fifth places exactly 20 times in
the unaltered list. A change of labels by $C$ does not touch them.

Every nonzero difference $i$ occurs among those four labels. Indeed
the four and their translate by $i$ have at least one point in common.
Applying powers of $g$ now shows that **every** ordered pair in
fourths and fifths occurs 20 times. Each copy thus has 20 occurrences
of each nonzero difference. Their sum modulo seven is zero, a
contradiction.

## Five parts

Here $g$ has two fixed bells. There are three cases according to
how many of the five moving bells $C$ touches.

### One moving bell

Call the fixed bells 6 and 7, the other bell touched by $C$ 5, and
let $\sigma$ exchange 6 and 7. We claim $v(\sigma s)=-v(s)$.

* If neither fixed bell occurs in $s$, use a power of $g$ to put
  5 outside the suffix. It is now fixed by $C$ and (1) gives zero.
* If just one occurs, again put 5 outside. The three suffixes in (1)
  are the given suffix, its image under $\sigma$, and one containing
  neither fixed bell. Their sum gives the claim.
* If both occur, put 5 outside as before. The other two suffixes in
  (1) each contain just one fixed bell. Add (1) for $s$ and $\sigma s$.
  Those other terms cancel since $\sigma C\sigma=C^{-1}$.

These rotations are legitimate since $\sigma$ commutes with $g$.
The increment ignores the distinction between the fixed bells.
Pairing $O$ with $\sigma O$ now makes the last sum in (2) zero.

### Two or three moving bells

In this paragraph $G_0$ can be any generator of $\langle g\rangle$,
and $S$ can be either $C$ or $C^{-1}$. Both equations (1) still apply.
Number the moving bells along $G_0=(12345)$. With two moving bells
choose the generator to make them consecutive. With three, make the
remaining two consecutive. This gives the following small table.

| $S$ | $j$ | $A=G_0^j S^{-1}$ | $G_0 S$ |
| --- | ---: | --- | --- |
| $(123)$ | 1 | $(145)$ | $(13245)$ |
| $(126)$ | 2 | $(164)(235)$ | $(1345)(26)$ |

Regard $v$ as a real vector with 840 coordinates. A relabelling
preserves lengths and inner products. By (1),

$$
  \langle v,Av\rangle=\langle v,S^{-1}v\rangle=-\|v\|^2/2.
$$

Since $A^3=1$, the three vectors $v,Av,A^{-1}v$ have the same
length and all three pairwise inner products are $-\|v\|^2/2$.
Their sum has squared length zero. Also $A^{-1}v=S v$. Comparing
their sum with (1) gives

$$
                G_0^j S^{-1}v=Av=S^{-1}v .
$$

Thus $G_0$ fixes $S^{-1}v$ as well as $v$, and fixes $Sv$ by (1).
On these three vectors $G_0 S$ acts exactly as $S$. But the order
of $G_0 S$ is five or four, prime to three. It follows that $Sv=v$,
and then (1) forces $v=0$. This again contradicts (2).

## An independent finite verification

Run `python3 -B python/almost_parts.py`. The [checker](../../python/almost_parts.py)
first fixes $C=(567)$ and tries all 2,520 even $g$, deriving $D$ from
the return equation. Of 539 and 791 passing that equation for five
and seven parts, respectively 504 and 720 pass the orbit-size test.
All are single $p$-cycles with $D=C$.

It then fixes the canonical $g$ and tests all 35 supports for $C$.
Give each $g$-orbit an unknown $v_O$. For each $C$-orbit $B$ the
row with entries $|O\cap B|$ has dot product zero with $v$. Over
the field of $p$ elements the row of increments $\delta$ belongs
to the span of these rows in all cases. The ranks at five are 168
on 30 supports and 158 on the other five. At seven all ranks are
120. Thus (2) fails independently of the geometric argument.

## An arbitrary last call in each copy

There is another useful way to specify almost repeated parts. Require
all the copies to agree in **every column except one**, allowing *any*
mixture of plains and bobs in that column. Rotate it to the last
column. For two, three or five copies the minority consists of at
most one, one or two calls respectively. If it is nonempty the
preceding results exclude a peal. Exact repeats are covered by the
[exact-parts arguments](../overview/exact-parts.md).

For seven copies there can be three minority calls. Take as the plan
the majority word and let $g$ be its effect. Let $s=(567)$ or its
inverse, chosen so that the minority word has effect $gs$. A part
beginning at a row $x$ ends at $xg$ or $xgs$. Closure gives
$$
                    t_1t_2t_3\,g^7=1,\qquad
                    t_j=g^{i_j}s g^{-i_j},
$$
where $1\le i_1<i_2<i_3\le7$ are the three indices. This is obtained
by moving each power of $g$ to the right in the product.

As before, seven divides the order of $\langle g,s\rangle$ because
the seven copies of each suffix position belong to a single orbit.
If $g$ had order prime to seven, $g$ would be a power of $g^7$.
Thus $g$ and $s$ would both belong to the group generated by the
three $t_j$. This group must be transitive on the seven letters.
Indeed a group of permutations of seven letters whose order is
divisible by seven contains a 7-cycle.

The supports of the three 3-cycles would then have to connect all
seven letters. Adding a 3-cycle can merge at most three components into one. Starting with seven individual letters and ending
with one component, each of the three steps must merge three different
components. Multiplying the permutations in that order joins three
different cycles each time, so $t_1t_2t_3$ is a 7-cycle. This contradicts
its being $g^{-7}$ for such a $g$.

Consequently $g$ itself is a 7-cycle and $t_1t_2t_3=1$. The first two
3-cycles must have product a 3-cycle. They share at least two letters
and all three supports lie in one four-set.

But these supports are three distinct translates of one triple on a
circle of seven. Two distinct translates sharing two points must be
three consecutive points shifted one step, using the difference of
their translates as step. Indeed two of the points have their
successors in the original triple, forming a three-point chain.
Their union is four consecutive points, containing only two
three-consecutive-point translates. A third translate cannot fit.
This proves the claim for seven copies as well.

For an independent check, [the program](../../python/almost_parts.py) tries the products for all
even effects $g$ and every nonconstant choice of the last column for
five and seven parts. No product is the identity with distinct part
heads. For three parts the bob total alone excludes a mixed column.
