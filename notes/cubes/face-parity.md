# Removing the contribution of the forbidden pairs

For a bobs-only Erin cover write $k$ for the number of round blocks,
$X_r$ for the bit indicating selection of start $r$ and

$$
 z=\sum_r X_r X_{Fr}=\sum_r Z_r
$$

for the number of selected pairs joined by the forbidden successor. The
correspondence with the [original stars](../six-ends/boundary.md#one-product-three-different-roles)
is $X_rX_{Fr}=Z_{Dr}$. Here is a decomposition valid for **every** cover.

**Theorem.** There are 204 bits $d_i$ read from the joint-count parities
alone, and 204 linear forms $\ell_i$ in the starts, such that

$$
               \boxed{k\equiv z+\sum_{i=1}^{204}d_i\ell_i(X)\pmod2.}
$$

Each $d_i$ is the parity of selected colours at four corners of a square
face of a front cube. Holding these face parities fixed makes $k+z$ a
linear function of $X$. In particular the integer counts may change.
The [construction](../../python/face_form.py) gives every coefficient and checks
the identity on a space larger than the covers. On this binary linear
space the number 204 is optimal for the correction to $z$.

The [reflection argument](face-reflection.md) and [rank calculation](face-rank.md)
give hand proofs of the vanishing and the dimension count. The same
correction has a shorter description as [four pair counts](../block-parity/pair-sign.md).

**Exhaustive result.** If the face sums agree with those of any known
cover, the integer count pattern is one of the known 34. In particular
if every face sum vanishes, the cover has even block parity. A
[separate check](face-support.md) shows that an odd cover needs at least
fourteen front cubes with nonzero face sums.

## The link with the proposed non-existence proof

The [step-three pairing](../block-parity/heptagon.md) partitions the $z$ contributions
among all 360 plain courses. The conjectured score $H$ keeps just the
contributions paired with courses made entirely of singleton plains.
The exact remaining question is whether

$$
             \sum_i d_i\ell_i(X)
           \ \equiv\ \sum_{C:I_C=0}\ \sum_{r\in C}Z_{DTr}\pmod2 .
$$

This is the parity of the contributions discarded by the heptagon rule.
It holds for all 34 known count patterns. No equality of this kind for
arbitrary covers is assumed below.

## First identity by hand, using the reflected starts

Let $P,B,F$ be the three successors of $abcdefg$,

$$
         caebgdf,\qquad caebdfg,\qquad caebfgd
$$

respectively. For $A=P,B,F$ put $z_A=\sum X_r X_{Ar}$, so $z=z_F$.
Write $q(X)$ for the [mark formula](../six-ends/boundary.md#the-sign-from-the-positions-of-the-changes)
applied to $U_r=X_r+X_{Pr}$ over $\mathbb F_2$. The formula is defined
on any balanced selection, even if some singletons cannot be matched.
For a cover $q(X)=k\bmod 2$.

Interchange places six and seven and interchange the labels 1 and 2,
calling the result $MX$. This operation interchanges $P$ and $F$,
preserving $B$. For a cover, $MX$ itself can never support a covering
permutation, by the [singleton-plain theorem](../six-ends/singleton-plains.md).
Nevertheless

$$
                 \boxed{k\equiv q(MX)+z_B\pmod2.}
$$

To prove it, extend the matching convention to a balanced selection
$S$ by accepting a forbidden edge at any singleton that needs one.
At doubles keep the unique legal matching, at full joints use bobs.
Let $a$ be the number of cycles and $u$ the number of forbidden
singletons. Then $q(X)\equiv |S|+a+u$. Indeed in the
[pairing of marks](../six-ends/boundary.md#proof-by-pairing-the-marks)
a forbidden singleton adds one to the forward distance in the joint.
Its sole pair of marks is two steps apart, where an ordinary singleton
bob takes one. Everything else in that proof is unchanged.

Compare using $P,B$ with using $F,B$ on the same starts. At singletons
the selected edge is the same. The correction $u$ changes by one
exactly when that edge is a plain or a forbidden edge. At doubles
the two matchings agree exactly when the absent source and absent
target are joined by a bob. Otherwise the matchings differ by one
transposition. At complete joints take the same three bobs.
In each case the resulting change of parity equals the contribution
of the joint to $z_P+z_F$. Hence

$$
 q(X)+q(MX)\equiv z_P+z_F\equiv |S|+z_B .
$$

For the last step all nine pairs at a joint together contribute $n^2$,
which has parity $n$. A cover has $|S|=840$. This proves the identity
and also proves that the correction $q(X)+z_F$ is invariant under $M$.

## The square faces

Use the 70 [front cubes](../block-parity/cube-parity.md#comparing-two-covers). Each
has 12 edges coloured by the three possible front rotations. The
three colours are the nonzero vectors $1,2,3$ of $\mathbb F_2^2$,
using bitwise exclusive OR for addition. At each vertex $v$ put
$p_v=\sum_{e\ni v}x_e$ for its three edge colours. Each colour occurs
there $n_q$ times for the corresponding joint. Thus $p_v$ is read
from $\nu_q=n_q\bmod 2$. It is zero at a rainbow corner, the lone
colour at a double and the common colour at a constant corner.

For a square face put

$$
                       d_f=\sum_{v\in f}p_v .
$$

The sum of the eight $p_v$ is zero since every edge occurs twice.
Opposite faces therefore give equal vectors. Read one of each of the
three opposite pairs, two bits per face, obtaining $70\cdot3\cdot2=420$
bits. Only 204 of them are independent.

**Geometric interpretation.** Label the vertices of an ordinary cube
by the three binary coordinates. A function on the eight vertices
sums to zero on every face exactly when it is affine in the coordinates.
Indeed the three differences on edges at the origin then determine
the values at the three weight-two vertices and finally the opposite
vertex. Thus equality of face sums allows the corner parities to differ
by an arbitrary affine function on each cube, subject to agreement
between cubes.

## Why fixing the count parities already gives an affine rule

There is a hand calculation for this intermediate assertion. It extends
the [argument at fixed integer counts](../block-parity/cube-parity.md#the-affine-rule-by-hand).
The local sign formula gives

$$
 k+z\equiv K+R+N_2+N_3,
$$

where $K$ counts crossings of the ordered groups, $R$ sums the
permutation parities at rainbow corners and $N_i$ counts joints of
size $i$. Both $K$ and $N_2+N_3$ are determined by $\nu$. For the
latter use $2(N_2+N_3)=N_0+N_2$, the number of even entries.

For colours $a,b$ now choose a bilinear form with value one on every
nonzero diagonal,

$$
 \beta(a,b)=a_1b_1+a_1b_2+a_2b_2,\qquad
 [a,b]=\beta(a,b)+\beta(b,a).
$$

Draw the cube on a sphere. At each corner read the colours in
counterclockwise order starting at any cut, and use the expression

$$
               \sum_{i<j}\beta(x_i,x_j)+[p_v,x_2].
$$

At a rainbow corner this is the permutation parity, up to a fixed
order correction. At a double the expression is zero regardless of
the two colours or their positions. At a constant corner it is one.
Constant corners come in pairs, one at each end of a full joint, so
the last contributions sum to zero even if the full joints change.
The order corrections are fixed when $\nu$ is fixed. The edge sum
$\sum_e\beta(x_e,x_e)$ is constant as well.

For two covers with the same $\nu$ the difference of edge colours is
a circulation. On a cube write it as $t_f+t_g$ on the edge separating
faces $f,g$. The [face calculation](../block-parity/cube-parity.md#the-affine-rule-by-hand)
uses just bilinearity and the alternating bracket, unchanged here.
It gives, with a sum over **all six** faces of each cube,

$$
  (k+z)+(k'+z')\equiv
  \sum_v\left[p_v,\sum_{f\ni v}t_f\right]
     =\sum_f[d_f,t_f].
$$

The potentials can be recovered linearly by fixing one of them to
zero and integrating the differences along a tree of the dual graph.
Thus at fixed $\nu$ the change in $k+z$ is linear in the change in
the starts. This proof allows changes of the actual double and
complete joints.

## The 204 factors on a larger space

All the remaining linear algebra is over $\mathbb F_2$. Let $V$ be
the space of 2,520-bit vectors satisfying homogeneous suffix equations
and joint balance modulo two. It has dimension 931. A cover belongs
to the affine translate by the all-ones vector. Complementing every
bit preserves both $q$ and $z$ modulo two. The first assertion follows
from the marks and the second from the fact that $F$ is a permutation
on an even number of positions.

Define the quadratic form on $V$ and its polar form by

$$
 Q(x)=q(x)+\sum_r x_r x_{Fr},\qquad
 b(x,y)=Q(x+y)+Q(x)+Q(y).
$$

Read the face sums as linear functions on binary vectors. A colour
bit at a corner is obtained by summing the joint entries whose colours
have that bit. Complementing all indicators changes none of the face
sums, since each colour bit occurs in two of the three colours. Let
$W$ denote the common kernel of those sums on $V$.

The following computations in [face_form.py](../../python/face_form.py) are small
enough to verify directly by binary elimination.

| Quantity | Value |
| --- | ---: |
| Dimension of $V$ | 931 |
| Dimension after also fixing the individual joint parities to zero | 700 |
| Dimension of $W$ | 727 |
| Rank of the face sums on $V$ | 204 |
| Rank of $b$ on $V$ | 408 |

The essential check is **$Q$ vanishes on $W$**. On each of the 727
basis vectors $w$ the checker calculates $Q(w)=0$ and verifies that
the row $b(w,\cdot)$ belongs to the span of the balance, suffix and
face equations. Hence all cross terms on $W$ vanish too.

Choose 204 independent original face bits $d_i$ and lifts $r_i\in V$
with $d_j(r_i)=[i=j]$. For $u=\sum_i d_i(x)r_i$ we have $x+u\in W$,
so $Q(x)=Q(u)+b(u,x)$. Expanding the right side gives the theorem with

$$
 \ell_i(x)= b(r_i,x) + Q(r_i)d_i(x)
                 +\sum_{j<i} b(r_i,r_j)d_j(x).
$$

The checker constructs the resulting linear forms, verifies that they
also vanish on the all-ones vector, and tests the final identity on all
basis vectors of $V$ and every cross term. A single product of linear
forms contributes rank at most two to a polar form, so rank 408 requires
at least 204 products, even with additional affine terms. This lower
bound applies on $V$. The set of actual covers is much smaller.

## When the face sums vanish

There are 840 joint parities. At each corner their three entries sum
to one modulo two. In each cube, for each colour, the totals on the
two sides agree. Subtract the all-ones vector. The resulting binary
linear system has nullity 231. Requiring zero face sums reduces its
nullity to 27. Thus the face-sum condition alone allows $2^{27}$ vectors.

Quotient by even relabellings and odd relabellings combined with
reversal. There are **28,386** cases. Give each front cube its complete
list of colourings with the specified parities. There are between 14
and 69 possibilities per cube, enumerated from its $3^{12}$ colourings.
Use the [fixed-parity search](../starts/joint-parity.md) to require equal integer
counts and the permitted singleton matchings.

Only **42 labelled count vectors**, one orbit of kind 4, survive.
At the orbit of the supplied kind 4 vector, one must also test for
other integer counts with those same parities. The search excludes
a branch only after all 840 integer counts are forced to agree with
the specified reference. Every other branch in every case contradicts
a required count or a singleton matching. The fixed-count computation
for kind 4 gives only even covers. Thus any odd cover requires a
nonzero face sum on at least one cube.

## Fixing any of the known face patterns

Take any of the 34 integer count patterns in the 60 examples. Prescribe
only its face sums. Equivalently, allow the corner parities to change
by an affine function on each cube. The parity vector can now be any
of $2^{27}$ vectors, and integer joint counts can vary further.

**Result by exhaustive computation.** In any such cover the integer
counts belong to the known list. In the labelling of the initial test,
the complete possibilities are as follows.

| Initial count family | Number of labelled count vectors left | Families left |
| --- | ---: | --- |
| 4 | 42 | 4 |
| 16 or 19 | 2 | 16 and 19 |
| 33 or 36 | 2 | 33 and 36 |
| 38 | 2 | 38 |
| Each other family | 1 | The initial family |

The two overlap pairs use a common labelling found by relabelling
and reversal. In particular family B, number 33, shares its face sums
with an even family. Fixing face sums does not fix block parity.

### Checking completeness

The 34 patterns have 32 different systems of face sums up to the 5,040
actions. For each system choose a base parity vector $y$. Every other
candidate is $y+w$ for a vector $w$ in the 27-dimensional face kernel.
If $g$ preserves the face sums, it acts on $w$ by

$$
                      w\longmapsto (gy+y)+gw .
$$

The translation is important. It need not vanish when the face
pattern is preserved. The program constructs generators for each
stabilizer, verifies that they generate the whole group and traverses
the affine orbits. The 32 tests visit 206,357,394 orbits representing
4,294,967,296 parity vectors in these labellings. Allowing all images
of the face sums gives 7,735 labelled systems and
$7{,}735\cdot 2^{27}=1{,}038{,}174{,}126{,}080$ distinct labelled parity
vectors.

Each orbit receives the fixed-parity test described above. If a
parity vector of a known pattern occurs, the search still has to exclude
every other set of integer counts at that vector. The sum over the 32
tests is 1,711,889,088 search nodes. The final 8,301 labelled integer
vectors are precisely the relabellings and reversals of the 34 patterns.
The [paired heptagon proof](../block-parity/paired-certificate.md) therefore applies
to all covers with these face sums.

## Reproduce

Use Python 3.10 or later and C++20 with assertions enabled. The
first two commands check the formula and reflection without external
input. For the others use the [pinned examples](../block-parity/local-sign.md#reproduce).

~~~sh
python3 -B python/face_form.py
python3 -B python/face_reflection.py
python3 -B python/face_form.py "$data"
g++ -O3 -march=native -std=c++20 cpp/parity_search.cpp -o /tmp/erin-faces
python3 -B python/face_parity.py "$data" --solver /tmp/erin-faces --cases 4
# All 32 tests, including 4. This is a longer calculation.
python3 -B python/face_parity.py "$data" --solver /tmp/erin-faces
~~~

[face_parity.py](../../python/face_parity.py) computes the actual affine action on
the 27 free bits. The [C++ checker](../../cpp/parity_search.cpp) visits orbits
by closing under the supplied generators. It counts each vector
exactly once and verifies the orbit sizes of all reference fields.
