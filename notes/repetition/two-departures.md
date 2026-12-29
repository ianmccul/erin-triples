# What if the two halves disagree at just two calls?

Compare the 420 calls of the first half of a proposed bobs-only 5,040
of Erin Triples with the corresponding calls of the second half.
[Exact agreement](../overview/exact-parts.md#two-parts) and
[one disagreement](../overview/open-extent.md#the-word-cannot-repeat-exactly-up-to-the-gap)
are both impossible.

**Two disagreements** would force a very specific structure. After
rotating the calling and relabelling, the two intervals between the
disagreements must correspond across halves by
$$
                 g=(35)(46),\qquad h=(36475).
$$
Bells 1 and 2 therefore occupy identical places at every pair of
corresponding six starts. The two distances between disagreements
round the 420-call circle must be **at least 93 sixes in the interval
with $g$ and 85 with $h$**.

The [five-bell calculation](five-bells.md) now excludes this last
case as well. Thus the two strings of 420 must differ at **three
or more places**. The bounds on interval lengths below are independent
of the final SAT calculation.

## Where the relabellings come from

Take even starts. The successors of $abcdefg$ are
$P=caebgdf$ and $B=caebdfg$. Write $\beta$ for the place permutation
taking $abcdefg$ to $abcdfge$. Thus the bob successor is the plain
successor followed by $\beta$. Denote relabelling by multiplication
on the left and place permutation by multiplication on the right.

Cut the two halves just after one disagreement. Write $X,Y$ for
the two intervals of the first half, including the disagreeing calls
as the **last** calls of their intervals. Use the same letters to
denote their lists of starts, with the row after each interval
excluded. Because agreed calls commute with relabelling, the diagram
must be

$$
 r\xrightarrow{X}a\xrightarrow{Y}d=gr
     \xrightarrow{gX}ha\xrightarrow{hY}r.
$$

Here $gX,hY$ refer to the starts. Their last calls are opposite to
the corresponding last calls in $X,Y$. Consequently
$$
               C=hg,\qquad A=g^{-1}h
$$
are 3-cycles. Indeed $Cr=hd$ and $r$ are the two possible successors
at the last call, and $Aa$ differs from $a$ just by rotating its
last three bells. In particular the support of $C$ is the rear
three of $r$. The support of $A$ is the rear three of $a$ and also
of $d$, since $h^{-1}g d=h^{-1}r$ is the alternative to $d$.

The two possibilities for each last call are now distinguished.
If $Aa=a\beta$, $X$ ends with a plain, otherwise with a bob.
If $Ad=d\beta$, $Y$ ends with a bob, otherwise with a plain.
This fixes the row $q$ immediately before $a$ once we choose $a$.

## A small classification

The 840 ordered suffixes $defg$ must occur once each. They fall
into pairs of the form $\{s,gs\}$ from $X$, or $\{s,hs\}$ from $Y$.
Every orbit of $\langle g,h\rangle$ must therefore have even size.
Neither $g$ nor $h$ can be the identity.

There is a further quick exclusion. If $g$ and $h$ both interchange
the same two bells, use the [comparison](../overview/exact-parts.md#two-parts)
between those bells. The change of this comparison is the same
modulo two on both members of each pair. It changes 240 times in
the extent, hence 120 times in the first half. Yet $r$ and $gr$
give opposite results.

Relabel to make $C=(567)$. Try the 2,520 even permutations $g$,
put $h=Cg^{-1}$ and keep the 274 with $g^{-1}h$ a 3-cycle.
Up to further even relabellings commuting with $C$ there are 15 cases.

| Test, in order | Cases |
| --- | ---: |
| Identity map in one interval | 2 |
| Common exchanged pair | 7 |
| Odd orbit on suffixes | 2 |
| Remaining, moving four bells in all | 2 |
| Remaining, moving five bells in all | 2 |

Cutting at the other disagreement changes $(g,h)$ to $(h,g^{-1})$.
Using that freedom and relabelling again, each of the last two lines
reduces to a single case.

| Bells moved | $g$ | $h$ | $A$ |
| --- | --- | --- | --- |
| Four | $(45)(67)$ | $(465)$ | $(476)$ |
| Five | $(35)(46)$ | $(36475)$ | $(347)$ |

In both cases $g$ is an involution. Let $H$ be the suffixes in
$Y$ and $hY$ together. The complement is a union of $g$-pairs.
Hence **$gH=H$**. Once $Y$ is specified the remaining pairs for
$X$ are forced, though their order, starting rotations and which
members belong to the first half are still to be determined.

## The shapes of the orbits

Draw an edge between $s$ and $gs$ at every pair, and another from
$s$ to $hs$ whenever the ends differ. In the latter case remember
the direction but allow the edge to match its two ends either way.
A perfect matching chooses all the pairs. The tail of each directed
edge in the matching is the suffix occurring in $Y$.

| Case | Orbit size | Number of orbits | Matchings per orbit | Maximum contribution to $|Y|$ |
| --- | ---: | ---: | ---: | ---: |
| Four | 4 | 24 | 2 | 1 |
| Four | 12 | 62 | 8 | 4 |
| Five | 20 | 12 | 50 | 8 |
| Five | 60 | 10 | 12,500 | 24 |

To check the numbers, take the first unmatched vertex and try all
its edges to other unmatched vertices. Include parallel edges with
different meanings separately. In the largest orbits, contracting
the $h$-cycles gives respectively a tetrahedron and an icosahedron.
Before contraction these are a truncated tetrahedron and a truncated
icosahedron, the latter the familiar football with pentagons and
hexagons. The [checker](../../python/two_departures.py) verifies the adjacency
lists and the cyclic orders at the vertices.

In the five-bell case this already gives
$|Y|\le12\cdot8+10\cdot24=336$, so $|X|\ge84$.

## Excluding the four-bell case

There are 72 even possibilities for $a$. Permuting the three fixed
letters cyclically reduces this to 24. For each choice, trace $Y$
forwards using either call whenever possible. The search stores a
list of permitted bit patterns for each of the following conditions.

* Each suffix of $Y$ has exactly one selected rotation, the other
  suffixes none. Every orbit takes a matching from the preceding table.
* The suffixes of $q$ and $d$ must be outside $H$. For each $s$ this
  means neither $s$ nor $h^{-1}s$ occurs in $Y$.
* Exactly one of the 72 candidates for $d$ is the finish. For testing
  incoming targets, remove $a$ from the list of starts and insert $d$.
* At each joint the sources of $Y$ and their incoming targets admit a
  matching by plains and bobs. This gives the usual [17 possibilities](../exact-parts/start-symmetry.md#direct-test-of-a-group).
  In the singleton case its one target must be allowed.

Fixing a bit deletes incompatible patterns. An empty list ends the
branch. Force every bit shared by the remaining patterns, repeating
until no further bit is forced. On reaching a possible $d$ by the
required last call, fix the suffix set to precisely those visited.
Also try continuing through that row instead, if possible. Each step
selects a new suffix. These are necessary tests, so exhausting the
tree suffices even though some impossible prefixes can pass.

The [search](../../cpp/two_departures.cpp) visits **19,170,275** prefixes,
of maximum length 108. It tests 134,512 candidate endings.
None survives. This leaves only the five-bell case.

### One formal call

Consider an [open 5,039](../overview/open-extent.md) with one difference between
its two 419-call strings. Close the gap by the unique formal successor
giving rounds. If that is a plain or a bob, the preceding exclusions
apply. If it is $F(abcdefg)=caebfgd$, the halves still disagree in
two positions. Two distinct successors still differ by a rear
3-cycle. The comparison is unchanged by cycling the rear three.
Thus the same classification applies.

After choosing which disagreement precedes $X$, interchange halves
if necessary to put $F$ in the second half. This replaces $(g,h)$ by
$(g^{-1},h^{-1})$ and preserves the number of bells moved and the
order of $g$. The same classification therefore still gives the
displayed representatives with $g$ an involution. The first $X,Y$
use ordinary calls throughout.

In the four-bell search remove the restriction at $q$ and allow
either last call into $d$. At the end of a complete $Y$ try **both**
ordinary predecessors of $a$. At least one must have a suffix
outside $H$, since the last start of $X$ precedes $a$. Here are
the full counts for this relaxation.

| Prefixes | Greatest length | Endings tested | Complete paths | With a free predecessor |
| ---: | ---: | ---: | ---: | ---: |
| 618,298,096 | 183 | 4,981,425 | 1,440 | 0 |

Thus the five-bell restriction holds in this case too. In particular
the two fixed bells have the same places 420 sixes apart. The
[4,392 tests at these endpoints](five-bells.md#what-the-solvers-found)
now exclude this last case as well. The two strings of 419 calls must
differ in at least two places. The lower bounds below use more
information about the last calls and concern the bobs-only round problem.

## Lower bounds on interval lengths in the five-bell case

Interchanging the halves sends $(g,h)$ to $(g,h^{-1})$.
The even relabelling $J=(36)(45)$ restores the original pair.
It takes the new $a,d$ to $Jha,Jgd$ respectively in terms of the
old ones. These maps are fixed-point-free involutions on the 72
possibilities. Hence we can halve either list when we search.
Use the full other list.

For a partial walk in either interval, each orbit has a minimum
number of edges of that type in a matching containing all the
edges used so far. Add these minima. A sum greater than the length
being tested is impossible. The calculation for $X$ uses a table
on subsets of the $g$-edges. For $Y$ the 20-vertex orbits use a
similar table. In a 60-vertex orbit bring one selected directed
edge to a fixed position using a permutation commuting with $g,h$.
Of the 12,500 matchings just 3,500 contain this edge. Test the
remaining edges against these, in order of increasing cost.

For $X$ start at $q$ and work backwards. Forbid the two $g$-edges
incident to the suffixes of $a,ha$. At a possible beginning $r$,
the minimum must equal the length already seen and the suffix of
$gr$ must have the required rear set.

For $Y$ use the two comparisons interchanged by $g$, those on
$35$ and $46$. Let $F$ be the two bits, and let $\phi(s)$ be the
change of these bits at suffix $s$, independent of rotation and
call. We have $\phi(gs)=\phi(s)$. There are 120 flips per comparison
among all 420 possible $g$-pairs, counting once per pair. Removing
the pairs in $H$ leaves the flips in $X$, so
$$
              \bigoplus_{s\in H,\ s<gs}\phi(s)=F(a)\oplus F(gd).
$$
Here addition is bitwise exclusive or. Give each suffix a 64-bit
value. Use the same upper 62 bits on both members of each $g$-pair.
The low two bits are $\phi(s)$ on the lesser member and zero on
the other. For each start in $Y$ take the sum of the values for
$s,hs$. Since $gH=H$, these contributions must sum to the two bits
on the right, with all higher bits zero.

Split the walk. Work back a fixed number of steps from $d$, with
the last call prescribed, forbidding the suffixes of $d,gd$. Store
the sum on this walk plus $F(gd)$ and a code for the row reached.
From $a$ work forward, forbidding the suffixes of $q,gq$. Add
$F(a)$ and the same code for the joining row to the forward sum.
A genuine walk **must** give equal keys. Save every reverse walk,
including duplicates of a key. For an equality reconstruct the walk.
Require the joining rows to agree, the suffix pairs to be disjoint,
the two pairs from $X$ at $q$ and $d$ to be absent, and $gH=H$.
The two excluded pairs are distinct since $|X|\ge84$. Stop with an
error if any match passes. Shorter walks that finish before the split
are tested directly.

**Results.** The $X$ search to 92 visited 28,395,059,793 nodes and
reached depth 70. For $Y$ to 84 split off the final 42 calls. There
are 142,483,725 reverse paths and 8,509,434,012 nonempty prefixes in
the forward search. There was one equality of 64-bit keys. It failed
the reconstruction test. No shorter walk passed either.

## Reproduce

Run with assertions enabled. The final two rows of the orbit
table take only a few seconds to reproduce. The interval tests
are separate from the four-bell exclusion.

~~~sh
c++ -O3 -std=c++20 cpp/two_departures.cpp -o /tmp/erin-four
python3 -B python/two_departures.py --solver /tmp/erin-four
python3 -B python/two_departures.py --input | /tmp/erin-four --open
c++ -O3 -std=c++20 -fopenmp cpp/two_intervals.cpp -o /tmp/erin-interval
python3 -B python/two_departures.py --five-input | OMP_NUM_THREADS=4 /tmp/erin-interval Y 48 24 23
python3 -B python/two_departures.py --five-input | /tmp/erin-interval X 92
python3 -B python/two_departures.py --five-input | OMP_NUM_THREADS=4 /tmp/erin-interval Y 84 42 29
~~~

The 48-six test uses 42,317 reverse paths and 3,354,322 nonempty
forward prefixes. No equality occurs there. The 84-six test requires
about 9 GiB including the saved reverse paths. The two positional bounds
concern a round bobs-only calling. A path closed by an artificial
third kind of call would require a separate check.
