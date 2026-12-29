# Three joints that detect the short blocks

Every known cover of odd block parity contains **at least sixteen
separate blocks of five bobs**. Each closes in just 30 changes. This
is in addition to the separate [plain courses](heptagon.md). Sixteen
is sharp, as kind 56 illustrates. These statements cover all
65,372,400 odd start sets in the 34 known joint-count patterns,
with every choice of calls on complete Q-sets.

There is a way of detecting both sorts of short block by examining
just three joints. It gives the [heptagon score](heptagon.md) **term by
term**. The place permutation that specifies the bobs is the one in
the last term of the [five-pair sign formula](pair-sign.md).

**The outstanding step is to dispense with the known patterns.**
The three-joint test and its connection with the short blocks below
are conjectural for an arbitrary cover.

There is another way to pick out some of these forced blocks.
Two count patterns fail the [invariant leader test](../exact-parts/comparison-order.md#the-two-odd-values-of-the-leader-test).
In each, the tails of the forced bob blocks orient a Fano plane.
By contrast the second source of odd parity passes [every
additive test](../counting/mixed-lattice.md) shared by the known covers with
neither sort of short block.

There is also a [four-bit test on the calling alone](call-words.md).
It separates the odd covers from covers without any block of five
bobs across the known patterns, without needing to identify the
paired heptagons or the three joints.

## The test

Write $P,B$ for a plain and a bob, and $F$ for the third, forbidden,
successor. For $x=abcdefg$ these are $caebgdf$, $caebdfg$ and $caebfgd$.
Let $X_x$ record selection of the start. A joint is named by the
first four bells of its targets. A double joint uses two sources
and two targets. The matching there is unique.

Start with a double using two plains. Of its two sources there is
exactly one, say $x$, whose forbidden successor $Fx$ is the target
of the **other** plain. The test for this situation is

$$
  E(x)= X_x X_{Fx}(1-X_{Dx})(1-X_{PDx}),\qquad D=P^{-1}B .
$$

Indeed the three positions at the joint, in $D$ order starting with
$x$, have source and plain-target bits $11,00,11$. The last two forced
zeros leave only two possible sources and targets. The two specified
ones cannot be matched to one another, so both remaining positions
must be occupied.

Now inspect the following two other joints. Reverse the four letters
of the joint coming into $x$, and similarly reverse the four letters
of the joint going out of $Fx$. Require each reversed joint to be
a double, using the indicated bob.

| Where | Joint name | Required steps for $x=1234567$ |
| --- | --- | --- |
| Between $x$ and $Fx$ | $caeb$ | Plains `1234567 → 3152746` and `1237546 → 3152674` |
| Reverse of the incoming name at $x$ | $dcba$ | Bob `3147256 → 4321756` |
| Reverse of the outgoing name at $Fx$ | $afce$ | Bob `6517342 → 1635742` |

For any other $x$ relabel this table by $1234567\mapsto x$.
The rows in the last column are requirements, without any assumption
that a peal begins with them.

### Why these two bobs go together

Put $G=PF$, so $Gx=ecfadbg$, or
`5361427` in place notation. Then $G^3=1$. The 2,520 starts split
into **840 triangles**, each with vertices $x,Gx,G^2x$. Going from
a vertex to the next takes a formal $F$ followed by a plain.
These are auxiliary steps, never an instruction to ring $F$.

For $x=abcdefg$ put $z(x)=cadgbef$ and let $J(x)$ be one if
$z(x)\to Bz(x)$ is a bob used at a double joint. The target is
$dcbagef$. The test above is

$$
                  L(x)=E(x)J(x)J(Gx).
$$

Thus a vertex test for the specified bob is shared by the two edges
touching that vertex. Reversing a six as in [the census](../overview/exact-parts.md)
takes $x\to Fx$ to $\overline{Fx}\to\bar x$ and swaps the two bobs,
reversing each of them. The test does not depend on the chosen
direction.

Now write $r=P^{-1}x$. By substitution
$$
                   z(Pr)=r[5326174],
$$
where the brackets mean reading the places in that order. This is
exactly the partner of $r$ in the count $m$ in the five-pair formula.
The formula counts all selected pairs of this shape. Here we are
asking for a specific bob at the second position and also testing
its neighbour in a triangle. The link between the place permutations
is unconditional. The sign formula alone does not imply the next result.

## What happens for all settings of the 34 patterns

Use $T(abcdefg)=afgcbed$ and let $I(u)$ be one if the whole plain
course through $u$ is selected with all seven joint counts one. For
each of the 2,520 possible $x$ the following is an integer equality
on these patterns.

$$
             \boxed{L(x)=I(T^{-1}x)X_x X_{Fx}.}
$$

Hence $\sum_x L(x)=H$ and its parity is the number $k$ of round
blocks modulo two. Moreover, whenever $L(x)=1$, **at least one
of its two indicated bobs belongs to a forced block of five bobs**.
These consequences also hold if we change the calls on any complete
Q-sets.

| Pattern | Positions that can contribute | Two reversed joints | Five-bob blocks through the two indicated bobs |
| --- | ---: | --- | --- |
| Kind 14, A | 21 | Both use two bobs | Exactly one of the two bobs lies on a forced five |
| Kind 33, B | 12 | Both use one plain and one bob | Both lie on forced fives |
| Other 32 patterns | 0 | | |

For example in kind 14 take $x=$ `1253674`. The two plains at `5162`
are `1253674 → 5162437` and `1254637 → 5162743`. The reversed joints
are `3521` and `1756`. The first uses `5134267 → 3521467` in the
following closed block.

~~~text
1452367 → 5134267 → 3521467 → 2345167 → 4213567 → 1452367
~~~

The corresponding plain course begins at $T^{-1}x=$ `1634725`.
The other indicated bob, `7614532 → 1756432`, is forced, but
only four of the five steps on its bob orbit are forced. Requiring
both complete bob orbits would lose this example.

### Why triangles recover the four-point calculation

For A there are 21 contributions and 21 forced fives. In B the twelve
positions are exactly four whole triangles. Their twelve specified
bobs belong to twelve distinct forced fives, present in every setting.
On the vertices of these four triangles $X_{Fx}=X_{Gx}$. Each
[arrow](local-sign.md#four-points-describe-this-whole-pattern)
arriving at point $j$ removes one particular vertex of triangle $j$.
Contributions are precisely edges with both vertices still present.

If $d_j$ arrows arrive there, we get
$$
                   \sum_x L(x)=\sum_{j=0}^3\binom{3-d_j}{2}.
$$
The twelve candidate positions and this grouping into four triples
can therefore be recovered directly from the ringing permutations.
Changing the arrows changes the score even though the twelve
specified five-bob blocks remain.

### Why sixteen is the minimum

Besides those twelve common fives, in B there are twelve possible
blocks of five bobs **all at singleton joints**. Each unordered pair
of the four points accounts for two. The two are present if and only
if there is no arrow in either direction on that pair. Each point
sends at most one arrow and opposite arrows are forbidden. With $a$
arrows the number of these further blocks is exactly $12-2a$.

| Arrows $a$ in B | Odd diagrams | Guaranteed five-bob blocks |
| ---: | ---: | ---: |
| 2 | 12 | 20 |
| 3 | 40 | 18 |
| 4 | 24 | 16 |

Further fives can depend on the six remaining components. We need
no assumption about them for the lower bound. Kind 56 has exactly
sixteen on testing all 504 bob orbits. In A there are exactly 21.

## Finite verification

The [checker](../../python/pentagon.py) uses the [fixed-count enumeration](local-sign.md#what-the-census-check-establishes).
For each variable start it records its component and the set of settings
on which it occurs. To require several starts present or absent, intersect
these sets or their complements within each component. For constant
starts compare directly. This is exact because distinct components
can be chosen independently.

* A bob $z\to Bz$ is forced just when both ends occur and at least
  one of $Pz,Dz$ is absent. Indeed a plain at $z$ would then have
  to be accompanied by a plain from $Dz$ into $Bz$. When both
  alternatives are present those two plains are a matching, extended
  by a third plain if necessary.
* Check each candidate singleton plain course simultaneously. Every
  possible one proves fixed. For each of its paired edges test the two
  endpoints together. Independently test $L(x)$ for every $x$,
  trying the four ways of requiring one absent alternative for each
  of the two bobs. The two sets of **possible** contributions agree.
* To prove agreement on individual settings, check at each remaining
  $x$ that the two bobs are fixed, and that neither $Dx$ nor $PDx$
  can coexist with $x,Fx$. Thus the only remaining test on both sides
  is selection of the same two endpoints.
* On B use single-arrow diagrams to identify vertices and the pairs
  of singleton fives. Check the resulting correspondences on all
  163 diagrams. The relevant starts do not depend on the other
  six components. Check sign by counting cycles, checking the other
  components separately and checking all cross terms in the
  [quadratic sign](../../python/check_fields.py).

Two implications would suffice for the general question. Prove
$k\equiv\sum_x L(x)$ for an arbitrary cover, and prove that a
positive test forces a separate short block. The latter could be
either the plain course or a bob orbit. Even the first implication
alone would not exclude a peal.

### Reproduce

Use Python 3.10 or later with assertions. The first command builds
A and B directly from the [two product tests](../six-ends/boundary.md). The
second uses the [pinned data](local-sign.md#reproduce) for all 34
patterns, checking the total of 28,658,395,895,718 labelled start sets.

~~~sh
python3 -B python/pentagon.py
python3 -B python/pentagon.py "$data"
~~~
