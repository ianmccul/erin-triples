# How much do the names of the singleton plains determine?

A **singleton plain** has one source and one target at its joint, joined
by a plain. Let $E$ consist of just the four-letter names of those
joints. Each name $q=caeb$ refers to the three possible sources
$abcdefg$ obtained by rotating $dfg$. We forget which one was selected.
For the oriented rear triple $T=[dfg]$ of a name, see the
[local tables](singleton-plains.md#one-oriented-triple).

There are three conclusions.

* **All covers.** If $E$ agrees with the list of any known cover,
  the parity of the number of blocks agrees too. In nearly every case
  all 840 starts agree. The only ambiguity is between two even families.
* **All covers near the two families admitting odd parity.** Even
  allowing arbitrary errors on twelve oriented triples, the names
  force the joint counts and three or twelve particular plain courses.
  A change of parity from an odd list requires at least **13 changed
  names**. The bound is attained.
* **Inside family B.** Eight fixed yes/no questions about $E$ suffice
  to read the sign. Eight is best possible. Allowing each question
  to depend on earlier answers reduces the minimum to six.

An independent [quadratic rule](singleton-sign.md) uses the same pairs of
names in every labelling and for all known families. The unrestricted
conjecture about odd parity and a plain course remains open.

## Recovering the counts from a list

Take one of the [34 count patterns](../block-parity/local-sign.md#what-the-census-check-establishes)
in a fixed labelling. Call the integer counts $n$. Let $L_n$ and
$U_n$ be the intersection and union of $E$ over all covers with these
counts. For an **arbitrary** cover with counts $n'$ the implication is

$$
              L_n\subseteq E\subseteq U_n
              \quad\Longrightarrow\quad n'=n .
$$

For kinds 2 and 3 replace the conclusion by **one of those two complete
count vectors**, in the corresponding labelling. The converse follows
by construction. This is a test of necessary and forbidden names. It
allows all other names to be chosen freely in the hypothesis.

### Computing the bounds

At fixed counts, [enumerate the front cubes](../../python/check_fields.py), using
the counts at their eight corners. At a singleton forbid the incompatible
source and target pairs. At every other joint all equal-sized selections
have a matching. This gives independent components of choices. For each
component enumerate all its settings, keeping the others at their
original settings.

A singleton cannot see changes to both its ends in different independent
components. If each end had two possibilities, all four pairs between
them would have to be allowed. A six-cycle contains no four-cycle.
The checker also verifies disjointness directly. Consequently, for
disjoint sets of variable names, the complete list has the form

$$
                 E=L_n\ \cup E_1\cup\cdots\cup E_j,\qquad
                 E_i\in\mathcal E_i.
$$

Taking the unions and intersections now requires only the individual
component enumerations. In every one of these 34 computations, different
settings of a component produce different lists on its variable names.
Thus **the counts and $E$ determine the starts** in these families.

### Checking the implication without fixing any counts

Use the 178,473 profiles in the [singleton-plain proof](singleton-plains.md).
Each profile specifies the counts of the 12 joints at its triple and the
subset belonging to $E$. Check the two bounds on that subset. At each
ordered last pair join the surviving words on the five slices, imposing
agreement on the two starts at every meeting. Require a common word at
each of the 210 incidences between pairs and triples, repeatedly deleting
entries with no support on the other side. A large pair table can be
deferred until others have shortened its lists. Every pair table must
eventually be built in full.

A branch ends successfully only when *one and the same* allowed count
vector agrees with **every** surviving profile at all 70 triples. This
prevents a mixture of the counts for kinds 2 and 3. Otherwise take an
incidence with fewest surviving words greater than one. Try each such
word and propagate again. An empty list discards that trial.

| Test | Nodes including root | Words tried | Branches with counts settled |
| --- | ---: | ---: | ---: |
| Each of 29 patterns | 1 | 0 | 1 |
| 2 | 3 | 2 | 2 |
| 3 | 3 | 2 | 2 |
| 11 | 2 | 80 | 1 |
| 23 | 2 | 71 | 1 |
| 33 | 35 | 34 | 18 |
| **Total** | **74** | **189** | **53** |

Relabelling and reversal transport the implication to every image of
a tested pattern.

### The overlap and the minima

In the supplied labelling, 2 and 3 have the same $L_n$ and exactly
the same families of variable sets $\mathcal E_i$. They give $2^{30}$
lists for each of 42 images. Each list has exactly two choices of
starts, both even in block parity. Indeed one choice occurs for each
of the two count vectors. The implication above excludes all other
counts. For any other pattern the choice of starts is unique.

| What is counted | Number |
| --- | ---: |
| Labelled sets of starts | 28,658,395,895,718 |
| Lists with exactly two choices of starts | 45,097,156,608 |
| Lists with exactly one choice of starts | 28,568,201,582,502 |
| Distinct labelled lists | 28,613,298,739,110 |

This counts start sets. Calls on complete Q-sets are still free and
do not change the parity.

The minimum number of names in the known patterns is **84**, attained
by 14 and 37. The minimum number of distinct triples hit by $E$ is
**36**, and the minimum through any one bell is **12**. Both triple
minima are attained by 28. For the latter calculation, mark a triple
when any component hits it. In a dynamic program retain the mask of
marked triples still accessible to later components. Charge one for
each marked triple as it leaves this mask, keeping the least cost for
each remaining mask. The sum of the seven separate minima at bells
is at least 108 for every pattern. Each triple counts three times.
A single minimization over all 70 triples verifies attainment at 36.

## Two concrete tests without the examples

Use [A and B](boundary.md#two-lists-of-products-that-force-odd-parity)
in their stated labellings. Generate names from the following seeds
under the groups acting on **bell labels**. A permutation written in
one-line form gives the successive images of $1,\ldots,7$.

| Family | Group generators | $|L_n|$ | $|U_n|$ | Forced plain courses |
| --- | --- | ---: | ---: | ---: |
| A, kind 14 | `2347156`, `1375642` | 84 | 84 | 3 |
| B, kind 33 | `2314675`, `1674523` | 216 | 444 | 12 |

For A take the images of the following names for $L_n=U_n$.

~~~text
1456 1465 1475 1476
~~~

For B take the images of these names for $L_n$.

~~~text
1234 1236 1246 1247 1253 1254 1257 1276 1375
1423 1426 1432 1437 1532 4126 4127 4136 4137
~~~

For $U_n$ add the images of these names.

~~~text
1245 1264 1265 1325 1347 1354 1365 1372 1376 1452
1453 1523 1524 1527 1534 1542 1543 4125 4135
~~~

The [product tests](../../python/product_tests.py) construct reference covers
for A and B. Applying the fixed-count enumeration to their counts
gives the intervals above. The names alone then force those counts
by the implication just proved. The same enumeration verifies that
the three or twelve specified courses are present with only singleton
plains in every setting. A has one start set, always odd. B has
667,648 start sets with both signs.

## Requiring only 84 names

There are two shorter hypotheses, using only names which must occur.
**Leave every other name unrestricted.**

* For A require the 84 images of the four A seeds above. These suffice
  to force A. Conversely the hypothesis $E\subseteq L_n$ alone also
  forces A. Its list is therefore incomparable by strict inclusion
  with every list from any other cover.
* For B take just these seven seeds under the group of order twelve.

~~~text
1234 1247 1253 1276 1437 1532 4126
~~~

Their 84 images are exactly the seven names on each of the twelve
specified plain courses. Requiring those names **alone** forces B,
including those twelve courses. Seven names on one course need not
even select one of its starts, as the [kind 23 example](../block-parity/heptagon.md#two-tempting-simplifications-fail)
shows. In B the twelve courses together force the rotations.

For an odd sign as well, require two further names **1354 and 1347**
without taking their images. They record the arrows $0\to3$ and
$1\to3$ respectively. Thus the two arrows meet. There can be no
second meeting at another head since two heads each receiving two
arrows would have to send arrows to each other. Seven of the 163
diagrams pass, allowing 28,672 start sets.

To verify the positive implications, keep the full 17-state list
at every joint, restricted to its three singleton-plain states at a
required name. Keep three states at each suffix. Propagate forced
start bits across the three lists that see each start. Try each
surviving state of a joint provisionally, deleting the state from
its list only if the trial leads to an empty list. Repeat until
stable. If the counts are still undecided, branch on all states
at one joint, preferring a joint where trials shortened many lists.
One may stop a branch when every surviving state everywhere has
the prescribed count. A fully decided branch with other counts
would fail the check.

| Required names | Nodes | Provisional states tried | Maximum depth | Branches reaching the target |
| --- | ---: | ---: | ---: | ---: |
| A, 84 | 1,203 | 20,255,468 | 40 | 1 |
| B, 84 | 3,245 | 56,089,170 | 16 | 1 |

The converse inclusion for A uses the pair and triple tables from
the interval proof with an empty lower bound. It takes 3,962 nodes,
16,060 word trials and one branch reaching A.

## Eight questions read the sign in B

Use the [four-point diagrams](../block-parity/local-sign.md#four-points-describe-this-whole-pattern).
Each of the points 0, 1, 2, 3 sends at most one arrow. There are no
loops or opposite pairs. To learn the outgoing arrow at a point, ask
whether each of the two names in its row belongs to $E$. With both
names present there is no outgoing arrow. Otherwise the table gives
its head.

| Tail | First name | Second name | Only first absent | Only second absent | Both absent |
| ---: | --- | --- | ---: | ---: | ---: |
| 0 | 1265 | 3517 | 1 | 2 | 3 |
| 1 | 5261 | 6372 | 2 | 3 | 0 |
| 2 | 2736 | 3157 | 3 | 1 | 0 |
| 3 | 1625 | 2376 | 0 | 1 | 2 |

For example, missing 1265 and 3517 gives $0\to3$. Missing 6372
with 5261 present gives $1\to3$. With the four remaining names
present there are just these two arrows. Their meeting gives odd
parity. In general, if $d_i$ arrows arrive at point $i$,

$$
                   k\equiv\sum_i\binom{d_i}{2}\pmod2.
$$

The checker compares the changes in the front cubes with the
[original arrows](../../python/check_fields.py) and counts actual cycles with
all complete Q-sets bobbed. The other six independent four-way
choices keep these eight answers and the sign fixed. They give
$4^6=4,096$ start sets per diagram in this labelling.

An individual arrow changes 13 names, losing nine and gaining four.
For an allowed diagram the changes combine by symmetric difference.
The total number of names is $360-5m$ for $m$ arrows. That count
by itself does not settle the parity.

| Arrows | Names | Even diagrams | Odd diagrams |
| ---: | ---: | ---: | ---: |
| 0 | 360 | 1 | 0 |
| 1 | 355 | 12 | 0 |
| 2 | 350 | 36 | 12 |
| 3 | 345 | 32 | 40 |
| 4 | 340 | 6 | 24 |

### Why eight is optimal for fixed questions

Hold the six small components fixed. Exactly 132 names change.
Up to complementing the answer, there are 30 distinct questions.

* Each of 12 directed arrows is tested by nine names.
* Each of 12 pairs of arrows with the same tail has one name testing
  their exclusive OR.
* Each of six pairs of opposite arrows has two names testing their
  exclusive OR.

With $r$ fixed questions, give each directed arrow a column of $r$
bits indicating which answers it changes. **All twelve columns must be
distinct and nonzero** even to recover just the sign.

An arrow can change the sign by joining another arrow into its head.
Two arrows with the same head can jointly change the sign by being
present together. For arrows with different heads, compare having
one or the other, adding a common arrow into the first head. Choose
its source different from both tails and the first head. If the first
head is the second tail, also avoid the second head. This excludes at
most three points and avoids opposite arrows. Exactly one of the two
diagrams has a meeting. The checker separately verifies witnesses
for all 12 single columns and all 66 pairs.

At most $r$ columns have weight one. So the total weight is at least
$24-r$. Each question sees at most two arrows, giving $24-r\le2r$.
This proves $r\ge8$, with equality in the displayed table.

### Six questions suffice if the next question can depend on the answer

For a set $V$ of surviving diagrams let $D(V,h)$ mean that their sign
can be determined in at most $h$ further questions. It holds for a
single sign. Otherwise it fails at $h=0$, and for $h>0$ it holds
exactly when one of the 30 questions splits $V$ into two smaller
sets both satisfying $D(\cdot,h-1)$. Memoizing this recursion on
subsets of the 163 diagrams gives failure at 5 and success at 6.
All 30 questions use names unaffected by the other components. The
lower bound holds even with these components fixed.

## Allowing errors on twelve triples

There is a stronger implication for A and B. For a candidate list $E$
call a name defective when it belongs to

$$
                  (L_n\setminus E)\ \cup\ (E\setminus U_n).
$$

Mark an oriented rear triple if it contains at least one defective name.

**Theorem by finite computation.** If at most twelve triples are marked,
then the entire count vector equals $n$. In particular **there are
actually no defective names**. Thus every cover outside the specified
family must have defects on at least 13 different triples.

**First reduce to one bell.** Twelve marked triples have at most
36 incidences at bells. In A the symmetries preserving both bounds
and the reference counts have order 21 and act transitively. Some
bell meets at most five marks, so we may take it to be 1. In B this
group, allowing reversal, has order 24. It fixes 4 and is transitive
on the other six. If none of those six meets at most five marks, they
use all 36 incidences. Then 4 meets none.

In the first case allow arbitrary changes on any five of the 30 triples
through 1, padding a smaller set if necessary. Leave all 40 triples
away from 1 unrestricted as well. Impose the list conditions on just
25 triples. The stabilizer of 1 has order three in A and four in B.
In the remaining case of B impose the conditions on all 30 triples at
4, with the other 40 unrestricted.

**Then force the counts.** Use the [pair and triple lists](singleton-plains.md)
on the twelve ordered last pairs through the chosen bell. Retain only
slices at triples where conditions were imposed. Agreement on overlaps
is required.

* For B, repeatedly delete entries with no supporting word at a
  neighbour. Collect all surviving rotations at each suffix, taking
  the intersection across its occurrences. Pass these restrictions
  to the full joint and suffix propagation.
* For A, project each retained triple table onto its two incident
  pairs through the chosen bell. Branch on the ordered pair with
  fewest compatible arrangements. Pass the prescribed rotations to
  the same propagation, also testing partial assignments before
  some late splits.

At a required name keep only the three singleton-plain joint states.
At a forbidden name remove those three. Enforce the usual joint and
suffix constraints everywhere, including at omitted triples. If
necessary, try a possible rotation or an entire joint state temporarily.
A contradiction rules out that trial. Force bits common to all
surviving trials. A test finishes only on contradiction or when
every possible count is the prescribed one at every joint. Trying
fewer rotations in a probe can only weaken the deductions.

| Family | Bell | Subsets before symmetry | Cases | Pair choices tried | Calls to propagation test |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 1 | 142,506 | 47,502 | 2,042,470,035 | 8,045,608 |
| B | 1 | 142,506 | 35,672 | 0 | 35,672 |
| B | 4 | 1 | 1 | 0 | 1 |

Every case finishes. This is a statement about **all** covers using
the indicated bounds. In particular it does not assume that the candidate
shares any symmetry with the reference.

## How close can the other sign be?

Fix an odd cover in A or B. For another cover count the names in
$E\triangle E'$ or the distinct triples these names hit. Every
defective name belongs to the difference. A different count vector
requires at least 13 triples, hence at least 13 names. Within A the
sign cannot change. For B compare all 76 odd diagrams with all 87
even ones. Changing any of the six independent components can only
add differences on other names. Keeping those components fixed
attains both minima.

| Odd B diagrams | Number | Minimum changed names inside B | Minimum changed triples inside B |
| --- | ---: | ---: | ---: |
| Exactly two arrows into one head | 72 | 13 | 7 |
| Three arrows into one head | 4 | 26 | 13 |

Consequently, for every known odd start set **every even cover differs
in at least 13 names**, even if its count pattern is new. For 72
diagrams the two nearest even diagrams at distance 13 come from
removing either of the two meeting arrows. For the other four diagrams
the triple distance 13 is exact even among all covers. The name
distance 26 for those four is proved only inside B. The theorem does
not establish equality at 13 for A.

## Reproduce

Use C++20 and Python 3.10 or later with assertions enabled. Only the
last command uses the
[pinned examples](../block-parity/local-sign.md#reproduce).

~~~sh
g++ -O3 -march=native -std=c++20 cpp/singleton_support.cpp -o /tmp/erin-lists
g++ -O3 -march=native -std=c++20 cpp/singleton_distance.cpp -o /tmp/erin-distance
g++ -O3 -march=native -std=c++20 cpp/singleton_positive.cpp -o /tmp/erin-positive
python3 -B python/singleton_sets.py --solver /tmp/erin-lists
python3 -B python/singleton_positive.py --solver /tmp/erin-positive --upper-a /tmp/erin-lists
python3 -B python/singleton_distance.py --solver /tmp/erin-distance
python3 -B python/singleton_sets.py --solver /tmp/erin-lists "$data"
~~~

See [singleton_sets.py](../../python/singleton_sets.py) and
[singleton_support.cpp](../../cpp/singleton_support.cpp) for recovery,
[singleton_positive.py](../../python/singleton_positive.py) and
[singleton_positive.cpp](../../cpp/singleton_positive.cpp) for the two tests of 84 names,
[singleton_distance.py](../../python/singleton_distance.py) and
[singleton_distance.cpp](../../cpp/singleton_distance.cpp) for the omission
tests. They share [the word tables](../../cpp/singleton_tables.hpp). The latter
also uses [the bit propagation](../../cpp/singleton_joints.hpp).
