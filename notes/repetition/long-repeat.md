# How long can the halves match exactly?

Compare calls 420 places apart in the 840-call circle of a hypothetical
bobs-only peal of Erin Triples. A comparison at the last call continues
at the first. If there is a matching stretch, the corresponding sixes
are relabellings of each other, with the same relabelling throughout.

**Theorem by finite computation.** There cannot be more than **394
successive matches**. Equivalently, no interval of 25 consecutive
positions on the 420-call circle can contain all the disagreements.
There is no restriction on which or how many calls disagree within
the interval. The proof does not assume any of the known count patterns.

For a [complete open extent](../overview/open-extent.md) with a failed finish,
mark the missing call by $F$ and count it as a disagreement. Here
there can be at most **401 successive matches** by the same method.
The [record on the known patterns](repeat-distance.md) is 308.

## The two short words

Let $W$ be a longest matching stretch and $t=420-|W|$. Exact
repetition in a peal is already [excluded](../overview/exact-parts.md#two-parts).
In an open extent the position of $F$ always breaks a repeat.
Cut the circle as follows, with $r$ rounds after an even relabelling.

$$
 r\xrightarrow{U}s\xrightarrow{W}a
   \xrightarrow{V}gs\xrightarrow{W}r,\qquad a=g^{-1}r.
$$

Here $U,V$ are two words of length $t$. Their first letters differ
and their last letters differ by maximality of $W$. None of the
intermediate calls is prescribed. The relabelling $g$ that takes
$s$ to the end of $V$ takes $a$ to $r$ because it commutes with
every call. Exchange halves if necessary, taking the word beginning
with a plain first in a round extent. In the open case put the
exceptional $F$ in the first word. It acts by $abcdefg\mapsto
caebfgd$ as in the [endpoint test](../overview/open-extent.md). Only $U$ or
$V$ can contain $F$.

Count the ordered suffixes of **starting rows** before the calls
of an interval, so the row reached by its last call belongs to
the next interval. The $2t$ suffixes in $U,V$ must be distinct.
Every other suffix must belong to a pair $\{z,gz\}$ from the two
occurrences of $W$.

If $g$ has odd order, all its orbits have odd size at most seven,
including any fixed points. A matching of consecutive positions
on such an orbit covers at most six sevenths of it. Hence
$2|W|\le720$. This settles all odd orders for the lengths here.
An even permutation of seven letters of even order has one of
the following three cycle types.

| Nontrivial cycles | Relabellings | Suffix orbit lengths |
| --- | ---: | --- |
| $2,2$ | 105 | 2 |
| $2,4$ | 630 | 4 |
| $2,2,3$ | 210 | 2 or 6 |

## Two tests while choosing the short words

**Matching suffixes.** Mark deletions in each $g$-orbit as we
choose the two short paths. The remaining suffixes must be covered
by adjacent pairs. Each odd interval between deletions requires
at least one more deletion. If their number exceeds the number
of short positions left, stop this branch. An untouched orbit
is even and requires no deletion. On completing both short paths,
check that the pairs of suffixes for the first and last starts of
the two $W$ intervals can occur in the same matching. For the
first starts take $s,gs$. For the last try both ordinary
predecessors of $a$, paired with their images under $g$.

**Comparisons.** For each even cycle of $g$ of length $2d$ take
its $d$ pairs of opposite bells. Count the [comparison
flips](../overview/exact-parts.md#two-parts) of these pairs, with multiplicity.
The counter also works on $F$ because its difference from the
ordinary calls just rotates the last three places. Each pair flips
240 times in the extent. The $W$ stretches have identical totals
since $g$ permutes the pairs.

The path $UW$ takes rounds to $g^{-1}$ applied to rounds.
Choose a direction for each opposite pair. In going round the
cycle the directed pairs come back reversed after $d$ steps,
so the action of $g$ reverses an odd number of directions. The
sum of the comparison bits is changed modulo two. Thus the flip
total on $UW$ is odd. If the two short words contribute $u,v$
and each long word contributes $w$, then
$$
         u-v=2(u+w)-240d\equiv2\pmod4.
$$
Apply this test to **both** even cycles independently.

[long_repeat.cpp](../../cpp/long_repeat.cpp) enumerates the paths from the
specified rows. In the gap case the search exchanges halves
internally so that the path with one $F$ comes second, then exchanges
them back and relabels for output.

## What a matching must contribute

Let $D$ be the set of deleted suffixes. There is just one way to
pair the remaining suffixes on a touched orbit. After each deletion
start at the first available position and take alternate positions
for the first $W$. On an untouched orbit the suffix set of $W$
is either the even or the odd positions. Keep the option containing
the suffix of $s$ on its orbit.

Use a vector of [additive counters](../exact-parts/additive-counters.md) on rows.
Take all 21 ordinary comparisons, the integer counter $C_*$, and
the 70 indicator functions of the cyclic orders of the last three
bells. Each has a well-defined increment on a suffix. Start with
one choice for each unprescribed orbit. The difference of the
total increments between its two options is a column. If the
required change from $s$ to $a$, less the current sum of increments,
is outside the span of these columns modulo two or three, $W$
cannot exist.

For example, the first round cases remaining are these two at
$t=19$. The same ordinary comparison with one pair of bells,
added to $C_*$, suffices for each row with its indicated pair.

| $g$ as image of rounds | $U$ | $V$ | Pair |
| --- | --- | --- | --- |
| `5743261` | `PBPBBPBPPPBBPBPBBPP` | `BBPPPPPBPBBBPPPPPBB` | 16 |
| `5764231` | `PPBBPBPBBPPPBPBBPBP` | `BBPPPPPBBBPBPPPPPBB` | 13 |

The combined increment is the same modulo two on the two choices
at every untouched orbit still free. Its total is wrong at the
specified ends.

## Testing existence of the path

Use one bit per even row for membership among the starts of $W$.
For each suffix $z$ take the six possible starts on $z$ and
$g^{-1}z$. Require exactly one if $z$ is outside $D$, none otherwise.
Require $s$ selected. Use additional bits for the plain and bob
arcs. Each selected start has one outgoing arc. Each has one
incoming arc except $s$ which has none. The unselected $a$ must
have one incoming arc. All other unselected starts have neither.

Exclude whole internal circuits of seven plains or five bobs. The
test allows other disjoint circuits, so failure suffices for
exclusion. No additional assumption about the rest of the extent
is used.

## Results

The table includes every length with candidates after the first
two tests, through 25 in the round case and 18 in the open case.
The last three columns give the numbers excluded at each step.

| Finish | $t$ | Short pairs | Modulo two | Modulo three | Path test |
| --- | ---: | ---: | ---: | ---: | ---: |
| Round | 19 | 2 | 2 | 0 | 0 |
| Round | 22 | 2 | 2 | 0 | 0 |
| Round | 23 | 13 | 2 | 11 | 0 |
| Round | 24 | 36 | 5 | 25 | 6 |
| Round | 25 | 56 | 6 | 40 | 10 |
| Open | 12 | 4 | 0 | 4 | 0 |
| Open | 16 | 2 | 0 | 2 | 0 |
| Open | 17 | 5 | 0 | 4 | 1 |
| Open | 18 | 6 | 0 | 6 | 0 |

## Verification

Use a C++20 compiler and Python 3.10 or later, with assertions
enabled and `python-sat==1.9.dev27`. No census data is required.

~~~sh
g++ -O3 -march=native -std=c++20 cpp/long_repeat.cpp -o /tmp/erin-long
/tmp/erin-long 1 25 0 0 945 >/tmp/erin-long-round
/tmp/erin-long 1 18 1 0 945 >/tmp/erin-long-gap
python3 -B python/long_repeat.py 25 /tmp/erin-long-round
python3 -B python/long_repeat.py 18 /tmp/erin-long-gap --gap
~~~

The C++ arguments are the first and last lengths inclusive, the
gap flag and a half-open interval of relabelling indices. For
separate runs pass all the corresponding output files to the
[Python verifier](../../python/long_repeat.py). It checks coverage of the
ranges and regenerates each remaining case from the two words.
