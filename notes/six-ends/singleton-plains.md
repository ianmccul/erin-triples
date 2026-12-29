# Why a cover needs singleton plains

Consider any cover of Erin Triples using only plains and bobs. A
**singleton plain** is a plain at a joint with one selected source
and one selected target. It is forced by the starts. Write $E$ for
the list of **four-letter names** of these joints. No starting row
or rotation is recorded.

**Theorem by finite computation.** Every cover has a singleton plain.
In fact, at each bell at least **six** different oriented rear triples
containing that bell have a singleton plain. In total at least **fourteen**
oriented rear triples have one. These results require no symmetry and
no assumption on the known examples.

The short proof that $E$ cannot be empty has just **18 cases** after
local deductions. It answers a question raised by the
[reflection of the product sets](../counting/product-inclusions.md).
The stronger bound uses a separate search. Both calculations start
from the two allowed calls.

For a connection to parity, see the [paired heptagons](../block-parity/heptagon.md)
and [how the names recover the sign](singleton-sets.md).
The smallest values over the known count patterns are 84 names, 36
triples in total and 12 triples at a bell. It remains open whether
every odd cover has seven consecutive forced plains closing a course.

## The reflection

For an even start $r=abcdefg$ let

$$
 P r=caebgdf,\qquad B r=caebdfg,\qquad F r=caebfgd .
$$

The first two successors are allowed. The third is the remaining
target at the joint $q=caeb$. Its three sources arise by rotating
$dfg$. They must be matched to the selected targets with prefix $q$.
Each ordered suffix $defg$ takes one of its three even starts.
A joint has a common number $n_q$ of selected sources and targets.

Interchange **places** six and seven and also interchange **bells**
1 and 2 to keep the starts even. Call this operation $M$. Direct
substitution gives

$$
                 MB=BM,\qquad MP=FM,\qquad MF=PM .
$$

It permutes the sixes. It permutes source triples and the corresponding
target triples, so the reflected counts still balance. At a double
there is always a matching, since the three forbidden edges form a
permutation. A complete joint can always use three bobs. At a
singleton the sole match has to survive. It survives exactly when it
was a bob. Thus

$$
 \boxed{M(S)\text{ supports a cover}\quad\Longleftrightarrow\quad E(S)=\varnothing.}
$$

Here $S$ already supports a cover. Allow new calls after reflection.
The theorem rules this out even when one is free to change every
double and complete joint. Reading each block backwards is a different
operation, used below as a symmetry of the search.

## The 18 cases

### One oriented triple

An oriented rear triple is $T=[dfg]$, with cyclic shifts identified.
Its opposite orientation counts separately. The name $q=caeb$ fixes
$T$ since evenness of $abcdefg$ fixes the orientation of the remaining
three letters. Conversely, for given $T$ and two distinct outside
letters $e,b$, the order of $c,a$ is fixed. Thus the 840 names split
into 70 groups of 12.

