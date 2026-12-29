# Two ways to ring the same 1,188 rows

Use each of the three heads below. From each head repeat the first
22 calls **three times** for the first way, or the second 22 calls
**three times** for the second way. A call means one six from its even
start, with `3.1.3.1.3.7` for `P` and `3.1.3.1.3.5` for `B`.

~~~text
BBPPPPPBBPBBBBPBBBBPPP
PPPPPBBPPPBBBBPBBBBPBB
~~~

| Start | After 132 | After 264 | After 396 |
| --- | --- | --- | --- |
| `1523764` | `1634572` | `1742653` | `1523764` |
| `1534762` | `1642573` | `1723654` | `1534762` |
| `1542763` | `1623574` | `1734652` | `1542763` |

For the second way **interchange the middle two columns**.
The part ends are $(234)(567)$ and its inverse. In each way there
are three true 396s, with 108 bobs altogether. The two ways have
exactly the same 1,188 rows, including their starting rows. Compare
the starts of the 198 sixes by looking up the four bells at the back.

* 90 sixes have the same start in both.
* 108 have a different start. The joint counts change too.
* They have the same [class after forgetting whole orbits](../cubes/orbit-classes.md).
  The symmetric difference of the start sets is the sum modulo two
  of 18 whole plain orbits and 54 whole bob orbits.

By the [distance bound](../starts/leading-distance.md), 108 is the **least
possible** positive number of different starts under that last condition,
even if we allow any number of rows or blocks. Without the condition
there are [smaller exchanges](../starts/count-exchange.md).

Here the second way can be obtained from the first by reversal
and the relabelling $(25)(36)(47)$. The same difference of starts
can also occur between two **single** round blocks that are unrelated
by relabelling or reversal. [Four such pairs](../../data/orbit-blocks.txt) are
given with their six heads and calls. Repeat each word as indicated.

| Length | Starting row | Repetitions | Bobs in the two ways |
| ---: | --- | ---: | ---: |
| 1,638 | `1324576` | 3 | 141 and 141 |
| 1,962 | `1435267` | 3 | 171 and 171 |
| 3,336 | `1234567` | 1 | 288 and 288 |
| 3,456 | `1235476` | 3 | 318 and 291 |

## Turning the three 396s into one 1,638

Take either set of three 396s above. Add four more round blocks,
the same four in each case.

| Start or starts | Word | Repetitions | Changes per block |
| --- | --- | ---: | ---: |
| `1563427`, `1673425`, `1753426` | `PBPBBPBPBB` | 1 | 60 |
| `1324576` | `BBBPPPPBBBPPBPB` | 3 | 270 |

This gives seven blocks, 1,638 changes and 150 bobs. At each joint
named below, change all three bobs to plains. The name gives the
first four bells **after** the call. Changing all three calls at
such a joint permutes the three destinations cyclically.

| Way | First joint | Second | Third |
| --- | --- | --- | --- |
| First word for the 396s | `4532` | `4632` | `4732` |
| Second word for the 396s | `2567` | `2675` | `2756` |

