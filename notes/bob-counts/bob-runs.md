# Why 588 and 585 bobs are impossible

**Theorem by exhaustive computation.** A cover of Erin Triples with
no all-bob block must have at least **258 plains**. In particular a
bobs-only peal would have **at most 582 bobs**. This proof uses no
classification of covers, no symmetry of the calling and no assumption
about the sign conjecture.

The [earlier bound](course-bound.md) gave 252 plains. The improvement
comes from recording the two ends of each run of bobs. They have
to fit the runs on two other ordered pairs of last bells. The same
condition excludes both 252 and 255 plains.

## Runs on a fixed pair of last bells

Use even starts. From $r=abcdefg$ a bob gives $Br=caebdfg$ and a
plain gives $Pr=caebgdf$. There are 42 ordered pairs $fg$, each
accounting for 20 sixes, one for each ordered choice of $de$ outside
the pair. A bob keeps $fg$ fixed. A plain goes from $fg$ to $df$.

Cut just after each plain. If there are no all-bob blocks, this cuts
the entire cover into runs of consecutive starts in a single bob orbit,
with a plain at the last start. A single plain by itself counts as
a run. The twelve bob orbits on $fg$ have length five each. Hence a
run has from one to five starts.

The [twelve pentagons](course-bound.md#at-least-252-active-bob-orbits)
on $67$ are representative. The union of any five misses some of
the 20 sixes. So we need at least six runs on every $fg$.
If there are just 252 plains, **every** pair needs exactly six runs
and each uses a different pentagon. A peal with 588 bobs would be in
this case. A closed block consisting just of bobs has only five sixes.

## A local list with both ends specified

For each ordered pair $fg$ do the following in the labelling $67$.

1. Choose six of the twelve pentagons covering all 20 suffixes. There
   are 112 such choices. In each take a nonempty directed interval.
   Even if it uses all five starts, specify its last start, which takes
   the plain. Use every suffix just once. There are 44,880 partitions
   into runs.
2. For an interval beginning at $u$ and ending at $v$, record the plain
   coming from $P^{-1}u$ and the plain going to $Pv$. All six previous
   suffixes must be different. So must the six next suffixes. This
   leaves 26,520 possibilities.
3. At each of the five possible outside letters $d$, record two
   partial matchings of the other four letters. A plain from
   $abcdefg$ uses a slot labelled $e$ and goes to one labelled $b$.
   Record it as $e\mapsto b$ in the outgoing matching at $d$ of $fg$
   and in the incoming matching at $g$ of $df$. This encoding is
   lossless for a plain. The order of $a,c$ follows from evenness.

The two matchings at $d$ of $fg$ have equal size. To see this, divide
the 20 suffixes into groups according to their fourth letter at the
source and fifth letter at the target. A bob carries the source's fourth letter to the target's fifth.
For a given letter the two groups each have size four. What remains has to be filled
by outgoing and incoming plains respectively.

## One triangle of ordered pairs

The three pairs $fg,df,gd$ form a directed triangle in this order.
They use the same [oriented rear triple](../block-parity/local-sign.md#the-short-proof-of-locality)
$[dfg]$. The outgoing matching from one pair must be exactly the
incoming matching at the next. In particular there is a common
number $p_{[dfg]}$ of plain departures at each of the three corners.
There are 70 numbers $p_t$ and the total number of plains is
$3\sum p_t$. Thus once 252 is excluded the next possible total is 255.

Fix a cyclic order of the triple and use a common ordering of the four
outside letters, chosen so that the four followed by the triple make
an even row. The three corners have the same list of allowed pairs
of matchings in this convention. A rotation of the triple is even.
Changing the even ordering of the four outside letters only relabels
the local choices.

Suppose a corner has outgoing matching $x$ and incoming matching $y$.
For some third matching $z$ the other two lists must offer $(y,z)$
and $(z,x)$. This test leaves 691 of the 859 pairs $(x,y)$ in the
initial list. Apply it at all five positions of every run partition.

| Sorted five heights $p_t$ | Distinct ends | After the triangle test |
| --- | ---: | ---: |
| 00222 | 240 | 0 |
| 01113 | 1,920 | 0 |
| 01122 | 12,480 | 11,160 |
| 11112 | 11,880 | 11,460 |

For each particular order of the five heights this leaves either
372 or 2,292 run partitions. **The only two shapes left are 01122
and 11112.** Hence the triangles with height zero share no vertex.

## Fitting the heights together

At each of the 42 ordered pairs list all 35 possible assignments
of the heights, 30 of the first shape and five of the second. If a
value at one position is unavailable at any of the three vertices
of its triangle, delete every assignment using it. Repeat until stable,
then branch on one vertex with fewest remaining choices greater than
one. Continue until every list has one choice or a list is empty.

Use even relabellings, together with odd relabellings accompanied by
reading the blocks backwards. An odd relabelling reverses each cyclic
triple and each ordered pair. This action is valid since reversal of
a six takes $abcdefg$ to $acbedgf$, reversing every arc and preserving
its call type. It preserves the absence of all-bob blocks.

* If any triangle is zero, take a vertex on it to $12$ and sort the
  five heights there as 01122. This leaves 11,815,881 assignments.
* If there are no zero triangles, allow just the second shape at
  every vertex. Start with 11112 at $12$. This gives 96 assignments.

An even permutation of the other five bells suffices to sort the
heights. If an initial permutation is odd, exchange two letters at
equal height. The stabilizer of $12$ consists of the 60 even
permutations of those five bells, each either alone or accompanied
by exchanging 1 and 2 and reading backwards. The two orbit sizes
on orders of heights are 30 and five.

For each complete assignment take the least image among those with
the chosen first five heights. Each image is counted with multiplicity
equal to the stabilizer order. With $j$ zero triangles there are
$3j$ eligible vertices and four ways per vertex to align a specified
order, giving $12j$ maps. Without a zero there are $42\cdot24$ maps.
These multiplicities reproduce the two input counts exactly. Restoring
all labels gives **563,497,545 assignments in 112,530 orbits**.

## Fitting the actual plains together

For each representative take the run lists of the prescribed heights.
Test all triangles again using these shorter lists. After any deletion,
reconsider the other vertices of every affected triangle. If a list
empties, no cover is possible. If necessary try each remaining run
partition at one ordered pair separately and repeat. **At most two
such choices in succession suffice.** No assignment survives.

| Zero triangles | Orbits | Needed a choice | Search nodes |
| ---: | ---: | ---: | ---: |
| 0 | 3 | 3 | 11,658 |
| 1 | 3 | 3 | 903 |
| 2 | 22 | 22 | 4,650 |
| 3 | 117 | 117 | 14,163 |
| 4 | 551 | 534 | 39,442 |
| 5 | 1,980 | 220 | 14,555 |
| 6 to 14 | 109,854 | 0 | 109,854 |
| **Total** | **112,530** | **899** | **195,225** |

With one partition at each pair, the equality of the matchings makes
every outgoing plain the prescribed incoming plain of exactly one run.
The runs already cover all suffixes and have no all-bob block. Thus
the test uses a necessary and sufficient condition for the stated
covering problem. No test of the number of blocks is needed.

## Why the extra three runs form a triangle

Write $p_{fg}=\sum_{d\notin\{f,g\}}p_{[dfg]}$. This is the number of
runs at $fg$. Regard the ordered pairs as directed edges on the seven
bells. Each $p_t$ contributes a circulation of the same size on the
three directed edges of $t$. The constant six on all 42 edges is
also a circulation. Hence the nonnegative excess $p_{fg}-6$ is a
circulation. If there are 255 plains, the total excess is three. The
only possibility is **one directed triangle**. We may take it to be
$12,23,31$ by an even relabelling. Every other ordered pair still
has exactly six runs.

## The calculation with 255 plains

Call $12,23,31$ exceptional and their triangle central. Twelve other
triangles have one exceptional vertex each. These meet 24 distinct
ordinary vertices, called adjacent here. Each such vertex lies on
just one of the twelve triangles. This leaves 15 ordinary vertices
unaffected. These counts can be checked by listing the four choices
of a third letter outside $123$ at each exceptional vertex.

Generate partitions into seven runs at an exceptional vertex by
covering the first unused suffix with an interval, then repeating.
This allows a pentagon to be used for two runs. As before, require
distinct previous suffixes and distinct next suffixes. This gives
518,820 partitions.

Repeat the triangle test with the original six-run and seven-run
lists. At the central triangle a vertex has two seven-run partners.
At each of the twelve other affected triangles the exceptional vertex
has two six-run partners and the other vertices have one partner of
each type. For an adjacent vertex allow both possible orders for the
partners in this preliminary test. The final test uses the actual
order. At every unaffected triangle use the two six-run lists.

| Vertex | Slots of this type | Partitions left | Ordered height patterns |
| --- | ---: | ---: | ---: |
| Ordinary, unaffected | 15 | 22,620 | 35 |
| Ordinary, adjacent | 24 | 23,256 | 45 |
| Exceptional | 3 | 423,468 | 28, 38, 40, 19 according to central height |

For each height $h$ of the central triangle, choose the height pattern
at each of its three vertices. This specifies all twelve neighbouring
heights. The stabilizer of the central triangle has order $5040/70=72$.
Take the least twelve-tuple in each orbit. For example at $h=0$ the
$28^3$ choices reduce to 345 representatives. The sum of orbit sizes
is checked at every height.

For each such representative, extend the heights to every triangle
by the preceding search. Take least images under the subgroup still
fixing the twelve-tuple. For every resulting distribution try to fit
the actual matchings. Again no distribution survives, with at most
two successive choices required.

| $h$ | Representatives of twelve heights | Labelled distributions fixing the central triangle | Orbits tested | Needed a choice | Search nodes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 345 | 295,705,700 | 4,108,215 | 1,039 | 4,194,037 |
| 1 | 844 | 977,867,922 | 13,584,192 | 45,095 | 16,639,234 |
| 2 | 966 | 1,126,236,468 | 15,644,383 | 77,293 | 21,432,946 |
| 3 | 124 | 453,728,163 | 6,303,524 | 23,158 | 8,027,122 |
| **Total** | **2,279** | **2,853,538,253** | **39,640,314** | **146,585** | **50,293,339** |

The labelled totals agree with a separate enumeration of the heights
without the second symmetry reduction. The quotient search also
checks each representative by summing its orbit sizes. For example,
if the twelve-tuple has stabilizer of order $a$ and a complete
distribution extending it has stabilizer of order $b$, it supplies
$a/b$ extensions of that twelve-tuple and $72/b$ distributions in the
labelled column.

This excludes 255 plains. Since the total is a multiple of three,
a peal would need at least 258 plains and at most 582 bobs. The
[lower bound](adjacent-runs.md) gives the interval **201 to 582 bobs**
for a peal. Neither endpoint is asserted to be attainable.

## Verification

Use Python 3.10 or later and a C++20 compiler, with assertions enabled.
The first Python command checks just the local lists. The second
checks the case of 252 plains. The option `--layouts` stops after enumerating
the height distributions.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/bob_runs.cpp -o /tmp/erin-bob-runs
python3 -B python/bob_runs.py
python3 -B python/bob_runs.py --solver /tmp/erin-bob-runs
g++ -std=c++20 -O3 -march=native cpp/three_extra.cpp -o /tmp/erin-extra
python3 -B python/three_extra.py --solver /tmp/erin-extra > /tmp/erin-extra.log
python3 -B python/three_extra.py --verify /tmp/erin-extra.log
~~~

The [seven-run generator](../../python/three_extra.py) and [driver](../../cpp/three_extra.cpp)
handle 255 plains. This is a much longer computation. Optionally split
it by passing a list of numbers from 1 to 2,279 to `--cases` and
give all the logs to `--verify` together. The verification checks
coverage, multiplicities and totals. The exclusion itself requires
running the search.

The [Python program](../../python/bob_runs.py) constructs the intervals and
checks both ends under all the coordinate changes it uses. The
[C++ driver](../../cpp/bob_runs.cpp) enumerates the [height assignments](../../cpp/run_plans.hpp)
and checks their [triangle constraints](../../cpp/run_domains.hpp). As a
cross-check, an independent generation of the local partitions by
covering the least remaining suffix gave the same 44,880 and 26,520.
A second implementation of the two searches also reproduced the orbit
and node totals.
