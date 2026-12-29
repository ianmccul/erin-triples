# Which round blocks fit between 5,002 and 5,040?

**Theorem.** A true round block of Erin Triples with plains and bobs,
strictly longer than 5,002 and strictly shorter than 5,040, can have
only **5,004 or 5,010 changes**. Starting or finishing partway through
a six does not add any lengths. This is a necessary condition. We
have no example at either length. The [nearby-family search](near-families.md)
excludes both within 24 ordinary starts of the 60 known families.
[Exact parts at 5,004 and 5,010](../exact-parts/near-parts.md) are excluded regardless
of that distance. Symmetric starts require at least 24 and 25 blocks
respectively, even with arbitrary calls.
The lower bounds on bobs are [198 at 5,002](../bob-counts/combined-path.md),
[198 at 5,004 and 196 at 5,010](../bob-counts/near-bobs.md). The [distances from a full cover](near-distance.md)
show which lists of omitted sixes are possible with the fewest
changes to the parities of the joint counts.

There are also restrictions on the calls and on which rows can be
left out. In the table a list records the **whole** omitted sixes,
after putting a short group first if present. In that case put its
first row at rounds. At the other lengths count all labellings with
even starts.

| Changes | Whole sixes rung | Short group | Whole sixes omitted | Possible lists | Bobs modulo 3 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5,010 | 835 | None | 5 | 2,688 | 1 |
| 5,004 | 834 | None | 6 | 1,680 | 0 |
| [5,002](../overview/weeks-5002.md) | 833 | 4 changes | 6 | 184 | 0 |

At 5,002 the two additional omitted rows in this convention are
`3124567` and `1325476`. Reversing and relabelling to start at rounds
pairs the 184 lists into 92 pairs. With no short group, even relabelling
reduces the 2,688 lists to four types and the 1,680 to two.
The lists satisfy the necessary conditions below. They need not
give actual round blocks.

At 5,002 with the usual start [six tallies at the back](../missing-rows/back-calls.md)
distinguish all 184 lists. The [two examples](../missing-rows/different-5002.md)
with that start have just two omissions in common. They represent
one of the 92 pairs. [Changing where the calling starts](../missing-rows/rotate-calls.md)
shows that all 834 rotations and their 834 reversals are distinct as
words, even when we leave the position of the short group unmarked.

## The two ends of the block

Every change is odd, so a round block has even length. Count the rows
from the initial rounds up to but excluding the final rounds. Number
the six positions from 0 at the start to 5 just before the plain or
bob. Say the two occurrences of rounds are at positions $i,j$.
They have the same parity. Relabel if necessary so the starts of
ordinary sixes are even.

