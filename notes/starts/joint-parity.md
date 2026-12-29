# Changing the parities of the joint counts

Write $n_q$ for the number of selected sources at joint $q$, which
also equals the number of selected targets. There are 840 joints.
Keep just $\nu_q=n_q\bmod 2$. There are two results by finite search.

**For every bobs-only Erin cover**, at least 48 of the joint counts are
even. Consequently at least **24 joints have two or three starts**.
In particular the [product $Z$](../six-ends/boundary.md#one-product-three-different-roles)
is one in at least 24 positions. This calculation needs no census.
A [later count at each bell](../six-ends/bell-gap.md) strengthens these lower
bounds to 106 even entries and 53 double or full joints.

**For any one of the 34 known patterns**, compare the 840 parities with
those of another cover. If they differ at fewer than 48 joints, the
integer counts agree at all 840 joints. This works in every labelling
and both directions. The starts and the calls can still vary. For
example, the [two covers](../six-ends/boundary.md#two-covers-that-separate-the-data)
with 58 and 49 blocks have the same counts.

Thus a peal, or any odd cover without a complete plain course, would
have to change at least 48 of these bits from every known pattern.
The [reflected tests](#allowing-odd-relabellings-without-reversal)
show that this last assertion holds even when the bell names are
permuted arbitrarily, with or without reversal.
This uses the [earlier fixed-count result](../block-parity/local-sign.md#what-the-census-check-establishes)
which excludes all such covers when the counts agree.
Neither distance bound is claimed sharp.

## The count behind the first result

Let $N_i$ count joints with $i$ selected starts. Counting joints and
then starts gives

$$
 \sum_i N_i=\sum_i iN_i=840,\qquad
 N_0=N_2+2N_3,\qquad
 N_0+N_2=2(N_2+N_3).
$$

The distance of $\nu$ from the all-ones vector is exactly $N_0+N_2$.
Each double or full joint contributes at least one product equal to
one by the joint table. The all-ones vector is an algebraic reference,
not an assumed feasible cover. Both this vector and every cover have
even weight, so it suffices to exclude distances zero through 46.

## Enumerating all possible changes up to weight 46

Use the [four-set representation](balances.md#how-much-information-do-the-balances-keep).
Partition the joints by the unordered set of four bells in the joint
name. There are 35 four-sets and 24 joints in each. At a four-set,
the two orientations of the complementary triple give two count matrices
with row and column sums three. Each matrix has 138 possibilities.
Each of the $138^2$ pairs therefore gives a 24-bit vector of parities.

Subtract the vector of ones modulo two. The resulting 1,024 distinct
vectors are **all** the vectors with even row and column sums. For a
single orientation the 12 off-diagonal positions are the edges of the
connected bipartite graph on four rows and four columns with the diagonal
removed. Its even-edge space has dimension $12-8+1=5$. Two orientations
give dimension ten. In particular this list includes the difference
between any two allowed parity vectors on the four-set.

For a change $v$ on one four-set, take the differences of parities

$$
                h_{abc}=v_{abce}+v_{caeb}\pmod2
$$

for each ordered triple $abc$ in the set, with $e$ the remaining letter.
Group them into four faces of six bits, one face for each unordered triple.
They obey two elementary restrictions.

1. On the four four-sets containing a given triple, the six-bit vectors
   on that face must sum to zero modulo two. Indeed, for each order
   $abc$ the original integer balance sums to zero as the outside bell
   $e$ varies. Both sides count all selected starts with prefix $abc$.
   This holds at the all-ones reference too.
2. The 1,024 local possibilities have 256 different values of $h$,
   with four choices of $v$ per value. At zero the choices have weights
   $0,16,16,16$. For a nonzero $h$ the following minima follow by
   scanning all 1,024 vectors.

| Nonzero faces of $h$ | 2 | 3 | 4 |
| --- | ---: | ---: | ---: |
| Minimum weight of $v$ | 8 | 6 | 4 |

Let $T$ be the set of four-sets with nonzero $h$. Every member must
share at least two different faces with others in $T$. If it shares
$m$ faces it costs at least $12-2m$ in weight. Thus a nonempty $T$
has size from 3 to 11. The helper enumerates every support that passes
these two tests at total weight at most 46. A partial support with $u$
faces used only once and $j$ four-sets still to choose will leave at
least $u-4j$ such faces, since one addition can account for at most
four. Each face still used only once costs two on top of the minimum
four per site. This explains the optional early pruning.

There are 135,142 nonempty candidate supports, in 84 orbits under the
5,040 relabellings and reversals. For each representative try local
changes. On the last visit to a face the sum condition prescribes its
six bits. Outside $T$, include all possibilities of cost 16 while the
weight budget allows. Include $T=\varnothing$ separately.
An odd relabelling interchanges the first two and the last two letters
of a joint name on reversal. This reverses the four-cycle used for
the differences, so preserves whether $h$ vanishes on a four-set.

The following counts are for candidates satisfying the linear tests.
The search for actual covers is a second step.

| Changed parities | Labelled candidates | Orbits |
| ---: | ---: | ---: |
| 16 | 105 | 1 |
| 24 | 1,680 | 2 |
| 32 | 15,435 | 12 |
| 36 | 4,480 | 3 |
| 40 | 300,384 | 103 |
| 42 | 53,760 | 16 |
| 44 | 287,280 | 68 |
| 46 | 161,280 | 36 |
| **Total** | **824,404** | **241** |

## Testing a complete vector of parities

A front cube fixes the cyclic order of the first three bells. Its
12 sixes correspond to the directed edges $e\to d$ on the four outside
bells, with no loops. Each edge has three colours, the three possible
rotations of the front bells. The counts of each colour on the three
edges out of each vertex and on the three in give 24 slots. Each slot
is one side of a joint.

The parity of the count at every slot is specified. At each of eight
corners the three parities sum to one modulo two. Each colour occurs
equally often on incoming and outgoing edges across the cube. Hence
the first two colours at the first seven corners determine all 24 bits.
The checker runs through the $3^{12}=531{,}441$ colourings once. All
$2^{14}$ keys occur and a key leaves between 14 and 69 colourings.
Colourings with the same key are stored as a bit set.

At the two ends of each joint require exactly equal counts. Since
the parity already agrees, it suffices to distinguish a small count
(0 or 1) from a large one (2 or 3). For singletons also forbid the
one impossible target for each source. All other equal counts admit
a matching. Repeatedly remove local choices that have no support at
the other end.

If a count remains ambiguous, branch on small or large. Once all
counts are fixed, split on the presence of a singleton position
whenever a forbidden pair is still possible. If no such pair remains,
arbitrary surviving colourings are mutually compatible, giving an
actual cover. The program would return its starts for direct checking.
For a reference with no parity changes only, stop a branch as soon
as all counts agree with the reference. At that point the question
of a *different* count vector has been settled.

## Why testing representatives suffices

For the all-ones reference the tests are the unchanged vector and
one representative of each of the 241 nonzero changes. For a known
reference $b$ and proposed change $v$, choose a transformation $g$
carrying $v$ to its representative. Then $g(b+v)=gb+gv$. Thus it
suffices to test every image of $b$ against the 241 representatives.
No symmetry of a proposed cover is assumed.

There are 8,301 reference images summed over the 34 known patterns.
The total number of tests is

$$
 (1+241)+34+8{,}301\cdot241=2{,}000{,}817 .
$$

They took 18,121,629 search nodes. For the all-ones vector and its
nearby vectors no cover survived. For each known reference only its
original integer counts survived at distance zero. Nothing survived
at positive distance through 46.

## Allowing odd relabellings without reversal

An odd relabelling on its own takes even starts to odd starts. As a
comparison of **joint names** it still makes sense. Reflect a reference
by interchanging the labels 1 and 2 in its four-letter joint names,
then allow all the usual even relabellings and odd relabellings with
reversal. Together the two runs cover every relabelling in either
direction. The reflection commutes with reversal up to relabelling.

For eight references, represented by kinds 2, 4, 11, 13, 17, 33, 36
and 38, the reflected **parities** already occur in the ordinary
orbit of the same reference. Use the ordinary result there. Any cover
within distance 46 has the integer counts of the corresponding
ordinary image. This distinction matters. The reflected **integer
counts** themselves are impossible by the [high-joint test](../counting/product-inclusions.md).

For the remaining 26 references there are 7,002 further images,
summed over references. Search again, this time allowing no exemption
even if the distance is zero. None of the
$26+7{,}002\\cdot241=1{,}687{,}508$ tests admits a cover. The two
runs together take 3,688,325 tests and 31,747,443 search nodes.
The conclusion about a new pattern is a bound on distance between
parities. It does not require an odd relabelling by itself to be a
symmetry of the cover problem.

## Reproduce

Use Python 3.10 or later and a C++20 compiler supporting unsigned
128-bit integers, such as GCC or Clang. Keep assertions enabled.
The Python driver checks the local enumeration and constructs the
two ends of every joint from the place notation. The compiled helper
performs the support scan and the colouring searches.

~~~sh
build=$(mktemp -d)
g++ -std=c++20 -O3 -march=native cpp/parity_search.cpp -o "$build/parity_search"
python3 -B python/check_parity.py --solver "$build/parity_search"
python3 -B python/check_parity.py --solver "$build/parity_search" "$data"
python3 -B python/check_parity.py --mirrors --solver "$build/parity_search" "$data"
~~~

The first Python command verifies just the census-independent result.
The second includes both results using the [pinned data](../block-parity/local-sign.md#reproduce).
The third adds the reflected references, marked by negative kind numbers.
The helper prints the reference kind, number of nonzero perturbation tests
and node count. Kind 0 denotes the all-ones reference.
