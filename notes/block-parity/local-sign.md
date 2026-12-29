# The sign of a bobs-only Erin cover

A cover is a set of round blocks using each of the 840 sixes once. A peal
would be a cover with just one block. Let $k$ be the number of blocks.

**Theorem.** The chosen starting rows alone determine whether $k$ is odd.
Its parity is the sum of 70 local parities, each for a matching of 12
inputs to 12 outputs. As a function of the 2,520 possible start indicators
over $\mathbb F_2$ it has degree exactly two on the domain of covers.

**Conjecture.** Every cover with odd $k$ contains a complete plain course.
That would rule out a peal, since a plain course is a separate block of
just seven sixes. I verified the conjecture for all starts with any of
the 34 patterns of joint counts in the [60 supplied kinds](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
The theorem holds without that restriction. A [further search](../starts/balances.md)
excludes new patterns in a neighbourhood of each of the 34.
The [plain-run](../bob-counts/adjacent-runs.md) and [bob-run](../bob-counts/bob-runs.md) bounds now
require between 201 and 582 bobs, in multiples of three.
The conjecture remains open in general.

## The short proof of locality

Take even starting rows, as in [the exact-parts note](../overview/exact-parts.md).
Each six is specified by its ordered suffix $defg$, with three possible
starts. From $r=abcdefg$ the next start is

$$
 B r=caebdfg, \qquad P r=caebgdf
$$

for a bob and a plain respectively. These follow from the notation
`3.1.3.1.3` and then `5` or `7`. See also [Knuth, pp. 2–3](https://cs.stanford.edu/~knuth/papers/erin-bobs.pdf#page=2).

Let $\sigma$ be the successor permutation on suffixes. Its sign is
$(-1)^{840-k}=(-1)^k$. Apply the auxiliary swap $J(uvwx)=vuwx$
to every output. This operation does not change the sign, since $J$
is a product of 420 transpositions. Look at what the new permutation does.

| Six | $\sigma$ at a bob | $J\sigma$ at a bob | $\sigma$ at a plain | $J\sigma$ at a plain |
| --- | --- | --- | --- | --- |
| $defg$ | $bdfg$ | $dbfg$ | $bgdf$ | $gbdf$ |

Both outputs of $J\sigma$ preserve the **cyclic order** $T=[dfg]$
of the bells in places 4, 6 and 7. The rotations $dfg,fgd,gdf$ describe
the same $T$, while $dgf$ describes the opposite one. There are
$2\binom73=70$ possibilities. For each there are three choices of $d$
and four choices of $e$ outside $T$. Thus $J\sigma$ splits into 70
permutations on 12 symbols and their signs multiply. The cycles of
$J\sigma$ themselves need not be round blocks.

For a given $T$ write the 12 input slots as $(e,d)$ and the 12 output
slots as $(b,x)$. In the cyclic order of $T$, a bob sends $d$ to $x=d$
and a plain sends $d$ to the **predecessor** $x=g$. The output's
original suffix, before applying $J$, is $bxyz$ with $[xyz]=T$.

This gives a local divisibility rule. Let $p_d$ of the four inputs at
$d$ be plain. Exactly four outputs have $x=d$, so
$4-p_d+p_{\mathrm{next}(d)}=4$. Thus the three $p_d$ are equal.
The numbers of plains and of bobs are both multiples of three **at
each oriented triple**.

A **joint** is specified here by $T$ and an ordered pair of distinct
outside bells $e,b$. It has the three possible source positions $d$
and three possible target positions $x$. This is the joint named by
the common target prefix $caeb$ in [the earlier formulation](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/cubes/README.md).
The two remaining letters $a,c$ have their order determined by evenness.
The allowed pairs form a bipartite six-cycle.

* The numbers of selected sources and targets must agree. Write $n_{eb}$
  for their common size at $T$.
* Size zero has the empty matching. At size one the unique pair must be
  allowed. At size two there is always exactly one matching.
* At size three there are two matchings, all plain and all bob. Changing
  between them acts by a 3-cycle, of positive sign. This is a Q-set.

These tests suffice for a cover once one start per six has been selected.
Each selected start is a source at one joint and a target at one joint.
Consequently the sign can be calculated from the starts without deciding
any complete Q-set. The 12 source sixes and the 12 target sixes used by
a local test correspond under $J$. Reading the incoming starts requires
the original, unswapped suffixes.

## An explicit formula

At each $T$ make two tables with four rows and three columns. Read the
columns in cyclic order starting at the smallest bell of $T$. Order the
four outside bells by their usual numerical order.

* In the outgoing table put $b$ in slot $(e,d)$ when the selected start
  is $abcdefg$.
* In the incoming table put $e$ in slot $(b,x)$ when the selected target
  is $caebxyz$.

The $4\times4$ matrix $n$ counts colours in the outgoing rows. Its
transpose does the same for the incoming rows. Its diagonal is zero and
all row and column sums are three. Define

$$
 K_T=\sum_{e<e',\ b>b'} n_{eb} n_{e'b'}.
$$

Let $R_T$ count the rows of **both** tables with three distinct entries
in odd relative order. Let $M_T$ count the double joints using one plain
and one bob. These are exactly the double joints where the omitted source
and omitted target form a forbidden pair. Then

$$
 \boxed{\displaystyle k\equiv\sum_T (K_T+R_T+M_T)\pmod 2.}
$$

**Proof.** Stably sort each row of the outgoing table by $b$ and each
row of the incoming table by $e$. The two ends are then grouped by
$(e,b)$ and $(b,e)$ respectively. To bring the second order into the
first, whole groups cross one another, giving $K_T$ transpositions
modulo two. It remains to include the sign inside each group and the
inversions incurred by the two sorts.

For a double joint number the columns $0,1,2$ and let $i,j$ be the
omitted source and target. Complete the matching with the omitted pair.
If the pair is allowed the completed permutation is cyclic or the identity.
If it is forbidden the matching is mixed and the completion is a
transposition. Deleting row $i$ and column $j$ adds $i+j$ to the sign
exponent. This adds one for each side on which the repeated colour
occupies columns 0 and 2. That is exactly the inversion parity of a
three-entry row with a repeated pair. These terms cancel. Constant rows
have no inversions and a complete joint contributes no sign, leaving
precisely $R_T$ and $M_T$.

### A version that uses only cyclic orders

The bells provide a natural cyclic order for the colours at every corner.
Read the three colours of an outgoing row in the order of $T$.
If all are distinct, count one when their cyclic order is opposite to
the front triple of that cube. Do the same on the incoming side using
the front triple of the target cube. Write $C_T$ for the total number
of reversed rows from the two tables. Then

$$
 \boxed{\displaystyle k\equiv
  \#\{T:n_T\not\equiv n_T^{\mathsf t}\pmod2\}
           +\sum_T(C_T+M_T)\pmod2.}
$$

For example, with $T=[dfg]$ the outgoing colour sequence $uvw$ has
the correct orientation precisely when $uvwdefg$ is even. On the
incoming side at $b$ the analogous test is evenness of $uvwbdfg$.
No reference ordering of the bells is needed to use this version.

**Proof.** Work modulo two. A row or column of $n$ has either one or
three ones. Call it full if it has three. These are exactly the rows
with three different colours in the two tables. The numbers of full
rows and columns agree by counting ones.

Number the four outside bells $0,1,2,3$ in increasing order. If the
ordered outside bells followed by $T$ have parity $\epsilon$, the front
order on outgoing row $i$ differs from numerical order by
$\epsilon+4-i$. On incoming row $i$ the difference is $\epsilon+3-i$.
This follows by moving outside bell $i$ to fifths or fourths respectively.
Let $D$ be the sum of those corrections at full rows and columns.
The $\epsilon$ terms cancel. Thus $R_T=C_T+D$ modulo two.

The corrected crossing parity $K_T+D$ is unchanged by reordering the
outside bells. To see this, swap two adjacent bells $i,j$. Swapping the
two row groups changes the crossing count by
$9-\sum_b n_{ib}n_{jb}$. Swapping the two column groups gives the
transpose expression. The nines cancel. Each product sum counts,
modulo two, the full columns or rows containing both letters. Exactly
these have their colour order reversed by the swap. Hence the change
in $D$ cancels the change in $K_T$.

This leaves six cases. A row described by one digit in the table has
just its entry in that column odd. A star means all three off-diagonal
entries are odd.

| Rows 0,1,2,3 | Number of matrices modulo two | $K_T$ | $D$ | $K_T+D$ | Symmetric modulo two |
| --- | ---: | ---: | ---: | ---: | --- |
| 1,0,3,2 | 3 | 0 | 0 | 0 | yes |
| 1,2,3,0 | 6 | 1 | 0 | 1 | no |
| ★,0,0,0 | 4 | 1 | 1 | 0 | yes |
| ★,0,1,1 | 12 | 1 | 0 | 1 | no |
| ★,★,3,2 | 6 | 1 | 0 | 1 | no |
| ★,★,★,★ | 1 | 0 | 0 | 0 | yes |

With no full row the odd entries form a derangement. With one full row
the only question is whether the full column has the same index.
With two full rows the complementary columns must be full, fixing the
matrix. Three full rows would force four full columns. This proves the
formula. The checker also tests all 138 integer matrices in both orientations.

There is an extra link to the [balance calculation](../starts/balances.md).
For each $T$ draw an edge $ij$ when $n_{ij}$ and $n_{ji}$ differ in
parity. Every degree is even by the row and column sums, and the edge
count is even since the entries sum to 12. A nonempty graph is therefore
a four-cycle. At any one vertex, counting pairs of incident edges
gives exactly the asymmetry indicator. It is quadratic, and **depends
only on the balances**, since changes preserving the balances add a
symmetric matrix.

### Why the formula is quadratic

Let $X_r$ be one if $r$ is selected and zero otherwise. The entries of $n$
are sums of these indicators. The stable-sort inversions are sums of
products of two indicators. For $R_T$, add the product of the indicators
in the two extreme columns for each colour on each side to these inversions.
This cancels the repeated-pair rows. At complete joints the two extreme
products cancel one another.

For $r$ in a joint $q$, set

$$
 Z_r=X_{B r} X_{B^{-1}P r}.
$$

The three such products count the selected forbidden source-target pairs
in $q$. Indeed $B^{-1}P r=abcgedf$ cannot lead to $B r=caebdfg$.
As $r$ runs over the three possible sources this lists every forbidden
pair exactly once. The mixed indicator is

$$
 M_q\equiv \binom{n_q}{2}+\sum_{r\text{ a possible source at }q} Z_r
 \pmod2.
$$

The number of selected forbidden pairs at an empty, single, pure double,
mixed double and full joint is respectively $0,0,1,2,3$.
The binomial counts pairs of selected sources, so this too is quadratic.
The four covers below prove that degree one is impossible.

## Exactly when a plain course is forced

Suppose $r$ and $P r$ are selected. To avoid the plain arc $r\to P r$,
one must use $r\to B r$ and $B^{-1}P r\to P r$. These two bobs fit
together whenever both extra starts are present. At size two they are the
whole matching. At size three choose the remaining bob.

Thus with every complete Q-set bobbed the indicator of the plain arc at
$r$ is exactly

$$
 X_r X_{P r}(1-Z_r).
$$

All these choices can be made simultaneously. Every plain arc still present
is forced in every matching of these starts.

The 2,520 entries form 360 orbits of length seven under $P$. This gives a
precise test for a counterexample to the conjecture. Seek indicators satisfying
all four conditions.

1. There is one selected entry per suffix.
2. Every joint is balanced and every singleton pair is allowed.
3. The boxed parity is odd.
4. In every orbit $C$ of $P$, some $r\in C$ has $X_r=0$ or $Z_r=1$.

These conditions are necessary and sufficient for an odd cover without a
plain course. They involve no search over calls and no tracing of blocks.
A solution would refute this particular obstruction. It might have three
or more blocks, so it would still need testing for a peal.

### Searching without fixing a count pattern

The program `odd_cover.py` writes the preceding test as a Boolean formula
in standard DIMACS CNF. The first 2,520 variables are $X_r$ in lexicographic
order on even rows. All other variables are determined by these once the
gate definitions are imposed. No census data are used in the search.

The sign calculation can reuse the $Z_r$ from the plain-course clauses.
For any outgoing row the sum of $\binom{n_{eb}}2$ over its three
colours is zero modulo two when the three letters differ, and one
otherwise. There are 280 outgoing rows, so summing this correction is
equivalent to counting the three-colour outgoing rows. In the cyclic
formula this changes the outgoing row test from reversed to aligned.
The incoming test still counts reversed rows. Both tests now accept
the **same three** colour sequences $uvw$, those for which
$uvwdefg$ is even at outside bell $e$ and triple $[dfg]$. Equivalently,
for each of the two tables at outside bell $i$ and $T=[xyz]$, the
sequence must make $uvwxiyz$ even.

Thus the odd-parity clause is an XOR of 2,520 forbidden-pair products,
$560·3=1{,}680$ three-colour products and 70 asymmetry bits. To compute
an asymmetry bit pick any outside bell. Test two of its three incident
pairs for unequal counts modulo two. A four-cycle meets the bell in
two edges, so at least one of these two tests detects it.

The default formula fixes a bob immediately followed by a plain, starting
from rounds. This loses no counterexamples. With all complete Q-sets
bobbed a cover using only bobs has $840/5=168$ blocks, since $B$ has order
five and no shorter orbits. A cover with odd parity and no plain course
therefore has a mixed block. Some bob in it is immediately followed by
a plain, and an even relabelling takes that bob's start to rounds.

```sh
python3 -B python/odd_cover.py > odd-cover.cnf
python3 -B python/odd_cover.py --check "$data"
python3 -B python/odd_cover.py --decode solver-output.txt
```

The first command needs no data file. It gives **11,759 variables and
53,212 clauses**. The second is a check using the pinned input below.
It tests all 64 selections at each joint against the possible matchings,
then compares the resulting gates with the actual block counts and
forced courses. The third accepts solver output with `v` lines. It uses
only the start variables, rebuilds the calls and counts the actual blocks.
Use `--unanchored` when generating the formula to omit the five clauses
that fix the initial bob and plain.

An unrestricted trial with Z3 returned unknown after 180 seconds.
This trial gives no bound on the number of solutions. The exhaustive
results below use a different method.

### An independent check by following just the bobs

For an actual calling, write $\beta$ for the set of starts taking a
bob, and put $Q=P^{-1}B$. Order the 2,520 starts by concatenating
the 360 plain courses, starting each course $C$ at an arbitrary head
$h_C$ and following $P$. Write $d_C=|\beta\cap C|$. Then

$$
 k\equiv|\beta|+\operatorname{inv}(Q|_\beta)
              +\sum_C(d_C+1)X_{h_C}\pmod2.
$$

Here the inversions compare the ordered list of bob starts with their
images under $Q$ in the same ordering of all starts.

To prove this, put a mark at $Qr$ for every bob at $r$. Since the bob
lands at $PQr$, the run it begins starts just after the mark. On a
course with marks, link each mark to the first bob strictly after it
in cyclic order. This links the marks bijectively to the $d_C$ exits.
The two lists match in order unless a run contains the head, in which
case the last mark links to the first exit. This rotation has sign
exponent $d_C-1$. Following $Q$ and then the links contracts each
block containing bobs to a cycle on $\beta$. The sign of this
permutation gives the formula above for those blocks. A course with
no exits is either absent or one plain block. Its contribution is
exactly $X_{h_C}$, as required when $d_C=0$.

## Two disjoint changes can interact

Start with the supplied kind 33 starts and set all complete Q-sets plain.
A front cube is the set of sixes with a given cyclic order $[abc]$ on
the front three. These are the [author's cubes](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/cubes/README.md).
They differ from the rear triples $[dfg]$ in the proof.

Each change below replaces eight starts in two front cubes. Each line
reassigns the prefixes among the same four suffixes.

| Change | Remove | Insert |
| --- | --- | --- |
| $A$ | 2513467 2517643 5123674 5127436 | 2513674 2517436 5123467 5127643 |
| $A$ | 1354672 1357246 3514267 3517624 | 1354267 1357624 3514672 3517246 |
| $B$ | 1372546 1376452 3712465 3716524 | 1372465 1376524 3712546 3716452 |
| $B$ | 6372514 6374152 7632145 7634521 | 6372145 6374521 7632514 7634152 |

All four combinations give covers with the same counts at all 840 joints.
The block counts here refer to the all-plain setting of complete Q-sets,
which need not minimize the number of blocks.

| Change | Blocks | Sources $d$ at 1357 | Targets $x$ at 1357 | Calls there |
| --- | ---: | --- | --- | --- |
| Neither | 64 | 4,6 | 2,4 | two plains |
| $A$ | 58 | 4,6 | 4,6 | two bobs |
| $B$ | 58 | 2,4 | 2,4 | two bobs |
| Both | 55 | 2,4 | 4,6 | one of each |

Here $T=[246]$. The two changes meet at joint 1357, where $A$ changes
the target pair and $B$ changes the source pair. This is the only joint
whose four mixed indicators sum to one modulo two.

Every individual start occurs an even number of times across these four
covers. So does every whole front-cube colouring, because $A$ and $B$ use
disjoint front cubes. But $64+58+58+55$ is odd. This proves both that
the degree really is two and that arbitrary separate scores for the 70
front-cube colourings cannot suffice.

### Four points describe this whole pattern

For these joint counts the choices split into six independent sets of
four possibilities each, and one set of 163. The latter can be drawn
using four points $0,1,2,3$. Each arrow changes two cubes. At most one
arrow can leave a point. Loops and pairs of opposite arrows are forbidden.
The twelve possibilities are given in `check_fields.py`, with
$A=(0,3)$ and $B=(1,3)$.

If $d_i$ arrows arrive at $i$, the block parity for this family is

$$
 k\equiv\sum_{i=0}^3\binom{d_i}{2}\pmod2.
$$

The six other choices and the Q-sets do not affect it. Of the 163
diagrams, 87 are even and 76 are odd. The checker matches all 163 to
the independently enumerated possibilities and counts actual cycles
once for every diagram. The same parity works throughout all $4^6$
settings by the calculation below.

## Even an arbitrary score at each individual joint fails

Consider the more flexible proposal $k\equiv c+\sum_q f_q(s_q)\pmod2$.
Here $s_q$ specifies exactly which sources and targets are selected at
joint $q$, and each labelled joint can use its own arbitrary function.
One can even allow $s_q$ to specify the calls, since the following
counterexample fixes all complete joints plain. The empty scores can
be absorbed into $c$.

There is a short computational contradiction in `check_joint_rule.py`.
Use kinds 27, 44, 47, 51, 58 and a second copy of 27 with just the change

```text
1352647 1354726 3512764 3514672
1352764 1354672 3512647 3514726
```

from the first line to the second. Their block counts with all complete
joints plain are 50, 24, 28, 55, 46 and 50 respectively. Use all even
relabellings of these six covers. The script derives the right hand sides
by following the calls and does not use the sign formula.

Identify the bells with $0,\ldots,6$. The transformations $x\mapsto ax+b$
with $a\in\{1,2,4\}$ form a group $H$ of 21 even relabellings. If a rule
worked, summing its 21 transforms modulo two would give an $H$-invariant
rule, since each sign occurs an odd number of times. This introduces no
symmetry assumption on the original scores or the covers.

There are $1+6+9+1=17$ feasible local states including the empty one.
The action on ordered joint prefixes is free. This leaves at most
$1+16·840/21=641$ coefficients including the constant, and
$6·2520/21=720$ equations. Over $\mathbb F_2$ the coefficient matrix has
rank 424 and the augmented matrix rank 425. The checker retains 212
equations whose sum cancels every coefficient and leaves $0=1$.
This excludes additive scores for individual joints. The 12-slot
formula allows interactions between several joints.

## What the census check establishes

A count pattern specifies $n_q$ at every labelled joint. Under even
relabellings and odd relabellings coupled with reversal, the 60 supplied
examples give 34 patterns. Fix a representative of each pattern and allow
**all** starts with those counts, without requiring any symmetry or any
sequence of exchanges from the representative.

1. Each front cube has 12 sixes. At each of its four outgoing corners
   the counts prescribe the multiset of the three front colours. Try at
   most $6^4$ assignments and keep precisely those with the prescribed
   incoming counts. These lists are complete because the corner and the
   front colour determine the joint.
2. Only singleton joints can forbid a pair of these choices. Temporarily
   force a choice and remove incompatible choices at its neighbours,
   propagating until stable. Discard the original choice only if a list
   becomes empty. Enumerate the remaining connected components of these
   constraints by backtracking. Different components now choose independently.
3. For each component compute the change in parity from the supplied
   representative. To justify adding changes from different components,
   the checker also tests all their pairwise interactions.
4. Mark starts present in every setting, and starts possible in some
   setting. A plain orbit contained in the first set with all its bob
   successors outside the second is a forced block throughout the pattern.
   This suffices for a lower bound. The earlier orbit test gives the exact
   number for any specific choice of starts.

For step 3, the counts fix $K$ and each row entering $R$ belongs to
one front cube. The only interactions between disjoint components
come from the selected forbidden pairs. Write $F(abcdefg)=caebfgd$
for the forbidden target. If $D,E$ are sets of toggled indicators,
the mixed difference modulo two is

$$
 |F(D)\cap E|+|F(E)\cap D|.
$$

It vanishes for every pair of changes from **different** components
in the 34 calculations. Quadraticity then proves that the signed counts
multiply, with the sign of the reference included once. Explicitly, if
$p$ is its parity and $p_D$ is the parity after changing just $D$, then

$$
 N_{\rm even}-N_{\rm odd}
 =(-1)^p\prod_{\text{components }L}
             \sum_{D\in L}(-1)^{p_D+p}.
$$

Only two patterns admit odd parity. These counts are for one labelling
of each pattern, counting starts before any choices at complete joints.

| Kinds sharing the pattern | Even | Odd | Plain courses common to every setting, at least |
| --- | ---: | ---: | ---: |
| 14 | 0 | 1 | 3 |
| 33 and 49–59 | 356,352 | 311,296 | 12 |

For example the three forced courses for kind 14 contain 1475236,
1526374 and 1634725 respectively. For the particular odd representatives
14, 50, 51, 53, 54 and 56 the exact numbers forced by their starts are
3, 13, 13, 14, 14 and 13.

Multiplying each pattern's count by $5040$ divided by its stabilizer
order gives **28,658,395,895,718** labelled start sets, of which
**65,372,400** are odd. Each complete joint independently doubles the
number of covers with calls.

Of all these start sets, **907,813,141,722** (about 3.17%) admit a
calling with no plain course. All are even. For this count, drop a plain
orbit test if some start is impossible or one of its breaks is guaranteed.
For each remaining test collect every component that can affect one of
the seven starts or either factor in a possible $Z_r$. Join components
that occur in a common test. The checker enumerates all choices within
each resulting group, then multiplies the numbers that pass. This counts
each start set once, regardless of how many callings can avoid plain
courses.

The [search with variable joint counts](../starts/balances.md) also shows that any
new pattern must change the differences between incoming and outgoing
counts on at least five of the 35 unordered four-bell sets, compared to
every known pattern in every labelling.

## Reproduce

Run with Python 3.10 or later, with assertions enabled. All scripts use
the standard library and the local `check_parts.py` and `check_kinds.py`.
The input is the same pinned file as in [the earlier checks](../overview/exact-parts.md#reproduce).

```sh
data=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/ai-named-claude/bells/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt -o "$data"
python3 -B python/local_sign.py "$data"
python3 -B python/check_joint_rule.py "$data"
python3 -B python/check_fields.py "$data"
```

The first script tests all partial joint matchings, checks the two
versions on all 138 local count matrices and compares every
one of the 70 local signs with the actual calls for each of the 60
covers. It checks the forced plains against the local matchings and
the contraction formula for both the supplied callings and the
callings with all complete Q-sets bobbed.
The second checks the contradiction for separate joint scores. The
third enumerates the 34 patterns and verifies the four-point description.
