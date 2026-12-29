# How close can the calling come to its reverse?

**Every true round block of bobs-only Erin Triples from 5,000 to
5,040 changes needs at least two mismatched pairs of calls under
reflection.** This includes unknown callings. If there are just two
mismatched pairs, there must be two bells which follow each other's
paths backwards throughout the ringing.

Compare calls at equal distances from a centre, going round the
circle in opposite directions. A centre may be a call or the middle
of a six. There are two centres half a circle apart. Count each
mismatched pair once. A call at a centre makes no contribution. At
5,002 the short group must reflect onto itself, so the comparison is
unambiguous. Write the call following the short group first, and
compare the resulting 834 letters with their reverse. In this case
the number of mismatched pairs has the same parity as the number
of bobs. Thus the [393-bob calling](../overview/weeks-5002.md) and any other
5,002 with an odd number of bobs need **at least three**.

The argument also applies to a complete [open extent](../overview/open-extent.md).
Put the formal closing call `F` in the blank. In particular, comparing
the 839 ordinary calls in order with their reverse leaves at least
two mismatched pairs. Here the blank is at a centre.

For examples, the closest matches at known counts and bounds on
two disjoint passages, see [ringing backwards](reverse-runs.md).

## The two relabellings at a changed call

Use even starts. The [length calculation](../other-designs/near-extent.md) leaves
only 5,002, 5,004, 5,010 and 5,040. A group comprises the five
internal changes `3.1.3.1.3`, or just `3.1.3` in the one short group,
and a call. When comparing opposite directions associate a group
with its **internal changes**. The calls then lie between groups.

The internal changes are palindromic. They take `abcdefg` to
`acbedgf` in an ordinary group or `cbaedgf` in the short one.
In both cases reading the group backwards takes the ordered suffix
$s=defg$ to
$$
                         \bar s=edgf.
$$
At any group there is a unique relabelling $g$ carrying its rows to
the corresponding rows in reverse order. Thus its partner has suffix
$g\bar s$. The relabelling stays the same on crossing matching calls.
On crossing a mismatched pair it changes by a **3-cycle**. Indeed the
two calls differ just by a rotation of the last three places, so the
change of relabelling rotates the three bells there. This works also
for `F`, whose place permutation interchanges places 12, 34 and 57.

At a centre the relabelling interchanges three disjoint pairs of
bells. For a group this follows from either of the two internal
permutations above. For a call it follows from its three swaps.
Starting at either centre, keep track of the relabellings along
one arm of the reflection. The other arm uses their inverses.

## Why one mismatch is impossible

A relabelling $A$ at a centre fixes 24 suffixes under $s\mapsto
A\bar s$. Choose two of its three pairs in order and orient each
pair. If all calls match, these 24 groups would have to lie at
centres or be omitted altogether. There are at most two such
centres and at most six missing groups.

Suppose there is just one mismatched pair. Let $A,B$ be the
relabellings at the centres. Since $A^{-1}B$ is a 3-cycle, $A$ and
$B$ share **two transpositions**. To see this, $A$ conjugates the
3-cycle to its inverse and hence swaps two of its three letters.
Off those three letters $A$ and $B$ agree.

