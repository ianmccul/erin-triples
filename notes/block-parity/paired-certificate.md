# A local check for the paired heptagons

**Result.** For every one of the 34 known patterns of integer joint
counts, the [step-three formula](heptagon.md) holds under a relaxation.
After testing which fillings of each front cube have local support,
choose any of the remaining fillings on each cube, independently.
At a singleton with the wrong pair of ends, allow its forbidden
transition. The parity of the number of cycles of this auxiliary
permutation equals the heptagon count with singleton edges omitted.

The proof uses one reference selection per pattern, 704 changes
of a single cube in total and a comparison at each double joint.
It does not require a list of the covers. The independent choices
describe **1,561,598,689,179,558 labelled selections**, including
incompatible ones. The [earlier proof](heptagon.md#proof-for-all-known-count-patterns)
counts actual covers by enumerating compatible components.

There is a useful reason to study the relaxation. The only interactions
between different cubes that survive the parity calculation are twelve
specific pairs in family B. The course pairing identifies all twelve
and gives the correct coefficient at every one.

## From a count vector to independent choices

Fix the **integer** counts $n_q$. On a front cube $[abc]$, assign one of
the three rotations of $abc$ to each of the twelve ordered pairs $(e,d)$
of distinct outside bells. This selects the start $abcdefg$, with $f,g$
in the unique even order. The colours at each outgoing corner $e$
must have the prescribed multiplicities $n_{caeb}$, and similarly
$n_{abcd}$ at each incoming corner $d$. Try every ordering of each
outgoing multiset and retain those with the required incoming counts.

This gives a Cartesian product of lists, with one start per six and
exact balance. The only outstanding conditions for a cover are at
singleton joints. The source and target of any joint lie on two
different cubes. Call two fillings compatible when they make no
forbidden singleton between them, in either direction.

1. Remove any filling that has no compatible partner on some neighbour.
   Repeat until stable.
2. Try fixing one cube to one of its fillings. Repeat step 1. If any
   list empties, delete the trial filling from the original list.
3. Repeat both tests until stable on all cubes.

These are the usual tests of arc consistency and singleton arc
consistency. No actual cover can lose any of its fillings. All the
following choices are made **independently from the remaining lists**.
A pair of chosen fillings may therefore be incompatible.

## Which courses and which edges?

For a plain course $C$ consider its seven starts and their outgoing
joint counts. Discard it if any count differs from one or if any
required start is missing from the union of its cube's remaining
fillings. In the 34 tests every course left is actually present in the
intersection of those fillings. Thus it is forced on the whole product.
This last fact is checked separately and is essential.

On the step-three heptagon paired with each remaining course take the
edges $a\to Fa$ where $a=Tr$, $r\in C$ and $T(abcdefg)=afgcbed$.
Omit an edge if either start is unavailable or the joint has size below
two. Such an edge contributes zero in every real cover. Call the set
left $L$, and put

$$
                H_*=\sum_{(a,b)\in L} X_aX_b .
$$

| Count pattern | Courses left | Edges in $L$ | Status of those edges |
| --- | ---: | ---: | --- |
| 14, family A | 3 | 21 | Both ends fixed present |
| 32 | 12 | 0 | None can contribute |
| 33, family B | 12 | 12 | One possible contribution per course |
| Other 31 | 0 | 0 | |

This step uses only the counts and small lists of local choices. In
particular the 12 courses in B and all 12 of their paired edges can be
located before choosing a single filling.

## Why it suffices to test one cube at a time

Let $b$ be the number of illegal singleton pairs in a selection.
Match all joints by their usual call rules except at one of these
singletons, where the only available pair is used. Choose bobs at
complete Q-sets. Write $k_*$ for the number of cycles so obtained.

The [five-pair formula](pair-sign.md) gains the term $b$ because each
such singleton contributes one to the selected forbidden pairs $z$
and nothing to the internal sign of its matching. Equivalently,

$$
     k_*\equiv z+b+u+v+\alpha
       \equiv \sum_{r:\, n_{\operatorname{pref}_4(Fr)}\ge2} X_r X_{Fr}+u+v+\alpha \pmod 2.
$$

Here the subscript in the sum means the first four bells of $Fr$.
The two counts $u,v$ sum terms inside individual cubes, and
$\alpha$ depends only on $n$. Complete joints have all their starts
fixed. Thus all mixed differences of $k_*+H_*$ between distinct cubes
come from double joints.

### Two lists of missing positions at a double

Index the three sources of a joint by $r$, and their three corresponding
targets by $Fr$. Each filling at the source end omits exactly one
position. Write $A$ for the set of positions it can omit, over the
remaining fillings. Write $B$ for the analogous set at the target
end, in the same indexing. A change at one end either changes nothing
or toggles the two positions that exchange roles.

When the two ends toggle sets $U,V$, the mixed difference of the
forbidden-pair sum at this joint is $|U\cap V|\bmod 2$.
The mixed difference of $H_*$ counts only those common positions
whose edges are in $L$. These two contributions agree **at each
joint separately**.

* If either list is a singleton, at least one toggle set is empty.
* In the remaining cases both lists have size two. When the lists
  agree, two nonempty toggles meet in two positions. Neither edge is
  retained. When the lists differ, two nonempty toggles meet in one
  position, precisely the retained edge at that joint.

| Count pattern | Doubles with equal two-element lists | With different two-element lists |
| --- | ---: | ---: |
| 8 | 20 | 0 |
| 11 | 21 | 0 |
| 23 | 8 | 0 |
| 33 | 0 | 12 |
| Other 30 | 0 | 0 |

Thus after subtracting the paired contribution there is no interaction
left. A sum of functions of at most two cubes with all mixed differences
zero is a constant plus a sum of functions of one cube. Choose the first
remaining filling on each cube. Check the value at this selection and
then at each selection changing a single filling. All 34 base values
and 704 single changes give zero. The checker also builds the auxiliary
permutation and counts its cycles directly at each test point.

This proves $k_*\equiv H_*$ on the whole product. On a legal selection
$b=0$ and $H_*=H$, giving the desired sign formula.

## The limit of this argument

Passing the individual tests does not itself prove that a count vector
is feasible. Here is a small example. Put one at every joint except
the 24 permutations of 1234. In lexicographic order give those
permutations the counts

~~~text
101202010212212010202101
~~~

There are 824 singleton joints, eight doubles and eight empty joints.
The local tests leave 2,472 starts possible, none required. There is
an independent selection with no complete plain course whose auxiliary
permutation is odd. Thus the proposed extension to every locally
consistent product fails. The count vector has zero balances on
every four-set and is ruled out by the [sparse balance theorem](../starts/balances.md).
It gives no counterexample to the conjecture for covers.

For a new pattern the mixed difference test, the individual changes
and the base value are distinct issues. A proof may have to use
compatibility between cubes throughout.

## Verification

[paired_certificate.py](../../python/paired_certificate.py) reconstructs the lists
from the counts. The first command checks the last example. The second
uses the [pinned data](local-sign.md#reproduce) for the 34 patterns.

~~~sh
python3 -B python/paired_certificate.py
python3 -B python/paired_certificate.py "$data"
~~~

The two stages of local deletion are invariant under relabelling and
reversal. The step-three pairing has the same invariance. Labelled
totals multiply the size of each product by the orbit size of its
integer count vector. Different count vectors cannot share a selection.