Use the [local matching](../block-parity/local-sign.md#the-short-proof-of-locality)
at $T$. There are 12 input slots $(d,e)$ and 12 output slots $(x,b)$.
The permitted images have $b\ne e$ and

$$
 x=d\quad\hbox{for a bob},\qquad x=\operatorname{pred}_T(d)
      \quad\hbox{for a plain}.
$$

Take a slice at each $d$ of $T$. For the four outside letters record

* $A(e)=b$ from the source with suffix $defg$,
* $C(b)=e$ from the target with suffix $bdfg$.

Each of the eight entries has three possibilities because it cannot
equal its argument. This gives a word of eight ternary digits. The
three slice words comprise the profile of $T$. They specify selected
starts at both ends and leave only the choice of calls at complete
joints.

Assign the slots in order, taking each allowed unused output. The
190,992 permutations give 178,473 distinct profiles, of which 4,353
have no singleton plain. This enumeration checks the following small
restriction as well.

**Why only 285 words occur without a singleton plain.** Regard the
two maps as sets of pairs $(e,b)$, using $(e,A(e))$ and $(C(b),b)$.
A pair can occur in their symmetric difference only at a double.
Indeed, a singleton bob aligns the two entries and a complete joint
uses both in every slice. The matrix of joint counts has row and column
sums three. So no two doubles share either index. The symmetric
difference must be a partial matching. Testing the $3^8$ words gives

| Pairs only on each side | Words |
| ---: | ---: |
| 0 | 9 |
| 1 | 216 |
| 2 | 60 |

All 285 occur in the 4,353 profiles.

### One ordered last pair

Now fix the last two bells $fg$. Each of the five possible $d$ gives
a slice at $[dfg]$. A word at $d$ specifies two starts for every other
letter $e$ among the five. The outgoing digit at $e$ determines the
second bell of the start with suffix $defg$. The incoming digit indexed
by $e$ determines the third bell of the start with suffix $edfg$.
Either piece of information chooses exactly one even rotation.

The word at $e$ specifies the very same two starts in reverse order.
Insist on both agreements at each meeting. With the 285 words available,
the numbers of compatible arrangements on $m$ of the five slices are

| $m$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Arrangements | 1 | 285 | 9,057 | 29,976 | 10,800 | 1,290 |

### Consistency between pairs and triples

Use 42 lists of pair arrangements and 70 lists of triple profiles. Each
of the $42\cdot5=70\cdot3=210$ incidences shares one whole word.
Delete an entry in a list if a neighbouring list has no surviving entry
with that word. Iterate to stability. This never removes part of an
actual cover. It leaves

* 804 arrangements at each pair,
* 1,716 profiles at each triple,
* 180 possible words at each incidence.

At the pair $12$ the even permutations of the other five labels act
on the 804 arrangements with **18 orbits**. Fix one representative at
a time, repeating the same deletion rule. In each case a list becomes
empty. This completes the proof for $E=\varnothing$. It uses neither a
guess of any count pattern nor branching at a second pair.

## A bound at each bell

Fix bell 1 by relabelling. Of the 70 triples, 30 contain it. Call
a triple exceptional if it contains a joint in $E$. Suppose exactly
$k$ of the 30 are exceptional. The other 40 triples are unrestricted.
Use all permutations of the six remaining bells. For an odd one $h$,
read the blocks backwards as well. On a start the resulting action is

$$
                 abcdefg\longmapsto h(acbedgf).
$$

A plain remains a plain, a bob a bob. A name $q$ becomes
$h(q_2 q_1 q_4 q_3)$ and the rear triple is reversed and relabelled.
This follows by applying the action to the two ends of an arc in
reverse order. It is checked on every allowed arc.

The 12 ordered pairs involving 1 are the vertices of a graph. Each
$[1fg]$ connects $1f$ to $g1$. The graph is $K_{6,6}$ with a perfect
matching removed. Its vertices account for 240 of the 840 suffixes.

1. At each vertex choose compatible 285-word slices for its
   unexceptional edges. At an exceptional edge the slices already
   chosen prescribe some of its digits by agreement on the two starts.
   Retain just these digits.
2. For each edge, use the profiles of the correct kind, 4,353 or
   174,120, and project onto the data retained at its two ends.
   The third slice, at $fg$, is free in this test. Require the two
   vertex choices to be compatible by this projection.
3. Choose a first vertex with no exceptional edge. Such a vertex exists
   for $k\le5$ since each edge uses only two vertices. Take orbits of
   its 1,290 arrangements under even relabellings fixing 1, that
   ordered pair and the set of exceptional edges. Try each representative.
   Thereafter branch on a vertex with fewest surviving choices,
   deleting incompatible neighbours after each assignment.
4. Pass the known starts to the full 840 suffix and 840 joint lists.
   Each suffix permits exactly one of three starts. A joint permits
   the 17 [local states](boundary.md#one-product-three-different-roles)
   obtained by allowing each source to be absent, plain or bob and
   prohibiting repeated targets. Forbid the three singleton-plain
   states at the unexceptional triples through 1. Every start bit
   occurs at a suffix, a source joint and a target joint. Propagate
   all forced bits to the other two lists until stable.
5. An empty list rejects the assignment. Otherwise try the remaining
   choices at a suffix separately and propagate again. Reject if
   every choice there leads to an empty list. A surviving assignment
   would make the check report `undecided`. There are none in the
   completed rows below.

| $k$ | Orbits of exceptional sets | Leaves | Leaves requiring step 5 |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 3,851 | 0 |
| 1 | 1 | 15,818 | 0 |
| 2 | 4 | 284,588 | 0 |
| 3 | 13 | 4,656,103 | 5 |
| 4 | 58 | 89,267,445 | 52 |
| 5 | 235 | 65,324,518 | 677 |

Leaves are full vertex assignments after the two symmetry reductions.
At $k=5$ the checker also runs step 4 on partial assignments before
branching at either of the final two vertices. A contradiction skips
the whole branch, which is why the last line has fewer leaves.
The 235 cases cover all $\binom{30}{5}=142,506$ exceptional sets.
Thus there must be at least six exceptional triples at each bell.
Summing over the seven bells counts each exceptional triple three times,
so there are at least $42/3=14$ in all.

Every singleton plain is on a joint with **no** nonzero product
$Z_r$. The theorem forces some plain arcs away from the products.
It leaves open whether all the arcs of a single plain course must
occur together in an odd cover.

## Reproduce

Use Python 3.10 or later and C++20 with assertions enabled. There are
no input files. The first command alone verifies the 18 cases.

~~~sh
python3 -B python/singleton_plains.py
g++ -O3 -march=native -std=c++20 cpp/singleton_search.cpp -o /tmp/erin-plain
python3 -B python/singleton_plains.py --solver /tmp/erin-plain --through 5
~~~

[The Python program](../../python/singleton_plains.py) generates every local profile,
conversion table, joint and orbit. The [search](../../cpp/singleton_search.cpp)
uses [this propagation code](../../cpp/singleton_joints.hpp). The `--first` and
`--through` options select inclusive endpoints. The default upper
endpoint is 3. The larger runs take substantially longer.
