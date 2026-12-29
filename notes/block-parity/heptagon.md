# A plain course and its paired heptagon

Can the quadratic product that breaks a course also explain why an odd
cover must contain one? The following formula would give that proof.
It works on every cover having one of the 34 known patterns of joint
counts. **The unrestricted formula is a conjecture.**

### The test in ringing terms

1. Look for complete plain courses where all seven plains are
   [singleton plains](../six-ends/singleton-plains.md). Each such plain has just
   one source and one target at its joint. The course is a separate
   block, whatever choices are made at complete Q-sets.
2. For each of these courses write the seven bells round a heptagon
   in plain-course order. Read every third bell to get a second
   seven-cycle, as specified below.
3. Mark the vertices of the second cycle whose starting rows were
   selected. Add up the edges with **both** ends marked, including the
   closing edge. Call the total over the qualifying courses $H$.

**Step-three conjecture.** For a bobs-only Erin cover with $k$ round
blocks,

$$
                       \boxed{k\equiv H\pmod2.}
$$

If true this would preclude a peal. An odd sum needs a contributing
course, and a course closes after seven of the 840 sixes. The conjecture
is stronger than the original question. A counterexample to this
identity need not be a peal.

Counting [when the same bell leads](rear-pairs.md) at two related
six starts separates two effects in the known patterns. One parity
counts the qualifying courses. A second counts the missing edges on
their paired heptagons. A [further test](leader-parity.md#a-further-test-on-the-known-patterns)
reads the parity of the arrow count in the diagram below.

A [test on just three joints](pentagon.md) gives the same answer
edge by edge in every known pattern. It also leads to forced blocks
of five bobs.

## How to pair the cycles

For an even six start $r=abcdefg$ the two allowed successors and the
excluded third target at the same joint are

$$
       Pr=caebgdf,\qquad Br=caebdfg,\qquad Fr=caebfgd .
$$

Think of $F$ as an auxiliary permutation. Its edges are never calls.
The following words put the two seven-cycles in a particularly simple
form.

| Permutation | Word read around the heptagon | Effect of one step |
| --- | --- | --- |
| $P$ | $b\,a\,c\,e\,g\,f\,d$ | Shift left by one |
| $F$ | $b\,a\,c\,e\,f\,g\,d$ | Shift left by one |

Read the first word in steps of three, starting at $f$. This gives
$f\,a\,g\,b\,e\,d\,c$. Interpreting that in the second order gives
the starting row $Tr=afgcbed$. Direct substitution gives

$$
           T^3=1,\qquad F T=T P^3 .
$$

Thus $T$ pairs the 360 plain courses bijectively with the 360 forbidden
cycles. It commutes with reading a six backwards, whose effect on places
is $abcdefg\mapsto acbedgf$. No head or numbering of the course is
needed. For example, for the course containing 1234567 the first word
is `2135764` and the second is `6172543`. The paired cycle of starts
in $F$ order is

~~~text
1673254   7126543   2751436   5247361   4532617   3465172   6314725
~~~

The seven rows can be read directly from the selected starts. If they
are all present the score is seven. If exactly two adjacent rows are
present the score is one.

### Why step three has so few competitors

Suppose the pairing of courses is to commute with every even relabelling.
The rotations of one plain word give seven even relabellings preserving
that course. They must also preserve its partner. A generator must
therefore rotate the forbidden word by a fixed nonzero amount. The word
has to be read in constant steps on the original heptagon.

The two word conventions differ by a transposition. So the permutation
of the seven positions induced by the step must be odd. Multiplying
indices modulo seven by 1, 2 or 4 is even and multiplying by 3, 5 or 6
is odd. This leaves exactly **three** equivariant pairings. Even
relabellings act transitively on the plain courses, so the step cannot
vary between courses.

There is a [geometric way to distinguish step three](../six-ends/course-surface.md)
without using any cover. Join plain courses sharing a six. Among the
51 furthest from a course take the seven that have four neighbours
in that layer. Their cycle is its step-three partner.

In kind 50 the three choices give totals **7, 36, 0** in order. Bobbing
all complete Q-sets gives 47 blocks. Only step three passes.

## Where the product comes in

Let $X_r$ be the chosen-start bit and put $D=P^{-1}B$. Recall the
[star](../six-ends/boundary.md#one-product-three-different-roles) at position $h$,

$$
           Z_h=X_{Bh}X_{B^{-1}Ph}=X_{Bh}X_{D^{-1}h}.
$$

For $h=DTr$ the ends are $FTr$ and $Tr$. Thus **every edge counted on
the paired cycle is exactly one of the original products**,

$$
              X_{Tr}X_{TP^3r}=Z_{DTr}.
$$

In fact $r\mapsto DTr$ is a permutation of the 2,520 positions. Before
we restrict the plain courses, the 360 paired cycles account for all
stars, each exactly once.

For a plain course $C$ let $I_C$ be one if its seven starts are selected
and all seven outgoing joint counts are one. Then

$$
              H=\sum_C I_C\sum_{r\in C} Z_{DTr}.
$$

This separates the course which is forced from the positions where
the products occur. At the seven singleton joints of a qualifying
course **every star vanishes**. The paired positions can have stars.

## Proof for all known count patterns

The input for this part is the [60 supplied examples](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
The [fixed-count enumeration](local-sign.md#what-the-census-check-establishes)
gives all starts with any of their 34 inequivalent integer count vectors.

For each vector, first discard a candidate course if any of its seven
counts differs from one. For the others test the seven starts **together**.
For each independent component intersect the sets of its settings that
supply each required start. Any empty intersection makes the course
impossible. A start outside all variable positions must already be
present. These tests are necessary and sufficient because the components
are independent. In this calculation every possible qualifying course
turns out to be present in every setting of its count vector.

Only three patterns have any such courses. In the table the last
three columns count the positions $DTr$ on their paired cycles by
the size of the joint at that position.

| Kind | Qualifying courses | Paired positions | Empty | Singleton | Double |
| --- | ---: | ---: | ---: | ---: | ---: |
| 14, family A | 3 | 21 | 0 | 0 | 21 |
| 32 | 12 | 84 | 12 | 72 | 0 |
| 33, family B | 12 | 84 | 0 | 72 | 12 |

For the other 31 patterns $H=0$. The [independent count of signs](../../python/check_fields.py)
gives only even covers there. Kind 32 is even and has $H=0$ because
a product requires a joint of size at least two. A has one set of
starts in a fixed labelling. All 21 indicated positions are stars at
00 in the [joint table](../six-ends/boundary.md#one-product-three-different-roles).
Thus $H=21$, agreeing with the odd sign.

### Why B works

Exactly one position per qualifying course can contribute. Those
twelve positions are the twelve original stars denoted by $o$ in
[the four-point calculation](../six-ends/boundary.md#why-the-ambiguity-occurs-only-once).
At each of the four points there are three potential incoming arrows.
A pair of them contributes its original star precisely when **neither**
arrow is present. If $d_i$ arrows arrive at point $i$ and $m$ arrows
are present altogether, then

$$
 \begin{aligned}
 H&=\sum_{i=0}^3\binom{3-d_i}{2}\\
  &=12-2m+\sum_{i=0}^3\binom{d_i}{2}\\
  &\equiv k\pmod2.
 \end{aligned}
$$

The last equality is the [arrow rule](local-sign.md#four-points-describe-this-whole-pattern).
This also explains a useful cancellation. Adding one arrow removes
two contributions unless another arrow has already removed a common
one. The shared loss is exactly what changes parity.

| $H$ | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Diagrams | 6 | 24 | 32 | 36 | 36 | 16 | 12 | 1 |

The checker tests the twelve identities and counts actual cycles for
each of the 163 diagrams. It verifies that none of the other independent
components changes the relevant products or the sign. Each diagram
gives 4,096 start sets in this labelling. Changing the choice on a
complete Q-set is a 3-cycle, so all choices have the same sign.

The identity therefore holds for **28,658,395,895,718 labelled start
sets**, of which 65,372,400 are odd. Both sides commute with even
relabelling and with an odd relabelling combined with reversal. No
claim of completeness for the 34 patterns is needed for this count.

## A smaller implication to try to prove

Say that $A_i(r)$ holds when the specific arc $P^i r\to P^{i+1}r$
is used at a singleton joint. With $V_r=X_{Tr}X_{FTr}$, consider

$$
             V_r A_0(r)A_1(r)A_3(r)=1
       \quad\Longrightarrow\quad I_{C(r)}=1 .
$$

This holds term by term throughout the known patterns. There is a
second choice of positions, $1,2,6$, obtained by reversal and a change
of the starting point. Of the 35 choices of three indices, exactly
these two work throughout the patterns. Every one of the 21 choices
of two positions has a counterexample. These are tests of a **pointwise
implication**, stronger than requiring a parity identity after summing.

To verify this, at every $r$ outside a qualifying course, require the
two factors of $V_r$ and the two ends of each proposed singleton arc.
Check that the relevant counts are one. Intersect component settings as
above. One successful intersection disproves that choice of positions.

The implication itself is still open for arbitrary covers. Even proving
it would leave a second step, explaining why the sum of those local
terms has parity $k$. Ordinary propagation of the joint and suffix
conditions from the three specified arcs and the two factors leaves
many choices.

## Two tempting simplifications fail

**Counting every forced plain course.** The supplied kind 36 has
32 blocks with all complete Q-sets bobbed. Its single forced plain
course would contribute three. Some of its joints have more than one
source. It has no qualifying course, so the step-three score is zero.

**Keeping just the seven names.** If all seven joint names of a
candidate course are [singleton plains](../six-ends/singleton-sets.md), its
seven indicators are all equal. At each of the joints either that
particular plain is selected, or both its ends are absent. The common
value can be zero.

Here is a reproducible example. In kind 23 make the following change
of starting rows, one per column.

| | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Remove | 1246537 | 1247356 | 2416375 | 2417563 |
| Insert | 2416537 | 2417356 | 1246375 | 1247563 |

The counts stay the same. Bobbing all complete Q-sets gives 52 blocks
and no plain course. The only candidate with all seven names present
is the course through 1234567. Here are its starts and the actual
sources used at those seven joints.

| Candidate | Name | Actual source |
| --- | --- | --- |
| 1234567 | 3152 | 1237546 |
| 3152746 | 5371 | 3156724 |
| 5371624 | 7563 | 5372641 |
| 7563412 | 6745 | 7562431 |
| 6745231 | 4627 | 6743215 |
| 4627153 | 2416 | 4623175 |
| 2416375 | 1234 | 2417356 |

All seven candidates are absent. The paired score of this apparent
course is **one**, so including it would predict the wrong parity.

## Reproduce

[heptagon.py](../../python/heptagon.py) needs only Python 3.10 or later, the
neighbouring source files and assertions enabled. The first command
uses no examples. It verifies the geometry and constructs A and B from
the two [product tests](../six-ends/boundary.md#two-lists-of-products-that-force-odd-parity).
The second command uses the [pinned input](local-sign.md#reproduce)
to check all 34 count patterns and both counterexamples.

~~~sh
python3 -B python/heptagon.py
python3 -B python/heptagon.py "$data"
~~~
