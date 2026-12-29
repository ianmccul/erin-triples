# A four-start join in bobs-only Erin

There is a small analogue of the [two 2,520s](../overview/two-blocks.md) in which
the join **works**. Ring the same 360 changes twice from different rows.
Four changes of six start turn the two disjoint blocks into one true
720 on exactly the same rows. This is the smallest possible number of
altered starts for such a join, at any length. All the joint counts
agree before and after. [Changing the counts](../starts/count-exchange.md)
requires at least 24 changes of start, and that bound is sharp too.

## Try the 720

Use `P` for `3.1.3.1.3.7` and `B` for `3.1.3.1.3.5`. Start once
from `1234567` and once from `1536247`. This is the whole calling
for **each** 360, with 30 bobs.

~~~text
BPBBBBPPBPPBPBBPBPPBBPBPBPBPPP
BBPBBPBPPBBPPBPPBBPBBBPPBPPPPB
~~~

The exchange of 2 with 5 and 4 with 6 carries one block into the
other. To ring the **720 with 57 bobs**, start at `1234567` and ring
these four lines straight through.

~~~text
BPBBBBPPBPPBPBBPBPPBBPBPBPBPPP
PPPBPPBBPBPBPBPBPPBBBPPBPPPPBB
PBBBBPPBPPBPPPPBBPBPPBBPPBPPBB
PBBBPPBPPPBBBBPBBPBPPBBPPBPPBP
~~~

The first 180 changes agree. To compare the rest, identify a six by
its last four bells, which determine all six rows in it. For each
suffix below the old and new rows are the starts of that same six.

| Suffix | Two blocks | One block |
| --- | --- | --- |
| `5367` | `2415367` | `4125367` |
| `5673` | `4125673` | `2415673` |
| `7356` | `4127356` | `2417356` |
| `7635` | `2417635` | `4127635` |

Seven sixes change their call letter, five from bob to plain and two
from plain to bob. Nine change their start, call or following row.
Compare by suffix throughout, as the order of the sixes changes.

The [calling file](../../callings/four-starts.txt) has three examples, each given
first in two blocks, then in one. The [checker](../../python/four_starts.py)
rings all the rows and compares the sets. None is an extent of Triples.
The last illustrates why the size of the exchange matters.

| Two blocks | One block | Bobs before | Bobs after | Altered starts | Altered calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| 360 + 360 | 720 | 60 | 57 | 4 | 7 |
| 180 + 180 | 360 | 28 | 25 | 4 | 5 |
| 444 + 60 | 504 | 33 | 39 | 8 | 10 |

## Why four is the minimum

Consider any two collections of disjoint round blocks on the same
sixes. If their starts are identical, each joint is matched uniquely
except at a complete Q-set. Switching such a set cycles three images
and preserves the parity of the number of blocks $k$.

Now change $m$ starts. Count the changes in the list $n$ of joint
counts by comparing incoming starts. At most $2m$ entries can differ.
We show that $m\le4$ forces the whole list to agree, including for a
partial set of sixes.