In each [class of six rows](../overview/exact-parts.md#the-common-idea) the even
rows have the same ordered suffix $defg$, and the odd ones have suffix
$edgf$. The class is determined even by one row. A six uses every
row of its class. The fragments at the two ends therefore lie in the
same class, since both contain rounds if we include the final row
temporarily. They use $6-i+j$ rows in our count, so $j\le i$.
This includes $i=0$, when the first six is complete and $j=0$.

Put the fragments together by reading through the close. The internal
places alternate because $i,j$ have the same parity. This gives one
group beginning with the first $5-h$ changes of `3.1.3.1.3`, then a
plain or bob, where $h=i-j$ is 0, 2 or 4. The other groups are
ordinary sixes. If $m$ classes are absent altogether, the length is

$$
                             5040-6m-h .
$$

## Counting the missing suffixes

Put the start of the possibly short group at `1234567`. The three
forms of the group give these next rows and corrections to the
[weight calculation](../overview/open-extent.md#recovering-the-first-four-bells).

| $h$ | Plain | Bob | Correction $w$ on bells 1, 2, 3 |
| ---: | --- | --- | --- |
| 0 | `3152746` | `3152467` | $(0,0,0)$ |
| 2 | `2351746` | `2351467` | $(-1,2,-1)$ |
| 4 | `1253746` | `1253467` | $(1,1,-2)$ |

The other four corrections are zero. Let $D_x,E_x,F_x,G_x$ count
appearances of bell $x$ in the corresponding positions $d,e,f,g$
**among the $m$ missing suffixes**. There are three identities.

1. The set in places 1 to 4 loses $d$ and gains $e$ at every group,
   even a short one. The changes telescope, and the complete list
   of suffixes is uniform, so $D_x=E_x$.
2. Give places 1 to 7 weights $3,2,4,1,0,0,0$. In an ordinary six the
   change for $x$ is $4$ in fifths, $-1$ in the front four and zero
   otherwise. Its sum over the complete list is zero. In the round
   block the change for the short group includes the correction in
   the table. Subtracting the omitted terms gives
   $$
                 5 E_x+F_x+G_x=m+w_x .                         \tag{1}
   $$
3. Put brackets around a cyclic triple, identifying its three rotations
   only. A move sends $[dfg]$ to the last three bells of the next
   row in that cyclic order. This holds for the short group too.
   Consequently on the missing list
   $$
                 \{\![ [dfg] ]\!\}=\{\![ [efg] ]\!\}             \tag{2}
   $$
   as multisets. Both sides occur twelve times per triple on the
   complete list, and the used ones balance around the block.

For the lengths of interest $m\le6$, and $m+w_x\le8$, so (1) gives
$E_x\le1$. Call the $m$ letters with $E_x=1$ active. Each appears
once as $d$ and once as $e$. Thus the arrows $d\to e$ of the missing
suffixes form a permutation $\pi$ of the active letters with no
fixed points.

**Useful rule.** For an inactive letter $t$, the arrows carrying $t$
in $fg$ are a union of whole cycles of $\pi$. In (2) keep the triples
containing $t$. This selects just those arrows, on both sides. Count
each other letter and cancel the common contributions from $fg$.
The selected arrows have matching sets of heads and tails.
In particular neither one arrow nor all but one is possible.

## Excluding the other lengths

With $m=0$ equation (1) forces $h=0$. With $1\le m\le4$ any active
letter needs $w_x\ge5-m$. At $m=1,2$ there is no such letter and
at $m=3,4$ there are too few. This leaves $m=5,6$.

For $m=5$ a negative correction forces the letter to be inactive.

* If $h=2$, letters 1 and 3 are inactive. By (1) each is carried
  on four of the five arrows, contradicting the rule.
* If $h=4$, letter 3 is inactive and is carried on three arrows.
  The other inactive letter $t$ has zero correction and is carried
  on all five. The remaining two arrows form a transposition and
  carry $t$ with 1 and $t$ with 2 respectively. Neither endpoint
  of the transposition can be 1 or 2. Among the triples lacking
  3, the triple containing 1 would have different third letters on
  the two sides of (2), a contradiction.

Hence $m=5$ allows only $h=0$. With $m=6$, only $h=0,2$ are in
range. This proves the length assertion.

## The possible lists

### 5,010

The two inactive letters both occur on every arrow, by (1).
Their order must be constant on each cycle by (2). There are 24
five-cycles and 20 permutations of type $3+2$ on any five letters.
This gives $\binom75(24\cdot2+20\cdot4)=2688$ lists.

### 5,004

Call the inactive letter $t$. It occurs on all six arrows. The other
letter in $fg$ on arrow $d$ is $x=\tau(d)$, where $\tau$ is a
permutation by (1). Mark that arrow $+$ for $fg=xt$ and $-$ for $tx$.

Match the target triple $[efg]$ of arrow $d$ with a source triple
on arrow $j$ in (2). The two possibilities, by removing $t$, are

| $j$ | Required extra letter at $j$ | Sign at $j$ |
| --- | --- | --- |
| $e$ | $x$ | Same as at $d$ |
| $x$ | $e$ | Opposite to that at $d$ |

The first is impossible since $\tau$ is injective and $e\ne d$.
So $\pi=\tau^2$ and the signs alternate around $\tau$. Its cycles
are even and none has length two, hence it is a six-cycle. This
gives $7\cdot5!\cdot2=1680$ lists.

### 5,002

The inactive $t$ cannot be 2 by (1), or 1 or 3 by the rule about
all but one arrow. Thus $t$ is one of 4, 5, 6, 7. It is carried on
all six arrows. Write $x=\tau(d)$ and use signs as before. This time
the extra letters are 2 three times, and the other three active
letters from 4 to 7 once each. In particular neither 1 nor 3 is an
extra letter.

For each of the three unique extra letters only the second line of
the table is possible. These matches use exactly the three sources
at those letters. The other three targets have $x=2$ and must match
sources at 1, 2, 3. To match 1 and 3 needs the first line, so
$\tau(1)=\tau(3)=2$. Write $k$ for the third arrow carrying 2.
The other three arrows must deliver the three unique extra letters.
There can be no fixed point or two-cycle among them, as $\pi(d)$
would then equal $d$ or the suffix would repeat a letter. This gives

$$
 \tau:\quad 2\to u\to v\to k\to 2,\qquad 1,3\to2
$$

for some order $u,v,k$ of the other active letters. In particular
$\pi(2)=v,\ \pi(u)=k,\ \pi(v)=2$, and the signs at $2,u,v,k$
alternate. The remaining options are

| $\pi(1),\pi(3),\pi(k)$ | Signs at 1 and 3 | Number including both signs at 2 |
| --- | --- | ---: |
| $3,1,u$ | Equal, either sign | 4 |
| $3,u,1$ | Both the sign at $k$ | 2 |
| $u,1,3$ | Both the sign at $k$ | 2 |

Indeed the remaining target with $e=u$ must use the second line of
the matching table, at $j=2$. Those with $e=1,3$ must use the first.
This accounts for $4!\cdot8=192$ lists. We must remove the eight
containing `4567`, as the short group uses that class. These are the
cases $u=4,k=5$, with $t,v$ the two possible orders of 6, 7 and
the order of the tail at 4 fixed. This leaves **184**.

Reversal changes $defg$ to $edgf$ and then relabels `3215476`
to rounds. It moves $t$ to a different bell in every case. The
operation is an involution, giving exactly 92 pairs.

## Why the numbers of bobs have the indicated remainders

[A shorter proof for 5,002](../singles/bob-clock.md#an-application-to-every-round-5002)
uses only the number of omissions and the four-place weights. It
does not require the classification above.

Give each cyclic triple positions 0, 1, 2 in its cyclic order. On
the used suffixes a bob sends position $d$ to position $d$ in the
next last three, and a plain sends it to its predecessor. Therefore
the number of plains modulo three is the sum over the missing list
of the position of $e$ in $[efg]$ minus that of $d$ in $[dfg]$.
Comparing the matching triples in (2) makes this independent of the
choice of zero.

In a 5,010 the matching preserves the distinguished position. In
the matching table for six omitted classes the first line contributes
zero. The second contributes $-1$ for a plus and $+1$ for a minus.
At 5,004 all six signs alternate. At 5,002 the second line applies
at $2,u,v$ and at the arrow delivering $u$, whose sign is opposite
to the one at 2. The sum again vanishes. Thus **plains are a multiple
of three** in all three lengths. Subtract from $840-m$ to get the
bob count modulo three.

The [full additive test](short-counters.md) shows what these lists allow
when comparisons and ordered tails are tested simultaneously. Every list
survives, even with counters chosen separately for each set of omissions.

The [completion test](../5002/near-completion.md) also allows ordinary calls
to change while retaining all ordinary starts. At 5,004 this can
turn a single round block into an odd cover of the whole extent.

## How special is the link to the 5,039?

For a 5,002 with the short group first, try replacing just that group
by seven ordinary sixes, allowing the forbidden move $F$ at most once.
Keep the exact starting row and the same next start. Test the
$2^7+7\cdot2^6$ words, disallowing a repeated class, including the
class of the next start. There is no word using just plains and bobs.
There are precisely two words using $F$.

| Short call | Replacement | Six omitted classes |
| --- | --- | --- |
| Plain | `BPBBFPB` | `1726 2467 3126 4265 5326 7546` |
| Bob | `PPBBFPP` | `1624 2746 3124 5324 6574 7245` |

Each replacement uses the short class and the six listed classes.
Thus **every** true 5,002 with the short call and missing list in
the corresponding row extends to a complete open 5,039. Cut at
$F$ and relabel. The first row gives precisely the
[construction for Weeks and the 393-bob calling](../overview/weeks-5002.md#relationship-to-the-open-extent).
Other ways of changing the block are outside this test.

## Reproduce

[near_extent.py](../../python/near_extent.py) verifies the weight changes from
place notation, generates the lists from the formulas and independently
enumerates derangements, unordered last pairs and both orders of each
pair using (1) and (2). It checks the remainders, reversals and short
replacements. Only Python 3.10 or later and the local files are needed.

~~~sh
python3 -B python/near_extent.py
python3 -B python/near_extent.py --lists
~~~
