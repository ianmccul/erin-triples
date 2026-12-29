# Why the correction has 204 products

Here is a derivation by hand of the dimensions and rank in the
[face formula](face-parity.md). It uses the
[opposite-cube argument](face-reflection.md). The rank bound concerns a
quadratic extension to all binary solutions of the linear equations.
The parity problem on actual covers is still open.

## The 21-dimensional calculation used twice

On every four-set $S=\{a,b,c,d\}$ give its three partitions into pairs
bits $f_{ab|cd},f_{ac|bd},f_{ad|bc}$ with sum zero. Require, for every
three distinct letters,

$$
                \sum_{d\notin\{a,b,c\}} f_{ad|bc}=0.                \tag{1}
$$

**Claim.** The space has dimension 21.

Distinguish bell 7. Before using (1) there are $2\binom64=30$ free
bits on the first six bells. For each triple among these six the three
equations (1) determine the three values on the four-set obtained by
adjoining 7. Their sum is automatically zero.

Consider the triple $7,b,c$. The equation for $f_{7d|bc}$ holds
automatically, since the expansion on the six letters counts each
$f_{de|bc}$ twice. The other two give the same condition

$$
      \sum_{\{d,e\}\subseteq \{1,\ldots,6\}\setminus\{b,c\}}
                      f_{bc|de}=0 .
$$

In fact for each unordered pair $d,e$ the two terms are
$f_{ce|bd}+f_{cd|be}=f_{bc|de}$. We have fifteen conditions indexed
by pairs $bc$. A linear combination with coefficients $\lambda_{bc}$
vanishes identically just when on every four-set

$$
 \lambda_{ab}+\lambda_{cd}
  =\lambda_{ac}+\lambda_{bd}
  =\lambda_{ad}+\lambda_{bc}.
$$

Equivalently all triangles have the same sum, since two triangles
sharing an edge have equal sums. Subtract that common bit from every
edge. Now every triangle has sum zero, so the edge labels are
$u_b+u_c$ by using triangles through one fixed vertex. The five
independent vertex differences and the common bit give six dependencies.
This proves the claim, since $30-(15-6)=21$.

## From 840 parity bits to 231

Use $v_{abcd}=1+\nu_{abcd}$, so corner sums are homogeneous.
On each four-set, the two orientations give two matrices with the
diagonal deleted, each with zero row and column sums. Each matrix has
dimension $12-8+1=5$ by connectivity of its bipartite graph. This
leaves ten bits per four-set. Write

$$
    h_{abc}(d)=v_{abcd}+v_{cadb}.
$$

The remaining compatibility condition at each front cube is

$$
             \sum_{d\notin\{a,b,c\}}h_{abc}(d)=0.                  \tag{2}
$$

It says that the two sides have the same total for each colour.

### The kernel at one four-set

If $h=0$, the values of $v$ are constant around the cycles of
$abcd\mapsto cadb$. Each cycle has two even and two odd orders of the
four letters, relative to any fixed order. The two third letters in
the even orders form an unordered pair. The odd orders give the
complementary pair. The six cycles thus label the six edges of a
complete graph on four letters.

The row sums for the even orders say the edge set has even degrees.
The odd row sums say that the complementary triples of edges at each
vertex also sum to zero, so the edge count is even. The possibilities
are the empty graph and the three four-cycles. They also satisfy the
column equations. Thus

$$
              v_{abcd}=f_{ad|bc}
$$

with the three values summing to zero. This gives two dimensions per
four-set in the kernel and eight dimensions in the image of $h$.
The kernel automatically satisfies (2).

### Splitting the eight dimensions of $h$