The two common transpositions give **eight** suffixes fixed by
both reflections. Each can occur only once, so again each must be
missing or at a centre. At 5,040 none is missing. For the other
lengths the [omission rule](../other-designs/near-extent.md#counting-the-missing-suffixes)
says that a given bell occurs at most once in fourths among the
missing groups. Our eight suffixes use only four bells, so at most
four can be missing. At least four would need to sit at the two
centres. This proves the lower bound.

## What two mismatches would require

Write $A,H,B$ for the three successive relabellings on one arm.
Each of $A^{-1}H$ and $B^{-1}H$ is a 3-cycle. Multiply the three
transpositions of $A$ by such a cycle. Their product with the
cycle has one of just four shapes.

| Letters used by the 3-cycle | Nontrivial cycles of $H$ |
| --- | --- |
| A whole pair and the fixed bell | $2,2,2$ |
| A whole pair and one bell from another pair | $3,2$ |
| The fixed bell and one from each of two pairs | $5,2$ |
| One from each of the three pairs | $6$ |

In the first line $A$ and $B$ each keep two of the three pairs
of $H$, so one pair is common to all three maps. In the next two
lines the unique 2-cycle of $H$ is common to all three. It remains
to exclude the last line.

### Eight odd sets of nine

Number the letters on the 6-cycle alternately $U_i,V_i$, with
indices modulo three. Write $H(U_i)=V_i$ and $H(V_i)=U_{i+1}$.
Both $A$ and $B$ exchange neighbours on the cycle, each using
one of its two alternating matchings. Indeed the 3-cycle used to
form $H$ moves only one member of each pair, so at least one
direction of each exchange remains an edge of the cycle. In
particular all three relabellings fix the seventh bell.

In a suffix put one $U$ and one $V$ in places 4 and 5, and one
of each in 6 and 7. Fix the order of the two types in **each**
pair of places. Require the second $U$ index minus the first to be
the same as the second $V$ index minus the first. Fix this common
difference to be $+1$ or $-1$. These are eight disjoint sets of
nine suffixes, with the two initial indices free.

Every set is preserved by $s\mapsto g\bar s$ for $g=A,H,B$.
Reversing the two pairs of places and exchanging $U,V$ restores
the types. Both index differences are preserved because each map
adds a constant on each type before exchanging the types.
Consequently each of the eight sets needs a missing suffix or a
centre. If six groups are missing, at least one of them involves
the seventh bell, by equation (1) of the
[omission rule](../other-designs/near-extent.md#counting-the-missing-suffixes).
It therefore belongs to none of the eight sets. At most five
omissions and two centres are available, which is insufficient.

Thus there is a pair of bells exchanged throughout. This means
that at **every row** of one arm their positions agree, in opposite
order, with their positions in the corresponding row on the other
arm. Even the mismatched calls must move this pair in exactly the
same way. The three bells rotated by either change of relabelling
cannot include either of the pair.

## Where the two bells would have to be

For a full 5,040 there is a further restriction. If the centres are
inside sixes, the two bells must occupy **the very same ordered
places at both six starts**. The possibilities are `23`, `32`, `45`,
`54`, `67` and `76`. If the centres are calls, read the places
**after** the calls. Both centres must lie in one line of this table.

| After a plain | After a bob |
| --- | --- |
| 12 or 34 | 12 or 34 |
| 21 or 43 | 21 or 43 |
| 56 | 67 |
| 65 | 76 |

At 5,002 put the start of the four-change group at `1234567`. The
bells would have to be **1 and 3**. At the ordinary six start
opposite, after 2,500 changes, they would have to be in fifths
and fourths respectively. Of the [184 possible lists](../other-designs/near-extent.md#5002)
of missing suffixes only 46 pass this test. They are exactly the
lists containing a suffix beginning `31` and none beginning `13`.
These are necessary conditions. Existence with two mismatches is open.

### A small parity test

Keep the positions of the two bells $x,y$ only. Let $p$ be this
ordered pair of places at a six start. Write $Jp$ for their places
at the partner start, so for instance $J(1,4)=(5,1)$. To obtain it,
move through the five internal changes, which interchange 23, 45
and 67, and exchange the two bells. This is an involution on 42
pairs with six fixed points and 18 two-element orbits.

Write $s(p)$ for the projection of the suffix on the two bells,
using dashes for the others. There are 21 possible projections.
For example `x--y` specifies fourths and sevenths, and `----`
puts both bells in front. In a **complete list of suffixes**, each projection occurs 20, 60
or 120 times, according as it specifies two, one or neither of
the positions. In particular all the totals are even.

Use 45 coordinates over the field of two elements, one for each
projection and one for each orbit of $J$. Write $S(p)$ and $L(p)$
for the respective unit vectors and $E(p)=S(p)+L(p)$. Attach
$E(p)$ to a step starting at $p$. For a step $p\to q$ between
ordinary groups and its partner, the sum is
$$
                           E(p)+E(Jq).
$$
This holds even at a mismatch because the two selected bells
continue to correspond there. Reduce modulo the span of these
columns for all 42 pairs of places and both possible calls.
Its dimension is 26.

The total of the $S$ coordinates is the parity vector of the missing
suffixes. The $L$ coordinates count paired starts twice, leaving
only a contribution $L(p)$ for each start at a centre. Equating this
total with the sum over steps gives the test.

* A call at a centre contributes $E(p)$ with $p=Jq$. The 12
  possibilities give the four classes in the table.
* An ordinary group at a centre contributes $L(p)$ on the other
  side of the equation. Its six possible contributions are distinct
  in the quotient.
* At 5,002 the short group is at a centre. Count only $S(p)$ for
  its start, omitting the ordinary $L$ coordinate there. The pair
  of steps incident with it contributes $S(p)+E(Jq)$, where $q$
  is obtained by taking the short group and its call from $p$.
  The short internal changes interchange 13, 45 and 67. Try each
  as the pair $x,y$ in that order. The opposite group contributes
  $L(r)$ for one of the six ordinary fixed pairs $r$.

In addition, the missing projections as a multiset must be preserved
by interchanging places 45 and 67 in the suffix and exchanging $x,y$.
The [checker](../../python/call_reflections.py) does the binary elimination,
checks the relabellings and the eight sets of nine, and runs the
test on the possible omission lists. For a specified pair of bells
1,328 lists pass at 5,010 and 720 at 5,004. Other choices of the
pair need not give the same lists.

~~~sh
python3 -B python/call_reflections.py
~~~
