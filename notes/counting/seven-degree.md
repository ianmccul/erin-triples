# Why seven starts enter the proof

**A sharp bound.** Suppose we are allowed to know all 840 integer
joint counts $n$. Seek a polynomial $R_n$ in the chosen-start bits,
over $\mathbb F_2$, with the following two properties.

1. On every legal cover with counts $n$, $R_n$ is the parity of the
   number of round blocks.
2. On every balanced selection with counts $n$ and **no complete plain
   course**, $R_n=0$, even when there are illegal singletons.

Here *balanced* includes exactly one start per six and exact equality
of source and target counts at each joint. A course is complete in this
test if its seven starts are present. Any certificate made by multiplying
course indicators by weights automatically has property 2. For a proof
against a peal the vanishing should also cover selections whose complete
courses can all be broken. The upper bound below does so.

**Degree seven is necessary already for one count pattern.** It is
also sufficient across the 34 known patterns. The coefficients may
depend arbitrarily on $n$. This bound concerns an extension satisfying
property 2. On covers alone the [sign has degree two](../block-parity/pair-sign.md).
It does not bound every possible proof of non-existence.

## Seven independent switches

Use the count pattern of kind 14, family A. One example is selection
3 in [the data](../../data/pair-probes.txt). Bobbing every complete Q-set gives
79 blocks, and the three plain courses start as follows.

~~~text
1475236  7124653  2761345  6237514  3652471  5346127  4513762
1526374  2135467  3241756  4372615  7463521  6754132  5617243
1634725  3176542  7351264  5723416  2547631  4265173  6412357
~~~

All seven plains of each course are singletons. Fix the integer counts
and list all fillings on each front cube, postponing the singleton
tests. Each outgoing corner has at most six orders of its three
colours. Test the resulting incoming counts for each choice of the
four orders. This gives the following small calculation.

* Of the 70 cubes, 49 have one filling each and 21 have six each.
  The 21 displayed starts belong to the 21 different six-way cubes.
* For each displayed start two fillings contain it and four omit it.
* Looking at the union of all 70 lists, just the three displayed
  courses have all seven starts available. Even before the singleton
  tests, no other complete course is possible.

Switch $j$ replaces the three cubes in column $j$ by fillings omitting
their displayed starts. Choose one such replacement in each cube.
Switches in distinct columns affect disjoint cubes, and preserve the
counts exactly. Thus every choice of seven switch bits $t_i$ gives a
balanced selection. All nonempty choices break all three courses.

Every start is constant, a switch bit, or its complement. On this
seven-dimensional binary cube the required polynomial must therefore
be

$$
       R_n(X(t))=\prod_{j=0}^6(1+t_j).
$$

An equivalent argument is to sum its values over the 128 corners.
Every monomial of degree at most six omits a switch and so contributes
an even number of ones. The required sum is one. This proves the bound.

## Matching upper bound for the 34 patterns

Run the [local tests](../block-parity/paired-certificate.md) at the given $n$.
For each remaining course $C$ and each retained paired edge $(a,b)$
corresponding to that course, use the monomial

$$
                  X_a X_b \prod_{r\in C}X_r .
$$

Drop factors known to equal one **from the original count lists alone**.
The later singleton tests can be used to omit impossible terms, but a
course factor forced only by those tests must be kept. This distinction
ensures vanishing even on incompatible balanced selections.

* In A the paired factors are already one in every balanced selection.
  Each of the three courses occurs seven times. This leaves the sum
  of three monomials of degree seven.
* In B there is one retained edge per course. Exactly two of the seven
  course starts were fixed in the original lists. This leaves five
  course starts and two paired factors in each of twelve monomials.
* In the other 32 patterns there are no retained terms.

On any cover the result is exactly the proposed heptagon score. The
[local calculation](../block-parity/paired-certificate.md) proves it has the required
sign on these families. Each term still requires all seven starts of
a course whose counts are one. Consequently a nonzero value forces
a separate seven-six block on every legal input.

## A lower bound on the weights of illegal pairs

Let $q=z+u+v+l+m$ be the [five-pair sum](../block-parity/pair-sign.md) modulo two,
evaluated even when the selection fails the singleton test. Write
$D_r$ for the indicator that the forbidden pair $r,Fr$ is the only
pair at its joint. For fixed counts it is $X_r X_{Fr}$ if the count
is one, and zero otherwise.

One possible proof would take a weighted sum of the singleton errors.
The exact target on balanced inputs without a complete course would be