Put $\Delta_a(b,c;d)=h_{abc}(d)+h_{acb}(d)$. The
[opposite-edge identity](face-reflection.md#a-local-identity-on-four-bells)
says $\Delta_a(b,c;d)=\Delta_b(a,d;c)$. This bit therefore depends
only on the partition $ad|bc$. Its three values sum to zero by the
two cyclic sums of $h$. All four possibilities occur. For example,
in one orientation put ones on the rectangle with rows $a,b$ and
columns $c,d$, and take the other orientation zero. This gives a
nonzero pattern, and permuting the labels gives the other two.

When $\Delta=0$, denote $h_{abc}(d)$ by $g_{ad}$ on this four-set.
The order of the remaining two letters is immaterial. The four column
sums of $g$ vanish. Telescoping around $abcd\mapsto cadb$ gives

$$
                 g_{ad}+g_{da}=g_{bc}+g_{cb}.                    \tag{3}
$$

Of the three equations of this form, two are independent modulo the
column sums. Indeed a linear combination has coefficients constant
down every column only when the three coefficients on the partitions
are equal. These conditions leave $12-4-2=6$ dimensions, exactly
the required kernel of $\Delta$ within the image of $h$. They suffice.

### Imposing the global sums

Taking the difference of the two orders in (2) gives (1) for the
bits $\Delta$. This leaves 21 dimensions for $\Delta$.

After this requirement the residuals of (2), for each unordered
triple, have one bit for each distinguished letter, summing to zero.
They can all be prescribed by changing $g$ alone. Here is a dual
proof of that assertion.

Suppose weights $w_{abc,a}$ on the three distinguished letters of
each unordered triple annihilate every change in (2) coming from $g$.
On a four-set, the coefficient of $g_{ad}$ is $w_{abc,a}$. By the
column sums and (3), it must have the form

$$
             w_{abc,a}=p_d+u_{ad|bc},\qquad
        u_{ad|bc}+u_{bd|ac}+u_{cd|ab}=0.
$$

The $p$ and $u$ here may be different on different four-sets. Hence
$w_{abc,a}+w_{abc,b}=u_{ab|cd}=w_{abd,a}+w_{abd,b}$. This sum depends
only on $a,b$ and equals the sum for the disjoint pair $c,d$.
All pairs are linked by disjointness, so this is a single constant.
The sum of the three differences on any triangle is zero, forcing
the constant to be zero. Thus the weights are constant on each
triple, giving only the automatic relations already used.

The residual map is therefore onto all $2\binom73=70$ dimensions.
Every admissible $\Delta$ lifts, and for fixed $\Delta$ there are
$35\cdot6-70=140$ free bits in $h$. Restoring the kernel gives

$$
              \boxed{35\cdot2+21+140=231.}
$$

## Exactly 27 dimensions with zero face sums

By the [hand argument](face-reflection.md#zero-face-sums-force-symmetric-parities),
vanishing face sums imply $h_{abc}(d)=t_b+t_c$ for a bit $t_b$ on
each bell. Subtract $t_a+t_b$ from $v_{abcd}$. This removes $h$ and
preserves zero face sums, since on either side of each cube the
subtracted corner pattern is independent of the outside letter.

The remainder has the form $f_{ad|bc}$ above. Its two opposite corner
parities agree, so the remaining condition for zero face sums is just
that one side of each cube sum to zero. For these entries that is (1).
Conversely these conditions make all the face sums zero. The six
independent differences of $t$ and the 21 independent bits in $f$
are disjoint, since the former are detected by $h$. Thus the answer is
$6+21=27$. The face sums have rank $231-27=204$.

## A quadratic extension and its rank

Allow a formal colour $x_e\in\mathbb F_2^2$ on each front-cube edge,
including zero. It determines an odd-weight triple of start bits by
$X_{e,i}=1+[i,x_e]$ for colours $i=1,2,3$. The zero colour selects
all three possibilities modulo two. Actual covers have nonzero colours.
The bit $v$ at colour $i$ of a corner is $[i,p_v]$, where $p_v$ is the
sum of colours incident there. In this section a vertex subscript on
$p$ distinguishes it from the joint variable $v_{abcd}$.

Condition (2) suffices to realise these corner values on the edges.
For each of the two bits separately prescribe the required vertex sums
on a cube. Their sum is zero, so solve from the leaves of a spanning
tree after choosing the five non-tree edges freely. This shows that
the dimension of the space of formal colourings is

$$
            231+70\cdot 2\cdot5=931.
$$

Here is an explicit quadratic extension $\Phi$ of $k+z$. It also
explains why the argument on actual covers extends through the use
of zero colours.

* Start with $K(\nu)$, the sum of the local crossing parities. Add
  $\sum_{q<q'}v_qv_{q'}$. Since $v$ has even weight, this is
  $\frac12\operatorname{wt}(v)$ modulo two, giving $N_2+N_3$ on covers.
* Add the [bilinear corner expression](face-parity.md#why-fixing-the-count-parities-already-gives-an-affine-rule)
  at each vertex. Correct its ordering by adding a fixed bit times
  $(1+p_1)(1+p_2)$, the indicator $p=0$. Choose the bit so that the
  expression on a rainbow corner is the required inversion parity.
  Read opposite cubes in orders transported by $A(abcdefg)=acbedfg$.
* Add $\sum_e\beta(x_e,x_e)$. This is zero on covers since all 840
  colours are nonzero. It makes the face-change calculation work even
  when a colour passes through zero.

At a double corner the corrected expression is zero, at a constant
nonzero corner one. These last ones cancel in pairs on actual covers.
All terms are quadratic or of lower degree. On the zero face-sum
subspace $W$ the same parity-matrix argument cancels the first two
terms $K$ and $\frac12\operatorname{wt}(v)$. Compare opposite cubes
by face changes. The ordering corrections agree, and now the edge
terms have been included explicitly. Thus $\Phi$ vanishes on $W$,
even with zero colours. This includes the origin.

For a colour $t$, let $y$ add $t$ on the four edges around a single
face $f$. This preserves all corner parities, so $y\in W$.
The [face-change calculation](../block-parity/cube-parity.md#the-affine-rule-by-hand)
gives the polar form exactly on these directions,

$$
      b_\Phi(x,y)=\Phi(x+y)+\Phi(x)+\Phi(y)=[d_f(x),t].
$$

Taking both coordinate colours on all faces produces the entire
204-dimensional space of face functionals. The radical of $b_\Phi$
therefore lies in $W$. Its codimension inside $W$ is 204, because
the map $w\mapsto b_\Phi(w,\cdot)$ on $W$ contains all these
functionals and annihilates $W$ by vanishing of $\Phi$ there. Hence
the polar rank is $204+204=408$.

Finally [expanding in dual lifts](face-parity.md#the-204-factors-on-a-larger-space)
gives 204 products. The rank proves optimality for this extension.
The independent [binary checker](../../python/face_form.py) constructs the products
from the original sign formula and verifies the same rank directly.
