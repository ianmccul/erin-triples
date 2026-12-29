# A single place distinguishes odd covers within a class

For each six write down its chosen even starting row. Keep the
120 rows in which one specified bell is in one specified place.
For instance, keep the starts with the treble leading. Separately
keep the [class of the starts](../six-ends/boundary.md#forgetting-whole-orbits)
after forgetting whole plain and bob orbits.

**Theorem by finite computation.** These two pieces of information
determine the entire set of 840 starts, with only the
[known pairs of kinds 2 and 3](../cubes/orbit-classes.md#how-to-find-the-partner)
as possible exceptions. An exception is possible in the lead, fourths
or fifths. In seconds, thirds, sixths or sevenths there is **no
exception**. Neither cover is assumed to have known counts.

The same conclusion holds if the class is replaced by the weaker
[1,260 rectangle tests](../cubes/rectangle-places.md).

In particular for **any odd cover**, including a hypothetical peal,
the class and any one of the 49 choices of bell and place suffice.
The conclusion is about the starts. A Q-set can still leave the
choice of calls open. The [distance calculation](../starts/leading-distance.md)
also treats disagreements on the lists of leading starts.

Each bell appears 120 times in fourths, fifths, sixths and sevenths,
since the 840 ordered suffixes occur once each. Every fourth bell
was second at the preceding start, every second bell was leading,
and every leader was third. This gives 120 in all seven places.
An even relabelling lets us use bell 1 throughout the proof.

## The space of possible differences

Let $Z=X\mathbin\triangle Y$ for the two start sets. In the same
class, membership in $Z$ has the form

$$
             z_r = h_{C(r)}+f_{L(r)}\pmod2
$$

with one bit per plain course $C$ or bob orbit $L$. The connected
[incidence graph](../cubes/orbit-classes.md#excluding-further-starts) allows
us to fix the first plain bit to zero. On each suffix the three
bits $z_r$ sum to zero. They are either all zero, or two ones and
a zero, with the row at the zero necessarily absent in both covers.

Impose these linear equations and set $z_r=0$ wherever 1 is in
the specified place. Elimination gives the following dimensions.

| Agreement required | Binary dimension |
| --- | ---: |
| None | 197 |
| Leading | 45 |
| Fourth or fifth, specified separately | 41 |
| Leading and fourth, or leading and fifth | 40 |
| Second, third, sixth or seventh, specified separately | 4 |

In each of the two 41-dimensional spaces the projection to rows
with 1 leading is spanned by the all-ones vector. All 360 rows
with 1 leading cannot change, because the two covers supply only
$120+120$ such rows. Thus either of these places reduces to leading.

For each of the four cases of dimension four, the 15 nonzero
vectors have weight 1,152 and form a single orbit under even
relabellings fixing 1. Reversal with an odd relabelling fixing 1
interchanges seconds with thirds and sixths with sevenths. Both
representatives fail the simultaneous cover test below.

## When the leaders agree

There are 360 sixes with the treble in the front three. For such
a suffix $s$, write $d_s$ for the bit saying the start changes.
If it changes, the two chosen rows have the treble in seconds and
thirds, in some order. Thus each of those two rows has bit $d_s$
in $Z$, and the leading row is missing from both covers.

The projection to these 360 bits has rank 45. Consequently they
determine **all** of $Z$, including the changes on the other 480
sixes. Initially there are $2^{45}$ possible lists. The following
test on 240 joints cuts them down to just **370**.

Take a joint whose name starts with 1 or has 1 second. One side
of the joint has three potential starts with 1 leading. Call these
$A_0,A_1,A_2$. On the other side $T_0,T_1,T_2$, the treble is in
seconds or thirds. All six suffixes are different. The allowed
matches form a six-cycle.

Suppose two of the $T$ rows change. There must be exactly two,
since the $A$ rows are unchanged and both covers balance. Their
common count is either one or two. At count one the same $A$ must
match each changing $T$ in turn, so it has to be their **unique
common neighbour** $A_k$. At count two there must be two available
$A$ rows. If $d$ is one at $A_k$ and at either other $A_h$, neither
requirement can hold.

Thus for each $i<j$ and $h\ne k$ we forbid four simultaneous changes,

$$
       d(T_i)=d(T_j)=d(A_k)=d(A_h)=1,
$$

where $d(r)=d_{r[4\ldots7]}$ refers to the suffix of a row. This
gives $240\cdot3\cdot2=1440$ clauses. Use the 315 independent
binary equations for the projection as well. Enumerate the solutions,
excluding each returned 360-bit list before asking for the next.
Lift each solution back to $Z$ by binary elimination. Of the 370,
exactly 214 also leave fourths and fifths unchanged.

| Rows in $Z$ | Number of labelled differences in each orbit |
| ---: | ---: |
| 0 | 1 |
| 216 | 20 |
| 432 | 10 |
| 480 | 6 |
| 500 | 72 |
| 544 | 45 |
| 576 | 10 |
| 600 | 60 |
| 864 | 90 and 10 |
| 960 | 6 |
| 1,008 | 10 |
| 1,104 | 30 |

The orbits here use the 720 relabellings fixing 1, coupled to
reversal in the odd cases. The calculation checks that the whole
of each orbit is present.

## Testing both covers at once

For each representative $Z\ne\varnothing$, choose one bit $X_r$
per even row. At a suffix permit a three-bit word $w$ if both $w$
and $w\oplus Z$ have weight one there. At a joint permit a six-bit
word if both it and its translate are among the 17 allowed words.
The only symmetry used in this final test is swapping the covers.
It lets us require $X_r=1$ at one changed row. The checker generates
clauses for each local table and tests them on all possible inputs.
An alternative run uses separate incoming and outgoing plain and
bob arcs in each cover.

Only the orbit of size six with 480 rows changed can work. Its
representative can be taken to be the displayed difference of
kinds 2 and 3. In that labelling the distinguished bell is 5.
Orient the pair by choosing a row present in the supplied kind 2
and absent in the supplied kind 3, outside all exchanges. Require
it in $X$. To test whether any other solution exists, impose that
one of the following happens.

* A fixed row of kind 2 is absent.
* One side of a four-six exchange has some of its four rows
  present and some absent.

Either would be necessary to escape the indicated family. Indeed
each exchange offers two sets of four on the same four suffixes.
With all 720 fixed rows present, each of the 30 exchanges can supply
at most four starts and must supply four. If neither side is split
it must be one of the two prescribed choices. Both kinds of
departure are excluded by the test. The translate is then exactly
the complementary setting of kind 3. The two families do occur,
so the exceptions are real.

## Reproduction

[same_place.py](../../python/same_place.py) uses the [original data](../../README.md#reproduction)
only to verify and block the exceptional pair. Use Python 3.10 or
later without `-O` and `python-sat==1.9.dev27`.

~~~sh
python3 -B python/same_place.py "$data"
python3 -B python/same_place.py "$data" --arcs --solver glucose42
~~~
