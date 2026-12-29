# How many sixes must start differently?

Consider any two collections of true round blocks of Erin, formed of
whole sixes, with the **same sixes** used once in each. This need
not be a full extent. Require that they have the [same class of
starts](../cubes/orbit-classes.md). In other words we can turn one set of
starts into the other by toggling whole plain and bob orbits, taking
symmetric differences. The intermediate sets need satisfy no conditions.

**Theorem by finite computation.** If the starting rows differ at all,
they differ on at least **108 sixes**. Equality has a unique shape up
to relabelling and reversal. The [two ways of ringing 1,188 rows](../round-blocks/orbit-exchange.md)
attain 108, as do some pairs of single round blocks.

For a **full extent** the corresponding lower bound is **133 sixes**.
The known [pair of kinds 2 and 3](../cubes/orbit-classes.md#how-to-find-the-partner)
differs on 240. We do not know the sharp bound on a full extent.

## Looking at one bell

Let $X,Y$ be the sets of even starts and $Z=X\triangle Y$. A six
with a different start contributes two rows to $Z$. Write $t_b$ for
the number of rows of $Z$ with $b$ leading. Then

$$
             t_b=0\quad\text{or}\quad t_b\ge36.
$$

For a full extent **$t_b=36$ is also excluded**. Since the weights are
even, a nonzero value then has to be at least 38. Here we count the
two lists together. Each full list has 120 entries, so at least 19
entries in each list would have to be replaced. An even relabelling
lets us take $b=1$.

To obtain the theorem, sum over the seven bells. If every $t_b$ is
positive then $|Z|\ge7\cdot36=252$ in general and $|Z|\ge7\cdot38=266$
for a full extent. If some $t_b$ vanishes, the
[first part of the unchanged-leader calculation](../block-parity/same-place.md#when-the-leaders-agree)
applies. That calculation only needs the two suffix selections to
change together and the joints to balance with allowed matches. An
unchanged suffix can be unused in both. Of its 370 candidates the
smallest nonzero ones have weight 216 and form a single orbit of
size 20 under the symmetries fixing the leading bell. This gives
the bound 108 and the uniqueness at equality. For a full extent the
[rest of that calculation](../block-parity/same-place.md#testing-both-covers-at-once)
leaves just the exceptional pair with 480 rows of difference.

## Projecting the linear space

For the proof of the bound on $t_1$, use the [197-dimensional
binary space](../block-parity/same-place.md#the-space-of-possible-differences) of
sums of whole plain and bob orbits which have even weight on every
suffix. Keep only the 360 rows with the treble leading. The resulting
space has dimension 152. Call a vector in it a column. Its weight
is the number of ones.

The translates of the following six rows under the even relabellings
fixing 1 give a partition of the 360 places into 60 groups of six.

~~~text
1234567  1267534  1452367  1467352  1734652  1752634
~~~

Each group has even weight in every column. The code checks these
claims by binary elimination. The 720 symmetries fixing 1, using
reversal for odd relabellings, permute the groups.

## A short search suffices for weights up to 36

Let $a_i$ be half the weight in group $i$, so $0\le a_i\le3$,
and $m=\sum_i a_i\le18$. We will use four specific sets of 30
groups, called halves. After a suitable symmetry, **one of the four
halves has weight at most 12**. This assertion is about all the
vectors of small nonnegative integers $a$, independent of how the
bits in each group are distributed.

The two lists in `BASES` in [leading_distance.py](../../python/leading_distance.py)
specify two halves, the other two being their complements. Give a
half signs $\epsilon_i=+1$ inside and $-1$ outside. Let $M$ be the
average of $\epsilon\epsilon^T$ over both listed halves and all 720
images of each. The lists have the following two easily checked
properties.

1. $21M+20(J-I)$ is positive definite, where $J$ is the matrix of
   ones. Multiply by 1,440 and check the leading principal minors by
   fraction-free elimination on integers.
2. For each listed half $S$ there is an element $g$ of order three
   such that the indicator vectors of $S,gS,g^2S$ add to zero
   modulo two. The same holds for each translate by using the
   conjugate element.

If all the images and complements have weight greater than 12,
then $k=\sum_{i\in S}a_i$ lies between 7 and $m-7$ for every
image. Thus $14\le m\le18$ and $|\epsilon^Ta|=|2k-m|\le m-14$.
For $m=18$, the square of this quantity can only be 0, 4 or 16.
A value of 16 requires $k$ odd. In each triple of translates at
most two values are odd by property 2. Consequently the average
square is at most $(16+16+4)/3=12$. Each of the three positions
in the triple is uniform over images when we translate the entire
triple uniformly.

On the other hand $M$ kills the all-ones vector. Apply property 1
to $a-(m/60)\mathbf1$, which is nonzero in this range. We get

$$
   a^T M a>\frac{20}{21}\left(\sum_i a_i^2-\frac{m^2}{60}\right)
          \ \ge\ \frac{20}{21}\left(m-\frac{m^2}{60}\right).
$$

For $14\le m\le17$ the last number exceeds $(m-14)^2$. For $m=18$
it is exactly 12, and the first inequality is strict. This proves
the assertion about halves.

## Enumerating the columns

On each of the four halves the first five bits of each group give
150 independent coordinates. There are just two more free bits.
Elimination supplies an extension to the other 30 groups of each
possible even pattern in a chosen group, together with two
generators vanishing on the chosen half.

[leading_distance.cpp](../../cpp/leading_distance.cpp) tests all patterns of
weight up to eight on the chosen half directly, including all four
free choices. It also tests three groups of weight four. All other
distributions of ten or twelve can be split on disjoint groups into
one part of weight six and a second part of weight four or six.
There are 294,105 possible parts on one or two groups and 13,702,500
on three. If both parts use three groups, put the first three
occupied groups on the left and the other three on the right.

At most 26 bits can be set outside the chosen half, so at most 13 of
the other 30 groups are nonempty. Split these 30 groups into five
sets of six. One set has at least four zero groups. Try each of
the $5\binom64=75$ possibilities for them. Match partial extensions
by their first five bits in each of those four groups, including
the two free bits in the comparison. Then test the full weight.
This permits duplicate discoveries. The Python checker verifies
membership of every reported column in the projected space.

## Lifting the small columns back to full differences

The four half searches find respectively 10, 8, 10 and 9 distinct
columns of weight 24, then 10, 10, 9 and 11 of weight 32, and
24, 29, 31 and 37 of weight 36. There are no other nonzero weights
up to 36. Take the images under the 720 symmetries. This gives
exactly 370 distinct nonzero columns, in seven orbits. This number
happens to equal the number of candidates in the zero-column test,
which counts something different.

The first two orbits admit simple descriptions. In a row `1bcdefg`

* choose a partition of the six bells into three pairs and mark
  every row in which the pairs are `bc`, `de`, `fg`, in any order.
  This gives 24 rows. There are 15 choices.
* distinguish one of the three pairs. Require it to occupy `bf`
  or `cg`. Require `d` and `e` to be taken from different remaining
  pairs. This gives 32 rows. There are 45 choices.

For each orbit choose one column and use elimination to get one
lift $Z_0$ to the 197-dimensional difference space. Every other
lift is obtained by adding an element of the 45-dimensional
[space with zero leading column](../block-parity/same-place.md#when-the-leaders-agree).
Use its 360 suffix bits $d_s$, with their 315 equations, as variables.

At each of the 240 joints of that calculation try all 64 settings
of the six relevant bits. On each of its suffixes keep the bit from
$Z_0$ at the leading start, and add $d_s$ at the two others. Exclude
the setting unless there is a choice of the six joint bits for $X$
such that both $X$ and $X\triangle Z$ are legal at the joint. Here
a row with zero bit in $Z$ on a changed suffix is necessarily absent
from both covers. Use these clauses and the projection equations to
list the surviving lifts.

| Weight | Columns in orbit | Lifts for one column | Lifts up to symmetry | Differences possible on some set of sixes, by size |
| ---: | ---: | ---: | ---: | --- |
| 24 | 15 | 140 | 20 | None |
| 32 | 45 | 38 | 14 | None |
| 36 | 10 | 48 | 2 | None |
| 36 | 60 | 0 | 0 | None |
| 36 | 60 | 43 | 26 | None |
| 36 | 60 | 129 | 47 | None |
| 36 | 120 | 31 | 14 | 216 and 336 |

In the last test use the [simultaneous cover clauses](../block-parity/same-place.md#testing-both-covers-at-once)
at **all** joints and suffixes. First allow a suffix to be empty,
which gives the last column. Then require all 840 suffixes. No
difference survives. Thus the two lower bounds on $t_b$ hold
without any assumption on the counts or the number of round blocks.

## Reproduction

Use Python 3.10 or later with `python-sat==1.9.dev27` and a C++20
compiler. Leave assertions enabled. The [unchanged-place check](../block-parity/same-place.md#reproduction)
is needed separately for the zero column. The computation here needs
no census file. [The equality example](../round-blocks/orbit-exchange.md) checks
the sharp bound of 108 directly.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/leading_distance.cpp -o /tmp/erin-lead
python3 -B python/leading_distance.py /tmp/erin-lead
~~~

The option `--arcs` uses an alternative encoding for the last test.