$$
                   q(X)=\sum_r D_r(X) W_{n,r}(X).
$$

Then $q=0$ there for legal inputs. A similar argument would be needed
for complete courses that can be broken. The seven switches show
that some $W_{n,r}$ must have **degree at least five**, even with
arbitrary dependence on $n$. Indeed $q+\sum D_rW_{n,r}$ has the two
properties used for the lower bound, since the errors all vanish on
a cover. Degree four in every weight would give degree at most six.

### Five suffices in family A

The same small local tables give an explicit construction. Number the
seven starts in one course $r_i$, so $P r_i=r_{i+1}$. Use $D=P^{-1}B$
only as a rotation here, and write

$$
              h_i=X_{r_i},\quad y_i=X_{D r_i},\quad
              w_i=X_{D^2 r_i},\qquad h_i+y_i+w_i=1.
$$

At the previous joint, in target order $Pr_{i-1},PD r_{i-1},PD^2r_{i-1}$,
the three bits are $h_i,w_i,y_i$. This is checked on the six possible
fillings in each of the 21 cubes. Each of the three possible positions
is used twice. The forbidden pairs ahead therefore have indicators

$$
       A_i=h_i y_{i+1},\qquad B_i=y_i h_{i+1},\qquad
       G_i=w_i w_{i+1}.
$$

The following exact identity reduces a product of three consecutive
course starts.

$$
 \begin{aligned}
 h_{i-1}h_i h_{i+1}
   &= h_{i-1}(h_i+w_{i+1})\\
   &\quad + h_{i-1}(A_i+G_i)+A_{i-1}w_{i+1}.
 \end{aligned}
$$

To check it expand $h_{i+1}=1+y_{i+1}+w_{i+1}$ on the left
and $h_i=1+y_i+w_i$ in the resulting last term. Multiplying by the
four remaining course starts gives error weights of degree five and
a remainder of degree at most six.

In each six-way cube take the singleton errors whose other end is
fixed by the counts. These are functions of just that cube. Their
value vectors on its six fillings have binary rank five, and all
vanish on the original filling. They therefore span every function of
that cube vanishing there. In particular each difference of a start
bit from its original value is a sum of these errors.

Now reduce one triple in each of the three course monomials of $R_n$.
After separating off the error terms, $q+R_n$ has a remainder of degree
at most six which vanishes at the original choice. Expand in differences
from that choice. Every remaining monomial has at least one difference
factor. Replace one such factor by its expression in the local errors.
The other factors have degree at most five. This proves the identity

$$
                     q+R_n=\sum_r D_r W_{n,r}
$$

on the entire product of $6^{21}$ balanced choices for A with weights
of degree at most five. The bound is sharp there. Extending such an
identity beyond the known families remains open.

## Two other cautions about singleton errors

**Without knowing the counts**, number the three possible sources
$s_i$ and the three forbidden partners $t_i$ in corresponding order.
On integer-balanced inputs the error at position $i$ is

$$
              s_i t_i(s_0+s_1+s_2)+s_0s_1s_2 .
$$

At size three the two terms cancel. At size one the expression just
selects the incompatible pair. This is cubic. The ranks of evaluation
of all multilinear monomials up through the indicated degree are

| Domain at one joint | 0 | 1 | 2 | 3 |
| --- | ---: | ---: | ---: | ---: |
| All 20 balanced choices | 1 | 6 | 15 | 20 |
| The 17 legal ones | 1 | 6 | 15 | 17 |

Since one set contains the other, equal ranks up through degree two
mean that every quadratic identity on the legal choices already
holds on the balanced ones. No such local identity detects even one
of the three illegal choices.

**Even knowing the entire list of errors**, an affine rule in the
starts cannot repair the sign on all balanced selections without a
complete course. The four selections in `same_errors()` have identical
counts, the same 26 illegal pairs and no complete course. The two
independent changes are on cubes $[236]$ and $[256]$. Each bit occurs
an even number of times among the four selections. The values of $q$
are $0,1,0,0$ in order, with odd sum. The statement concerns the formal
five-pair sum on infeasible selections.

## Verification

The first command uses [the four local examples](../../data/pair-probes.txt)
and requires no external data. The second checks the degree-seven
construction on the [pinned inputs](../block-parity/local-sign.md#reproduce).

~~~sh
python3 -B python/seven_degree.py
python3 -B python/paired_certificate.py "$data"
~~~