Each time three blocks join into one. The successive numbers of
blocks are **7, 5, 3, 1** and the bobs fall to **141**. The starts
of the sixes stay fixed, so the same 108 differences survive. From
`1324576` either calling is in three parts, reaching `1324765` and
`1324657` before coming round. This is the shortest single-block
example in the table. It is minimal if the two sets of starts have
[any common nonidentity symmetry](#shortest-single-blocks-with-a-common-symmetry).
Minimality without that condition is open.

## The 108 changes have only one shape

Write `A` for any of 234 and `B` for any of 567. Use all **even**
rows having one of the following twelve forms. Each form stands for
18 rows. Together these 216 rows are exactly the symmetric difference
$Z$ of the two sets of starts.

~~~text
BABBAA1  ABAAB1B  BA1BABA  BAAAB1B
AABBA1B  A1BBABA  ABBBAA1  ABBABA1
BBAABA1  BAABA1B  BA1BAAB  A1BBAAB
~~~

No row here has the treble leading. Each other bell leads in 36 rows.
The 20 possible ordered splits of 234567 into two threes give the
20 labelled differences with the treble distinguished in the
[leader calculation](../block-parity/same-place.md#when-the-leaders-agree).
Allowing the distinguished bell to vary gives $7\cdot20=140$.

## Why at least 90 other starts are needed

At each joint the three possible sources can be matched to the three
possible targets by a plain or a bob. This is a six-cycle. Each
cover uses equal numbers on the two sides. Count just the rows
of $Z$ on each side.

| Sources changed | Targets changed | Joints |
| ---: | ---: | ---: |
| 0 | 0 | 624 |
| 2 | 0 | 36 |
| 0 | 2 | 36 |
| 1 | 1 | 144 |

At each of the middle two types, one changed row must be in each
cover. The unchanged side must supply at least one common start.
Keep the 18 such demands with the treble leading on the **source**
side, all 18 in fourths and all 18 in fifths.

At a joint of the last type the two changed rows occur in the
same cover, again by equality of counts. In 18 of these joints
they are a forbidden match, so that cover also needs an unchanged
source and an unchanged target. These are common to the two covers.

The resulting $54+2\cdot18=90$ sets of possible common starts are
**pairwise disjoint**. This is a small direct check on the twelve
forms above. Thus at least $108+90=198$ sixes are needed.

At equality all 90 demands must be met exactly once. For the first
54, each joint has count one. Its common start must be the unique
common neighbour of the two changed rows. Also, the number of starts
with the treble leading equals the number in fourths and the number
in fifths. This follows from the moves from lead to seconds to
fourths, and from fifths to thirds to lead, in both plains and bobs.
The treble already leads 18 times in the common rows and never in $Z$.
The 18 places in fourths and the 18 in fifths are therefore full in
each cover. Each of the remaining 36 demands has just one choice
outside those positions. The common starts are exactly

~~~text
1BAABBA  ABBA1BA  ABBAA1B  BAA1BBA  BAABBA1
~~~

## Why neither way can be a single 1,188

Join the two changed rows in each changed joint, and also the
two in each changed six. On a joint of the last type they belong
to the same cover. On any other edge they belong to opposite
covers. The graph has one component of size 144 and nine of size
eight. Once the covers are ordered by the choice on the large
component, there are at most $2^9$ choices of starts.

All 512 choices occur. The nine smaller components are precisely
independent [four-six exchanges](four-starts.md). Each cover also
has nine independent Q-sets, where the calls can change. Begin
with bobs at all nine. This gives 21 blocks. On each side the 18
switches of starts or calls operate on disjoint sets of sources
and preserve the set of targets on each. Contract the intervening
fixed paths and apply the [switch calculation](../../python/check_kinds.py).
After fixing switches where a local saving pays for any possible
loss outside, there are three independent components. Each has
three switches on 24 remaining sources and needs at least one
block. Hence each way requires **at least three blocks**, attained
simultaneously by the two words above.

## Shortest single blocks with a common symmetry

**Theorem by finite computation.** Keep the requirement of 108
different starts in a single class, with each way giving one round
block. If a nonidentity symmetry preserves both sets of starts
separately, at least **1,638 changes** are needed. This includes
reversal with an odd relabelling. The calls need have no symmetry.

Any common symmetry preserves $Z$. Its stabilizer has order 36,
checked by applying the 5,040 operations to the twelve forms of
rows. We need only test elements of prime order, thus two or three,
since any nonidentity element has a power of prime order.

Every involution in this stabilizer fixes some component of the
graph on $Z$ setwise and interchanges its two assignments to the
covers. This is checked by taking one actual assignment from the
first three 396s. Complementing the component does not help. This
argument works at any length since the relations on the graph
hold regardless of the common starts.

The elements of order three are the two generators of each of

$$
    \langle(234)\rangle,\quad\langle(567)\rangle,\quad
    \langle(234)(567)\rangle,\quad\langle(234)(576)\rangle.
$$

For each group impose equality of the start indicators on its
orbits, and test both covers at once, as in the [joint test](../block-parity/same-place.md#testing-both-covers-at-once).
Allow a suffix to be unused. Give each cover its own choices of
plain and bob arcs. Require one incoming and one outgoing arc at
each chosen start and neither at the others. Since each orbit of
starts has size three, a shorter pair would have at most 270 sixes.

To impose the bound, use the 90 demands again. Each can supply one
or two common rows. In a demand with three options, the other side
of its joint has one changed row in each cover and at most one
unchanged row. Hence three are impossible. Charge one for a second
row at a demand and one for each common start outside the demands,
grouping the latter by suffix. The total cost plus $108+90$ is
the number of sixes. Count once per orbit of three. A fixed suffix
cannot be used since its three possible starts rotate. The resulting
bound on the number of extra orbits is $(270-198)/3=24$.

Exclude circuits consisting of all plains or all bobs at the outset.
Whenever a solution contains a circuit using fewer than 108 of
the changed starts on one side, forbid simultaneous use of the arcs
of that circuit on that side. It can never be the sole circuit.
Continue until the problem is infeasible or both sides give single
blocks. All four groups give infeasibility. The 1,638 example
attains the bound with the second group.

## Verification

[orbit_exchange.py](../../python/orbit_exchange.py) expands the words into actual
rows, checks all five pairs, tests the disjoint demands and verifies
the switching argument. It uses the Python standard library.

[orbit_shortest.py](../../python/orbit_shortest.py) performs the additional
test at 270 sixes. It uses `python-sat==1.9.dev27`.

~~~sh
python3 -B python/orbit_exchange.py
python3 -B python/orbit_shortest.py
~~~
