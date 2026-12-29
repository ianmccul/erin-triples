# Pairing opposite front cubes

This is a hand proof of the vanishing step in the
[face formula](face-parity.md) for actual covers. It also gives a direct
comparison formula when the parities of the joint counts are symmetric.
No census or binary elimination is needed.

Write $\nu_{abcd}=n_{abcd}\bmod 2$ for the parity of the count at the joint
with name $abcd$. The **transpose** of $abcd$ is $badc$. At a fixed
oriented rear triple, this exchanges the row and column of the
[local matrix](../block-parity/local-sign.md#an-explicit-formula). Call $\nu$ symmetric
if $\nu_{abcd}=\nu_{badc}$ for all names.

**Two conclusions.**

1. If every square face sum vanishes, then $\nu$ is symmetric.
2. When $\nu$ is symmetric there is a formula for $k+z$ involving just
   one front cube of each pair of opposite orientations. In particular,
   if all face sums vanish then $k\equiv z\pmod 2$.

Here $k$ counts blocks and $z$ counts the selected forbidden pairs.
The [separate search](face-parity.md#when-the-face-sums-vanish) is what
establishes evenness of $z$ for covers with vanishing face sums.

## A local identity on four bells

All sums in the argument are binary. The three parities at any corner
sum to one. In particular

$$
 \nu_{abcd}+\nu_{bcad}+\nu_{cabd}=1,\qquad
 \nu_{cadb}+\nu_{abdc}+\nu_{bcda}=1.
$$

Write $h_{abc}(d)=\nu_{abcd}+\nu_{cadb}$. This compares the incoming
and outgoing parity for colour $abc$ at the two opposite corners
indexed by $d$. Adding two outgoing corner equations gives

$$
 \nu_{abcd}+\nu_{acbd}=h_{dab}(c)+h_{dac}(b).                 \tag{1}
$$

Indeed one equation has the three names $abcd,bdca,dacb$ and the
other has $acbd,cdba,dabc$.

There is a second useful fact. For any oriented rear triple, draw an
undirected edge $ij$ on the four outside letters when the $(i,j)$ and
$(j,i)$ parities differ. Each degree is even because row and column
sums are odd. The number of edges is even because the entries sum to
twelve. Thus the graph is empty or a four-cycle. In either case
**opposite edges have equal bits**.

## Zero face sums force symmetric parities

Give the three rotations of $[abc]$ the three nonzero colours in
$\mathbb F_2^2$. At each vertex $v$ of this cube let $p_v$ be the sum
of the three incident colours. The parity of colour $u$ is $1+[u,p_v]$,
where $[u,v]=u_1v_2+u_2v_1$. This follows by checking the four
odd-weight parity triples.

If all face sums are zero, $p$ is affine on the cube. Opposite
vertices therefore have a constant sum. The four vertices in one
bipartition class also sum to zero, since each binary coordinate
occurs twice there. It follows that

$$
 h_{abc}(d)=h_{abc}\quad\text{is independent of }d,\qquad
 \sum_{d\notin\{a,b,c\}}\nu_{abcd}=0.                       \tag{2}
$$

We first show that $h_{abc}=h_{acb}$. Put
$\Delta_a(b,c)=h_{abc}+h_{acb}$. Expanding on four distinct letters gives

$$
 \Delta_a(b,c)+\Delta_b(a,d)
   =\nu_{cadb}+\nu_{acbd}+\nu_{dbca}+\nu_{bdac}=0.
$$

The four names have the same orientation, and the two transpose
pairs give opposite edges $db$ and $ca$ in the preceding graph. For
fixed $a,b$, varying $c$ and choosing $d$ outside both choices shows
that $\Delta_a(b,c)$ is independent of $c$. Symmetry in $b,c$ removes
the dependence on $b$, and the displayed equation removes the
dependence on $a$. All these bits are equal. The sum of the three
bits at $a,b,c$ is zero, since
$h_{abc}+h_{bca}+h_{cab}=0$ in either orientation. Hence the common bit
is zero.

Set $T_{ab}=\sum_{d\ne a,b}h_{dab}$, so $T_{ab}=T_{ba}$. Sum (1) over
the four possible last letters $d$. By (2) the left side vanishes.
The right side is $T_{ab}+T_{ac}+h_{cab}+h_{bac}$. By the symmetry
just proved and the cyclic sum, the last two terms give $h_{abc}$.
Consequently

$$
 h_{abc}=T_{ab}+T_{ac}.
$$

Put $t_a=\sum_{d\ne a}T_{da}$. Summing the last identity with indices
$d,a,b$ over $d\ne a,b$ gives $T_{ab}=t_a+t_b$, since the two omitted
off-diagonal terms cancel. Thus $h_{abc}=t_b+t_c$. Finally, (1) gives

$$
 \nu_{abcd}+\nu_{badc}
 = h_{dab}+h_{dac}+h_{acb}
 = (t_a+t_b)+(t_a+t_c)+(t_b+t_c)=0.
$$

This proves the first conclusion.

## The sign when the parity matrices are symmetric

Start with the [local formula](../block-parity/local-sign.md#an-explicit-formula)

$$
 k+z=K+R+N_2+N_3.
$$

Here $K$ counts crossings of the row and column groups, $R$ sums
the inversion parities at the rainbow corners, and $N_i$ counts
joints with $i$ selected sources. Use the same numerical order on
the outside labels for both sides of a rear triple.

For symmetric $\nu$ the transpose pairs up all crossings in $K$ except
those between reciprocal entries $(i,j)$ and $(j,i)$. The exceptions
count the unordered pairs with odd entries. There are six unordered
pairs per matrix, so this has the parity of the number with even
entries. That number globally is $(N_0+N_2)/2=N_2+N_3$. Hence $k+z=R$.

Now pair $[abc]$ with $[acb]$ by the place permutation

$$
                    A(abcdefg)=acbedfg .
$$

It exchanges an outgoing slot with the corresponding incoming slot at
the **same** rear triple $[dfg]$. The outgoing table entry $b$ at
$(e,d)$ becomes the incoming table entry $b$ at $(e,d)$. Thus the
inversion tests agree under transport. It also transposes the joint
name. Consequently, if $\nu$ is symmetric, the two colourings $x,x'$
on one cube obtained from its own starts and its partner's transported
starts have the same colour parities at every corner.

The difference is a circulation. Write $x_e+x'_e=u_f+u_g$ on the edge
between faces $f,g$. On this cube set $d_f=\sum_{v\in f}p_v$. Then

$$
 \boxed{\displaystyle
 k+z=\sum_{\text{one cube per pair}}\ \sum_{f\text{ on the cube}}[d_f,u_f].}
$$

There are six faces in the inner sum. To see this, apply the
[corner calculation](face-parity.md#why-fixing-the-count-parities-already-gives-an-affine-rule)
to $x,x'$. At a rainbow corner the same fixed ordering correction enters
twice. The constant corners from the two colourings need to be counted
only in the total over all 35 pairs. Each full joint supplies two, so
their total is even. The edge terms agree since all edges have nonzero
colours. The face calculation now gives the displayed formula.
Changing all six $u_f$ by the same vector has no effect, since opposite
faces have equal $d_f$.

In particular the right side vanishes for zero face sums. More
generally, a pair of faces contributes only through the sum of its two
potentials. All quantities in this proof come from the selected starts.
The transported selection need not itself support a cover.

[face_reflection.py](../../python/face_reflection.py) checks the four-letter identities,
the transport of the slots and the face calculation, including the
constant corners. It can also compare with actual cycle counts on the
[pinned examples](../block-parity/local-sign.md#reproduce).

~~~sh
python3 -B python/face_reflection.py
python3 -B python/face_reflection.py "$data"
~~~
