# It takes 24 changes of start to alter the counts

**Theorem.** Take any two collections of true, disjoint round blocks
of bobs-only Erin Triples, each using exactly the same set of sixes.
Compare by suffix, allowing every call and the order of the sixes to
change. If the two lists of joint counts differ, then **at least 24
sixes must start differently**. The bound is sharp.

At equality the counts change at exactly 16 joints. All 16 names
are permutations of the **same four bells**. Eight counts go up by
one and eight go down by one. There is a single pattern of differences
up to relabelling and reversal.

The [four-start join](../round-blocks/four-starts.md) can change the number of blocks
while preserving every count. This result explains how much more work
is needed to change the counts themselves. It holds for an arbitrary
set of whole sixes, and also if the same short section with prescribed
ends is kept in both arrangements.

Requiring that the start sets also agree after [forgetting whole
orbits](../cubes/orbit-classes.md) raises the minimum from 24 to [108
sixes](leading-distance.md). A pair of [triples of 396s](../round-blocks/orbit-exchange.md)
attains this sharper bound.

## Two pairs of 360s

Use this 30-letter word **twice** for each 360. Each letter stands for
`3.1.3.1.3` and then `7` for a plain or `5` for a bob.

~~~text
BPPBPBBPPP BPBPPBPPPP BBPPPPPBPP
~~~

| Arrangement | First 360 starts at | Second 360 starts at |
| --- | --- | --- |
| A | `1234567` | `3412567` |
| B | `1432765` | `2341765` |

Every 360 comes back to its own starting row with 20 bobs. The
two arrangements cover exactly the same 720 distinct rows. Going
from A to B, 24 sixes change start, 16 change call and 40 change the
start of the following six. There is no change in the total number
of calls. The changes in joint counts are

~~~text
−1   1234  1324  2143  2413  3142  3412  4231  4321
+1   1342  1432  2341  2431  3124  3214  4123  4213
~~~

## Why a small change can be checked exhaustively

Let $m$ be the number of sixes changing start. Write $n_q$ for the
number of selected starts with prefix $q$ and $\delta_q$ for the
difference in this count. It is also the difference in the number
of sources whose successor has prefix $q$. Assume $m\le24$ and
$\delta\ne0$. Each altered start removes one incoming occurrence
and adds one, so $\sum_q|\delta_q|\le48$.

Partition the sixes into 70 [front cubes](../block-parity/cube-parity.md#comparing-two-covers).
Fix a cyclic front triple and label the outside letters by four
symbols. Each available edge joins an outgoing corner $e$ to an
incoming corner $d$ with $e\ne d$. Its three colours are the
possible front rotations. Its two ends record its contributions to
the corresponding outgoing and incoming joint counts. Each joint is
read twice in this system, once at each end of the joint.

At a corner, the three differences sum to zero. For each colour,
the sum on the incoming half of the cube equals the sum on the
outgoing half. These homogeneous equations apply even with sixes
missing, because the same sixes are used on each side.

### A cost on each cube

First work modulo two. Use any nonzero vector of joint parities
satisfying the homogeneous equations and having at most 48 ones.
Keep the first two colour bits at seven corners per cube. The corner
sums and the colour totals recover the other bits. A change of edge
colour toggles the same nonzero pair of bits at both ends of that
edge. All three nonzero pairs are possible.

For each of the $2^{14}$ local vectors compute the smallest number
of changed edges by breadth-first search from zero, with the 36
moves just described. A shortest expression cannot use an edge
twice since the two moves there could be combined or cancelled.
Adding these local minima over the 70 cubes gives a cost $L$.

The [small parity enumeration](joint-parity.md#enumerating-all-possible-changes-up-to-weight-46)
works through weight 48 by also allowing three changes of weight 16
with zero face differences. At this radius the support test has
273,287 candidates in 166 orbits. There are 4,160,205 labelled
vectors at weight 48 alone. Over weights 1 to 48 there are **1,322
orbits** of nonzero vectors. Just five have cost at most 24.

| Parities changed | Cubes of cost 1 | Cubes of cost 2 | Cubes of cost 3 | Total $L$ |
| ---: | ---: | ---: | ---: | ---: |
| 36 | 18 | 0 | 0 | 18 |
| 16 | 0 | 0 | 8 | 24 |
| 24 | 6 | 0 | 6 | 24 |
| 36 | 12 | 6 | 0 | 24 |
| 48 | 24 | 0 | 0 | 24 |

### If every difference is even

In this case $\delta/2$ is an integer vector with entries $0,1,-1$,
as the joint counts lie between zero and three. Its reduction modulo
two is nonzero. Use this reduction to calculate $L$.

In a cube take one colour at a time. On edges where that colour is
gained or lost mark $+1$ or $-1$. The sums at the corners are even,
so these edges form disjoint cycles, since each corner has degree at
most three. Split the marked edges into two sets giving half the signed
sum at every corner. Indeed two like signs must go to different sets
and two unlike signs to the same set. Each cycle has even length
and an even number of changes of sign, so this is consistent.

Let $D_i$ be the minimum number of edges with the required corner
parities for colour $i$ in the halved vector. Each set in this split
uses at least $D_i$ edges. Every change of start affects two colours.
Thus $m\ge\sum D_i$, summed over colours and cubes. On each cube
any two of the three binary solutions determine the third by XOR,
with joint cost no greater than the sum of the chosen two costs.
Adding the three pair bounds gives $3L\le2\sum D_i$. This would
force $m\ge27$. So at least one difference is odd.

### Why 18 cannot work

Now compute $L$ directly from $\delta$ modulo two. Then $m\ge L$.
In the first row of the table each active cube has exactly one way
to make the change with a single edge, up to choosing which of the
two colours is gained. That choice gives a sign on the cube. At
each affected joint, the two signed differences must agree. Hence
that joint prescribes the product of the signs of its two cubes.

There are six disjoint triangles of cubes for which the three
prescribed products multiply to $-1$. The product of the three
actual products must be $+1$, since every sign appears twice. So
at least one cube in **each** triangle must use a more expensive
change. This costs at least three edges on that cube. Indeed, the
XOR of a distinct solution with the one-edge solution has zero
boundary. Its support has no vertex of degree one, so it contains
a cycle and has at least four edges. We obtain $m\ge18+2\cdot6=30$.

### Why only one of the four equality cases works

In each of the last four rows every cube must attain its local
minimum. Enumerate the shortest expressions on that cube and allow
both directions for each change of colour. Form the 24 signed
differences at its corners. Discard any nonzero difference facing
an unchanged cube. This leaves just two local tables on each
active cube. Require exact integer equality at the two ends of
each joint and enumerate the surviving combinations.

Only the row with 16 parity changes survives. The two global tables
are negatives of one another, with the changes shown in the example
up to symmetry. In each active cube two opposite corners change.
The three altered edges form a path between them, exchanging the
same two colours. There are six shortest paths in each of eight
cubes. This gives $2\cdot6^8$ possibilities at the level of signed
differences and edge choices. Whether a particular choice extends
to legal ringing still depends on the rest of the sixes.

## Check

The first command replays all four 360s. The last adds the finite
proof. No file of previously known covers is required.

~~~sh
python3 -B python/count_exchange.py
g++ -O3 -std=c++20 cpp/parity_search.cpp -o /tmp/erin-parity
python3 -B python/count_exchange.py /tmp/erin-parity
~~~
