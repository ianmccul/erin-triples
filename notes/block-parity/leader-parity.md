# Reading two sign terms from groups of eight starts

Take a selected six start $abcdefg$. Look for starts with the
following properties.

* The bell $f$ leads.
* The bells $b,c$ are second and third, in either order.
* One of the pairs in places 4,5 and 6,7 is $a,g$. The other is $d,e$.

There are eight possible even rows. For example `1234567` gives

~~~text
6231754  6237145  6234571  6235417
6321745  6327154  6324517  6325471
~~~

Count how many of the eight are selected. Do this at every selected
start and add the answers modulo two. **The result is $C+R$**, where
$C$ counts the rows of three different colours in reversed order at
the corners, and $R$ counts agreements of the leader when the last
four bells rotate by one place. This holds for every cover. Using
$g$ as the new leader and $a,f$ as the pair gives the same result.

Recall the [three terms in the sign](rear-pairs.md),

$$
             k \equiv \alpha + A + B,\qquad A=C+R,\quad B=M+R .
$$

Here $k$ is the number of blocks, $\alpha$ counts asymmetric rear
matrices modulo two and $M$ counts doubles using both calls.
The test above computes $A$. Three similar tests suffice for
$\alpha$ or for $\alpha+A$. In particular all that is needed to
compute the sign **apart from $B$** is a linear count of starts
once we know **70 bits** of the joint parities. The unrestricted
vanishing problem on covers with no forced plain course remains open.

There is a particularly short test for $C+R$ on the 34 known
patterns. Take the [two invariant parities](../exact-parts/comparison-order.md)
of the starts. The answer is one just when the first is one and
the second is zero. [Additive tests alone](../counting/mixed-lattice.md) cannot
account for block parity even on the known examples.

## The 315 questions

Use $E_{a|bc;de|fg}$ for the parity of the eight possible starts
with $a$ leading, $bc$ the unordered pair in places 2,3, and
$de|fg$ the unordered pairing of the back four bells. This notation
is local to this note. The $7\binom62\cdot3=315$ groups partition
the 2,520 even starts.

A word $w$ formed from the seven digits specifies the positions
giving such a subscript. For instance $6231745$ specifies
$f|bc;ag|de$. Write $L(w)$ for the sum of the resulting $E$ bits
over all selected starts. The word itself need not be even.
In this notation our identities are

$$
\begin{aligned}
 A &= L(6231745) = L(7231645),\\
 \alpha &= L(7241356)+L(4261357)+L(6271345),\\
 A+\alpha &= L(3162547)+L(1372456)+L(6123745).
\end{aligned}
$$

