# Why multiplying an overlap by a third block is still insufficient

The [two 180s which join into a 360](../round-blocks/four-starts.md) give a limit
on parity proofs. The earlier calculation allowed a **constant**
weight on each clash between two blocks. Here the weight on each
clash can depend on **every other block**, provided the dependence
is affine over the field of two elements. Even with that freedom,
the proposed proof is impossible.

This is a limitation on one way of proving the result. The 329
fillings used below are formal sums. None of them is an extent.

## What the proof would have to show

Use one Boolean variable $x_C$ for each possible true round block
of whole sixes containing both a plain and a bob. Allow the block to
be as long as a peal. An overlap means that two distinct blocks
use a common six, identified by its four-bell suffix. Take

$$
       g_s=1+\sum_{C\ni s}x_C,\qquad h_{CD}=x_Cx_D
                   \quad(C,D\text{ overlapping}).
$$

Simultaneous zeros of all these polynomials are exactly the covers
with neither pure plain nor pure bob blocks. Indeed an odd number
of selected blocks must use each six, and at most one can use it.

Consider either of two targets $T$.

* $\sum_C x_C$ is the block parity itself.
* The [five-pair sum](../block-parity/pair-sign.md) $z+u+v+l+m$, with each start
  bit $X_r$ replaced by the sum of the $x_C$ for blocks using
  that start, gives the same answer on true covers.

**Theorem.** Neither target has an identity on Boolean inputs of the form

$$
    T=\sum_s p_s(x)g_s+
      \sum_{C,D\text{ overlapping}} (a_{CD}+\sum_E b_{CDE}x_E)h_{CD}.
$$

The $p_s$ are completely unrestricted. The coefficients $a,b$
may distinguish all labels and all calls. Thus even a proof that
eliminates the linear equations first, then uses the clashes with
multipliers of degree one, would fail. The theorem does not address
arbitrary higher-degree multipliers, integer inequalities, or
arguments using the requirement of a single connected circuit.

## An odd family of formal fillings

Let $A$ be the two 180s and $B$ the single 360 in the
[calling file](../../callings/four-starts.txt). They cover the same 60 sixes.
Call the other 780 sixes $U$.

There are 1,020 individual true round blocks in the construction,
all avoiding the 60 sixes. Each is a relabelling of one of the
following short words.

| Word | Changes | Blocks used |
| --- | ---: | ---: |
| `BBPBP` twice or `BBBPP` twice | 60 | 561 |
| `BP` seven times or `BBPPPPP` twice | 84 | 298 |
| `BBBBP` three times | 90 | 161 |

The [data](../../data/block-moments.txt) specify 329 lists of these blocks.
The last column is a binary mask printed in hexadecimal. Low bit
one means the block belongs to the first list. Two facts are checked
directly by [ringing the blocks and comparing the masks](../../python/block_moments.py).

1. For each suffix in $U$, the XOR of all masks for blocks containing
   it is 329 ones. Thus each list uses every suffix an **odd** number
   of times. The total number of sixes per list ranges from 5,416 to
   6,636, counting repeats.
2. For each of the **64,424** overlapping pairs of blocks, the AND
   of their two masks has **even** weight. Thus that pair occurs
   together in an even number of lists.

Only these two properties and the odd number of lists are needed
for the first target.

## Sum 658 evaluations

For each list $L$ evaluate the proposed identity at $L+A$ and
at $L+B$. Set all unlisted variables to zero. Add all the answers
modulo two.

Every $g_s$ vanishes at every evaluation. Every nonzero clash
is internal to $L$ and therefore has the same value in the two
evaluations. The sum of its two affine weights is a constant
depending only on $A,B$ and the coefficients. By property 2 the
total contribution of that clash is zero. Thus the right side sums
to zero.

The first target changes by one for each of the 329 lists. Its
total is one. For the second target, let $Q$ denote the quadratic
five-pair expression. The difference

$$
                       Q(L+A)+Q(L+B)
$$

is affine in $L$, since all the terms quadratic in $L$ cancel.
The sum of an odd number of evaluations of an affine function
is its value at the XOR of the inputs. In that XOR exactly 338
blocks remain. Using the XOR of their start bits gives the following
figures after adjoining each alternative.

| Inner choice | $z$ | $u$ | $v$ | $l$ | $m$ | Sum mod 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Two 180s | 515 | 500 | 500 | 241 | 509 | 1 |
| One 360 | 516 | 500 | 500 | 244 | 506 | 0 |

The second target also sums to one. The individual parities in
the table need not give the actual number of blocks modulo two
on overlapping lists. Only the difference was used.

## Consequence for proofs using starts and steps

A variable for a start, an arc, or a specified passage at a specified
start can be replaced by the sum of the block variables that supply
it. A passage is read around the circuit when necessary. Ordinary
flow and window marginal equations then hold on every list, by
addition over individual circuits. Equations requiring one choice
per six hold modulo two on the lists with $A$ or $B$ adjoined.

When two prescriptions disagree on a shared six, their product
expands into a sum of block clashes. No individual block can supply
both. An affine weight on such a product is still affine after the
substitution. Also a passage of seven plains or five bobs occurs
in none of these blocks. Thus these linear rules and affine-weighted
clashes cannot prove the five-pair sum zero either. This conclusion
concerns variables for passages with linear marginal equations.
Extra nonlinear constraints on them have to be considered separately.

## How the lists were found

This search is not needed to verify the result. Let $D$ be the
binary matrix with the 780 outside suffixes as rows and candidate
blocks as columns. The column of a block marks its suffixes. Write
$b$ for 780 ones. Seek a symmetric binary matrix $M$ with diagonal
$t$ satisfying

$$
  Dt=b,\qquad DM=bt^{\mathsf T},\qquad
  M_{ij}=0 \quad\text{on overlaps }i\ne j.
$$

These are linear equations. If $M=\sum_j L_j L_j^{\mathsf T}$
for an odd number of lists with $DL_j=b$, they are exactly the
required first and second moments. Conversely any such matrix
has this representation.

To see this, put $K=M+tt^{\mathsf T}$. Then $K$ is symmetric with
zero diagonal and $DK=0$. If $K_{ij}=1$ take columns $u,v$ at
$i,j$ and add $uv^{\mathsf T}+vu^{\mathsf T}$ to $K$. The two
columns and their rows become zero. Repeat to obtain an expression
for the original $K$ as a sum of these terms. Begin with the one
list $t$. For each term replace one existing list $L$ by

$$
                       L+u,\quad L+v,\quad L+u+v .
$$

All three still solve $DL=b$. Their three outer products sum to
$LL^{\mathsf T}+uv^{\mathsf T}+vu^{\mathsf T}$. This constructs
the desired lists.

For a smaller linear calculation, take a particular solution $t_0$
and a matrix $Z$ whose columns form a basis of the kernel of $D$.
Vary a symmetric matrix $C$, set $w=Z\operatorname{diag}(C)$ and try

$$
 M=t_0t_0^{\mathsf T}+wt_0^{\mathsf T}+t_0w^{\mathsf T}
                    +ZCZ^{\mathsf T}.
$$

It suffices to impose the overlap equations. Here $t=t_0+w$.
The successful search used 1,160 candidate blocks, rank 690 for
$D$, and 110,685 variables in $C$. The 83,498 overlap equations
had rank 70,240. One solution gave $K$ of rank 328, hence 329 lists.
The 140 unused blocks were dropped from the supplied data.

## Verification

The verification requires Python 3.10 or later with the standard
library. It uses neither the catalogue nor a linear solver.

~~~sh
python3 -B python/block_moments.py
~~~
