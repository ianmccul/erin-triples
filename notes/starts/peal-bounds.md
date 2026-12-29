# How far would a peal have to move from the known covers?

**Theorem.** Suppose a true 5,040 in one round block is possible
in Erin Triples with only plains and bobs. Compare its six starts
with any of the 60 [families](mixing-starts.md#what-is-a-family).
The actual start must fall outside that family's entire list of
choices on **48 or more of the 840 suffixes**. This applies in every
labelling and either direction. It also holds for one larger list
containing families 8, 9, 21 and 22 together.

For example, consider a pair of [2,520s](../overview/two-blocks.md). Even with
arbitrary changes to calls, exchanges of four starts throughout its
family, and changes to the joint counts, changing a further 47 starts
cannot give a single block. This argument uses the 840 whole sixes.
There is a [different test](../other-designs/near-families.md) for shorter lengths.

## A price test with a specified edge

Let $U$ be the list. Its cost for a cover is the number $d$ of chosen
starts outside $U$. Start with all 5,040 possible directed edges on
the 2,520 even rows. From $r=abcdefg$ there are two choices of next
start, $caebgdf$ and $caebdfg$. A single block must use precisely
one edge from each suffix $defg$.

Apply the [integer price inequality](../other-designs/near-families.md#a-lower-bound-from-the-cost-of-leaving-a-circuit)
for a full cover in one block. Here is the specialization used in
the computation. Give edge $r\to t$ price

$$
           L\,\mathbf1_{r\notin U}+p_r-p_t .
$$

Optionally use proper components $C$ of the family as in that proof.
Let $A$ be all starts with suffix in $C$, and $B=A\cap U$.
Subtract a nonnegative integer $a_C$ on every exit from $A$.
For each edge from $B$, add a nonnegative integer $b_C$ and deduct
$|C|b_C$ if the edge leaves $B$. Every block under consideration
visits $A$ and must leave it. A visit to $B$ requires at least one
exit from $B$, and there can be at most $|C|$ such visits.
The $p$ terms sum to zero. Consequently, with $P$ the sum of the
840 minimum prices, one per suffix,

$$
                    Ld\ \ge\ P+\sum_C a_C .
$$

This remains true if we specify an edge and exclude previously
eliminated edges. At the suffix of the specified edge, take its own
price. Elsewhere take the minimum over edges still allowed. If a
suffix has no choice the assumed block is already impossible.

**Induction.** Assume $d<48$. If the test with a particular edge
gives $P+\sum a_C>47L$, delete that edge. Also delete all its images
under the group preserving $U$. Each image would give a block of the
same cost by relabelling, with reversal for odd elements. The
hypothesis and all previous deletions are invariant. The prices and
components used to prove an individual deletion may be asymmetric.
Visit the surviving cases again after a pass of deletions.

## Why these edges suffice

There are two choices of a set that the block has to leave.

* Use a proper suffix component $C$. A peal visits all 840 suffixes.
* Use $U$ itself. The assumed cost is less than 48 so there are many
  visits. A block entirely in $U$ is impossible by the
  [one-family result](mixing-starts.md#what-is-a-family).

For the four families taken together use
$W=U_8\cup gU_8$, with $g$ interchanging bells 4 and 5 and reversing
the sixes. This list contains 1,000 rows. The checker verifies the
four inclusions. A block entirely in $W$ is impossible by the
[two-family test](mixing-starts.md#two-families-in-a-5040). We take
$U=W$ for both the cost and the exits. No component prices are used.
A bound on departures from $W$ is at least as strong as the same
bound for each of its sublists.

In either case delete every orbit containing an exit. Under reversal
an exit can correspond to an entrance. We always test the whole
orbit, represented by its least edge. When no exit remains, the
assumed peal cannot exist.

## Calculation

The [original prices](../../data/start-weights.txt) give the conclusion for
39 families without specifying an edge. The remaining 21 are covered
as follows. The four-digit entries designate the component containing
that suffix. Each pass column counts newly excluded orbits. The order
within each pass is lexicographic by source, plain before bob.

| Family | Exit from | Orbits | Pass 1 | Pass 2 | Pass 3 |
| --- | --- | ---: | ---: | ---: | ---: |
| 8, 9, 21, 22 | $W$ | 34 | 27 | 7 | 0 |
| 2 | $U$ | 8 | 4 | 3 | 1 |
| 4 | $U$ | 10 | 4 | 4 | 2 |
| 6 | $U$ | 58 | 54 | 4 | 0 |
| 12 | 1276 | 25 | 25 | 0 | 0 |
| 18 | $U$ | 30 | 30 | 0 | 0 |
| 23 | 1365 | 49 | 49 | 0 | 0 |
| 24 | 1264 | 50 | 50 | 0 | 0 |
| 28 | 1367 | 24 | 24 | 0 | 0 |
| 29 | $U$ | 46 | 40 | 6 | 0 |
| 39, 40, 43, 44, 45, 46, 48 | 1247 | 25 each | 25 | 0 | 0 |
| 41 | 1276 | 25 | 25 | 0 | 0 |

This deletes all 534 required orbits. Across the 18 tests the
corresponding sets of edges have 8,847 members in total, counting
each test separately. There is no claim that 48 is sharp.

### Reproduction

Use [the pinned input](../block-parity/local-sign.md#reproduce). The
[checker](../../python/peal_bounds.py) first verifies the existing prices using
Python integers. It uses SciPy's `linprog` to suggest further prices
and rounds them to integers at scale $10^7$. A separate routine
checks nonnegativity, the permitted edges and every minimum from
scratch. Neither the reported objective nor the correctness of the
linear programming solver is needed to accept any deletion.
Different suggested prices could change the number of passes.

~~~sh
python3 -B python/peal_bounds.py "$data" --cases 2
python3 -B python/peal_bounds.py "$data"
~~~

Use case 0 for the test of the four families together. The full run
also needs the two-family exclusion, whose reproduction is given
[separately](mixing-starts.md#reproduce).
