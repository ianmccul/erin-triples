# A cover without a plain course needs at least 198 bobs

The [overlapping-pair calculation](adjacent-runs.md) raises the bound
to **201**. This first table is still used to handle the
[short join at 5,002](near-bobs.md).

This finite proof is for Erin Triples with plains and bobs.
It applies to **every cover with no all-plain block**. Such a block
would have only 42 changes, so a peal in one block meets this condition.
Neither the joint counts nor any symmetry of the starts are assumed.

We use the [runs of plains](plain-runs.md) again. The improvement
from 192 comes from a sum of squares. It can detect a collection of
pairs that passes individual tests but could never describe the pairs in
a single cover.

## Fifteen possible groups

Cut every block just after each bob. A run of length $i$ starting
at $x$ contains the $i$ starts $x,Px,\ldots,P^{i-1}x$ and ends with
the bob leading to $BP^{i-1}x$. If there are $b$ bobs, there are
$b$ runs, of lengths one through seven adding to 840.

Call a run **short** if it has length one through three. The word
`PPPBPPP` repeats a six with a different starting row. Thus every long
run is followed by a short run. Group each long run with its short
successor. Leave each remaining short run on its own. There is no
overlap. The 15 possible groups, in the order used below, are

~~~text
1  2  3  41 42 43  51 52 53  61 62 63  71 72 73
~~~

For example `62` stands for `PPPPPB PB`. Let $c_i$ count bobs and
$l_i$ count starts in type $i$. These are respectively the number of
digits and their sum. For all the groups together $\sum c_i=b$ and
$\sum l_i=840$. There are at most $b$ groups.

## Scores with known total

For a group $R$ of type $i$, relabel its starting row to rounds and use
the same labelling for every other group $S$. Suppose $S$ starts at $y$
and its final bob leads to $e$. Define

$$
                  F_R(S)=\sum_{s\text{ in } S} w_i(s)+u_i(y)-u_i(e).
$$

Here $s$ runs over the ordered four-bell suffixes used by the group.
The [table](../../data/square-weights.txt) gives integers $w_i$ on suffixes and
$u_i$ on even rows. For each $i$, $w_i$ sums to zero over all 840
suffixes. The $u_i$ terms cancel between groups. Thus for **each** $R$,

$$
                         \sum_S F_R(S)=0.
$$

To add the squares, give each type $i$ an integer vector $a_i(t)$ of
length 15 for every even row $t$. Interpret a row as the permutation
sending rounds to that row. If the original start of $R$ is $x$,
associate to it the vector of all $a_i(x^{-1}h)$ as $h$ ranges over even
permutations. Take the scalar product of this vector with the one for
$S$. If $S$ has type $j$ and starts at $y$ **in the labelling of $R$**,
this gives

$$
                K_R(S)=\sum_t a_i(yt)\cdot a_j(t).
$$

Indeed put $h=xyt$. Here $yt$ is $t$ with bell $p$ renamed to the bell
in place $p$ of $y$. The sum of $K_R(S)$ over **all ordered pairs
including the diagonal** is the squared length of the sum of the
vectors. Consequently

$$
     V_R(S)=K_R(S)+F_R(S)+F_S(R),\qquad \sum_{R,S} V_R(S)\ge0.
$$

## The integer inequalities

Let $U=20,000$ and $D=U^2$. The table has the following properties.

1. For a group $R$ of type $i$, $V_R(R)<(30c_i/7-l_i)D$.
2. For any two distinct groups in the cover, $V_R(S)\le U$.

Sum these inequalities. There are at most $b^2$ off-diagonal terms.

$$
      0\le\sum_{R,S}V_R(S)
        < (30b/7-840)D + b^2 U .
$$

At $b=195$ the right side divided by $D$ is
$-30/7+38025/20000<0$. For smaller $b$ it is even less. Hence
$b>195$. The number of bobs is a [multiple of three at every
oriented rear triple](../block-parity/local-sign.md#the-short-proof-of-locality),
which gives **at least 198**.

## How to check the inequalities

Normalize the first group to rounds. Check the diagonal separately.
For distinct groups rule out overlapping suffixes. Record every
start with the calls just before and after it. For each group also
record the start before it with its outgoing bob and the start after
it with its incoming bob. If a shared suffix has two different
starts or two inconsistent calls on the same side, discard the pair.
Of $15^2\cdot2520$ trials, 532,433 off-diagonal pairs remain, and
the largest score on these is **16,684**. These are only necessary
tests, so the list can contain extra pairs.

The [checker](../../python/square_bound.py) uses the calls from the place notation.
The first line of the table is $U$. Each four-bell row gives the 15
$w_i$ values. Each seven-bell row gives the 15 $u_i$, then the 15
entries of $a_1$, followed by those of $a_2$ through $a_{15}$.
Everything is checked with integers. NumPy, when available, speeds up
the scalar products. The program checks a bound on every intermediate
sum before using 64-bit arithmetic.

~~~sh
python3 -B python/square_bound.py
python3 -B python/square_bound.py --standard
~~~

### Finding a table

One can search for a symmetric matrix of scores $K$ whose entry on
two groups depends on their types and relative relabelling. Require
the matrix to be positive semidefinite and impose the two displayed
bounds after adding the cancelling scores. Equivalently, start from
putative pair counts of groups. These must form a positive semidefinite
matrix since the counts are sums of outer products of incidence
vectors, averaged over relabellings. Restrict them to the allowed pairs
and impose the equations for equal suffix totals and flow of groups.

The table was found using this second formulation, alternating projections
onto restrictions on entries and onto positive semidefinite matrices
satisfying the homogeneous flow and coverage equations. The group
action reduces the latter calculation to smaller matrices. Taking a
matrix square root and rounding the resulting vectors gives the $a_i$.
Only the two integer inequalities and the zero sums are needed to
verify the bound.
