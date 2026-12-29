# Four 1,260s from 42 calls

There are exactly **two ways**, up to relabelling, to use every row
of Erin Triples in four round blocks of 1,260 **if every block has
a calling of period at most 42**. This is the smallest possible bound
on the longest of the four periods. All four periods equal 42.

We allow four different words, four different part ends, and any
starting rows. In both answers the same word works for all four
blocks, twice forwards and twice backwards. The blocks have a common
group of five part ends, fixing two bells. All four nonidentity
elements occur, one at the end of the first part of each block.

These are four separate round blocks. The result leaves the question
of [one round block of 5,040](../../README.md#where-the-non-existence-argument-stands)
open.

## The two callings

Use `P` for `3.1.3.1.3.7` and `B` for `3.1.3.1.3.5`. Each line
is a word of 42 calls, or 252 changes.

~~~text
D    PPBBPPBPPBPPBPPPBPBBBPPPBBPBPPBBPBBBPBBBPB
E    BBBBPBPBPBBBBPBPBPBBPPBPBBBBPPPPBPBBPPBPBP
~~~

Pick **one** of the two plans. For each row of its table ring
the word **five times**. For a backwards entry read the letters from
right to left, retaining the usual changes within each six.
The second column gives a check after just one repetition. The fifth
repetition always comes back to the starting row.

| D, 105 bobs per block | After 252 | Word | Power of $(24765)$ |
| --- | --- | --- | ---: |
| `3167524` | `3156247` | Forwards | 1 |
| `1234567` | `1532674` | Backwards | 4 |
| `1346572` | `1354726` | Forwards | 3 |
| `3216754` | `3712546` | Backwards | 2 |

| E, 120 bobs per block | After 252 | Word | Power of $(17246)$ |
| --- | --- | --- | ---: |
| `1234567` | `7436512` | Forwards | 1 |
| `1432576` | `6237514` | Forwards | 4 |
| `2375461` | `1365724` | Backwards | 3 |
| `6315427` | `7325164` | Backwards | 2 |

The powers show how the bells change labels throughout the next
part. In total D has 420 bobs and E has 480.

In E, change [just three bobs to plains](two-periods.md#joining-three-quarters)
to join any three quarters into a 3,780. Changing all five sets of
three bobs restores the five-part symmetry in that longer block.

## A join that drops exactly 38 rows

Use the first two quarters of D. Write `W` for the first 203 calls
of `DDDDD`. Equivalently drop its last seven letters `BPBBBPB`.
From rounds ring

~~~text
pBBPB     W     PPB     reverse(W)
~~~

Only the first letter is special. Lower-case `p` is `3.1.3.7`.
This puts the short group at the beginning as in the
[near-extent test](../other-designs/near-extent.md). Here are the endpoints.

| Passage | Begins | Ends | Changes |
| --- | --- | --- | ---: |
| `pBBPB` | `1234567` | `3167524` | 28 |
| `W` | `3167524` | `7412365` | 1,218 |
| `PPB` | `7412365` | `5361742` | 18 |
| `reverse(W)` | `5361742` | `1234567` | 1,218 |

This gives **one true round block of 2,482 with 204 bobs**. The two
long passages follow the original quarters exactly. Leave the other
two quarters alone. We now have **5,002 in three blocks with 414 bobs**.
Six whole groups are gone, with starting suffixes

~~~text
1726  2467  3126  4265  5326  7546
~~~

The short group drops `3124567` and `1325476` as well. Those are
precisely the [38 rows omitted by Richard Weeks](../overview/weeks-5002.md).
Every surviving six keeps its starting row. The joint counts differ
from Weeks's. [Even changing every start and call](../5002/near-cuts.md) at
these omissions and counts cannot bring the number of blocks below
three. The [393-bob calling](../../pdf/5002-393.pdf) uses Weeks's counts and
does close in one block.

## Why the only periods to check are 30, 35 and 42

There are 210 sixes in a quarter. Normalize the starts to be even
as in the [exact parts argument](../overview/exact-parts.md#the-common-idea).
If the least cyclic period is $m$, the $m$ calls give a relabelling
$g$ of **order exactly $210/m$**. Returning earlier would repeat
the initial six. The possible orders in $A_7$ are 1 through 7.
Thus $m\le42$ leaves just

| $m$ | Order | Cycle type |
| ---: | ---: | --- |
| 30 | 7 | 7 |
| 35 | 6 | 3, 2, 2 |
| 42 | 5 | 5 |

Write $H=\langle g\rangle$. The suffixes used by a quarter are a union
of $m$ full $H$-orbits. A shorter orbit would repeat a six. Each suffix
$defg$ names the six containing the even rows with these last four
bells. An odd relabelling is always combined with [reading the sixes
backwards](../exact-parts/start-symmetry.md), replacing $defg$ with $edgf$ before
relabelling. This gives an action of $S_7$ preserving truth and disjointness.

## First look for two disjoint quarters

[The C++ search](../../cpp/quarter_search.cpp) works with two **ordered** blocks
A and B. We may choose the order of the pair. Only one direction for
each pair of orders is needed.

1. Rotate A to the lexicographically first calling with `B` before
   `P`. Also use the smaller of the two directions. Relabel to start
   at rounds. Generate every primitive word of length $m$ in this
   convention. Discard any prefix repeating a suffix. At the end check
   the order of the part end and distinctness of the $m$ full orbits.
   There is **no restriction on the number of bobs in A**.
2. Conjugate the part-end subgroup of A to a standard $H_A$ for its
   order. Fix the subgroup $H_B$ of B in standard position and leave
   its first row and calling free. To place A it suffices to try one
   representative $v$ per double coset
   $N_{S_7}(H_B)\backslash S_7/H_A$. Multiplication on the right by
   $H_A$ keeps the first set of suffixes. On the left, the normalizer
   preserves the family of all possible second blocks. We set aside
   equal subgroups of orders five or seven, and pairs of order six
   sharing the same subgroup of order three.
3. Remove every suffix orbit for B which is short or which meets A.
   At each remaining orbit take a representative suffix. Each of its
   three even starting rows has two possible successors and two
   possible predecessors. If no choice offers at least one of each
   among remaining orbits, delete the orbit and repeat.
4. If enough orbits remain, try the least orbit that B might use,
   in a fixed ordering. Try all three rows at its representative.
   Rotating the block and acting by $H_B$ permit this normalization.
   Follow either call, visiting distinct orbits above the chosen
   minimum. After $m_B$ calls the row must be the initial one
   relabelled by a generator of $H_B$. Try **all** those generators.

For completeness, the word recursion in step 1 maintains the length
$p$ of the current primitive prefix repeated as far as it will go.
Start with `B` and $p=1$. The next letter must be at least the letter
$p$ places earlier. Equality continues the repetition. A strict
increase resets $p$ to the new length. Indeed a smaller letter gives
a smaller rotation starting $p$ places later. A strict increase gives
a word strictly smaller than each proper nonempty suffix, since a
comparison that was tied so far now ends in the increase. This proves
the recursion by induction. Retain only a strict increase in the last
position, then test the reverse rotations. The one-letter constant
words have already been excluded by the period argument.

| Period | True words up to rotation | Also up to reversal |
| ---: | ---: | ---: |
| 30 | 127,019 | 63,525 |
| 35 | 398,689 | 199,434 |
| 42 | 97,922,383 | 48,962,210 |

The next table excludes the subgroups set aside in step 2. Each
placement is tried for each word in the last column above. The
last column below counts search records, with no assertion that
they are inequivalent.

| Orders A, B | Placements per A | Enough untouched orbits | Enough after deletions | Disjoint pairs |
| --- | ---: | ---: | ---: | ---: |
| 7, 7 | 17 | 4,175 | 407 | 0 |
| 7, 6 | 15 | 12,053 | 330 | 0 |
| 7, 5 | 18 | 359,224 | 12,271 | 0 |
| 6, 6 | 18 | 123,761 | 5,489 | 0 |
| 6, 5 | 22 | 1,395,905 | 43,246 | 0 |
| 5, 5 | 25 | 423,618,800 | 8,057,764 | 6,678 |

If one quarter has order six, every other one must have order six
and share the same 3-cycle subgroup. But all 24 suffixes on the four
bells fixed by that subgroup are unusable by **every** quarter. If
one quarter has order seven, all four must share its subgroup of
order seven. This is checked below.

## Can the 6,678 pairs be completed?

Only order five remains for the last two quarters. For each disjoint
pair the [Python checker](../../python/four_quarters.py) reconstructs both sets
of 210 suffixes. For each of the 126 subgroups of order five in
$A_7$, retain just its orbits contained in the 420 remaining suffixes.
A group needs at least 42 orbits. Two groups, possibly the same,
must account between them for **all** the remaining suffixes.

| Groups with at least 42 orbits | Pairs | Also passing the union test |
| ---: | ---: | ---: |
| 0 | 944 | 0 |
| 1 | 2,040 | 0 |
| 2 | 3,694 | 2,188 |

Apply the local predecessor and successor deletions of step 3 to
each surviving group. In every case **both** fall below 42 orbits.
Thus no two quarters with different subgroups can occur together
in a complete answer.

## When the four subgroups coincide

Now the complete set of starts and the calls are invariant under
the common group. [Direct enumeration](../exact-parts/start-symmetry.md#direct-test-of-a-group)
of invariant starts allows a short final check. For an orbit of
complete Q-sets choose either matching throughout the orbit.
All the other joints already have a unique matching. A partial
choice closing a block of the wrong length or creating an open
path with at least 210 arcs can be discarded.

| Fixed group | Start sets | Invariant choices including calls | Four blocks of 1,260 |
| --- | ---: | ---: | ---: |
| Order seven | 36 | 50 | 0 |
| Order five | 793 | 527,113 | 6 |

For the fixed order-five subgroup the normalizer gives four images
of D and two of E. The [checker](../../python/quarter_common.py) verifies this
even using just the even relabellings. These exhaust the six answers.
The subgroup on each block is determined by rotation by 42 places.
There are therefore $126\cdot6=756$ settings with labelled bells.
In particular the classification does not assume the list of known
patterns of joint counts.

## Reproduce

The first command checks the examples. The next three suffice for
the lower bound of 42. The final three complete the classification.
The full word search is the slowest step. No precomputed list of covers or SAT solver is used.

~~~sh
python3 -B python/four_quarters.py --show
g++ -std=c++20 -O3 cpp/quarter_search.cpp -o /tmp/erin-quarters
g++ -std=c++20 -O3 cpp/start_symmetry.cpp -o /tmp/erin-starts
/tmp/erin-quarters && python3 -B python/quarter_common.py /tmp/erin-starts --seven-only
/tmp/erin-quarters --full > /tmp/erin-pairs
python3 -B python/four_quarters.py --pairs /tmp/erin-pairs
python3 -B python/quarter_common.py /tmp/erin-starts
~~~
