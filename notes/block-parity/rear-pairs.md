# A test using the bell leading at two six starts

Take any cover of bobs-only Erin Triples. For each ordered suffix
$defg$ there is a unique selected six start. **Rotate the back four
bells one place to $efgd$. Does the same bell lead at the new start?**
Count the agreements and call the result $R$.

For example, if the first start is `1234567`, the second must be
`1325674` for an agreement. Evenness determines the other two front
places. Each of the 210 circles of four suffixes contributes from
zero to four agreements, counting the closing edge. No choice of
calls at Q-sets enters the test.

The count separates the two known sources of odd block parity.
The separation holds for **all starts and calls with any of the
34 known patterns of joint counts**. There is also an unconditional
result about the scope of this approach. Among the 73 shapes of
pairs in a common rear table, there are just **three
independent parity tests** left to investigate after testing for
a forced plain course on the known examples.

## Three bits

Use the [cyclic sign formula](local-sign.md#a-version-that-uses-only-cyclic-orders).
At the oriented rear triple $[dfg]$ the start $abcdefg$ supplies
an outgoing slot. At $[efg]$ it supplies an incoming slot.
Brackets identify cyclic rotations. Each of the 70 triples has
12 slots on each side, arranged in four rows of three.

* Let $C$ count the rows of three distinct colours whose order is
  reversed from the front cyclic order. Use both sides.
* Let $M$ count double joints using one plain and one bob.
* Let $\alpha$ count rear triples at which the four-by-four
  joint-count matrix is asymmetric modulo two.

For every cover in $k$ blocks, work modulo two and write

$$
    A=C+R,\qquad B=M+R,\qquad
    \boxed{k=\alpha+A+B}.
$$

The last equality follows immediately from $k=\alpha+C+M$.
The point is what the two copies of $R$ do **separately**.

Write $s$ for the number of complete plain courses all seven of
whose plains are singletons. Each is forced. On their
[paired heptagons](heptagon.md) let $H$ count edges with both ends
selected. The number of other edges on these heptagons is $7s-H$.

**On the known patterns** the following three identities all hold.

$$
                  \alpha=0,\qquad A=s,\qquad B=7s-H\pmod2.
$$

| Joint-count pattern | $s$ | $H$ | $A$ | $B$ |
| --- | ---: | ---: | ---: | ---: |
| Kind 14 | 3 | 21 | 1 | 0 |
| Kind 32 | 12 | 0 | 0 | 0 |
| Kind 33, including the variant in kind 50 | 12 | Depends on the starts | 0 | $H\bmod 2$ |
| Other 31 | 0 | 0 | 0 | 0 |

For instance, in kind 14 the leader agrees 231 times. $C$ is even
and $M$ odd. In kind 50 there are 262 agreements. Again $C$ is
even and $M$ odd. The two different bits detect these two odd
examples. The [eight-start calculation](leader-parity.md) reads
$A$ and $\alpha$ directly from the starts using a common set
of 70 joint parity bits. The freedom in kind 33 comes from changing six starts.
Switching calls while retaining those starts preserves the sign.

**Open question.** Is each of the three bits zero for *every*
cover with no forced plain course? That would rule out a peal.
Even the weaker statement that the three bits sum to zero in this
case would suffice. The three separate identities involving $s,H$
are stronger conjectures. They would imply the heptagon conjecture.

## What can be learned from pairs in one table?

For an even place permutation $w$ let $[w]$ count unordered pairs
of distinct selected starts of the form $\{r,rw\}$. Thus $[w]=[w^{-1}]$,
and for an involution count each pair only once. In particular
$R=[1325674]$. Use the notation of the [five-pair proof](pair-sign.md)
and put $S=[1234675]$. The latter counts all pairs in one incoming
joint, hence $S=\sum_q\binom{n_q}{2}\equiv N_2+N_3$. The same proof
gives

$$
 \begin{aligned}
 \alpha &= l+m,\\
 A &= u+v+S+R,\\
 B &= z+S+R.
 \end{aligned}
$$

These are parity formulas in the start indicators. They also
specify which functions we mean on a *balanced selection* that
has illegal singleton pairs. On that wider domain $B$ is defined
by the pair formula. We claim no block interpretation there.

Allow any sum of pair counts with fixed place permutations and
an optional constant. First require the two starts to occur in
the same rear table, on either side. For each start the two possible
table labels are the cyclic orders of its bells in places 467
and 567. Thus the test for a pair is that these two-element sets
of labels intersect. It is enough to test the first start `1234567`
because even relabelling preserves the test.

**Dimension theorem.** Up to equality on all balanced selections, every
such expression which vanishes on the 17 unforced covers supplied
[here](../../data/rear-witnesses.txt) and their reversals is a unique linear
combination of $\alpha,A,B$. In particular any proposed identity of
this form for all covers without a forced course must be one of the
eight sums, including zero. The [checker](../../python/rear_pairs.py) needs no
census file to prove this statement.

Here is a more detailed version. The first column of dimensions
includes all balanced selections. In the next two columns restrict
to the indicated covers, including reversals. The dimension of
each space of parity functions includes the constant.

| Pairs allowed | Columns including constant | Balanced | 19 covers | 17 unforced |
| --- | ---: | ---: | ---: | ---: |
| Same table and same side | 38 | 13 | 12 | 12 |
| Also allow any two starts at one joint | 41 | 15 | 14 | 13 |
| Both sides in any common table | 74 | 25 | 24 | 22 |

Thus on the first line the only possible nontrivial identity
passing the tests is $\alpha=0$. On the second line the two
independent possibilities are $\alpha=0$ and $A+B=0$. The latter
is $C=M$ modulo two. Only the third line can separate the two
odd families. In each line the displayed dimensions for 19 and
17 stay the same on using all known patterns and their unforced
subsets respectively. This follows from the three identities above
and the fact that the two additional examples give different bits.

### The finite proof

For each test selection make a binary row containing 1 and its
pair counts. The rank equals the dimension of the space of functions
on these selections. A selection is balanced when each six has one
start and at every joint the source and target counts agree as
integers. A cover further requires every singleton pair to be legal.

1. Verify every one of the 19 selections and their reversals as
   covers. For the first 17 check [absence of forced courses](local-sign.md#exactly-when-a-plain-course-is-forced).
   Read $\alpha,A,B$ from the actual tables and the 840 leaders.
   All three bits vanish on the first 17. The other two give
   $(0,1,0)$ and $(0,0,1)$. The first [balanced probe](../../data/pair-probes.txt)
   gives $\alpha=1$. The combined rank is 25.
2. For the upper bound relax both sets of balance conditions modulo
   two. This affine space is the all-ones vector plus a linear space
   $V$ of dimension 931. Complementing a selection does not change a
   pair count modulo two. Indeed the graph of a shape has even total
   edge count, constant degree, and the number of selected starts is
   even. This argument works for every vector of the affine space.
   We can therefore calculate using $V$ itself.
3. Write $Q(x)$ for the list of pair counts on a vector $x$, omitting
   the constant. Then $Q(x+y)+Q(x)+Q(y)$ is bilinear. Choose generators
   whose even relabellings span $V$, verified by elimination. Use
   $Q$ on each generator and its bilinear expression against a basis
   of $V$. This suffices since relabelling fixes each pair count and
   carries $V$ to itself. Include the constant column by adding the
   row for the zero vector. This calculation gives rank 26.
4. Reimpose just one condition. $[2314567]=0$ for a balanced selection
   since distinct rotations at one six cannot both be selected.
   This column was nonzero on the relaxed space. Intersecting the
   row span with its zero hyperplane therefore gives an upper bound
   of 25. The witnesses attain it. Restricting the columns of the
   same spaces gives the other two lines of the table.

The space of identities in the last line consequently has dimension
$25-22=3$. Independence follows from the three exceptional evaluations
in step 1. This proves the claim. In particular, the reduction to
three possible independent tests does not require a conjecture about
which other covers exist.

### All pairs, with no locality restriction

Taking any two starts gives 1,312 nonidentity shapes, up to inversion.
The same calculation gives rank **205** with the constant, before
imposing $[2314567]=0$. The resulting upper bound 204 is attained
by [116 balanced selections](../../data/pair-witnesses.txt) and their reversals,
**each without any complete plain course**. These selections may
have illegal singletons.

Consequently any parity identity in such pair counts that follows
just from exact balance and absence of complete plain courses already
follows from balance alone. This statement is about fixed coefficients
on shapes. It allows every even relabelling, and does not assert
anything about arbitrary coefficients on individually named pairs.
For the proof of non-existence, legality of the singleton joins is
essential.

## How the known patterns were checked

Use the [independent components](../../python/check_fields.py) of possible start
sets at fixed counts. For each candidate singleton plain course test
simultaneous presence of its seven starts, as in the
[heptagon calculation](heptagon.md#proof-for-all-known-count-patterns).
Every possible such course is fixed throughout the pattern.
The count $H$ is then a sum of products of two start indicators,
one for each edge of a fixed list of heptagons.

The four quantities
$$
             \alpha,\quad A+s,\quad B+s+H,\quad
             A+[1326754]+[2317654]
$$
are now quadratic in the start indicators. Check them on the base
selection, every change in one component and every pair of changes
in distinct components. These tests suffice for all combinations,
since a quadratic has no higher mixed differences and the components
change disjoint starts. The last test gives another short way of
reading the first of the two odd families. Both its shapes use the
same **set** of front bells in the two starts.

## Reproduce

Use Python 3.10 or later, with assertions enabled. The data files
use the [front cube encoding](pair-sign.md#reproduction) of the four
balanced probes, with one selection per line. The last command needs
the [pinned examples](local-sign.md#reproduce).

~~~sh
python3 -B python/rear_pairs.py
python3 -B python/rear_pairs.py --all
python3 -B python/rear_pairs.py "$data"
~~~
