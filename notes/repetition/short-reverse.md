# How long a passage can be repeated backwards in 5,002?

The [417-bob example](reverse-runs.md#a-round-5002-from-a-passage-of-196-calls)
has two disjoint passages of **406 ordinary calls**, one the
reverse of the other. The unrestricted maximum is **between 406
and 409**. Here a call includes a plain. Each passage consists of
complete ordinary sixes. The short group of four changes lies
outside both.

There is a further restriction on any improvement. The relabelling
carrying one passage onto the other backwards must move **four bells
in a single cycle**. With the short group starting at rounds, the
omissions must be one of just **four of the 184 lists**. These are
the same two pairs of lists that occur in the
[separate 2,482 and 2,520](../5002/near-cuts.md#the-2482). The restrictions
allow arbitrary joint counts and arbitrary numbers of bobs.

There is also a test on the starting rows of the sixes. In the
406 example nearly the whole passage comes in pairs of sixes
with the starts related by one fixed interchange of two pairs of
bells. In **any** improvement at least **eight pairs of starts**
would have to be out of step. [How to count these pairs](#opposite-suffixes).

## The two connectors

Take a longest such pair. Ring the words in the order
$$
   s\xrightarrow{W}\beta\xrightarrow{X}q
     \xrightarrow{W^R}r\xrightarrow{Y}s ,
$$
with $\beta$ relabelled to rounds. Choose which passage to call $W$
so that $X$ consists of ordinary sixes and $Y$ contains the unique
short group. Write $L=|W|$, $m=|X|$, $n=|Y|$. Then
$$
                   m+n=834-2L,\qquad n\ge1.
$$
As in the [whole-six argument](reverse-runs.md#bounds-with-arbitrary-starts),
$q=g\bar\beta$ and $r=g\bar s$ for an odd relabelling $g$,
where $\overline{abcdefg}=acbedgf$. The corresponding map on suffixes
is $M_g(defg)=g(edgf)$.

Suppose $L\ge407$. If $m=0$ or $1$, $g$ interchanges three pairs
and $M_g$ fixes 24 suffixes. None can be internal to either passage.
No two can occur consecutively, even at the short group. Its
successors from $abcdefg$ are $bceagdf$ and $bceadfg$. The same
argument as for ordinary sixes applies because $d$ could no longer
be paired with $e$. Including the six omitted suffixes, at most
$$
       6+\left\lceil\frac{m+1}{2}\right\rceil+
       \left\lceil\frac{n+1}{2}\right\rceil\le18
$$
fixed suffixes could be accommodated. Thus $m\ge2$ and, since the
sum is even, $L\le415$. The first and last letters of $X$ must differ,
or both passages could be extended. This also applies to $Y$ when
both letters are ordinary.

## Enumerating the possibilities

Ring $X$ from rounds to get $g$. Ring a possible $Y$ from $r$,
requiring $r=g\bar s$. Relabel each of the
[184 omission lists](../other-designs/near-extent.md) to the actual start of the
short group. Require all $m+n+2$ connector suffixes, including
their ends, and the six omissions to be distinct.

Mark those $m+n+8$ positions on the cycles of $M_g$. Between
successive marks there must be an even number of unmarked
positions, to be paired in order as the two copies of the passage.
A cycle with no mark must have even length and admits either
alternation. This leaves the following counts.

| Length $L$ | After pairing | Of these, $g$ a four-cycle | Distinct path tests for those four-cycles |
| ---: | ---: | ---: | ---: |
| 415 | 18 | 0 | 0 |
| 414 | 57 | 0 | 0 |
| 413 | 16 | 0 | 0 |
| 412 | 54 | 0 | 0 |
| 411 | 121 | 0 | 0 |
| 410 | 162 | 0 | 0 |
| 409 | 352 | 22 | 14 |
| 408 | 456 | 36 | 26 |
| 407 | 1,200 | 45 | 39 |
| **Total** | **2,436** | **103** | **79** |

The [generator](../../cpp/short_reverse.cpp) uses [the same orbit tables](../../cpp/reverse_orbits.hpp)
as the whole-six search. Conjugate the reversing maps of the
connectors, one to the inverse of the other. Fix one conjugator
for $Y$ and run through all for $X$. A table indexed by the
parities of the numbers of marks per orbit keeps every candidate
at that index. Every hit is checked for distinctness and the
exact pairing rule. The [Python checker](../../python/short_reverse.py)
also enumerates lengths 415, 414 and 413 directly, trying each
permitted $r$ and each list of omissions without that table.

## Reconstructing the long path

Apply the [path test](reverse-runs.md) to $W$ from $s$ to rounds.
Its interior must take the forced alternating suffixes plus one
side of each free cycle. Choose one starting rotation per selected
suffix. Require one incoming and one outgoing ordinary step, with
the appropriate exceptions at the ends. Remove separate circuits
and repeat if necessary.

There are **2,333 exclusions** outside the four-cycle column.
In particular all 428 cases at 410 or above fail. Two cases at
413 and 412 can give extra circuits before these are removed.
The four-cycle column is left open. Its omission indices in the
order of `near_extent.short_cases()`, starting at zero, are 143
and 161, and 146 and 176. The last two are the two directions of
Weeks's omissions. This information comes from the connectors
alone. It imposes no pattern of counts on the missing path.

The last column identifies some identical path problems. Keep the
first row of $W$, the forced suffixes and the unordered pairs of
alternating sets. These determine the whole path question since
the last row is rounds and all its steps are ordinary. For the
reverse description choose the odd relabelling $l$ sending
$\bar s$ to rounds, reverse the order of the path, and send
$u$ to $l\bar u$. The new first row is $l\bar\beta$.
Each step remains a step of the same kind, and the suffixes transform
by $M_l$. Take the smaller of these two descriptions. This is a
symmetry of the **path problem** and does not require the connectors
themselves to agree.

## Opposite suffixes

Let $M$ send a possible start $u=abcdefg$ to $g(acbedgf)$, and
use the same letter for its action on suffixes. The reversed path
has just the starts $M(W)$, including its two ends. In the 103
cases $g$ is a four-cycle. Put $h=g^2$. Then $M^2(u)=hu$.
The 840 suffixes fall into 210 sets of four in cyclic order under
$M$. Cross out the six omitted suffixes and the **interiors** of
the two connectors. Keep the endpoints $s,\beta,q,r$.

In each set there remain either two consecutive suffixes or all
four, as can be checked directly for each connector. In the first
case $W$ must use just the first of the two. In the second case
it must use two opposite suffixes $v$ and $hv$. Each admits three
rotations of the front bells. Call this a **mismatch** if the two
starts chosen for $W$ are $u,u'$ with $u'\ne hu$. Count once per
pair, including the ends of $W$ in this test. The sets with just
two suffixes left cost nothing.

### Why few mismatches are easy to test

For each four-bell joint $j$ count the selected starts in $W$
whose ordinary step goes to $j$, minus the selected starts there.
Leave out the outgoing step of $\beta$ and the incoming step of
$s$. Each count must be zero. Now subtract the same count at $hj$,
keeping one difference per pair. This gives 420 equations. Two
matched starts $u,hu$ away from the ends contribute **nothing**
to any difference. The incoming names correspond by $h$, and so
do the outgoing ones.

Keep the cases with just one start, the endpoint cases and the
mismatches. For each try the actual starting rows. A mismatch
contributes at most four signed units, and a case costing nothing
at most two. To enumerate possibilities, choose any nonzero
difference and supply some unused option of the opposite sign.
Branch on the first such option, excluding earlier ones in the
remaining branches. If all differences vanish, include any still
required group. Once all requirements are met, any additional
options must themselves sum to zero. Enumerate these supplements
separately from their least member. The least cost of a nonempty
supplement is at least four in all the tests, so at most one can
be needed at a limit of seven.

At each remaining free set of four, choosing any matched pair for
$W$ fills **all four** suffixes of $W$ and $M(W)$ together. There
are three possibilities, determined by a single starting rotation.
The four starts are $u,Mu,M^2u,M^3u$. They are independent of
which opposite pair belongs to $W$.

### Put the two paths together

The action on joints takes $abcd$ to $g(badc)$ and exchanges
sources and destinations. At each joint there are three of each.
Number a source and its forbidden destination alike. A legal choice
of occupied slots has equal numbers on each side, and two occupied
singletons must have different numbers. These are 17 masks out of
64. For the union of the paths leave out the incoming ends $s,q$
and outgoing ends $\beta,r$. Test all four images of each joint,
since the exceptional choices can make them different.

This test permits joining the two paths incorrectly. To finish,
reconstruct all possible local matches on the actual rows.
Starting with both heads, follow every arc in any such match.
Any unreachable starts force a separate circuit. Where all starts
are reachable, follow the first path from $s$, consuming the paired
start under $M$ at each step. Require the corresponding reversed
step, the prescribed ends and no repeated start. Ring each success
from rounds using place notation.

| Mismatched pairs | Choices satisfying the 420 differences | Choices after placing all starts |
| ---: | ---: | ---: |
| 0 | 102 | 64 |
| 1 | 0 | 0 |
| 2 | 76 | 0 |
| 3 | 3,102 | 128 |
| 4 | 101,565 | 768 |
| 5 | 14,280 | 0 |
| 6 | 366,836 | 64 |
| 7 | 3,377,281 | 1,536 |
| **Total** | **3,863,242** | **2,560** |

This counts all 103 connectors separately. All 2,560 successes
in the second column of results belong to the same connector
at length 407, list 161, with $g=$ `1374526`, $X=$ `PBPPBBPPB`,
$Y=$ `bBBPPBBBBPP` and $r=$ `3456712`. The lower-case letter
uses the short group. **All 2,560 leave unreachable starts.**
An earlier calculation using the 79 distinct path tests gives
identical matching inputs and answers for each retained case.

As a positive control use the length 406 connector of the
[417-bob example](reverse-runs.md). Two settings with no mismatches
give seven true callings in all, one with 417 bobs and two each
with 423, 429 and 435. No further calling occurs for that connector
through seven mismatches. This control is excluded from the table.

## Reproduction

Compile with assertions and use Python 3.10+ with
`python-sat==1.9.dev27` for the path tests. The first command with
`--solve` suffices for the upper bound. The next checks all 2,333
exclusions. The last command only enumerates and writes the candidates.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/short_reverse.cpp -o /tmp/erin-short
python3 -B python/short_reverse.py /tmp/erin-short --minimum 410 --solve
python3 -B python/short_reverse.py /tmp/erin-short --minimum 407 --except-four-cycles --solve
python3 -B python/short_reverse.py /tmp/erin-short --minimum 407 --save /tmp/erin-short.txt
~~~

For the remaining search omit `--except-four-cycles` and use
`--reversals` to share the equivalent tests. The positive check
rings the 406 example through all 5,002 changes and tests its
assignment against the path clauses.

For the opposite-suffix test use the saved list from the last
command. [The driver](../../python/reverse_pairs.py) checks the orbits, generates
the equations and rings the answers. [The enumerator](../../cpp/reverse_pairs.cpp)
includes [the ordinary table search](../../cpp/start_symmetry.cpp) unchanged.
The limit of seven is the default. No SAT solver is needed for this
part. Use `--select -1 1279 --limit 3` for a shorter check.

~~~sh
g++ -std=c++20 -O3 -march=native -DERIN_PROBES=38 cpp/reverse_pairs.cpp -o /tmp/erin-pairs
python3 -B python/reverse_pairs.py /tmp/erin-pairs /tmp/erin-short.txt --jobs 2
~~~
