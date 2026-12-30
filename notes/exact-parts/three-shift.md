# The missing three-part counter

The [original counter argument](../overview/exact-parts.md#why-the-counter-argument-stops-at-three)
cannot give a shift of one modulo three with an increment depending
only on the six. There is a small correction. It needs **16 joint
counts**. This gives a hand calculation of the shift for the remaining
part end $g=(123)(456)$. It also gives a divisibility rule for arbitrary
covers, even with no parts.

Write $n_{abcd}$ for the number of selected starts with first four
bells $abcd$. The joint balance equations say the same number have
successor prefix $abcd$. Define

$$
  w(i,j,k) = \sum_{x\notin\{i,j,k\}}
                    (n_{ixkj}-n_{ixjk}).
$$

**Theorem.** Suppose the same selection and calls repeat under $g$.
Collapse each orbit of three sixes to one. Each block of this quotient
returns to its starting six with a relabelling $g^v$. Add the exponents
over all quotient blocks. Their sum is

$$
 \boxed{V\equiv w(1,2,3)+w(4,5,6)\pmod3.}
$$

In particular a peal with part end $g$ would require $V=1$, or $V=2$
for the inverse part end. The formula is independent of the calls
at complete Q-sets. It works for arbitrary joint counts.

One quotient block with $V=0$ lifts to three separate blocks. One
quotient block with $V\ne0$ lifts to one block. For several quotient
blocks a nonzero sum is possible even when no calling joins them.
**The missing step for a three-part proof by hand is to rule out one
quotient block at nonzero shift.** The [independent enumeration](start-symmetry.md#the-three-part-case)
excludes this case, confirming the [reported computation](../overview/exact-parts.md).

### The same shift from four counts of bobs

If we have the calls, put $b_{ijk}$ equal to the number of bobs
at suffixes $i\,x\,j\,k$ as $x$ runs over the four other bells.
The [ordered-tail counter](additive-counters.md#a-four-count-test-for-three-parts)
gives a second formula,

$$
               V=b_{123}+b_{456}-b_{132}-b_{465}\pmod3.
$$

It uses just 16 calling positions, or four totals. The formula above
works with the joint counts alone. In particular the two expressions
agree modulo three whenever the starts and calls are invariant under
$g$. No connectivity assumption is needed.

## A clock with a correction

Give the bells in both $123$ and $456$ the respective values $0,1,2$
modulo three. Write $f(i)$ for the value of bell $i$. Acting by $g$
increases each value by one. The clock $L$ uses the ordered first
four bells $q=abcd$.

* If the four bells contain neither entire moving triple, take the
  average of the values of the bells of $123$ present. There are one
  or two, so division is possible. Use this rule for $L'$ as well.
* If the four contain a moving triple $T$, there is a single outsider
  to $T$. Read the value in the following position.

| Position of outsider in $q$ | $L(q)$ | $L'(q)$ |
| ---: | --- | --- |
| 1 | $f(b)$ | $f(b)$ |
| 2 | $f(d)$ | $f(c)$ |
| 3 | $f(a)$ | $f(a)$ |
| 4 | $f(a)$ | $f(a)$ |

Both clocks increase by one under $g$. The difference $L'-L$ is
nonzero only if places 1, 3 and 4 form a whole moving triple. For
$1x32$ it is $2-1=1$, for $1x23$ it is $1-2=-1$. The other cases
are their images under $g$ and the corresponding terms for $456$.

For $r=abcdefg$ put $q=abcd$ and $q'=caeb$, the next prefix with
either call. Split the increment as

$$
     L(q')-L(q) = \bigl(L(q')-L'(q)\bigr) + \bigl(L'(q)-L(q)\bigr).
$$

The first bracket depends only on the six. Its sum over one
representative of each orbit of sixes is zero. This is proved below.
The sum of the second bracket is exactly the displayed 16-count rule.
For instance there are $n_{1x32}$ orbits meeting prefix $1x32$,
each meeting it just once. Finally the left side telescopes along
each quotient block to its shift. This proves the theorem.

### Why the first bracket cancels

Consider the contribution for one triple $T$ in the table, taking
its value to be zero when the triple is absent. The remaining average
on four-sets containing neither triple is an unordered set function,
taken to be zero on the other sets. Its increment is negated on
exchanging $d,e$.

For a fixed suffix the front three have a fixed cyclic order. Group
suffixes into fours by independently exchanging $d,e$ and $f,g$.
Each exchange reverses this cyclic order by evenness of the starting
row. The two exchanges commute with $g$. The four suffixes are in
distinct $g$-orbits, since the group of the exchanges acts freely
and has order four, coprime to three. So we may choose representatives
in whole groups of four.

For each $T$ the possible contributions to $L(q')-L'(q)$ are as follows.

* If the front set is $T$, the contribution is $f(c)-f(a)$. Modulo
  three this depends just on cyclic order, and reverses sign when
  the order reverses. The sum on the four is zero.
* If two front bells belong to $T$, read them in the order $i,j$
  immediately after the outsider round the front three. When $d$ is
  the missing member of $T$, the contribution is $-f(i)$. When $e$
  is the missing member, it is $+f(i)$. This follows from the three
  possible positions of the outsider in $abc$. Interchanging **both**
  pairs preserves $i,j$ and interchanges the signs.
* All other contributions are zero.

This calculation works also when the four-set at which the rule
changes is $1237$ or $4567$, the two fixed sets where averaging a
whole moving triple would have failed.

## A rule for all covers

No symmetry is needed for the following result. Fix any oriented
triple $(i,j,k)$ of bells and inspect places **1, 3 and 4** of all
840 selected starts. Count how often these places contain a cyclic
rotation of $ijk$, and how often they contain a cyclic rotation of
$ikj$. Then

$$
      \boxed{\#(ikj)-\#(ijk)=3h(i,j,k)}
$$

for an integer $h(i,j,k)$. The same difference is obtained in places
**2, 3 and 4**. Write $N_{ijk}=\sum_x n_{ijkx}$. A formula without
division is

$$
             h(i,j,k)=w(i,j,k)+N_{jik}-N_{kij}.
$$

In particular $h$ is alternating. It is unchanged under a cyclic shift
of the three letters and negated on reversing them. Reading the
blocks backwards negates it as well, allowing for the relabelling
that restores even starts.

### Integer proof

For $T=\{i,j,k\}$ allow *arbitrary integer* values $f$ on its three
bells. Use the two clocks of the table for $T$ alone and zero when
it is absent. Sum $L(q')-L'(q)$ over the complete selection. The
two-front-bell cancellation above still works over the integers.
If all three front bells are in $T$ the term is $f(c)-f(a)$. This
time retain that sum, since it can depend on the individual order.

The total of $L(q')$ equals that of $L(q)$ by joint balance. Thus
adding the total of $L'(q)-L(q)$ to the retained sum gives zero.
Collecting coefficients gives

$$
  \sum_{(a,b,c)\ {\rm cyclic\ in}\ (i,j,k)}
    (f(c)-f(b))\bigl(w(a,b,c)+N_{bac}-N_{cab}\bigr)=0.
$$

Taking $f$ to be the indicator of each bell in turn shows the three
bracketed numbers agree. Call the common integer $h$. The sum of the
three $N$ terms with either sign is twelve, since each order of
the four outside bells determines the cyclic order of the three in
front and the two orientations occur equally often. Hence $3h$ is
the sum of the three $w$ terms, as claimed.

To compare places 1 and 2, fix a fourth letter $x$. Consider the
24 names on these four bells, separated by parity. On each side
the matrix indexed by the last two letters of the name has row and
column sums three, by the [local balance equations](../block-parity/local-sign.md).
Among names of either parity the sum of counts with $x$ in position
one or two is $12-3-3=6$. The two differences for the triple use
these names with opposite signs according as $x$ occupies position
one or two. Moving $x$ from position one to two also changes the
parity of the full name. Thus their difference is, up to overall
sign, $6-6=0$. Reversal on names sends $abcd$ to $badc$, which
interchanges the two choices of first letter and swaps the last two.

For $g$-invariant counts, $N_{ijk}=4$ in each order of a moving
triple. Indeed the three cyclic orders have equal counts summing
to twelve. Consequently the shift is also $h(1,2,3)+h(4,5,6)$ modulo
three.

The parity of $h(i,j,k)$ also counts how often a comparison flip
of $ij$ comes before a flip of $ik$ in the same block. See the
[time-order identity](comparison-order.md#overlapping-pairs).

### What remains modulo two

Of the 35 entries $h\bmod2$, exactly 14 are independent on the
[binary space of possible counts](../cubes/face-rank.md). They satisfy the
following checks. Add the entries on all triples containing a given
bell, or all containing a given pair. In either case the result is
even. Here is a counting proof.

Each bell occurs 120 times in each of places 4 to 7 by the suffix
condition. From $abcde\mapsto caeb$ on the first four at the next
start, the same is true in places 1 to 3. Thus the sum at a bell is
even, since that bell lies in places 1, 3 or 4 on 360 occasions.

For the pair check, put $A_{ij}$ equal to the number of starts with
first two bells $ij$ minus the number with $ji$. Then

$$
                   \sum_{x\ne i,j} h(x,i,j)=2A_{ij}.
$$

To verify this let $p_{uv}$ be the same signed count in positions
$u,v$, so $p_{12}=A_{ij}$. The signed count for a triple in three
positions, summed over the extra bell, gives the alternating sum
of the three pair counts. For positions 1, 2 and 3 this triple
count vanishes by the suffix condition. Also $p_{12}=p_{31}$ by
the transition. Hence $p_{23}=-2A_{ij}$. The transition then gives
$p_{14}=p_{32}=2A_{ij}$ and $p_{24}=p_{12}=A_{ij}$. The unordered
front set paired with the fourth bell gives $p_{14}+p_{24}+p_{34}=0$
by the suffix condition. It follows that

$$
   -3\sum_x h(x,i,j)=p_{34}-p_{14}+p_{13}=-6A_{ij}.
$$

Binary elimination gives rank 21 for the checks at bells and pairs,
and rank 14 for the 35 expressions in $n$ after the basic equations.
The entries are determined by the [face sums](../cubes/face-parity.md), but
give 14 further independent bits beyond **both** arrays $E,\Delta$
in the [asymmetry calculation](../block-parity/split-sign.md). These rank statements
concern the formal binary space.

## How often does nonzero shift really occur?

Fix $g=(123)(456)$ in this labelling. Among all covers with one of
the [34 known count patterns](../block-parity/local-sign.md#what-the-census-check-establishes),
including all their images, there are 177 labelled count vectors
fixed by $g$. They have 27 orbits under the normalizer, including
reversal with an odd permutation. The following calculation requires
both the starts **and** the calls to be preserved by $g$.

| Shift | Block parity | Labelled sets of starts | Labelled choices including calls | Least quotient blocks | Least actual blocks |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0 | Even | 34,140 | 3,279,430,956 | 8 | 16 |
| 1 | Even | 28,284 | 14,189,334 | 10 | 24 |
| 1 | Odd | 54 | 1,536 | 15 | 43 |
| 2 | Even | 28,284 | 14,189,334 | 10 | 24 |
| 2 | Odd | 54 | 1,536 | 15 | 43 |

In particular **all 108 odd selections pass the nonzero shift test**.
Twelve come from family A and 96 from family B. Thus the corrected
counter cannot exclude three parts by itself, even with odd block
parity imposed. The [direct count](start-symmetry.md#the-three-part-case)
independently finds all 90,816 start sets and checks their block
counts without reference to the families. The minima in the table
therefore hold for **every** cover invariant under this part end.
Even allowing asymmetric calls gives the same actual minima.

### How the calculation works

For each fixed count pattern take the independent components of
[the start enumeration](../../python/check_fields.py). A component fixed by $g$
must take a fixed setting. In a group of three components, one setting
forces the other two. Check that every forced setting is on the
corresponding list. Transfer the surviving choices to the 280-six
quotient. Combine any choices affecting the same joint before
treating the resulting substitutions as independent. Every orbit
of complete Q-sets supplies one additional binary switch.

For a quotient edge record its destination and a residue. Starting
at the least suffix of its orbit, the edge ends at $g^d$ of the least
suffix of the destination orbit. Following two edges adds the two
residues modulo three. Join groups of choices and retain each routing
of the open paths, together with the multiplicities of the possible
numbers of internal cycles of each residue. Equal routings include
equal residues on all open paths. This permits their multiplicities
to be added without losing information.

A final triple $(a,b,c)$ of cycle counts with residues $0,1,2$
gives $a+b+c$ quotient blocks, $3a+b+c$ actual blocks and shift
$b-c$ modulo three. The checker verifies the shift against the
16-count formula and the total multiplicity against the product
of the numbers of choices. Each normalizer image has its shift
calculated separately because an image can exchange 1 and 2.

## Reproduce

The first command checks the identities and ranks independently
of the census. The other two use the [pinned data](../block-parity/local-sign.md#reproduce).

~~~sh
python3 -B python/three_shift.py
python3 -B python/three_shift.py "$data"
python3 -B python/three_parts.py "$data"
~~~

[three_shift.py](../../python/three_shift.py) checks the clocks and the 35 integers.
[three_parts.py](../../python/three_parts.py) enumerates invariant selections and
the complete distribution of cycle counts under the invariant calls.
