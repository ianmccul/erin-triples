# How far away must a new Erin pattern be?

This is a separate finite search using the [local sign note](../block-parity/local-sign.md)
and the same [60 supplied examples](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).

Each cover gives 840 joint counts $n_q$, indexed by ordered prefixes of
four bells. For an unordered four-set $S$, collect the 24 counts indexed
by the permutations of $S$. Define the corresponding **balances** by

$$
 h_{S,abc}=n_{abce}-n_{caeb},\qquad S=\{a,b,c,e\}.
$$

In the [front cube](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/cubes/README.md)
with cyclic order $[abc]$, this counts entries of colour $abc$ at the
incoming corner $e$ minus those at the outgoing corner $e$. Thus an
imbalance describes a difference of two counts. A cover need not have
zero imbalance at every corner.

**Result by exhaustive computation.** Fix any one of the known count
patterns, in any labelling and either direction. Allow arbitrary changes
to the balances on any four of the 35 four-sets, keeping the balances on
the other 31. Allow the underlying counts, starts and calls to vary
everywhere. The only feasible count pattern is the original one.

In particular an odd cover with no plain course must differ in balance
on at least five four-sets from every known pattern. This follows because
the [fixed-count check](../block-parity/local-sign.md#what-the-census-check-establishes)
already excludes such covers for each original pattern. The same bound
holds for a peal. It is a distance in the balances, with no bound imposed
on the number of changed starts.

## How much information do the balances keep?

Write $q=caeb$ and $\tau(q)=abce$. On the four places $\tau$ is a
4-cycle. The differences $n_{\tau(q)}-n_q$ along a cycle sum to zero,
and the four terms come from four distinct faces of the four-set.
Consequently fixing three faces of balances always fixes the fourth.

There is also a short description of all the freedom left at one
four-set. Take two tables with the same balances and put $z=n'-n$.
Then $z_q=z_{\tau(q)}$. Number the letters $0,1,2,3$. The six
orbits of $\tau$ are represented by $1203,1032,2013,0312,0123,0231$.

Group the twelve even prefixes by their third letter. Each of the six
orbits occurs once in each of two rows, so its value labels the edge
between those two letters. All six edges of the complete graph on four
vertices occur. The four row sums of $z$ are zero. Adding the equations
at the ends of an edge and subtracting the other two gives twice its
value minus twice that of the opposite edge. Thus opposite edges agree.

The two third letters of the even prefixes on the orbit of $q$
are either $q_2,q_3$ or $q_1,q_4$, depending on its parity.
It follows that $z_q$ depends only on the partition
$\{q_1,q_4\}\mid\{q_2,q_3\}$. Its three values sum to zero.
Each occurs eight times. In particular, any one outgoing corner,
together with the balances, determines the whole count table.
All counts at that corner are nonnegative and sum to three, so at most
ten tables are possible.

This gives another distance bound. A nonzero change preserving the
balances on a four-set must change at least 16 of its joint counts.
A change that alters balances must change at least four counts in that
four-set, since a matrix with zero row and column sums cannot be nonzero
in fewer than four places. Thus a new count pattern outside the census
changes at least 20 individual joint counts from every reference.

## Why the enumeration is small enough

1. For each four-set the two possible orientations of its complementary
   triple give two $4\times4$ matrices as in the sign formula. Each has
   zero diagonal and row and column sums three. There are 138 possible
   matrices, by trying the ten ordered partitions of three in each row
   and testing the column sums. Thus a four-set has $138^2=19{,}044$
   possible count tables before imposing any further conditions.
2. The 19,044 tables give 15,597 different balance tables. Each balance
   table has at most ten possible count tables. Also, specifying any
   three of the four faces of a balance table determines the fourth.
   Here a face is a three-element subset of $S$ with all six orders of
   its bells. Both facts are checked on the entire list.
3. For an ordered triple $abc$, the four values of $h_{S,abc}$ over
   sets $S$ containing it sum to zero. Both sums in the difference count
   all selected entries with prefix $abc$. Thus a changed face needs
   contributions from at least two changed four-sets. By step 2 each
   changed four-set needs to share at least two distinct faces with
   others in the change.
4. No support of size one or two passes this test. There are 210 possible
   supports of size three and 420 of size four. For each support choose
   the balance tables successively. When the last four-set at a face is
   reached, its six differences are prescribed by the sum condition.
   Use the complete list from step 2 to try every table satisfying all
   such prescriptions. Requiring the changed tables to differ from the
   original avoids counting a smaller support again.

Across the 34 reference patterns this produces 12 changes on three
four-sets and 28,790 on four. Under even relabellings preserving the
reference counts these reduce to 1 and 2,557 cases respectively.
This reduction identifies equivalent inputs. The candidate covers
themselves can have any symmetry or none.

## Testing a proposed list of balances

Regard a front cube as 12 directed edges $e\to d$ on its four outside
bells. Its colours are the three possible rotations of the prefix. For
each choice of $e,d$ and rotation, the remaining two letters have the
unique order giving an even row. Each colouring selects exactly one
entry per six in that cube.

* Group all $3^{12}$ colourings of a cube by their four triples of
  balances. At each corner the three entries sum to zero. The checker
  packs two entries in signed base seven, which is exact because they
  range from $-3$ to $3$.
* Keep the entire list for the specified balances at each cube. At each
  four-set keep all possible count tables for its balances. Each of the
  eight incident cube corners must have the outgoing triple prescribed
  by the chosen table. Its incoming triple then follows from its balances.
  The checker verifies that the outgoing triple at any one corner
  distinguishes the candidate tables. Remove a table if one of its
  incident corners no longer admits it. Remove colourings when they
  require a deleted table.
* A singleton joint forbids one target for each source. For any two
  cubes sharing singleton joints and any fixed candidate table there,
  group the colourings of the second cube by their chosen positions at
  these joints. A group is removed only when no remaining colouring of
  the first cube with the same table supports those positions. The
  forbidden map is $abcdefg\mapsto caebfgd$. Joint sizes zero, two
  and three always admit matchings.
* Apply these removals until stable. Branch on a four-set with several
  remaining tables, trying every one. If the counts are the reference
  counts, existence is known and the fixed-count calculation applies.
  Otherwise choose a cube involved in an incompatible pair and try
  each of its remaining colourings. This partitions all possible
  completions. If all remaining
  pairs are compatible, choose a colouring in each cube and check the
  resulting cover directly. No such additional cover was found.

The search is repeated for all 34 initial balance patterns as well as
the changes listed above. This first case is essential because the
counts themselves can change without changing any balances.

## Reproduce the search around the census

After obtaining the pinned data as in [the sign note](../block-parity/local-sign.md#reproduce),
use Python 3.10 or later with assertions enabled.

```sh
python3 -B python/check_balances.py "$data"
```

The optional second argument is the maximum number of changed four-sets.
The default is 4. Setting it to 0 checks the initial balances with all
underlying count tables free. The code uses integer bit sets for the
remaining lists of colourings. Its search order affects running time
only.

## A restriction independent of the census

Consider the case $h=0$ at every four-set. In ringing terms, for each
choice of front three and their order, every outside bell starts in
fourths just as often as it starts in fifths. There is **no cover** with
that property.

The following computation treats every possible start. Among the
$3^{12}=531{,}441$ front-cube colourings, 1,755 have all four triples of
balances zero. On one cube the even relabellings and the odd relabellings
coupled to reversal give 72 transformations preserving that cube. They
split those 1,755 colourings into 38 classes. The checker constructs the
actions on the 36 possible entries and checks the partition, including
transport to all 70 cubes.

Order the 38 classes. Take the first one occurring anywhere in a proposed
cover. Move that cube to the reference cube and its colouring to the
chosen representative, using relabelling and, when necessary, reversal.
At the other cubes allow all classes from that one onward. This gives 38
searches with the same constraints as before. All fail. The normalization
does not require any symmetry of the cover. A Python search and a second
implementation of the backtracking in C++ agree.

### Exactly three nonzero four-sets are impossible by hand

One or two are already excluded by the four-cycle and face-sum
arguments. For three, each four-set must share two different faces with
the others. Thus the sets have the form $1234,1235,1245$ after
relabelling. Indeed the first two share a triple, and the third must
contain the two bells outside their intersection and two of the three
inside it.

View these as the three edges of a triangle on $3,4,5$, with $1,2$
adjoined to every edge. Each edge $rs$ carries one six-entry vector of
balances on face $12r$ and another on face $12s$. Write the indices of
either vector in the standard form $123,132,213,231,312,321$ by renaming
the third bell of the face as 3. For example on $1234$ the index $231$
on face $124$ means $241$.

Along a $\tau$-cycle two of the four differences vanish, so the other
two are negatives. Tracing $\tau(caeb)=abce$ shows that the vector at
the other end of the edge is the negative of the first with coordinates
interchanged in these pairs

$$
 (123,231),\qquad (132,213),\qquad (312,321).
$$

At a vertex of the triangle the two incident vectors are also negatives
by the face sum. Going round the triangle applies the displayed
permutation three times and cancels all six minus signs. The vector
therefore agrees on each displayed pair.

The entries in each cyclic order of the front triple sum to zero,
since each corner has three incoming and three outgoing edges.
Consequently the six coordinates are $(-t,-t,-t,-t,2t,2t)$ in the
standard order above. They are nonzero as a vector, so we may exchange
3 and 4 if needed to arrange $t\ge1$ on face $123$ of $1234$.

At this four-set the following equalities use only those differences
and the zero differences on faces $134$ and $234$.

$$
\begin{aligned}
 n_{1423}&=n_{4312}=n_{3241}=n_{2134}+t,\\
 n_{3124}&=n_{2341}+2t,\\
 n_{4321}&=n_{3142}=n_{1234}+t.
\end{aligned}
$$

The three counts on the left have third letter 2 and the same parity
of the prefix. They form one row of a count matrix. Their sum is three,
but nonnegativity makes it at least $4t$. This proves the contradiction.

### Exactly four nonzero four-sets

The support test leaves 420 possible supports of size four. For 315
of them each four-set shares exactly two different faces with others
in the support. For 105 each four-set shares three. Enumerating the
balance tables subject to the face sums gives 14 candidates per
support in the former case and ten in the latter, for a total of
$315·14+105·10=5{,}460$. They form 12 orbits under even relabelling.

For each of these 12 balance patterns, first choose count tables on
the four exceptional four-sets. Use the symmetries preserving the
balance pattern to remove duplicates. Reversal coupled with an odd
relabelling $g$ sends joint $q$ to $g(\rho(q))$, where
$\rho(q_1 q_2 q_3 q_4)=q_2 q_1 q_4 q_3$. This follows by taking the
last row of each six as its reversed start. Since
$\rho\tau=\tau^{-1}\rho$, reversal permutes the balances and changes
their signs. In particular it preserves the property of vanishing
on a four-set. This also justifies using both directions for the
earlier distance bound.

The checker tests each relabelling on the entire list of allowed
tables at each exceptional four-set. The remaining 31 four-sets have
zero balances, leaving all ten choices at each. The numbers of
representatives on the four exceptional sets, in program order, are

$$
   7,1,21,127,1,13,1,127,21,13,1,1 .
$$

This gives 334 cases. Use the same cube search with the initial count
choices restricted accordingly. None admits a cover. Together with
the zero case and the hand argument, this gives a result independent
of the census.

**Every cover has nonzero balances on at least five four-sets.**
There is a convenient version directly about the selected starting
rows. For each ordered triple $abc$ and outside bell $e$, count the
starts of the form $abce\ldots$ and $abc{\cdot}e\ldots$. **At least
40 of these 840 comparisons give different counts.**

To see why, a single four-set has eight oriented corners, each
specifying three balances whose sum is zero. The checker tests all
$\binom85=56$ choices of five corners. In every case the projection
onto the five corners distinguishes all 15,597 balance tables. Thus
a nonzero table differs from zero at four or more corners, each
contributing at least two nonzero entries. Five such tables give at
least 40. By the same argument any pattern outside the census differs
from each reference in at least 40 balance entries.

The smallest numbers among the supplied examples are 15 nonzero
four-sets and 192 nonzero entries, both attained by kind 15.
The lower bounds 5 and 40 need not be sharp.

### Reproduce the census-independent check

The following commands require Python 3.10 or later and a C++20 compiler.
They use no census data. The full search takes longer than the
fixed-count check. The program prints a line as each orbit finishes.

```sh
build=$(mktemp -d)
g++ -O3 -march=native -std=c++20 cpp/balance_search.cpp -o "$build/balance_search"
python3 -B python/check_sparse.py --solver "$build/balance_search"
```

The C++ program accelerates just the search over the bit sets constructed
in Python. The caller checks any proposed cover against the original
matching rules. Omitting `--solver` runs the backtracking in Python as
well. Use `--zero-only` to restrict either run to the 38 classes at
zero balance. The two implementations use the same local constraints.
They can visit different numbers of nodes because they handle settled
count tables differently.

The exclusion here concerns a small number of nonzero balances.
It does not imply that an arbitrary odd cover must contain a plain
course, or that a peal cannot exist.
