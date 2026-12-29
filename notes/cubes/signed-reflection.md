# Reversing the signed rectangles

At the four corners of each of the [1,260 rectangles](orbit-rectangles.md)
add the two opposite start indicators and subtract the other two.
Keep the integer answer. When renaming bells carry the signs along
with the rows.

**For any cover with an odd number of blocks, the symmetry group
of these 1,260 numbers has odd order.** In particular a peal could
have no reversal symmetry even of the signed numbers. This allows
the positions of the starts to change.
Throughout, an odd relabelling includes reading the ringing backwards.
The [odd-order calculation](signed-cycles.md) shows that this group
is precisely the symmetry group of the starts in any odd cover.

Here is a more precise result for the difficult reflection
$g=(23)(45)(67)$. On even starts this means
$$
               R(abcdefg) = g(acbedgf).
$$
If these signed numbers stay the same and the starts change at all,
the cover consists of **60 plain courses and 84 blocks of five bobs**.
There are exactly 120 labelled examples with changed starts, all
having the same design up to relabelling. Every other cover invariant
in these numbers under $R$ has the starts themselves invariant.

## Why this is the last involution

The difference of the indicators of two covers is balanced at each
joint. By the [integer rectangle calculation](orbit-rectangles.md#signed-rectangles)
its alternating sums vanish if and only if it is an integer sum
of whole plain courses and bob orbits. Reducing the difference
modulo two gives a sum of the same orbits modulo two.

For a double transposition, or a single transposition with reversal,
the [binary sign argument](../six-ends/boundary.md#a-symmetry-obstruction-for-a-peal)
then makes the number of blocks even. A triple transposition with
reversal is conjugate to $R$. If the starts stay the same, the
[direct search on symmetric starts](../exact-parts/start-symmetry.md#excluding-every-reversal)
gives 1,048,710 choices of starts in patterns 10, 17, 23 and 35.
By the [parity calculation](../block-parity/local-sign.md#what-the-census-check-establishes)
every one gives an even number of blocks. The calculation here
adds exactly 120 further choices, all of which have 144 blocks.
The combined total for this reflection is **1,048,830**.

This exhausts all involutions on seven bells. A finite group of even
order contains an involution, by pairing each element with its inverse.
An odd relabelling has even order, so its powers would also give an
involution.

## A small range of integers

Make a vertex for each of the 360 plain courses and 504 bob orbits.
Join $C(r)$ to $L(r)$ by edge $r$ when the two orbits meet in
start $r$. For a selection $X$ with the specified symmetry of the
signed numbers there are integer heights $v$ satisfying
$$
      z_r = X_r-X_{Rr}=v_{C(r)}-v_{L(r)}.                 \tag{1}
$$
Indeed this is the sum of whole orbits above, negating the
coefficients of the bob orbits. The graph is connected. Two choices
of heights can differ only by an additive constant. Set the height of
the plain course through rounds to zero.

The reflection reverses both calls, preserving their types. It fixes
rounds, so $v_{Ri}=-v_i$ at every vertex $i$. This follows by applying
(1) after reflection and using the normalization. Thus all fixed
vertices have height zero. Neighbours differ by at most one. Counting
vertices by distance from the fixed ones gives a particularly small
range for each variable.

| Distance | Plain and bob vertices together | Allowed heights |
| ---: | ---: | --- |
| 0 | 48 | 0 |
| 1 | 192 | $-1$ to $1$ |
| 2 | 312 | $-2$ to $2$ |
| 3 | 312 | $-3$ to $3$ |

Of the 48 fixed vertices, 24 are plain courses and 24 bob orbits.
Keep one variable for each of the remaining 408 pairs.

## Why only six tests suffice

On each ordered suffix $s$, both lists supply exactly one start,
so we have the extra equations
$$
             \sum_{r\text{ ending in }s}
                      (v_{C(r)}-v_{L(r)})=0.             \tag{2}
$$
Take the 48 relabellings commuting with $g$, including reversal on
the odd ones. They preserve these equations and act on the heights
by permuting vertices. The program checks their effect on every
plain and bob arrow and on every suffix.

Use the following six orbits of plain courses under these
relabellings, in order. The course in the first column is specified
by one of its starts. The last column bounds the dimension left
after setting that orbit and all the preceding ones to zero.

| Start | Course number | Courses in orbit | Dimension at most |
| --- | ---: | ---: | ---: |
| `1243657` | 13 | 48 | 68 |
| `1245673` | 16 | 48 | 44 |
| `1243765` | 14 | 48 | 21 |
| `1245736` | 17 | 48 | 4 |
| `1246753` | 20 | 24 | 1 |
| `1234675` | 1 | 24 | 0 |

For these bounds use elimination modulo 11 on (2) and the
antisymmetry equations. Every minor nonzero modulo 11 is nonzero
over the rationals. The last zero therefore forces all integer
heights to vanish.

If the starts change, some height differs from zero. Consider the
first nonzero orbit in the table. It contains a positive height,
since the reflection pairs the signs within each orbit. By a
relabelling from the 48 we may require a positive height at its
listed course and zeros on all preceding orbits.

## The 120 answers

Start with [the design made from whole orbits](orbit-rectangles.md#checking-the-zero-list-on-covers).
It has 126 labelled images. Six are fixed by $R$. In the other 120
we obtain the following differences.

| Changed starts counted on both lists | Sixes begun differently | Labelled examples |
| ---: | ---: | ---: |
| 968 | 484 | 12 |
| 1,000 | 500 | 24 |
| 1,064 | 532 | 24 |
| 1,180 | 590 | 48 |
| 1,344 | 672 | 12 |

The 120 height lists are distinct. Each forces its entire selection
of starts. To check this, (1) specifies both bits at every nonzero
difference and gives equality everywhere else. In each suffix and
joint discard incompatible choices and keep every bit on which the
remaining choices agree. Repeat until all 2,520 bits are determined.

## Excluding further solutions

Each of the six tests imposes (1) and the range of each height.
For the starts impose one start on every suffix and the
[local matching conditions](../block-parity/local-sign.md#the-short-proof-of-locality)
on all 840 joints. In particular the starts may break the symmetry
of the counts, and calls at full joints are free. Equation (2) is
automatic. Here are two ways to impose the constraints.

* **Thresholds.** Represent a height by the ordered tests $v_i\ge t$.
  On an edge $ij$ require that $v_i\ge t$ implies $v_j\ge t-1$.
  If $v_i\ge t>v_j$ require $X_r=1$ and $X_{Rr}=0$.
  Conversely $X_r=1$, $X_{Rr}=0$ and $v_j\ge t$ imply $v_i\ge t+1$.
  Include the three rules in the other direction as well. Use the
  17 allowed selections at each joint. Remove the 120 specified
  lists of heights.
* **Direct choices.** Use one variable for every possible height
  and require exactly one. Try each pair of endpoint heights in (1).
  A difference of magnitude greater than one forbids the pair.
  At each selected start require exactly one outgoing and one
  incoming arrow, imposing neither at absent starts. Exclude each
  of the 120 selections directly by its 840 chosen starts.

Both calculations leave no further answer. This is a finite
solver check. It requires no assumption that any catalogue of
covers is complete.

## Reproduction

Use Python 3.10 or later with `python-sat`. With no numbers after
`--cases` the program checks just the examples, the propagation,
the symmetries and the rank bounds.

~~~sh
python3 -B python/signed_reflection.py --cases
python3 -B python/signed_reflection.py
python3 -B python/signed_reflection.py --direct
~~~
