# Which starts survive after forgetting whole orbits?

A [binary sign calculation](../six-ends/boundary.md#forgetting-whole-orbits)
assigns a class $[X]$ to the chosen starts $X$. To change a set
without changing its class we may toggle all seven starts of a
plain course, or all five starts of a bob orbit, as often as we
wish. Only the initial and final sets have to support covers.
Any two covers in the same class have the same parity of the number
of blocks.

**Theorem by finite computation.** Take any cover with one of the
34 known patterns of joint counts. Ask for **all covers** in its
class, allowing arbitrary new counts. Counting distinct sets of
starts with bells labelled gives the following answer.

| Starts in a class | Number of classes | Kinds represented |
| ---: | ---: | --- |
| 1 | 28,568,201,582,376 | 57 kinds |
| 2 | 45,097,156,608 | 2 and 3, one each |
| 126 | 1 | 10 |
| **Total** | **28,613,298,738,985** | **60 kinds** |

In particular every known **odd** cover determines its starts
uniquely by this class. There may still be many choices of calls.
Any peal must have a class outside **all** those in the table.
The calculation neither assumes nor proves completeness of the
34 patterns.

There is also a [result with both covers unrestricted](../block-parity/same-place.md).
If two covers in the same class agree on the 120 selected starts
with a specified bell in a specified place, only the kind 2 and 3
pairs can be different. For four of the seven places even those
pairs are excluded. Even when the lists differ, the [distance
bound](../starts/leading-distance.md) requires at least 36 rows in their
symmetric difference if the place is the lead.

## How to find the partner

Use the labellings of kinds 2 and 3 in
[the original file](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
The starting sets $S_2,S_3$ differ at 120 sixes. Both have the
same 30 independent four-six exchanges available and agree at
all 120 sixes involved in these exchanges.

Take any setting in kind 2. Use kind 3 with **every one of the 30
exchanges set the other way**. This changes the chosen start at
240 of the 840 sixes. The difference as a set of rows is always

$$
 Z=(S_2\mathbin\triangle S_3)\ \cup\
 \bigcup_{i=1}^{30}(A_i\cup B_i),
$$

where $A_i,B_i$ are the two sets of four rows of an exchange.
The first term has 120 rows with bell 5 in sixths and 120 with it
in sevenths. The second has 120 with it in seconds and 120 in thirds.

The 480 rows in $Z$ are the symmetric difference of 60 whole plain
courses and 84 whole bob orbits. These two collections contain 420
rows each and overlap in 180. A two-colouring calculation below
verifies the identity directly. It follows that every one of the
$2^{30}$ pairs is in the same class as its partner. There are
$5040/120=42$ labellings of each family, allowing reversal. Each
pair differs in exactly 240 **joint counts** too.

| Kind 2 count | Kind 3 count | Joints changing this way |
| ---: | ---: | ---: |
| 0 | 1 | 120 |
| 2 | 1 | 60 |
| 3 | 2 | 60 |

These partners can give very different numbers of blocks.
The minima over the respective kinds are 50 and 74.

## Class zero

Kind 10 consists of 60 plain courses and 84 bob orbits, now
**disjoint**. Together they account for all $60\cdot42+84\cdot30=5040$
rows. No complete Q-set occurs, so each start set determines the
calls and gives exactly 144 blocks. There are 126 labelled images.
The calculation shows that this is the entire class of zero, even
though arbitrary overlapping collections of whole orbits are allowed
in the definition of the class.

## Excluding further starts

Regard the 360 plain courses $C$ and 504 bob orbits $L$ as the
vertices of a bipartite graph. Each even row $r$ is an edge between
$C(r)$ and $L(r)$. To express a set $Z$ as a sum of whole orbits,
give each vertex one bit. On each edge require

$$
                 h_{C(r)}+f_{L(r)}=[r\in Z]\pmod2.
$$

The graph is connected, as checked by visiting from the first plain
course. Fix its bit to zero. Propagating along edges gives either
a contradiction or a unique assignment. In particular we can
exclude one specified difference by a **single clause** on 863
bits, with no need to enumerate exchange settings.

For a kind with supplied starts $S$, write $u_i$ for its independent
exchanges. Let $Y$ be any other proposed set of starts. Impose

$$
 Y_r+h_{C(r)}+f_{L(r)}+
       \sum_{i:r\in A_i\cup B_i}u_i=[r\in S]\pmod2.
$$

There is at most one term in the sum. The [coverage proof](../overview/two-blocks.md#why-the-count-covers-all-34-patterns)
justifies this parametrization of the **first** cover. On $Y$ impose
only the original rules. Choose one start per suffix and allow
exactly the 17 feasible selections on the six rows at each joint.
The checker obtains 18 clauses by finding the minimal forbidden
partial assignments and tests them on all 64 possibilities. A
second encoding instead selects actual plain and bob arcs, requiring
one incoming and one outgoing arc exactly at the starts in $Y$.

Exclude zero difference in each query. At kinds 2 and 3 exclude
also the displayed $Z$. For kind 10 use the zero vector for $S$,
require rounds in $Y$ and exclude the 42 known images through rounds.
This works because an even relabelling can send any chosen start
to rounds and keeps class zero fixed. All 60 queries are infeasible.
Relabelling or reversing both covers preserves the comparison, so
each test includes every labelling. Subtracting one per pair and
125 for the zero class from the
[28,658,395,895,718 labelled starts](../block-parity/local-sign.md#what-the-census-check-establishes)
gives the stated total.

## Reproduction

Use Python 3.10 or later without `-O`, with `python-sat==1.9.dev27`
and the [pinned data](../../README.md#reproduction).
[orbit_classes.py](../../python/orbit_classes.py) has both encodings. For a
single query use e.g. `--kinds 37 --dimacs kind37.cnf` to export it.

~~~sh
python3 -B python/orbit_classes.py "$data"
python3 -B python/orbit_classes.py "$data" --arcs --solver kissat404
~~~
