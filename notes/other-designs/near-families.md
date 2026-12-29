# Changing ordinary starts to try to beat 393

A [family](../starts/mixing-starts.md#what-is-a-family) supplies a set $U$
of allowed starts for the 840 sixes of a cover. For a shorter
round block count **only the whole sixes rung**, and count one
departure from the family whenever the actual starting row of such
a six is outside $U$. Changing a plain to a bob need not cost a
departure. Omitted classes and the one short group, if any, are free.

**Result.** Take any of the 60 families, in any labelling and
direction. Allow up to **24** departures. The omitted rows, the
short call and all the joint counts may change.

* Every true 5,002 in this range uses [Weeks's family](../overview/weeks-5002.md),
  up to relabelling, reversal and positioning the short group. The
  fewest bobs is **393**. All 40 minimum callings in the printed
  convention are attainable.
* There is no true round block of 5,004 or 5,010 in this range.
  These are the [only intermediate lengths](near-extent.md).

In particular a 390-bob improvement would require at least 25
outside starts **for each** of the 75,636 labelled families. We do
not know the unrestricted minimum. There is a [general lower bound
of 195](../bob-counts/path-bound.md).

## A lower bound from the cost of leaving a circuit

The following test works at 5,040 too. Make the directed graph
on suffixes with all the arcs supplied by a family, taking both
sides of every switch. Use its connected components $C$ as sets
from which a single block needs a way out. Discard the whole
vertex set if connected. All the proper components here have at
most 833 vertices. We use two tests per component, concerning

* $A$, all starts whose suffix is in $C$, and
* $B=A\cap U$, only the family's starts there.

A round block of length at least 5,002 uses at least 834 different
suffixes. Thus it visits at least one start outside either set. For
a set $T$ write $v_T$ for its number of visits and $e_T$ for the
number of edges leaving it. Writing $n=|C|$, we have

$$
                    v_T-n e_T\le0 .
$$

Indeed a visit requires at least one exit, and the block visits
at most $n$ different suffixes there. For $T=A$ we have the
stronger inequality $e_A\ge1$ whenever $n>6$, since at most six
suffixes are omitted. This also holds for every $A$ at 5,040.

Here is a certificate based only on integer addition and comparison.
Treat a transition between starts as an edge $r\to t$. Allow all
three rotations at every suffix. Include both calls and, in the
shorter test, all possible short edges. Start its price at $L$
for an ordinary six starting outside $U$, zero otherwise.

1. Add $p_r-p_t$ for arbitrary integers $p$. This telescopes to zero.
2. Add a nonnegative fee $f$ on each short edge. There is at most
   one in a block.
3. For each test $v_T-ne_T\le0$ add a nonnegative weight times the
   contribution of this edge. For the stronger test instead deduct
   a nonnegative weight on each exit. Write $W$ for the sum of the
   weights on these stronger tests.

The sum of prices in a block with $d$ departures is at most
$Ld+f-W$. Take the cheapest outgoing edge at each suffix. Sum the
840 minima, deleting the six largest positive terms, or all positive
terms if fewer, to allow for omissions. Call this sum $P$. At
5,040 omit the short edges, set $f=0$ and delete no terms. Then

$$
                         d\ \ge\ \left\lceil(P+W-f)/L\right\rceil .
$$

[The weights](../../data/start-weights.txt) give **more than 24** at every
length for 51 of the families. Those 51 plus family 18 have a bound of
**at least 33** at 5,040 using the second test. For instance family
10 gives 203 and 211 respectively. No optimum of the price method
is asserted. Linear programming supplied candidate prices. The
[checker](../../python/start_bounds.py) uses only integers and needs no solver.

Each line gives the family, a flag for 5,040 only, $L,f$, potentials
on the lexicographically least rows in each orbit under the even
relabellings preserving $U$, then two nonnegative weights for each
component in first-appearance order in the example. The orbit
convention only compresses the list of prices. The comparisons check
all rows individually. With no weights the trivial bound is zero.

## The nine direct tests

The families left are 2, 4, 6, 8, 9, 18, 21, 22 and 29. For 5,004 or
5,010 use all 1,680 or 2,688 omission lists at the original labelling
of the family. At 5,002 use all 184 normalized lists and translate
them by the row at the start of the short group. This row could be
any of 2,520 even rows. Two reductions save work.

* If an even relabelling preserves $U$, apply it to the entire
  block. It suffices to take one short row from each orbit.
* If some odd relabelling with reversal preserves $U$, take only
  one normalized list from each of the 92 reversal pairs. On
  returning the short start to rounds this operation on the list
  is independent of which reversing symmetry is used.

These reductions act on the whole candidate including any outside
starts. There is no requirement to preserve the base calling.
At other labellings or in the reverse direction, transport the whole
problem back with the inverse transformation.

### A sparse equation for the outside starts

Let $i(r)$ be the incoming joint name, the first four letters of
$r$, and $o(r)$ the common first four letters of its plain and bob
successors. Assign a vector $\lambda_q$ to each joint. Put

$$
                   w(r)=\lambda_{i(r)}-\lambda_{o(r)} .
$$

The sum of $w$ is zero in a round block, using the actual outgoing
joint for the short group.

Begin with a different unit vector at every joint. For each
four-six exchange in the family, take the two starts $u<v$ in
each of its four suffixes in lexical order. Collect the pairs
$(i(u),i(v))$ and $(o(u),o(v))$. They give exactly four distinct
ordered pairs on eight distinct joints, disjoint between exchanges.
For each pair $(a,b)$ replace $\lambda_a$ by $\lambda_b$ plus one
new unit vector common to the exchange. This gives $w(u)=w(v)$.
The generator checks all these properties.

Thus $w_s$ is well defined on the family at suffix $s$, even
if we use just one part of an exchange. For $r$ outside the family
define $\delta(r)=w(r)-w_{s(r)}$. Each has at most seven nonzero
coordinates, all $+1$ or $-1$. Let $M$ be the missing suffixes,
$h$ the short start and $w^*(h)$ its actual vector. The required
set $E$ of outside starts must satisfy

$$
  \sum_{r\in E}\delta(r)
     =\sum_{s\in M}w_s+w_{s(h)}-w^*(h).
$$

The last two terms disappear for a length divisible by six.
This equation follows by subtracting the sum in the original cover.

### Enumerating all small solutions

Keep the remaining demand on the right. While it is nonzero pick a
signed coordinate. Some unused row must contribute that sign. Branch
on the first such row in list order, excluding earlier ones and
forbidding reuse of its suffix. To bound the further rows needed,
greedily take signed coordinates such that no one row contributes
to two of them with the required signs. Their absolute demands
add to a lower bound.

The first zero demand need not end the search. Any further
completion has sum zero on the added rows. Partition these rows into
minimal nonempty zero sums. The preliminary search finds every such
set up to the size limit by fixing its least row and applying the
same rule until the first zero. It may also find nonminimal sets,
which are harmless. Try these supplements recursively, excluding
used suffixes. Duplicates can be discarded.

### From the equation to an actual block

At a joint mark the three sources and three targets. Pair a source
with its forbidden target when numbering the slots. Of the 64 masks
of occupied slots, exactly 17 admit a matching. The two sides must
have equal size and an occupied singleton pair must have different
indices. For a short start $abcdefg$ the outgoing slot is the one
for $cabdefg$, as verified from place notation.

For an exchange try all 16 ways of taking the alternatives on
its four suffixes. Check the masks on all eight joints simultaneously.
A suffix omitted, replaced or used for the short group can no longer
take its alternative. Elsewhere check a joint by itself. If one
group fails, some further zero-sum supplement must affect it.
Restricting the next supplement to those meeting the failing group
is therefore safe.

For every surviving list the Python checker reconstructs the local
matchings independently. It verifies that what remains is a
permutation together with independent binary changes on disjoint
sets of sources. Three checks are then sufficient for these data.

1. If the union of possible arcs is disconnected, a single
   circuit is impossible.
2. If the base number of circuits is even and every change has
   even sign, all settings give an even number.
3. Apply the [transposition bound](../overview/exact-parts.md#why-some-switches-can-be-fixed)
   to freeze switches without raising the least possible number
   of circuits. A closed circuit set aside plus a nonempty
   remaining component precludes a single circuit.

| Length | Distinct lists with local matchings | Connected | Pass parity | Pass reduction |
| ---: | ---: | ---: | ---: | ---: |
| 5,002 | 263 | 1 | 1 | 1 |
| 5,004 | 96 | 40 | 0 | 0 |
| 5,010 | 378 | 60 | 60 | 0 |

A list specifies the family, missing suffixes, short start if any
and outside starts. It can represent many different callings. For
example the 60 surviving the parity test at 5,010 are all in family
2. Each leaves 19 closed circuits in the reduction alone.

The single surviving list uses family 6 with no outside starts.
After normalizing the short row its 869 possible ordinary starts
are precisely the [ones in Weeks's family](../overview/weeks-5002.md#precisely-what-is-minimal),
in one of the two directions. The fixed-count argument there also
applies to any legal selection from this union and gives the minimum.
The [printed example](../../pdf/5002-393.pdf) realizes it.

## Reproduce

Use Python 3.10 or later, C++20 with assertions and the [pinned
examples](../block-parity/local-sign.md#reproduce). The first command checks all
price bounds in a few seconds. The C++ search with the default limit
of 24 takes longer. The last command repeats the direct test without
the price bounds or symmetry reductions at a smaller limit.

~~~sh
python3 -B python/start_bounds.py "$data"
g++ -O3 -march=native -std=c++20 cpp/near_families.cpp -o /tmp/erin-near
python3 -B python/near_families.py "$data" /tmp/erin-near
python3 -B python/near_families.py "$data" /tmp/erin-near --unreduced --limit 14
~~~

The [C++ search](../../cpp/near_families.cpp) and [Python checker](../../python/near_families.py)
also accept a range of families via `--first` and `--last` on the
Python command. The 24-start test takes 591,868,989 preliminary
search nodes and 31,451,781,683 main search nodes. At 14 the
unreduced search uses all 60 families and reaches the same conclusion.
