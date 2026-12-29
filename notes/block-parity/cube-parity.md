# How much of an Erin cover does the sign see?

Write $k$ for the number of round blocks. Use the [joint table](../six-ends/boundary.md#one-product-three-different-roles)
and let $n$ be the list of 840 joint counts, $\mathcal Z$ the set of
positions with $Z_r=1$ (stars) and $Y\subseteq\mathcal Z$ the positions
where a plain arc has both ends present and can be avoided (breaks).

**Theorem.** For fixed $n$ and $\mathcal Z$, one can calculate a bit $c$
and a list $L$ of one-star doubles such that every cover with those data
satisfies
$$
                  k\equiv c+|L\cap Y|\pmod 2 .
$$
Here the location of the one star names its joint. Thus the sign needs
no information about the actual singleton matchings. There is a
[hand proof](#the-affine-rule-by-hand) of the affine formula.
A small finite calculation gives **$|L|\le84$**, and a way of finding
such a list. The bound is uniform, with no assumption on the census.

There is also a [comparison rule](#comparing-two-covers) which needs
no precomputation. In particular, if $n$ and $\mathcal Z$ agree, the
only way to change sign involves a specific rearrangement of eight
sixes in a front cube. It changes a break at a double.

**Consequence for a peal.** If the three objects $n,\mathcal Z,Y$
are all preserved by swapping two disjoint pairs of bells, then $k$
is even. The same holds for a transposition combined with reversal.
This [proof](#a-symmetry-test-without-knowing-the-singleton-choices)
also works when the actual starts move. One can discard more of the
information about $Y$ using the [paired-cube formula](#when-only-the-counts-are-symmetric).

For all [34 known count patterns](../counting/product-inclusions.md), the list
$L$ can be empty for **every** choice of starts. Nothing here assumes
that those patterns exhaust the covers.

## Comparing two covers

The sign formula in the [earlier note](local-sign.md#an-explicit-formula)
is
$$
                    k\equiv K+R+M\pmod 2 .
$$
$K$ depends only on $n$. The term $M$ counts mixed doubles.
For $R$, arrange the starts of a front cube as a colouring of the
12 edges of the bipartite graph with vertices $L_i,R_i$, $0\le i<4$,
and edges $L_i R_j$ for $i\ne j$. This graph is an ordinary cube.
The vertices are called corners. Edge $e\to d$ has the colour
indicating which rotation of the front three was selected at the six
with fifth bell $e$ and fourth bell $d$.

Each of the three possible colours at a corner refers to one joint.
Its number of occurrences is that joint's count. There are three
possibilities for the multiset of colours at a corner.

* Three distinct colours give a contribution to $R$ equal to their
  permutation parity in the orders of the sign formula. Call this a
  rainbow corner.
* A double and a singleton give no contribution to $R$.
* A constant colour gives no contribution either.

In **differences** at fixed $n$, any fixed orders of slots and colours
at each corner suffice. The order correction is constant.

Take two covers with the same $n$. In each cube mark the edges
whose colour changes. Count two things.

1. Count a double joint if its two sets of stars are disjoint **and**
   its matching type changes. The types are two plains, two bobs and
   one of each. Call the count $J$.
2. Count a cube if the changes form three paths of lengths $2,2,4$
   between two corners on the same side, with no shared internal
   vertices. Call the count $T$. This is a theta graph. There are
   eight changed edges and seven affected corners.

Then
$$
                     \boxed{k+k'\equiv J+T\pmod 2.}
$$

For example the [58 and 49 block covers](../six-ends/boundary.md#two-covers-that-separate-the-data)
give $J=3$ and $T=0$. Each of the three old stars is disjoint from the
two new stars at its joint, and two plains become a mixed pair.
A change that merely adds the second star at a double cannot count
towards $J$.

### Proof of the comparison rule

At a corner the degree in the changed graph is 0, 2 or 3. Degree 3
requires three distinct colours and changes their order by a 3-cycle.
Degree 2 at a rainbow corner changes the order by a transposition.
Degree 2 at a repeated corner moves the omitted position of the double.
Thus for one cube, writing $d$ for the number of changed double ends,
$$
      R_{\rm cube}+R'_{\rm cube}\equiv
           d+\#\{\text{degree-two corners}\}\pmod 2 .
$$

Let $p,q$ count degree-three corners on the two sides and let $l,r$
count degree-two corners. Then $3p+2l=3q+2r$. If $l+r$ is odd,
interchange sides if necessary so $p=q+2$ and $r=l+3$.

* If $q=1$ we have $p=3,l=0,r=3$. The three poles on the left meet
  the same degree-three corner on the right. At any degree-three
  corner each old colour goes to the next colour in one fixed cyclic
  direction. Adjacent degree-three corners have the same direction.
  But through a degree-two corner the change $a\to b$ continues as
  $b\to a$. Two of the left poles are linked this way, a contradiction.
* Otherwise $q=0$ and $p=2$. Two left poles have exactly two common
  neighbours. They cannot have three, so $l=1,r=4$. This is precisely
  the configuration of three paths above. The converse follows by
  counting its five degree-two corners.

At a double label the target positions so that the forbidden matching
is the identity. Let $a,b$ be the omitted source and target and let
$c,d$ be the omissions in the other cover. Position $i$ in this
labelling names the star of its forbidden pair. The two star sets
are the complements of $\{a,b\}$ and $\{c,d\}$. The local contribution
from the changes of double ends plus $M+M'$ is
$$
              [a\ne c]+[b\ne d]+[a=b]+[c=d]\pmod2.
$$
This is the parity of the number of changes around $a,b,d,c,a$.
It is one exactly when three different labels occur and the repeated
one is adjacent to itself. Three different labels mean the star sets
are disjoint. With three labels, a repetition at opposite corners
means the two matching types agree, since the type is determined by
$b-a$ modulo three. This proves the formula for $J+T$.

### Why the theta graph changes a break when the products agree

The two poles are on the left, say $L_0,L_1$. The short paths go via
$R_2,R_3$. Name the intermediate left vertex of the long path $L_2$.
Along each path the same unordered pair of colours changes, with
the direction alternating. The three pairs are different at a pole.

Consider the unchanged edge $L_2R_3$. Its ends are internal to two
different paths. If both ends were rainbow, its colour would have to
be the colour omitted by each of two different pairs. This is impossible.
Thus at least one end moves the omitted position of a double.

With the stars fixed, a mixed double is fully specified. At a pure
double a single star leaves exactly the two possibilities 00 and 11.
Changing a double end therefore changes both ends and interchanges
00 and 11 at its star. This changes $Y$. In particular with $n$,
$\mathcal Z$ and $Y$ fixed both $J$ and $T$ vanish. This proves
uniqueness of the parity directly.

## The affine rule by hand

Here is a stronger form. **Fix just $n$.** There are a constant and
two tables of three bits at each double, one for each end, such that
$$
 k\equiv c(n)+M+\sum_{q:n_q=2}\{A_q(a_q)+B_q(b_q)\}\pmod2 ,
$$
where $a_q,b_q$ are the omitted positions. All these tables may
depend on $n$. This dependence is essential to distinguish the
statement from a [rule using individual joints alone](local-sign.md#even-an-arbitrary-score-at-each-individual-joint-fails).

It suffices to express the change in $R$ for one cube as a sum of
functions of the double ends. Identify the three colours with the
three nonzero vectors of $\mathbb F_2^2$. At a corner $v$ write $p_v$
for the sum of its three incident colours. It is fixed by the counts.
It vanishes at a rainbow corner. At a double it is the lone colour.

For colours $a,b$ put $\beta(a,b)=a_1b_2$ and
$[a,b]=\beta(a,b)+\beta(b,a)$. The latter is 1 for two distinct
nonzero colours and 0 for two identical ones. Draw the cube on a
sphere. At each corner choose any cut in the cyclic order of its
three edges and list their colours $x_1,x_2,x_3$ counterclockwise
starting at the cut. Form
$$
 Q(x)=\sum_v\sum_{i<j}\beta(x_i,x_j)
                       +\sum_e\beta(x_e,x_e).
$$
Swapping two adjacent distinct colours changes the corner sum by 1.
For a rainbow corner this is just the change in permutation parity.
For a double, that change is cancelled by adding $[p_v,x_2]$, which
detects whether the lone colour is **away** from the middle. The edge
sum is constant at fixed counts, since the number of edges of each
colour is fixed. Thus $R$ on the cube differs by a constant from
$$
                     Q(x)+\sum_v[p_v,x_2].
$$

The difference of two colourings has zero sum at every vertex.
It can therefore be written $x'_e+x_e=t_f+t_g$ on the edge between
faces $f,g$. Indeed the face boundaries generate the cycle space.
The six faces have just the relation that their sum is zero, by
connectivity of the dual, and $12-8+1=5$.

Add $t$ to the four edge colours of one face. Intermediate colours
may be zero. At a corner where the two edges are consecutive in
the linear list, say $a,b$, the corner sum changes by
$\beta(a,t)+\beta(t,b)+\beta(t,t)$. Each boundary edge is first at
one end and second at the other. Hence these terms sum to exactly
the change in the edge sum. Where the chosen cut splits the two
edges, there is an additional $[p_v,t]$, since cyclically moving
the last colour $u$ to the front changes the corner sum by $[p_v,u]$.

The cut lies in the face opposite the middle edge at that corner.
Adding in the change of $[p_v,x_2]$ therefore gives the cut-free formula
$$
 R_{\rm cube}(x)+R_{\rm cube}(x')
       =\sum_v \left[p_v,\ \sum_{f\ni v}t_f\right].
$$

Only non-rainbow corners contribute. The three faces incident with
each such corner are connected by its three edges in the dual.
The union of these triangles is connected unless the only two
non-rainbow corners are opposite. Indeed any two non-opposite
vertices of the cube share a face.

In the connected case fix one face of this union at potential zero.
This is legitimate since $\sum_v p_v=0$. Compute the other potentials
along a tree of the union, adding $x'_e+x_e$ at each step.
Only edges incident with non-rainbow corners are read. A constant
corner has no changes, and at a double the entire corner is determined
by the omitted position. Linearity of the displayed formula now gives
the two tables claimed above, relative to any reference filling.
When every corner is rainbow the displayed sum is zero directly.

In the exceptional case the two opposite vertices have the same
colour multiset, by comparing the two sides of the cube. Choose a
colour absent there. The other six vertices form a hexagon, with
this colour on alternate edges. On each of the other three edges
the spoke colours at its two ends agree, since both ends are rainbow.
Read each triple in the order preceding ring edge, following ring edge,
spoke. In this fixed convention the two orders differ by exactly
one swap. Their contribution as a pair is constant. Thus the sum
for the six vertices is constant as well. This finishes the proof.

With $n,\mathcal Z$ fixed, the two omitted positions of a pure
double are functions of just the single bit $[r\in Y]$ at its star.
A function of a single bit is affine over $\mathbb F_2$. All other
terms in the equation for $k$ are fixed. In particular the
coefficients on $Y$ can be chosen from $n$ and the location of the
star at each pure double. They do not depend on how the singleton
joints are filled.

## How to use at most 84 break positions

The following finite improvement uses [cube_sign.py](../../python/cube_sign.py).
For fixed $n,\mathcal Z$ treat the two ends of each pure double
separately for a moment. At one end of a double a star specifies
one of the two slots occupied by the repeated colour. Two stars
specify both. With one star, label the two choices by the bit
indicating whether the central 11 position is selected on this side.
In an actual cover the two end bits coincide and are the break bit.

At one cube keep every colouring having the right counts and the
required occurrences at its double ends. Singleton compatibility
with other cubes is ignored. Let $d$ be the dimension of the span
over $\mathbb F_2$ of differences of the resulting vectors of end bits.
Let $b$ be the minimum number of coordinates whose XOR gives the
change in $R$ **plus** the parity of all changed double ends.
By the comparison proof this adjusted change is the theta indicator.

The checker groups all $3^{12}=531{,}441$ colourings by their corner
counts. There are 401,674 groups and 195,234 unordered pairs within
groups, of which 11,664 are theta pairs. It tries each possible single
required occurrence at every repeated corner. A second required
occurrence can only fix a bit, so cannot raise either $d$ or $b$.
The results are
$$
                   b\le2,\qquad 2d+b\le6.
$$

| Maximum $b$ over the restrictions on one table | 0 | 1 | 2 |
| --- | ---: | ---: | ---: |
| Count tables | 394,030 | 7,620 | 24 |

To reproduce this step compare the two omitted positions at each
repeated corner, recording one bit for whether the position changed.
Within a restriction there are at most two positions per
corner. Compute the rank of the columns over all pairs of fillings.
Try every set of zero, one or two columns for the theta indicator.
The 24 tables which can need two probes have only two repeated
corners, opposite one another.

Sum the 70 adjusted expressions. Every actual double bit occurs at
both ends and cancels. The reference filling at each cube may be
chosen independently. The two reference bits at a double need not
agree, and their contribution is included in the constant. This gives
a first list of at most $\sum b$ break positions.

If some of the listed bits at one cube have constant XOR over its
local fillings, remove them and adjust the constant. Continue until
no such dependence remains. Only deletions occur. If $m$ positions
remain, there are at most $d$ incident ones at each cube. Each
position has two ends. Consequently
$$
                     5m\le2\sum d+\sum b\le6\cdot70.
$$
This gives $m\le84$. The function `break_rule(n,z)` returns the bit
and the remaining set, using just the counts and star positions.

## A symmetry test without knowing the singleton choices

Let $g$ be a double transposition, or a single transposition with
reversal. Suppose it preserves $n,\mathcal Z,Y$. In reversal the
labels of a plain arc are read backwards, so a position $r$ moves
to the reversed start of $Pr$. The joint named $abcd$ moves to
$g(badc)$ in that case.

Every non-rainbow corner has its whole word prescribed. In a pair
of front cubes exchanged by the action use the actual colouring
on one and its image on the other. There is a symmetric colouring
of every fixed cube as well.

* For a double transposition the only fixed front triples use the
  three unmoved bells. On a fixed cube the colours are fixed, and
  the four outside labels are interchanged in two pairs. With
  all corners rainbow, identify those labels with $\mathbb F_2^2$
  so the involution is a translation. Colour $i\to j$ by $i+j$.
  Otherwise a pair of corners on one side has prescribed words.
  The remaining variable edges lie on at most one square. Indeed
  each vertex on the other side touching both prescribed corners
  has its third edge determined too. A change on the square exchanges
  two alternating colours, and the involution swaps both pairs of
  opposite edges. Either filling is invariant.
* For a single transposition with reversal a fixed cyclic triple
  contains the two interchanged bells and one other. The two sides
  of the cube interchange by $i\to j$ going to $j\to i$, and the
  colours undergo a transposition. In the rainbow case use the fixed
  colour on a bidirectional perfect matching of the four outside
  labels. On the remaining square use one of the other colours in
  each direction around the square. Otherwise opposite corners
  $L_i,R_i$ have prescribed words. The remaining graph is a hexagon.
  Two different fillings with the given counts must differ round
  the whole hexagon in two alternating colours. The pair of colours
  is preserved by the transposition, so is interchanged by it.
  Transposition of the edges moves three steps round the hexagon.
  The two interchanges cancel.

In the resulting balanced selection match every double and full
joint legally, choosing bobs at full joints. Allow the unique pair
at a singleton even if it is the forbidden one. This produces an
auxiliary permutation of the 840 sixes. The sign calculation $K+R+M$
still applies, since a singleton has no internal inversion.
$K$ and $M$ agree with the original, and $R$ agrees by the cube
comparison since no double end has changed.

For the double transposition the [comparison counter](../overview/exact-parts.md#two-parts)
works on the auxiliary permutation too. The forbidden target differs
from the two others by a rotation of the last three places, which
preserves the comparison. The number of flip orbits is still 120,
so the block parity is even.

For the single transposition let $A$ be reversal followed by the
swap, acting on the auxiliary starts, and let $f$ be the auxiliary
successor. Reversing an arc again gives an arc of the same type,
including the forbidden singleton case. Thus $AfA=f^{-1}$.
Both $A$ and $Af$ are fixed-point-free involutions. Fixing a start
would require three transpositions by the reversal rule
$abcdefg\mapsto g(acbedgf)$. Fixing a reversed arc would require
a fixed joint, which needs at least two transpositions. Each
involution therefore has 420 transpositions and their product $f$
is even. This proves the obstruction.

### When only the counts are symmetric

There is a more general formula for either involution if only $n$
is invariant. Compare the cover with its image. Count $J$ on one
joint per pair and count $T$ on one cube per **two-element** orbit.
Then
$$
                   k\equiv J_{\rm pairs}+T_{\rm pairs}\pmod2.
$$
In particular if $\mathcal Z$ is invariant too, **an odd number
of pairs of cubes must show the theta rearrangement** for $k$ to
be odd.

Here is the extra fixed-cube check for this formula. There are 298
invariant corner-count tables in the first case above and 556 in
the second. For every one, try all its fillings. There is a symmetric
filling. For a filling $w$ let $u(w)$ count pairs of double corners
on which $w$ and its image disagree, taking one corner per pair.
The checker verifies that $R_{\rm cube}(w)+u(w)$ has constant parity
on the table. Thus replacing the filling by a symmetric one changes
$R$ by $u(w)$ modulo two.

Now make a symmetric auxiliary selection as before. At a paired cube
the change on the replaced side costs the theta indicator plus the
number of changed double ends. At a fixed cube it costs the number
of changed double ends counted one per pair by the preceding check.
Every pair of double joints contributes the two end comparisons and
the two mixed indicators, since the symmetric selection has even
$M$. This gives exactly $J_{\rm pairs}$. The auxiliary permutation
is even by the same argument as before.

## What happens in the known patterns?

Before using singleton matching, there are 842 unordered theta
comparisons of local colourings summed over the 70 cubes and 34
representative count patterns. **All 842** are excluded by requiring
the start factors of the [common stars](../counting/product-inclusions.md).
For each pair at least one such factor is missing in one filling.
This forces $b=0$ everywhere for any actual star set with those
counts. The change of parity between two covers with the same
counts is then just $J$.

Among the 60 supplied examples there are 283 tests of the paired
formula where the counts have the indicated symmetry. The 15 with
odd parity all use a double transposition. So symmetry of the
counts alone would not suffice.

For the peal question there is a useful distinction. At fixed
$\mathcal Z$ a fully selected plain orbit meeting a star can be
broken. Only **star-free** orbits need a missing start. At a pure
double both central positions on the starred orbit have value $y$
for the break bit $y$. Of the four other positions two are fixed
at one and two have value $1-y$. Thus if a start on a star-free
orbit depends directly on that double, changing $y$ to one can
only help to omit it. The remaining conditions at the suffixes and
singletons still couple these choices. The affine sign formula alone
does not prove that an odd cover has a complete plain course.

## Reproduce

Use Python 3.10 or later with assertions enabled. For the second
command use the [pinned input](local-sign.md#reproduce).

~~~sh
python3 -B python/cube_sign.py
python3 -B python/cube_sign.py "$data"
~~~

The first command checks the local tables, the linear weights, the
restricted ranks and the fixed-cube claims. For all 195,234 pairs of
distinct colourings with matching counts, `face_change` also recovers
the face potentials and checks the identity used in the hand proof.
The second command runs the rule on the supplied examples, compares
with actual block counts and checks the 842 exclusions. No external
solver is needed.