* Within one four-set, the differences of counts have zero row and
  column sums in each of the [two matrices](../starts/balances.md#how-much-information-do-the-balances-keep).
  The sums on both sides count the same prescribed sixes at a corner.
  A changed four-set needs at least four nonzero entries.
* If none of the differences of balances $h_{abc}=n_{abce}-n_{caeb}$
  on a changed four-set is nonzero, the four-cycle argument in the
  same note requires at least 16 nonzero entries there.
* Otherwise, some four-cycle has a nonzero difference. The four
  differences around it sum to zero, so there are changes on at least
  two distinct faces. For each order $abc$, summing $h_{abc}$ over
  all outside bells gives zero, by counting starts with that prefix
  at their two ends. Thus each of the two faces needs a second
  changed four-set. They need different ones since two distinct
  four-sets share at most one face.

This would cost at least $3\cdot4=12>2m$ entries. With $n$ unchanged,
in a [front cube](../block-parity/cube-parity.md#comparing-two-covers) each changed edge
must have at least one other changed edge at **each** end to preserve
the colour counts. The cube has no cycle shorter than four. Four
changed edges must therefore form a square, exchanging two alternating
colours. The same argument works if any other prescribed paths remain
fixed, for example the short join in a 5,002.

## A rule for the saving

Write $b$ for the number of bobs and hold the choices at complete
Q-sets fixed. For a single square exchange between legal collections,

$$
              3\mid\Delta b,\qquad
              \boxed{\Delta k\equiv \Delta b/3\pmod2.}
$$

In particular a four-start exchange taking **one block to one block**
saves a multiple of six bobs. A join from two to one needs an odd
multiple of three. This accounts for the nine six-bob savings in
[the route from 468 to 393](../overview/weeks-5002.md#from-468-to-393-saving-at-every-step).
Its other seven steps each switch a complete Q-set, saving three
while preserving parity. The 504 above changes eight starts, so
the four-start rule does not apply.

**Proof.** View the successor as a permutation of the occupied
suffixes. At the four corners of the square, two slots exchange
colours. At each affected joint just one endpoint on one side moves
from slot $i$ to slot $j$. The eight joints are distinct. For instance
a square with front triple $abc$ and opposite pairs of outside bells
$d,d'$ and $e,e'$ has incoming joints on $\{a,b,c,d\}$ or
$\{a,b,c,d'\}$ and outgoing ones on $\{a,b,c,e\}$ or $\{a,b,c,e'\}$.
Each of those four-sets has two different affected joint names.

Identify the moving position before and after the exchange, and keep
the remaining positions fixed. This identification on the suffixes
accounts for one transposition per corner, four in all, hence an
even sign. There remains the sign of the changes in the individual
matchings under these identifications.

The possible edges of a joint form a hexagon. Slots $i,j$ have just
one common neighbour $t$ on the opposite side. If $t$ is present,
it must match the moving slot in both versions. The third slot is
unable to reach $t$. This changes the bob count by some
$\delta\in\{1,-1\}$ and leaves the matching sign alone. It also works
for a singleton. If $t$ is absent, both other neighbours must be
present. This is a double, and the two images exchange. Two plains
become two bobs or conversely, for a change of $-2\delta$.
Call this second case exceptional.

At one corner the two moves between slots have opposite directions
in the same cyclic order, so their ordinary $\delta$ values cancel.
The order is unchanged on rotating the first three bells. Each
exception adds $-3\delta$ and reverses the sign. Since the permutation
acts on the same number of suffixes, a sign reversal changes $k$
modulo two. This proves the formula.

There is also a count of altered call letters **by suffix**. At an
incoming corner each moving target changes one call, or two if
exceptional. At an outgoing corner the two ordinary moves exchange
the slots and the two opposite calls, leaving both call letters in
place. An exception changes both of those letters and one stationary
letter. At most one of the two moves at any corner can involve a
double, as only three slots are available. With $i$ incoming and $o$
outgoing exceptions the count is $4+i+3o$. A join therefore requires
at least five changed call letters in a four-start exchange, attained
by the 360.

## A limitation of parity proofs using pairs of blocks

A tempting approach to the [five-pair problem](../block-parity/pair-sign.md) is to
use a variable $x_C$ for each possible true round block $C$ containing
both plains and bobs. A peal would be one such block. On these
Boolean variables over $\mathbb F_2$ impose

$$
 g_s=1+\sum_{C\ni s}x_C=0 \quad\text{for every suffix }s,
 \qquad x_Cx_D=0 \quad\text{if distinct blocks overlap.}
$$

Together these say exactly that the blocks partition the extent.
One might try to express $\sum_C x_C$, or the five-pair sum on the
resulting start bits $X_r=\sum_{C\ni r}x_C$, as

$$
        \sum_s p_s(x)g_s+\sum_{C,D\text{ overlapping}}\lambda_{CD}x_Cx_D
$$

with arbitrary polynomials $p_s$ and **constant** coefficients
$\lambda_{CD}$. This includes every proof obtained by multiplying
the coverage equations by linear forms and adding pair conflicts.

**Neither identity is possible.** Use the 180 + 180 and the 360 above
on a set $T$ of 60 suffixes. Take all even relabellings of the first
180 which avoid $T$. There are 836 choices. Their binary incidence
vectors have rank 689. Binary elimination gives a list of 338 of them
whose sum is one on each of the other 780 suffixes. The checker
constructs this list and replays every member. It uses the same
30-letter word throughout.

Add the identical list to each side of the join. In both evaluations
every $g_s$ vanishes. All overlap products are identical, because
overlaps occur only within the common list. But the left sides differ
in parity for **both** proposed identities.

| Blocks on $T$ | Total blocks | $z$ | $u$ | $v$ | $l$ | $m$ | Sum mod 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Two | 340 | 532 | 550 | 557 | 287 | 522 | 0 |
| One | 339 | 531 | 549 | 554 | 288 | 521 | 1 |

These are **formal evaluations only**. Some suffixes occur 29 times.
This is an obstruction to the indicated proof, and says nothing
against the actual conjecture. Even an arbitrary function of the list
of pair conflicts alone gives the same value at the two evaluations.
A proof in this form must use more information, for example products
of a conflict with a variable for a third block. A [stronger
obstruction](../counting/block-moments.md) shows that even arbitrary linear
combinations of those three-block products are insufficient.

~~~sh
python3 -B python/four_starts.py
~~~


## A related obstruction using runs of plains

We can illustrate a different limitation using two **genuine** covers
of the extent. They have 54 and 51 blocks, with the same thirteen
forced plain courses. For both use bobs at every complete Q-set.
Their bob counts are 381 and 387. The [checker](../../python/run_conflicts.py)
contains the first selection in base three. Two square exchanges
give the second. It verifies both successor permutations directly.

Cut just after every bob. Consider variables for windows of $n$
consecutive runs, each run ending with its bob. Use $n=1,2$ or $3$.
Require the following linear equations, which hold when the cover has
no plain block.

* At each of the $n$ positions in the window, the runs in that
  position must give all the selected arcs once.
* Every window with the last run deleted must occur as often as
  that same window with the first run deleted, counting its starting
  row as part of its name. At $n=1$ this is just flow at each start.

Also forbid pairs of windows with incompatible prescriptions on a
shared suffix, including the preceding and following starts. The
question is whether the five-pair sum can follow from the linear
equations, the conditions for a legal cover on the actual starts and
calls, and a constant linear combination of those pair conflicts
over $\mathbb F_2$.

Here is why that proof fails. Use the genuine windows of all the
blocks with bobs. Each plain course still needs to be accounted for.
On it choose two distinct starts $x,y$. Take the following signed
combination of four runs.

* Walk from $x$ by plains up to $y$ and then call a bob. Also walk
  from $y$ by plains up to $x$ and then call a bob. Give each
  coefficient $+1$.
* Subtract the immediate bob from $x$ and the immediate bob from $y$.

The bobs cancel. The remaining arcs go once round the original plain
course. The two positive and negative pairs have the same multiset
of starting rows and the same multiset of end rows. To lift to
windows of $n$ runs, put each signed run in each possible position.
Extend it on both sides by single-bob runs to fill the remaining
positions. At a fixed position the extra arcs cancel. On deleting
the first or the last run the boundary terms cancel as well, because
of the equal starting and end multisets.

The same $x,y$ can be chosen in each of the thirteen courses for
both covers so that the added windows avoid **every** changed window
on either side, even counting both neighbouring starts. This is a
small finite check with at most 21 choices per course. Every window
used is internally true with these neighbours.

| Runs per window | Windows only in the 54 | Only in the 51 | Suffixes to avoid |
| ---: | ---: | ---: | ---: |
| 1 | 13 | 19 | 54 |
| 2 | 21 | 27 | 74 |
| 3 | 28 | 34 | 110 |

Thus, after reduction modulo two, the pair conflicts have identical
values, all stated linear equations hold, and the five-pair sum
differs. This leaves open proofs using higher products, inequalities
or other conditions. In particular a signed combination need not
satisfy the nonnegativity used in the [bob bounds](../bob-counts/adjacent-runs.md).

~~~sh
python3 -B python/run_conflicts.py
~~~
