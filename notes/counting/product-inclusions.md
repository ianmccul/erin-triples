# Which Erin covers can be reached by adding or removing products?

Write $\mathcal Z(S)$ for the set of positions $r$ with
$Z_r=X_{Br}X_{B^{-1}Pr}=1$, called stars in the
[joint table](../six-ends/boundary.md#one-product-three-different-roles).
The joint counts $n_q$ give the number of selected starts at each
ordered target prefix $q$ of length four. The 60 supplied examples
give [34 patterns](../block-parity/local-sign.md#what-the-census-check-establishes)
of these counts, with 8,301 labelled versions in all.

**Result.** Start with any cover having one of these count patterns.
At each step replace it by any cover whose set of stars either
contains the old one or is contained in it. The direction may change
at every step. Every resulting cover still belongs to the known
patterns, and **the parity of the number of blocks never changes**.
From an odd cover, all steps preserve the same labelled counts and
the same three or twelve plain courses made entirely of singleton
joints. In particular no such sequence can reach a peal.

There is a quantitative separation too. Compared with **every**
known pattern in every labelling, a new pattern must

* lose at least **nine** of the stars common to that pattern,
  or at least **thirteen** for either pattern admitting odd parity,
  and
* gain at least one star at a joint where the pattern never has one.

This gives minimum Hamming distances of 10 and 14 respectively in
the 2,520 product bits. The search takes place in the full space
of covers. It does not assume that the census is exhaustive.
The distance bounds need not be sharp.

## Two one-sided tests

For a fixed labelled count vector $n$ define
$$
 L_n=\bigcap_{S:\,n(S)=n}\mathcal Z(S),\qquad
 U_n=\bigcup_{S:\,n(S)=n}\mathcal Z(S),\qquad
 H_n=\{q:n_q\ge2\}.
$$
Intersections and unions are over all feasible starts. By the
joint table, the set of joints containing at least one star is
exactly $H_n$ in every setting. Let $S'$ be any cover, with counts
$m$ and star set $\mathcal Z'$.

For every one of the 8,301 reference vectors $n$, **either** test
below is sufficient to force $m$ to be a known vector.

1. $L_n\subseteq\mathcal Z'$. This still works if we allow **any
   eight** omissions from $L_n$. In fact the missing stars are then
   forced back. For kinds 14 and 33 we can allow twelve.
2. $H_m\subseteq H_n$. The stronger information
   $\mathcal Z'\subseteq U_n$ therefore also suffices.

These statements are finite implications. Here is the complete list
of additional possibilities for $m$ in each of the three calculations.
In the labelling of the reference, $m=n$ is always possible. Unless
listed, it is the only possibility. Entries give kind numbers identifying
the pattern, with repetitions indicating distinct labelled count vectors.

| Reference | Contains $L_n$ | Contained in $U_n$ | Joints contained in $H_n$ |
| ---: | --- | --- | --- |
| 1 | 2 | 3 | 2, 3, ten copies of 34 |
| 2 | | 1, 3 | Same joint list as 1 after relabelling |
| 3 | 1, 2, 4, five copies of 29 | | |
| 4 | | 3 | 3 |
| 5 | 6 | | |
| 6 | | 5 | 5 |
| 15 | 19 | | |
| 17 | | | Two copies of 35 |
| 19 | | 15 | 15 |
| 28 | | | 15, 19 |
| 29 | | 3 | 3 |
| 31 | | 32 | 32 |
| 32 | 31 | | |
| 37 | | | 3 |

Every extra result in the first column satisfies $L_n\subsetneq L_m$
and $U_n\subsetneq U_m$. Both strict inclusions go the other way in
the second column. In particular **the precise star set determines
all 840 counts whenever one realization has known counts**. Indeed if
two different count vectors gave the same set, the first test applied
in both directions would give opposite strict inclusions.
The coarser last column only concerns joints.

### Reading the result without an example file

The two patterns admitting odd parity can be constructed directly
by the [two positive tests](../six-ends/boundary.md#two-lists-of-products-that-force-odd-parity),
called A and B. For an independent description requiring only
**zeros** take the images of these joint names under the same groups.

| Family | Group generators | Joint names | Number of joints |
| --- | --- | --- | ---: |
| A | $(1234765)$ and $(237)(456)$ | 1235 1247 1253 1264 1276 1432 1467 | 147 |
| B | $(123)(567)$ and $(26)(37)$ | 1237 1256 1263 1275 1326 1357 1362 1536 | 96 |

Allow stars only at the resulting joints. It is unnecessary to say
which, if any, positions in them carry stars. In each case this forces
the exact labelled counts. In A there are 126 doubles and 21 full
joints. In B there are 84 doubles and 12 full joints. The complete
joints are the images of 1432 and 1536 respectively.

| Family | Common stars | Possible stars | Common stars sufficient, in any locations within $L_n$ | Forced singleton plain courses |
| --- | ---: | ---: | ---: | ---: |
| A | 210 | 210 | 198 | 3 |
| B | 144 | 180 | 132 | 12 |

The last two tests in the table are different from the *particular*
sets of just 42 and 48 products in the positive tests. Here the
locations within $L_n$ are arbitrary. In A every setting is odd.
In B the [four-point rule](../six-ends/boundary.md#why-the-ambiguity-occurs-only-once)
is still needed to decide the parity.

## Why inclusion preserves parity

If stars are only added, use test 1. If only removed, use test 2.
This proves closure under either direction, including a sequence
of arbitrary length. The only count patterns with odd settings
are A and B. No other reference leads to A or B in either direction,
and neither A nor B can move to different counts.

A has only one star set. At a fixed labelling of B the 163 settings
of the large component have 163 distinct star sets. Write $x,y$ for
the presence of two incoming arrows at the same point of the
[four-point diagram](../six-ends/boundary.md#why-the-ambiguity-occurs-only-once).
At the corresponding double the stars have indicators
$$
                         ((1-x)(1-y),x,y).
$$
Adding stars preserves every existing arrow. At a point with no
incoming arrow or just one, adding any arrow removes a star at a
previously empty pair, which is forbidden. The only possible strict
increase is therefore from two incoming arrows to all three. Three
incoming arrows use all other sources, and the destination cannot
point back to any of them. No other arrows can survive.

Thus there are exactly twelve strict inclusions, three into each
of the four diagrams with a triple. All are from 157 to 159 stars,
and both ends have odd block parity. There are 72 diagrams with
one incoming pair and four with a triple. In particular among the
known odd star sets there are
$$
 240+210\cdot76=16{,}200\quad\text{distinct labelled sets},
 \qquad 240+210(60+4)=13{,}680\quad\text{connected components}
$$
under inclusion. The argument proves that even an undiscovered
cover cannot join two of these components.

Allowing arbitrary changes of **at most two** product bits per step
also preserves parity for a chain starting in the census. The distance
bound keeps the chain in the known patterns. A step involving A or B
stays at its original labelled counts. Inside B the closest opposite
parities have distance **three**. There are 144 even-to-odd pairs at
this distance, each losing one star and gaining two. For instance
start with one arrow into a point and add a second into that point.
This makes one formerly single-arrow pair mixed and changes an empty
pair to a single-arrow pair. The other patterns are all even.

A chain allowing up to **nine** arbitrary product changes per step
also stays in the known patterns, but can change parity. The same
closure holds if each step is allowed to lose at most eight stars
and gain arbitrarily many. These statements concern the product sets
of valid covers at the steps. The intervening bit strings need not
themselves be realizable.

## What a complete set of stars leaves undecided

The number of labelled sets of stars among the known patterns is
**1,626,376,863,693**. The following multiplicities count start sets,
before deciding the calls at full joints.

| Start sets giving the same stars | Distinct star sets |
| ---: | ---: |
| 1 | 1,599,952,693,158 |
| 256 | 21,139,312,320 |
| 4,096 | 5,284,858,215 |

The weighted sum is 28,658,395,895,718. Every ambiguity here consists
of independent [four-six exchanges](../overview/exact-parts.md#which-moves-are-included)
affecting only singleton joints. This conclusion uses the complete
fixed-count computation and the proof that the star sets of different
counts cannot coincide. It also describes the entire set of solutions
in the full problem with any one of these precise star sets.

The forced courses in A and B have a further property. **Every one
of the seven joints of each course has count one.** At a fixed labelled
count vector, a plain orbit all of whose joints have count one becomes
a block exactly when all seven starts are present. For each such orbit
the checker tests simultaneous presence within each independent
component. Among the 34 count patterns it finds just three with any
such blocks. Kind 14 has three, kind 32 has twelve, and kind 33 has
twelve. In every case their identities are constant throughout the
count pattern. There may be further plain courses involving doubles.

## Verification of the one-sided tests

[product_inclusions.py](../../python/product_inclusions.py) computes $L_n,U_n$
using the [independent components at fixed counts](../block-parity/local-sign.md#what-the-census-check-establishes).
It joins components when one star reads a start from both. Each
resulting group has at most 163 settings. A product varies within
at most one group. Thus taking unions and intersections one group
at a time is exact. The intersection also equals the set of products
whose two factors are both fixed present. The counts of different
star sets multiply across groups. Every group producing repeated
sets has exactly four settings, obtained by taking or leaving two
disjoint exchanges. The checker identifies both exchanges and
checks all eight joints of each.

For the lower test start with all 17 legal joint words and the three
choices at every suffix. Require each common star, propagate shared
start bits and try local states as in the
[positive tests](../six-ends/boundary.md#how-to-check-both-implications-without-any-example-file).
If some joint still has multiple counts, branch on all its remaining
words. Stop a branch once the count vector is determined. This takes
59 nodes and gives 46 leaves. Each resulting vector is matched to
a known example by an explicit relabelling, possibly with reversal.
For every additional vector the checker verifies the strict
inclusions for both bounds, so these are genuine possibilities.

### The upper tests

A useful hand reduction applies at each of the two count matrices
on an unordered four-set. A row and a column each sum to three.
Thus the allowed high entries, taken from $H_n$, form a partial
matching. Each allowed entry must be at least one, since the other
two entries in its row are at most one.

Start with ones in all off-diagonal positions. Each new zero has
to be in the row of an allowed entry $i$ and the column of a
different allowed entry $j$. Draw an arrow $i\to j$. The count at
$i$ is both one plus its outdegree and one plus its indegree.
Conversely any such balanced system of arrows gives a count matrix,
excluding loops and arrows landing on the structural diagonal.
The empty system gives the all-ones matrix.

The helper [support_search.cpp](../../cpp/support_search.cpp) implements
equivalent filtering by starting with all $138^2=19{,}044$ pairs of
matrices on each of the 35 four-sets. At a joint order the targets by
the forbidden pairing $u\mapsto Fu$ with $F(abcdefg)=caebfgd$.
A star at $Du$ is the coincidence of selected $u$ and $Fu$.
Give the joint a three-bit mask of permitted coincidences, from
$U_n$ or, in the coarser test, all or none from $H_n$.

* At a double at least one coincidence must be permitted. At a
  triple all three must be. For a singleton any coincidence is
  forbidden by legality.
* At each front cube try all $3^{12}$ fillings. At each of 24 slots,
  meaning one colour at one corner, apply the count filter and, at
  a double, require a selected position permitting a coincidence.
* Between a cube and a four-set match the six counts at their shared
  corner simultaneously, three outgoing and three incoming. Across a
  joint require that the positions chosen on one side have a choice
  of the same size on the other with all coincidences permitted.
  Repeat deletions in both directions until stable.

Every genuine cover survives. Branch on all remaining choices at
one four-set until the counts are settled. For a candidate count
vector seek one actual filling. If any incompatible pair across a
joint remains, branch on the choices of one of the two cubes. With
no incompatible pair arbitrary surviving fillings work. The special
all-singleton vector can be excluded once and reused across the
tests, since all its products must vanish. Every witness is checked
by the Python driver against the original matchings and classified
by its counts.

| Bound | Tests | Count search nodes | Count leaves | Filling search nodes | Feasible vectors including repeats between tests |
| --- | ---: | ---: | ---: | ---: | ---: |
| $U_n$ | 34 | 182,815 | 13,218 | 109,811 | 42 |
| $H_n$ | 33 | 5,819,220 | 839,813 | 1,459,209 | 55 |
| Reflected $H_n$ | 33 | 4,128,988 | 688,143 | 1,037,050 | 0 |

The joint lists for 1 and 2 agree after relabelling, saving one
test. For the independent A and B calculations the joint-list
search visits just 53 and 72 count nodes, respectively.

### Reflecting the high joints

Apply an odd permutation of the bell names to $H_n$, with no change
to the order of the four places of the joint name. **No cover at all**
can have all of its high joints inside any one of these reflected
lists. The last line in the table repeats the same search with the
transposition $(12)$ applied to the lists. All other odd permutations
are obtained by even relabelling. Equivalence between lists under
relabelling and reading backwards survives reflection, since the
letter permutation commutes with the place permutation and conjugates
even relabellings to even ones. Thus the same 33 tests still suffice.

This is stronger than ruling out the reflected integer counts. Even
the distinction between a double and a triple and the requirement
that each listed joint be high have been discarded. Some reflected
lists of **parities** do occur, as explained in the
[parity calculation](../starts/joint-parity.md#allowing-odd-relabellings-without-reversal).

The connection with actual starts is worth making explicit. Swap
places six and seven as well as interchanging the bell names 1 and 2.
This preserves evenness and permutes the sixes. On both sides of
every joint it reflects the joint name as above. Conjugation by this
operation fixes the bob $B$ and interchanges the plain $P$ with the
forbidden step $F$. Doubles and triples always admit a matching once
the counts agree. Thus reflected starts could support a cover exactly
when every singleton of the original cover uses a bob. The
[singleton calculation](../six-ends/singleton-plains.md) investigates this
obstruction without fixing any joint counts.

### Allowing missing common products

The helper [loss_search.cpp](../../cpp/loss_search.cpp) checks a covering of
the possible sets of omissions. To allow $t$ omissions, attach
arbitrary labels in $\mathbb F_2^t$ to the positions of $L_n$.
Any $t$ or fewer labels lie in an affine hyperplane, since their
differences from one of them span dimension at most $t-1$.
Repeated labels are harmless. For every nonzero linear form try
each of its two levels as the allowed set of omissions. This gives
510 cases at $t=8$ and 8,190 at $t=12$.

For kind 15 there are only 96 common stars and the implications
are harder. Use nine coordinates for eight omissions. Two independent
linear equations now hold throughout the missing set. Taking each
two-dimensional space of forms once gives
$$
                 4\cdot511\cdot510/6=173{,}740
$$
cases. The labels in the program are chosen with a fixed seed.
The proof checks every flat of the indicated dimension, for any
labelling produced.

For a case, require both factors of every product outside the allowed
set. Propagate the forced bits in all joint and suffix lists. To
prove another factor present, try its absence. A contradiction
permits the deduction. Difficult contradictions use further branching
on a bit, testing both values. A depth cutoff gives no deduction.

If the deductions stall, retain only the products still unresolved
and partition them into $t+1$ nonempty groups. At least one group
contains no omission. Try every group in that role, shrinking the
allowed set each time. When at most $t$ remain, the program must
prove the remaining factors directly or report failure. The final
run proves every case, 189,550 initial flats for $t=8$ and 16,380
for $t=12$.

## Reproduce

Use Python 3.10 or later, assertions enabled, and a C++20 compiler
with unsigned 128-bit integers. For the full searches obtain the
[pinned data](../block-parity/local-sign.md#reproduce).

~~~sh
build=$(mktemp -d)
g++ -O3 -std=c++20 -march=native cpp/support_search.cpp -o "$build/support_search"
g++ -O3 -std=c++20 -march=native cpp/loss_search.cpp -o "$build/loss_search"

# No example file. The two families are constructed from their seeds.
python3 -B python/product_inclusions.py --solver "$build/support_search"
python3 -B python/product_inclusions.py --loss-solver "$build/loss_search"

# All reference patterns.
python3 -B python/product_inclusions.py "$data"
python3 -B python/product_inclusions.py --solver "$build/support_search" "$data"
python3 -B python/product_inclusions.py --solver "$build/support_search" --joints "$data"
python3 -B python/product_inclusions.py --solver "$build/support_search" --mirrors "$data"
python3 -B python/product_inclusions.py --loss-solver "$build/loss_search" "$data"
~~~

The last three searches take longer. Branch order and partition order
can affect the amount of work. No failure or inconclusive branch
is counted as a proof.
