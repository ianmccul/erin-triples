# The surface of the 360 plain courses

Why pair a plain course with a particular cycle of seven forbidden
steps? There is a way to find the [step-three partner](../block-parity/heptagon.md)
using only the sixes in common between courses. It uses no examples
of covers.

**Choose a plain course. Join two courses if they share a six.** Of
the 359 other courses, 51 are at distance four, the maximum distance.
Keep those having exactly four neighbours among the 51. The seven
survivors form a cycle. This is the desired partner.

This gives a geometric interpretation of the conjecture. It proves
which cycle the rule selects. **It remains to prove the parity rule.**

## How to draw the graph locally

Let $C(r)$ be the plain course containing the even start $r=abcdefg$.
For each ordered suffix $defg$ there are three such starts, obtained
from one another by cyclically permuting $abc$. Their courses form
a triangle. Colour these 840 triangles black.

Write $P,B$ for the plain and bob permutations, $D=P^{-1}B$ and
$F=PD^{-1}$ for the forbidden step. We have

$$
    Pr=caebgdf,\quad Br=caebdfg,\quad Fr=caebfgd.
$$

The three possible sources at a joint are $r,Dr,D^{-1}r$. Applying
$P^4$ to them gives three starts of one six. In fact $P^4 DP^{-4}$
rotates the front three places. Thus the joints and black triangles
correspond bijectively. Write $J(r)$ for the black triangle at the
outgoing joint of $r$. The triangle for the **six starting at** $r$
is $J(P^3r)$ since $P^7=1$.

Direct a side of $J(r)$ by the rule

$$
            e(r)=(C(r),C(Fr))=(C(r),C(D^{-1}r)).
$$

At the course $C(r)$ let $r_i=P^i r$, $b_i=C(D^{-1}r_i)$ and
$a_i=C(Dr_i)$. The 14 neighbours in order round the course are

~~~text
    b0 a0   b2 a2   b4 a4   b6 a6   b1 a1   b3 a3   b5 a5
    └─┬─┘   └─┬─┘   └─┬─┘   └─┬─┘   └─┬─┘   └─┬─┘   └─┬─┘
      0       2       4       6       1       3       5
~~~

The lower numbers identify the black triangles. The 14 entries are
distinct, as can be checked at rounds alone since even relabellings
act transitively. Each side therefore occurs in exactly one black
triangle and has a unique directed name $e(r)$.

The gaps between successive black triangles are also triangles.
Indeed $W=PF=P^2D^{-1}$ has order three. The sides $e(x),e(Wx),e(W^2x)$
join head to tail since $C(Wx)=C(Fx)$. Colour these triangles white.
An incoming side at $C(r)$ from $a_i$ is $e(Dr_i)$. The next side
of its white triangle is $e(WDr_i)=e(r_{i+2})$, going to $b_{i+2}$.
This gives exactly the gaps in the displayed order, including the
last one.

The triangles therefore give a closed surface. The link of every
vertex is one 14-cycle, every edge belongs to one triangle of each
colour, and orienting the black triangles along the arrows and the
white triangles against them gives a consistent orientation. The graph
is connected by the distance calculation below. The Euler characteristic
is $360-2520+1680=-480$, so the genus is 241.

## Forbidden steps go straight on

At $C(r)$ the side $e(r_i)$ leaves for $b_i$. Its predecessor along
the forbidden cycle comes from $C(F^{-1}r_i)=a_{i-1}$. These neighbours
are **opposite** in the link. Thus the 360 cycles of $F$ are the 360
straight lines of the surface, each closing after seven steps. Each
edge lies on one line. Seven lines pass through each vertex.

This description can be read without knowing the names of any arrows.
In the graph made from common sixes the subgraph induced by the
neighbours of a vertex is exactly the 14-cycle above. In particular
it determines which sides are opposite.

## How a cover marks the surface

1. Each black triangle chooses one of its corners, specifying the
   selected start of its six. Choosing $r_i$ at $C(r)$ in triangle
   $J(r_{i+3})$ marks the diameter from $a_{i-1}$ to $b_i$ there. The
   two neighbours of this triangle, $b_{i+3}$ and $a_{i+3}$, lie halfway
   along the arc from $a_{i-1}$ to $b_i$ in the indicated link order.
2. A marked diameter supplies an outgoing end on one side and an
   incoming end on the opposite side. On the directed side $e(x)$ the
   two indicators are $X_x$ at its tail and $X_{Fx}$ at its head.
3. Inside each black triangle match the outgoing to the incoming ends.
   The two numbers must agree. Matching two ends of the **same side**
   would be $F$ and is forbidden. A match at the same corner is a
   plain and the remaining option is a bob. This is exactly the
   [joint test](boundary.md#one-product-three-different-roles).
   Following diameters and matches traces the round blocks.

A side marked at both ends contributes one to the count $z$ because
$X_xX_{Fx}=Z_{Dx}$. A vertex supplies a complete course of singleton
plains precisely when all seven diameters there are marked and each
of its seven black triangles has no further marked ends. The ends
at that vertex have to be matched in pairs. This makes a separate
block of length seven.

## Which straight line to count

For any fixed vertex, breadth-first search in the graph of common
sixes gives the following counts.

| Distance | 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Courses | 1 | 14 | 98 | 196 | 51 |

For every vertex at distance four count its neighbours also at
distance four.

| Neighbours in the last layer | 0 | 2 | 4 | 6 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Courses | 2 | 21 | 7 | 14 | 7 |

The seven with four neighbours induce a straight heptagon. For the
course through rounds the calculation gives this cycle in order.

| Start naming the directed side | Least start in its tail course |
| --- | --- |
| 1673254 | 1673254 |
| 7126543 | 1674235 |
| 2751436 | 1376245 |
| 5247361 | 1364752 |
| 4532617 | 1726534 |
| 3465172 | 1623745 |
| 6314725 | 1673542 |

Its first row is $T(1234567)$ where $T(abcdefg)=afgcbed$.
Since $FT=TP^3$, all seven sides are $e(Tx)$ for $x$ in the original
course. The transitive relabelling action gives the same result at
every vertex. The other two equivariant pairings in the
[heptagon calculation](../block-parity/heptagon.md#why-step-three-has-so-few-competitors)
are geometrically different. Step five has distance three and step
six has distance four with six neighbours in the last layer.

**The open step in this language.** For each vertex supplying a
complete course of singleton plains, count the sides marked at both
ends on its paired straight line. Prove that the sum has the same
parity as the number of round blocks. This is exactly the step-three
conjecture. The [five-pair theorem](../block-parity/pair-sign.md) gives a formula for
the latter parity without tracing blocks. For non-existence it would
suffice to show that this formula gives zero whenever no plain course
is forced.

## Reproduce

[course_surface.py](../../python/course_surface.py) constructs the graph directly
from common suffixes and checks every face, link, straight line and
distance table at all 360 vertices. The second command optionally
checks the geometric score on the [60 examples](../block-parity/local-sign.md#reproduce).
The calculation for **all** covers with those joint counts is in
[heptagon.md](../block-parity/heptagon.md#proof-for-all-known-count-patterns).

~~~sh
python3 -B python/course_surface.py
python3 -B python/course_surface.py "$data"
~~~