With only the balance conditions, the first line gives **all** the
single questions that work for $A$, up to the symmetries in the
subscript. The next two lines each need at least three questions.
No sum of these questions will give $B$ on all balanced selections.
Here and below, on a balanced selection with illegal singletons the
three terms mean their [pair formulas](rear-pairs.md#what-can-be-learned-from-pairs-in-one-table).

## Why the eight-start counts use just 70 bits

Write $\nu_{abcd}=n_{abcd}\bmod 2$. For a front triple and a
distinguished bell define
$$
 \begin{aligned}
 U_{a|bc} &=\sum_{j\notin\{a,b,c\}}(\nu_{abcj}+\nu_{acbj}),\\
 h_{abc}(j)&=\nu_{abcj}+\nu_{cajb},\\
 \Delta_{aj|bc}&=h_{abc}(j)+h_{acb}(j).
 \end{aligned}
$$
Thus $U$ counts all starts with that leader and that front set.
The [four-bell identity](../cubes/face-rank.md#splitting-the-eight-dimensions-of-h)
gives the symmetries of $\Delta$. The eight-start bit is

$$
             \boxed{E_{a|bc;de|fg}
                = U_{a|bc}+\Delta_{ad|bc}+\Delta_{ae|bc}.}
$$

Indeed $h_{abc}(j)$ counts starts with front $abc$ having $j$
in fourths or fifths. The first term uses the incoming joint and
the second the outgoing one. Summing for both front orders and for
$j=d,e$ counts exactly those starts in which just one of $d,e$ is
in fourths or fifths. Removing these from $U$ leaves the stated eight.

The three pairings at $a|bc$ sum to $U_{a|bc}$. Moreover if all
$E$ vanish then $\Delta_{aj|bc}$ is independent of $j$ outside
the front three. To see that this forces zero, for fixed $b,c$ any
two choices of the pair $aj$ are linked by pairs sharing a letter.
So $\Delta$ depends only on $bc$, and by interchanging the pairs
is the same on disjoint pairs $bc$. Every two pairs of bells have
a common disjoint pair. The three values on a four-set sum to zero,
forcing the common bit to vanish. Thus $E$ and $(U,\Delta)$ carry
exactly the same information.

Here is a count of the restrictions on $U$.

1. At each of the 35 front sets the three $U$ values sum to zero.
   There are 24 starts there.
2. For every $a,b$, $\sum_c U_{c|ab}=0$, where $c$ ranges outside
   the pair. This counts $a,b$ in places 2 and 3. To prove evenness,
   write $N_{ij}(a,b)$ for the number of starts with $a,b$ in
   positions $i,j$. Then $N_{12}=N_{31}$ because the new first two
   come from places 3,1, and the joint counts balance. Thus
   $\sum_c U_{a|bc}=N_{12}(a,b)+N_{12}(b,a)$ modulo two. It is
   symmetric in $a,b$, so the claim follows from step 1.
   These 21 equations add 20 independent conditions. A dependency
   would give weights on the pairs constant around each triangle,
   hence constant everywhere.
3. Sum the last expression for $\sum_c U_{a|bc}$ over $a<b$. This
   counts every selected start once, hence gives zero modulo two.
   On the left only the middle letters survive,
   $\sum_{a<b<c}U_{b|ac}=0$. It adds one more condition. Otherwise
   step 2 would have pair weights with
   $\lambda_{ab}=\lambda_{bc}\ne\lambda_{ac}$ on every increasing
   triangle. Triangles 123, 234 and 124 already contradict this.

This leaves at most $105-35-20-1=49$ dimensions. The argument works
also on the binary relaxation, where only the parity of the totals
was used. The [separate count](../cubes/face-rank.md#the-21-dimensional-calculation-used-twice)
for $\Delta$ gives at most 21. Binary elimination verifies the two
ranks **49 and 21 independently**, giving 70 in total.

## Finite proof of the three identities

Use a vector $x$ with one bit for each possible start. For a
nonidentity place word $w$, write $[w]$ for the number of unordered
selected pairs of that shape modulo two, counting a pair once also
when $w$ is an involution. Use the [five-pair notation](pair-sign.md)
and put
$$
 \begin{aligned}
 A^* &= u+v+[1234675]+[1325674]+[2314567],\\
 \alpha &= l+m.
 \end{aligned}
$$
The last summand in $A^*$ counts distinct front rotations of the
same six. It vanishes when exactly one start is chosen per six.
On the binary relaxation the displayed identities hold with $A^*$
in place of $A$.

Impose an odd sum at each six and binary balance at every joint.
The solutions are the vector $\mathbf{1}$ of all ones plus a vector
space $V$ of dimension 931. Both the pair formulas and the sums
$L$ are quadratic, so write each proposed difference as
$Q(x)=x^{\mathsf T}Dx$.

* For a pair shape, put one entry into $D$ per unordered pair.
* For $L$, in row $r$ of $D$ put ones in the eight columns of the
  question specified by $r$. Add matrices modulo two.
* Check $Q(\mathbf1)=0$ and $(D+D^{\mathsf T})\mathbf1\in V^\perp$.
  On a basis of $V$ check $Q(x)=0$ and
  $(D+D^{\mathsf T})x\in V^\perp$. This checks all cross terms,
  since $Q(x+y)+Q(x)+Q(y)=y^{\mathsf T}(D+D^{\mathsf T})x$.

The [checker](../../python/leader_parity.py) verifies all four equalities this
way. It also restricts each polar form to $V$ by reducing its rows
modulo the original equations. The ranks for $A^*,\alpha,A^*+\alpha$
are **140, 42, 140** respectively. Both $A^*$ and $A^*+\alpha$ are
therefore sums of exactly 70 products of linear forms in the sense
of minimum length on this extension. Indeed each $L$ sums products
with an $E$ factor. Expand the $E$ factors in a common basis of 70
and collect terms. Conversely each product contributes polar rank
at most two. The restriction to this extension matters for the
lower bound.

For the lower bounds on numbers of questions, the
[116 balanced witnesses](../../data/pair-witnesses.txt) and their reversals
suffice. Evaluate all 315 questions on these 232 selections. There
are 296 different columns, including zero. Only the two indicated
questions give the column for $A$. No two columns sum to $\alpha$
or to $A+\alpha$. The columns have rank 23, rising to 24 on adjoining
$B$. This even excludes a representation of $B$ by such a sum on
balanced selections with no complete course. **Some of those
selections have illegal joins.** The calculation does not exclude
additional identities on covers.

## A further test on the known patterns

Take the [paired heptagons](heptagon.md) belonging to complete
plain courses at singleton joints. Retain an edge of a paired
heptagon when the joint of its forbidden step has at least two
sources. Count its unselected endpoints, with multiplicity over
the retained edges. Write $D$ here for the total number of missing
endpoints.

On the 34 known count patterns $D$ is even, and
$$
                         L(4132657)=D/2\pmod2 .
$$
This is a test of the number of arrows in the
[four-point description](local-sign.md#four-points-describe-this-whole-pattern).
In kind 33 there are twelve retained edges, and $D$ is twice the
number of arrows. In kind 14 the 21 retained edges have all endpoints
selected. In the other patterns there are no retained edges.
For instance kinds 50 and 51 both have odd block parity. Their
missing endpoint counts are six and four, giving different answers
here.

For the verification, at fixed counts all qualifying courses are
fixed, as checked by intersecting component choices. The $E$ bits
are fixed too, so $L$ is linear on the start indicators there.
The integer $D$ adds independent changes from each component.
It suffices to check the base and each single change, in both
directions. The checker also verifies that only the component of
163 settings can affect the missing endpoints in kind 33, and
checks the arrow count for its settings. This last identity has
only been established for the known count patterns.

## Reproduction

Use Python 3.10 or later with assertions enabled. Only the last
command needs the [pinned examples](local-sign.md#reproduce).

~~~sh
python3 -B python/leader_parity.py
python3 -B python/leader_parity.py --shortest
python3 -B python/leader_parity.py "$data"
~~~
