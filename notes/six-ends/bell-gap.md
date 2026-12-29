# A gap in the number of even counts at one bell

Fix a bell $b$. For a cover of bobs-only Erin Triples define

$$
 w_b=\#\{q:\ b\text{ is third or fourth in the joint name }q,\
                           n_q\text{ is even}\}.
$$

A joint name is the ordered prefix of four bells *after* a six.
Its count is the number of selected starts leading to this joint,
which equals the number of selected starts with that prefix.
An even count means zero or two. There are 240 names in the test
for each bell.

**Result by exhaustive search.** For every cover and every bell,

$$
                        w_b=0\quad\text{or}\quad w_b\ge 30 .
$$

This includes covers in arbitrarily many blocks. No census and no
symmetry assumption on the cover are used. The first positive value
in the known examples is 40, attained for instance by kind 5.

The [two-bell argument](../starts/mixing-parities.md#a-restriction-on-every-cover)
shows that at most one bell can have $w_b=0$. Each even name is
counted twice, once for each of its last two bells. Consequently there
are at least $6\cdot30/2=90$ even counts, without classifying
the case of a zero weight.

When all seven weights are positive, the bound is $7\cdot30/2=105$.
The [count identity](../starts/joint-parity.md#the-count-behind-the-first-result)
says that the number of even counts equals twice the number of double
or full joints. It must be even, so we can round 105 up to 106.
The [zero case](bell-section.md#from-the-819-vectors-to-a-sharp-bound)
needs at least 144 even counts and at least 20 round blocks.
Thus **every cover has at least 106 even counts and at least 53
double or full joints**, irrespective of its number of blocks.

The first enumeration below excludes positive weights through 24.
[A second enumeration](bell-sites.md) groups the crossings four
corners at a time and extends the calculation through 28.

## Eighty triples

Relabel to make $b=1$. Split the 70 oriented front triples, or
[front cubes](../block-parity/cube-parity.md#comparing-two-covers), according as they
contain the treble (30) or do not (40). The joints with 1 in third
or fourth place are exactly the **crossings** between the two groups.
A joint $abcd$ joins the front triples $[abd]$ and $[abc]$. The
remaining joints are 240 internal to the first group, with 1 in
first or second place, and 360 internal to the second, with 1 absent.

On the side of 40 cubes the crossings come in triples at 80 corners.
For example `2314`, `3412` and `4213` form one such triple.
The three counts sum to three. Either they are all one, or there is
one odd count and two even counts. In the latter case record the
corner and the position of its odd count. There are $80\cdot3=240$
possible records. A weight $w_1=2t$ requires $t$ records at different
corners.

Each record gives three possible assignments. In the order
(first even, second even, odd) these are

$$
                         (2,0,1),\quad(0,2,1),\quad(0,0,3).
$$

Thus the other $80-t$ corners are prescribed as well. It is useful
to test the parities before trying the $3^t$ assignments.

## Eliminate the unprescribed counts

Use 840 variables $n_q-1$. On each cube impose the eight corner
sums and equality of the total incoming and outgoing counts of each
of the three colours. This gives a homogeneous system of 770 rows.
Each column has two corner coefficients $+1$, one outgoing colour
coefficient $+1$ and one incoming colour coefficient $-1$.

Over each of three fields, project the columns at crossings modulo
the span of the other 600 columns. For a record marking the even
positions $i,j$ and odd position $k$, the contribution is

$$
                 -C_i-C_j+2C_a,\qquad a\in\{i,j,k\},
$$

where $C$ denotes projected columns. Modulo two only $i,j$ matter.
An actual cover requires zero total in each field.

| Modulus | Rank of the 600 columns | Rank of the 840 | Rank of projected contributions |
| ---: | ---: | ---: | ---: |
| 2 | 500 | 609 | 29 |
| 29 | 500 | 609 | 29 |
| 3 | 498 | 609 | 31 |

The last column concerns only the contributions of records. The
80 corner sums are already accounted for. The program compresses
the vectors to independent coordinates and checks preservation of
rank. These are necessary tests. There is no assumption that
passing them guarantees an integer solution.

### Counting lists without constructing them

Here is an independent check on the size of the first search. At
a corner the three possible parity vectors $u,v,w$ are nonzero and
$u+v+w=0$ over the field of two elements. A linear functional
$\chi$ on the 29 coordinates is either zero on the whole triple
or one on two of its members. Write $k(\chi)$ for the number of
corners of the second type. Then the generating polynomial of the
**labelled** parity lists of sum zero, by number of records, is

$$
    2^{-29}\sum_\chi(1+3x)^{80-k(\chi)}(1-x)^{k(\chi)} .
$$

Indeed multiply the weight of a choice $u$ by $(-1)^{\chi(u)}$.
Each corner contributes the indicated factor, including one for
making no choice. Averaging the product leaves precisely the
lists with zero sum. [The checker](../../python/bell_dual.py) counts the $2^{29}$
functionals by [changing one bit at a time](../../cpp/bell_dual.cpp) and
does the polynomial arithmetic over the integers.

The 80 triples of vectors also form 40 pairs of identical triples.
One may calculate the polynomial on 40 triples and then lift back.
An identical pair contributes $1+3x^2$ for sum zero or $2x+2x^2$
for each of the three specific nonzero sums. The checker compares
all 81 coefficients from the two calculations. The numbers at
$t=12,13,14$ are respectively 265,484,955,180, 2,543,572,652,160
and 27,187,275,681,720. These are counts before testing the two
odd primes or any join.

### Enumerating the small supports

Number the records consecutively by corner, then by odd position.
Sort the $t$ records of a candidate. Take the least sorted list in
each orbit under the 720 actions fixing the treble. They act by
relabelling, with reversal for odd permutations. On joint names,
reversal takes $abcd$ to $badc$ before relabelling. The actions are
transitive on the 240 records, so any nonempty least list starts
with record zero. It suffices to compare with images containing zero.

Every initial segment of a least list is itself least. A smaller
image of a segment would still give a smaller list after sorting
in the extra records. Use this to prune the search for initial
segments. Tabulate the last three or four records, or fewer for short
lists, by the sum of their 29-bit vectors. Look up the sum of the
initial segment, require strict increase of corners across the join,
and check minimality of the complete list. The orbit size is 720
divided by the number of images fixing the list, counting group
elements. The case $t=1$ is immediate since all 240 vectors are
nonzero.

For each surviving list, split the $3^t$ count assignments into two
halves. Match partial sums using five linear forms modulo 29.
Their coefficients only affect speed. Check all coordinates modulo
29 and 3 on every match. Variants are counted on one list per orbit,
without dividing by the stabilizer again.

## Filling the side containing the treble

For an even start $abcdefg$ the outgoing joint name is $caeb$.
Use the [matrix at the oriented rear triple](../block-parity/local-sign.md#an-explicit-formula)
$T=[dfg]$. Its row is $e$ and its column $b$. There are 40 such
triples avoiding the treble. In the four-by-four matrix with zero
diagonal all row and column sums are three. Row 1 and column 1
away from the diagonal are the six prescribed crossings.

The remaining six entries form a cycle, alternating rows and columns.
Let its values be $x_0,\ldots,x_5$, and let $y_i$ be the crossing
on the row or column shared by $x_i,x_{i+1}$. Then

$$
               x_{i+1}=3-y_i-x_i,\qquad x_0=z_T.
$$

Require $x_6=x_0$. Each $x_i$ is a constant plus $(-1)^iz_T$.
The bounds from zero to three give an interval for each $z_T$.
Choose $x_0$ to be a joint with the treble first. The other entries
alternate between the treble second and first.

At a front cube $[1ij]$ one of the three colour equations now
requires a sum of four distinct $z_T$ to have a specified value.
A second uses the same left side as another cube after changing
sign. The code checks the equality of the right sides. The third
follows by adding the corner equations. This leaves 30 equations on
40 variables, each variable in three equations. Tighten each interval
using the other three in an equation and branch on all remaining
values until all 40 variables are fixed.

For each resulting table of 480 counts, try the [cube colourings](../starts/joint-parity.md#testing-a-complete-vector-of-parities)
at the 30 front cubes. Require all its counts, then test the legal
singleton matchings of the 240 internal joints. Defer the crossing
matchings. One witness suffices at this stage. The last test uses
only the counts of the witness.

## Direct test on all 840 sixes

Take each surviving table to the [start search](../exact-parts/start-symmetry.md).
Use the identity group and allow all 2,520 even starts. For each
of the 840 suffixes exactly one of its three possible starts must
be chosen. At each of the 840 joints impose the 17 locally legal
subsets of the three possible sources and three possible targets.
At the 480 prescribed joints intersect this list with the specified
count. The 360 remaining joint counts are completely free. In
particular **all** choices on the 30 earlier cubes are available
again. No table in the following calculation gives a cover.

| $w_1$ | Labelled parity lists | Orbits | Orbits passing both odd primes | Variants | Integer tables | All cubes fill | Internal joints match | Final search nodes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 4 | 120 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 8 | 8,460 | 24 | 4 | 8 | 133,237 | 9,599 | 8 | 188 |
| 10 | 5,760 | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| 12 | 561,480 | 855 | 45 | 93 | 1,128,566 | 70,393 | 9 | 1,103 |
| 14 | 1,411,200 | 1,960 | 71 | 98 | 838,855 | 37,676 | 0 | 0 |
| 16 | 38,900,670 | 54,919 | 1,489 | 3,800 | 23,219,733 | 1,194,879 | 64 | 397 |
| 18 | 196,373,760 | 272,756 | 6,698 | 9,985 | 45,120,299 | 1,789,506 | 1 | 31 |
| 20 | 2,972,241,672 | 4,135,639 | 91,979 | 209,193 | 720,558,739 | 30,178,292 | 37 | 64 |
| 22 | 23,013,684,480 | 31,963,496 | 631,084 | 1,020,768 | 2,506,366,786 | 91,402,795 | 21 | 24 |
| 24 | 265,484,955,180 | 368,810,974 | 6,869,017 | 14,101,406 | 26,157,804,855 | 933,237,630 | 402 | 10,107 |

[A second enumeration](bell-sites.md) works four corners at
a time. It gives identical numbers of variants and tables through
weight 24 and also excludes weights 26 and 28. At weight 24 the
two lists of 402 survivors agree as multisets after putting each
table in its least form under the 720 relabellings fixing the treble
(with reversal for odd permutations). There are 380 distinct forms.
The two lists take 10,107 and 10,050 final nodes respectively. The
branching order depends on the labelling.

## Reproduction

Use Python 3.10 or later and C++20 with assertions enabled. The first
number after `counts` is the number of orbits, then the labelled total,
the number of orbits passing both odd primes, and the variants. The
next number is the interval search node count, followed by the three
table counts. The order of branching can affect node counts.

~~~sh
g++ -O3 -march=native -std=c++20 cpp/bell_gap.cpp -o /tmp/erin-gap
g++ -O3 -march=native -std=c++20 -DERIN_ALL_SUFFIXES cpp/start_symmetry.cpp -o /tmp/erin-all
python3 -B python/bell_gap.py /tmp/erin-gap /tmp/erin-all --cases 1 2 3 4 5 6 7 8 9 10 11 12
~~~

Check the labelled-list column independently, or add `--all` to
obtain every coefficient.

~~~sh
g++ -O3 -march=native -std=c++20 cpp/bell_dual.cpp -o /tmp/erin-dual
python3 -B python/bell_dual.py /tmp/erin-dual
~~~

The code is in [bell_gap.py](../../python/bell_gap.py), [bell_gap.cpp](../../cpp/bell_gap.cpp),
[parity_domains.hpp](../../cpp/parity_domains.hpp) and [start_symmetry.cpp](../../cpp/start_symmetry.cpp).
The numbers after `--cases` are the numbers $t$ of corners, **half**
the weights tested.
