# Signed rectangles and cycles of bells

For each [rectangle](orbit-rectangles.md) of four possible starts,
add the two opposite selection bits and subtract the other two.
Read the result as an integer. Carry each sign with its row under
a permutation of the bells.

Do these numbers admit a symmetry which the actual starts lack?
There is one easy way. Make the cover entirely from whole plain
courses and blocks of five bobs. All the signed numbers then vanish.
The [zero case](orbit-rectangles.md#checking-the-zero-list-on-covers)
has just one design up to relabelling and 126 labelled images.

**For a relabelling of odd prime order this is the only way.**
The calculation below gives the following numbers for each *specified*
permutation. It allows independent changes of call at every complete
Q-set. The two middle columns count disjoint cases.

| Bell permutation | [Starts unchanged](../exact-parts/start-symmetry.md#direct-counts) | Starts changed, all signed sums unchanged | Total |
| --- | ---: | ---: | ---: |
| $(123)$ | 0 | 126 | 126 |
| $(123)(456)$ | 90,816 | 126 | 90,942 |
| $(34567)$ | 793 | 125 | 918 |
| $(1234567)$ | 36 | 126 | 162 |

Of the 126 labelled sets formed from whole orbits, one already has
the specified fivefold symmetry. None has either of the specified
threefold symmetries or the sevenfold symmetry. The small
[check of the examples](../../python/check_signed_cycles.py) constructs them all.

## Consequence for a peal

**In every cover with an odd number of round blocks the signed sums
and the starts have exactly the same symmetries.** Indeed the
[reflection calculation](signed-reflection.md) excludes every
involution from the group of the signed sums. The group therefore
has odd order. Every element then has order 1, 3, 5 or 7, as is
seen by writing out its disjoint cycles on seven bells. The extra
examples in the table all have $60+84=144$ blocks. Thus every
symmetry of the sums fixes the starts. The converse follows at
once by taking signed sums.

A peal has just one block. Since its [starts must be completely
asymmetric](../exact-parts/start-symmetry.md), its signed sums must be asymmetric
as well. In other words, the 5,040 ways to rename the bells,
including reversal for an odd renaming, must give 5,040 different
lists of signed answers. This test leaves open the existence of
an asymmetric peal. It also leaves open whether *unrelated* sets
of starts can have the same nonzero list. The [remaining calculation
for orders two and four](signed-twice.md) extends the equality of
symmetry groups to every cover except the 144-block design.

## Put integers on the courses and orbits

Let $g$ be the bell permutation, of prime order $p$. It is even in
all the cases in this note. Write $C(r)$ and $L(r)$ for the plain
course and bob orbit through a possible even start $r$. As in the
[reflection argument](signed-reflection.md), regard $r$ as the edge
joining these two vertices.

Let $X_r$ say whether $r$ is a chosen start. If the signed numbers
are invariant under $g$, the [signed difference theorem](orbit-rectangles.md#signed-rectangles)
gives integers $v_i$ at the vertices such that
$$
         X_r-X_{gr}=v_{C(r)}-v_{L(r)}.                    \tag{1}
$$
The graph is connected, so these integers are unique up to adding
a constant. On summing (1) over all powers of $g$, the left side
vanishes. Thus at every vertex the same integer $K$ occurs in
$$
                    \sum_{j=0}^{p-1} v_{g^j i}=K .
$$
Adding one to all the $v_i$ adds $p$ to $K$.

A seven-cycle fixes three plain courses. A five-cycle fixes four
bob orbits. At any fixed vertex $K$ is a multiple of $p$ and we
can take $K=0$. To see why this also works for a single three-cycle,
bring in the calls.

## An integer at each joint

Use $A_r$ for a plain from $r$ and $B_r$ for a bob. Put
$a_r=A_r-A_{gr}$ and $b_r=B_r-B_{gr}$. Thus $a_r+b_r=X_r-X_{gr}$.
At the joint with source $r$ we have
$$
             v_{C(r)}-a_r=v_{L(r)}+b_r.
$$
The common value is the same for all three sources. Indeed let
the plain from $r$ and the bob from $s$ end at the same row $t$.
Then $a_r+b_s=X_t-X_{gt}=v_{C(r)}-v_{L(s)}$. This links the three
sources cyclically. Call their common value $v_J$.

The sum of $v_J$ over all $p$ powers of $g$ is again $K$, by
cancelling the $a_r$ terms. For $g=(123)$ the joint named `4567`
is fixed. Thus $3$ divides $K$ and we can take $K=0$. For
$g=(123)(456)$ there is no fixed joint. The three cases to test
are $K=-1,0,1$.

## An invariant set of auxiliary starts when $K=0$

On each orbit of vertices find integers $T_i$ by walking round the
orbit and subtracting the $v_i$. The total to be subtracted is zero.
Set the minimum in each orbit to zero. Do the same at the joints.
This gives
$$
                 v_i=T_i-T_{gi},\qquad \min_j T_{g^j i}=0.
$$
Equation (1) now says that the following number is invariant under $g$.
$$
                 W_r=X_r-T_{C(r)}+T_{L(r)}.
$$
**This is a bit.** To obtain the lower bound zero, use an image of
$r$ at which $T_C=0$. To obtain the upper bound one, use an image
at which $T_L=0$. These may be different images.

The same argument makes $A_r-T_C+T_J$ and $B_r-T_J+T_L$ invariant
bits. They describe legitimate calls on $W$. Their sum at a source
is $W_r$. At a target the terms at the common joint cancel as well,
giving $W$ at that target. In particular the 17 possible choices at
a joint apply to $W$ too. **No one-start-per-six condition is used
on $W$.** It is $X$ that has to use each ordered last four exactly
once.

If all $T_i$ vanish then the starts are invariant. Otherwise we
look for nonzero $T$ and use the following small bound.

### How big can $T_i$ be?

For any power $h$ of $g$ let $d_i=T_i-T_{hi}$. Across an edge $r$
the two $d$ values differ by $X_r-X_{hr}$, hence by at most one.
They vanish on vertices fixed by $g$. Also they sum to zero on each
orbit. If $D$ denotes graph distance, it follows that
$$
 |d_i| \le \frac1p \sum_{j=0}^{p-1}D(i,g^j i).
$$
Indeed subtract the average of the $d$ values on that orbit.
Use also the distance to the nearest fixed vertex when one exists.
Choosing $h$ to take $i$ to a vertex with $T=0$ gives these same
bounds on $T_i$.

For the Boolean calculation use one bit per possible positive level
of $T_i$. Say that level $m$ is reached when $T_i\ge m$. Require
levels below a reached one to be reached too. To impose
$T_C-T_L=X_r-W_r$, require the following at every level.

* If $C$ reaches $m$ then $L$ reaches $m-1$.
* If $C$ reaches $m$ and $L$ does not then $X_r=1,W_r=0$.
* If $X_r=1,W_r=0$ and $L$ reaches $m$ then $C$ reaches $m+1$.

Interchange the vertices and the two bits and impose those rules
as well. Level zero is always reached.

## A second calculation for three-cycles

Use (1) directly and work with the three integers $v_i,v_{gi},v_{g^2i}$
as one choice. They sum to $K$. Their largest and smallest differ by
at most the distance from $i$ to $gi$, since (1) bounds the difference
along any edge by one. On each orbit of three rows also choose the
three start bits. Given the three integers at one end and the three
bits, (1) specifies the three integers at the other end. Make this
test in both directions.

For a single three-cycle, suffix `4567` is fixed and its three
possible starts are permuted cyclically. Apply a power of $g$ to put
the chosen one at rounds. This works for both calculations. For a
double three-cycle the first row remains unrestricted.

## Checking a smaller set of starting cases

Use the permutations taking $g$ to any of its nonidentity powers,
including reversal on odd relabellings. They permute the $T_i$
because $X$, $W$ and the vertices in the preceding construction are
carried along together. In particular the equations for the starts
and the normalization by minima are preserved.

Each of the [lists of starting cases](../../python/signed_cases.py) is a list
of representatives of orbits under these permutations. Check that
if every height in these orbits vanishes, all heights must vanish.
To do this use two sets of equations on the $v_i$.

1. The sum on every vertex orbit under $g$ is zero.
2. The sum of $v_C-v_L$ over the three starts of any suffix is
   zero, since both sets of starts in (1) have size one there.

Elimination modulo 11 gives an upper bound on rational dimension.
The following numbers are the bounds before imposing any zeros and
then after each successive orbit. Vertex numbers start at zero,
with plain courses first, then bob orbits. Within each list sort by
the lowest row in the orbit.

| Generator | Orbit representatives | Dimension bounds |
| --- | --- | --- |
| $(123)(456)$ | 378, 369, 362, 19, 411, 506, 382 | 132, 108, 84, 60, 36, 12, 4, 0 |
| $(34567)$ | 437, 360, 77, 74, 0 | 156, 124, 92, 60, 28, 0 |
| $(1234567)$ | 2, 373, 368, 364, 362 | 168, 132, 96, 60, 24, 0 |

Take the first orbit in the list with a positive height. By relabelling
we may put a positive height on its listed vertex $i$. By a further
power of $g$, choose the last positive height before a zero on that
cycle. Thus $T_i>0$ and $T_{gi}=0$ can be imposed together.
Equivalently for the direct triples calculation we may require a
positive $v_i$. A nonzero triple summing to zero has a positive entry.

## Reproduction

Use Python 3.10 or later with `python-sat` and assertions enabled.
Each test on $X$ imposes the actual suffix and joint rules, requires
changed starts and excludes the 126 explicit unions of whole orbits.
The first command uses only the standard library. It checks all 126
examples, every pair of height ranges up to seven, and the case
reductions by eliminating a second time modulo 101. In the remaining
commands a solver result of `UNSAT` excludes every further answer in its
case. The calculation uses the Boolean solver's answer directly.

~~~sh
python3 -B python/check_signed_cycles.py
python3 -B python/signed_cycles.py single
python3 -B python/signed_cycles.py single --triples 0 --arrows
python3 -B python/signed_cycles.py double --triples -1
python3 -B python/signed_cycles.py double --triples 1
python3 -B python/signed_cases.py double
python3 -B python/signed_cases.py five
python3 -B python/signed_cases.py seven
~~~

Further checks replace the matching clauses by explicit calls.
For the double three-cycle at $K=0$ the second check uses integer
triples throughout. For five and seven it drops the matching test
on the auxiliary starts. All three leave the same exclusions.

~~~sh
python3 -B python/signed_cases.py double --triples --arrows
python3 -B python/signed_cases.py five --arrows --no-match
python3 -B python/signed_cases.py seven --arrows --no-match
~~~
