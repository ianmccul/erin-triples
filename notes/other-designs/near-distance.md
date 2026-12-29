# How far from Weeks or from a full cover?

At each of the 840 joints put a bit for the parity of the number of
times we use it. Distance means the number of bits that differ. It
can be much smaller than the number of starts or calls that differ.
For 5,002 rotate to put the short group first and relabel its first row
to rounds. Its incoming joint is `1234` and its outgoing joint is `2351`.

The [comparison of all 16,836 pairs of lists](../missing-rows/first-four.md) gives
bounds without prescribing the parities of either example. It uses
the same search with the two sheets of tallies as input.

The [extension to all 156 short tables](short-distance.md) also
applies when the starting example consists of several blocks.

## Changing the 5,002

**Any improvement on 393 bobs needs at least 54 changes of parity
from Weeks**, even with a free choice of the omitted rows. The same
holds compared with Weeks read backwards, by reversing the proposed
improvement. Since the number of bobs is divisible by three, the
first target is 390.

Use every one of the [184 possible lists](near-extent.md#the-possible-lists)
of omitted sixes. Through distance 52 there are 27,708,187 candidates
consisting of a list and a parity vector satisfying the linear
equations. All 184 lists occur. Testing the integer counts leaves
exactly one answer, Weeks's original list and original counts. This
allows other starts and calls. The [fixed-count proof](../overview/weeks-5002.md#precisely-what-is-minimal)
gives the sharp minimum 393 there. Distance is even since the sum of
the counts is 834 on each side.

The search is independent of the census of full covers. When the list
is unchanged the equations for a difference are homogeneous. There are
11,876,473 nonzero vectors through weight 52 in that case. Of these
824,404 have weight at most 46, agreeing with the
[separate calculation](../starts/joint-parity.md) by orbits.

| Distance from Weeks | Candidate list and parity combinations | Feasible joint counts |
| --- | ---: | ---: |
| 0 through 46 | 2,063,074 | 1 |
| 48 | 6,216,850 | 0 |
| 50 | 5,044,253 | 0 |
| 52 | 14,384,010 | 0 |

## Comparing with an arbitrary full cover

At each length we can calculate the exact distance between two
*systems of parity equations*, before asking for actual covers.
Fix **any** solution of the full equations. Its distances from all
solutions of a shorter system have the same distribution, whichever
full solution is used. Indeed adding the difference of two full
solutions permutes the solutions of the shorter system.

The last column gives the number of vectors at the minimum distance
from a fixed full vector at a fixed list. Each list on the same orbit
has the same answer.

| Length | Representative list | Minimum | Number |
| ---: | --- | ---: | ---: |
| 5,010 | `1234 2134 5634 6734 7534` | 31 | 12 |
| 5,010 | `1234 2134 5643 6743 7543` | 33 | 3 |
| 5,010 | `1234 2534 5634 6734 7134` | 5 | 1 |
| 5,010 | `1234 2534 5734 6134 7634` | 25 | 2 |
| 5,004 | `1234 2536 4623 5137 6753 7413` | 36 | 8 |
| 5,004 | `1234 2537 4723 5136 6413 7653` | 6 | 1 |

For 5,002 use $t,u,v,k,\pi$ and the signs in the
[description of the 184 lists](near-extent.md#the-possible-lists).
Let $\epsilon$ be the sign at 2 multiplied by the sign of the order
$tuvk$ compared with `4567`. Compare the sign at 1 with that at 2.

| $\pi(1),\pi(3),\pi(k)$ | Signs | $\epsilon$ | Lists | Minimum | Number |
| --- | --- | --- | ---: | ---: | ---: |
| $3,1,u$ | Opposite | $+$ | 24 | 34 | 2 |
| $3,1,u$ | Opposite | $-$ | 22 | 32 | 1 |
| $3,1,u$ | Same | $+$ | 24 | 36 | 2 |
| $3,1,u$ | Same | $-$ | 22 | 34 | 2 |
| $3,u,1$ | Opposite | $+$ | 24 | 32 | 22 |
| $3,u,1$ | Opposite | $-$ | 22 | 26 | 1 |
| $u,1,3$ | Opposite | $+$ | 24 | 38 | 4 |
| $u,1,3$ | Opposite | $-$ | 22 | 6 | 1 |

Thus any 5,002 must differ from every full cover in at least 26
parities unless its omissions belong to the last 22 lists. For
these 22 lists, there is a unique way to change just six parities,
then a gap up to 20. Only eight of the 22 lists allow a
[balanced completion with unchanged ordinary starts](../5002/near-completion.md#at-5002).

### How to see the 22 by hand

At a missing suffix $s=defg$ one outgoing corner is short of a
choice, and one incoming corner too. For the outgoing corner the
rear triple is $[dfg]$ in cyclic order. For the incoming corner it is
$[efg]$. The six outgoing triples are distinct and occur again as
the incoming triples. Each of the two sets of deficient corners
therefore needs at least six bits changed. Each changed joint
supplies one corner of each sort.

At distance six the outgoing corner of $s$ must be paired with the
unique missing suffix $s'$ whose incoming triple is $[dfg]$. For a
start $abcdefg$ the outgoing joint is $caeb$, so $b$ must be the
first letter of $s'$. If $b=e$ the test fails. Otherwise the even
order fixes $a,c$ too. This determines one entry and one exit for
each of the missing suffixes. They need not be the same rotation.
Their colour differences on the front cubes must cancel the effect
of `123` in and `312` out at the short group.

Use $t,u,v,k=4,5,6,7$ for this check. If the renaming is odd, exchange
the last two places as well to restore evenness. This reverses all
the tail signs and leaves both joint names unaffected apart from the
renaming. The correction for the short group depends only on its
front cube and the two colours. This explains the use of $\epsilon$.

* With $3,1,u$ the two arrows at 1 and 3 give $b=e$.
* With $3,u,1$ and positive sign there is just one mismatch, `132`
  in and `321` out, in the wrong front cube.
* With $3,u,1$ and negative sign or $u,1,3$ and positive sign,
  the six mismatches are in six different front cubes.
* With $u,1,3$ and negative sign the test works. Here is the whole
  calculation. The one mismatch is at `5764`.

| Suffix | Entry | Exit | Outgoing name | Next suffix |
| --- | --- | --- | --- | --- |
| `1524` | `736` | `736` | `6753` | `3124` |
| `3124` | `675` | `675` | `5617` | `7324` |
| `7324` | `561` | `561` | `1536` | `6247` |
| `6247` | `153` | `153` | `3125` | `5764` |
| `5764` | `312` | `123` | `3172` | `2645` |
| `2645` | `317` | `317` | `7361` | `1524` |

The five agreements and one cancellation account for the six changes
of parity. The table is a calculation with joint names. It is not a
calling. In particular a whole six cannot use one front rotation
on entry and a different one to calculate its exit.

## Testing the full examples

Take as references all 8,301 labelled full parities, the 7,002 extra
parities obtained by an odd relabelling without reversal, and the
all-ones vector. The extra references need only solve the full binary
equations. We make no assumption that they support covers.

Through distance six there are 13 masks up to the normalizations above,
one each for a list at 5,010 and at 5,004, and eleven for 5,002 up to
reversal. Test all $13\cdot15{,}304=198{,}952$ cases. Only ordinary
references give any answers. In every answer the shorter counts are
obtained by subtracting one at each of the five or six indicated
joints, leaving the others unchanged.

| Length | Matches before normalization | Distinct lists with counts |
| ---: | ---: | ---: |
| 5,010 | 757 | 157 |
| 5,004 | 70 | 48 |
| 5,002 | 78 | 156 |

The second column counts matches on representative lists. In the
last column, identify even relabellings of a whole-six example and
restore both directions for each example with a short group.
This recovers exactly the [361 combinations](../../data/near-counts.txt) of
the [mixture test](near-mixtures.md#from-counts-to-blocks).
All starts and calls at these counts have been checked there.
Only Weeks in the two directions admits one round block.

**The same answers through distance 36.** Extending the test gives
72,375 differences, or 1,107,627,000 tests after multiplying by the
15,304 references. The only matches are exactly the ones in the
table. Thus a 5,002 with fewer than 393 bobs would have to differ
in **at least 38 parities from every reference**. For a single block
at 5,004 the bound is also 38. At 5,010 the corresponding bound is 37
since the distance is odd. These comparisons cover all labellings.
Reversal maps the reference set into itself and preserves distance.

## Enumeration

The [770 binary equations](near-parity.md#why-only-140483-tests-are-needed)
constrain 840 bits. Their matrix is unchanged with omissions.
Take the difference of the right hand sides and solve once by
elimination to obtain one particular difference $y$. To enumerate
all possibilities of low weight, group the 840 names by their
35 underlying sets of four letters.

1. On each set there are 16 corner equations of rank 14 on 24 bits.
   Translate the 1,024 solutions of the homogeneous equations by the
   local part of $y$. The local solution set can include zero or
   require a nonzero entry. If it includes zero every nonzero choice
   costs at least four bits.
2. The colour equations are sums over the four sets meeting a
   three-letter face. Each set contributes six bits on each of its
   four faces, as in the [balance calculation](../starts/balances.md).
   The checker verifies that these are exactly the original colour
   equations. The target on each face is the total contributed by $y$.
3. Choose a support containing every compulsory set. Bound its size
   by the minimum costs in step 1. A face with a nonzero target needs
   a neighbouring set. At a face with just one set present, the
   contribution is already specified. Sum the minimum costs per set
   under these extra requirements and discard a support if that is
   too expensive.
4. Visit the sets in the support in any order. At the last set
   incident with a face the residual contribution is compulsory.
   Enumerate every nonzero local word respecting all such requirements
   and the remaining weight budget. Each possible vector occurs once,
   on its own support.
5. For the integer test add each difference to the reference modulo
   two. Use [the modified front cube domains](../../cpp/near_domains.hpp) to
   impose the ordinary integer and singleton constraints. After any
   success repeat the search excluding its entire vector of counts.
   A second success would stop the program. Different choices of
   starts at the same counts are handled separately.

## Reproduction

Use Python 3.10 or later and C++20 with assertions enabled.
The first two searches use only the supplied files. For `full` set
`data` to the [pinned input](../block-parity/local-sign.md#reproduce). The
`--range FIRST LAST` option runs an inclusive subset of the cases.
Use 0 to 97 for the full comparisons and 98 to 281 for Weeks.

~~~sh
g++ -O3 -std=c++20 -march=native cpp/near_distance.cpp -o /tmp/erin-distance
python3 -B python/near_distance.py /tmp/erin-distance minima
python3 -B python/near_distance.py /tmp/erin-distance weeks --radius 52
python3 -B python/near_distance.py /tmp/erin-distance full --data "$data" --radius 36
~~~
