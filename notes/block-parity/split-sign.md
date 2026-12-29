# Two triples of bells and the asymmetry term

The [five-pair formula](pair-sign.md) gives $k\equiv z+u+v+\alpha$, where
$\alpha$ counts the asymmetric rear tables modulo two. Here is a way to
read $\alpha$ directly from **unordered** sets of bells. It explains
why the correction vanishes automatically for 28 of the 34 known count
families, including both families with odd covers.

For two disjoint triples of bells $A,B$ define a bit $W_{A|B}$.
Count the selected starts having their first two letters in $A$ and
the next two in $B$, and take the parity. It gives the same bit if
we exchange $A$ and $B$. There are 70 such splits, ten for each
choice of the bell left out.

There is a second array $\Delta$ on the 105 partitions of four letters
into two pairs. Write $\nu_{abcd}=n_{abcd}\bmod2$ for a joint parity.
Set

$$
 \Delta_{ij|kl}=\nu_{iklj}+\nu_{lijk}+\nu_{ilkj}+\nu_{kijl}.
$$

Thus each bit costs four parity lookups. The definition is independent
of the order of the pairs and of either internal order.

**Result.** Either whole array being zero suffices for $k\equiv z+u+v$.
More generally, there are two ways to calculate $\alpha$.

* Given $\Delta$, one can select at most **seven** of the 70 splits
  and add their $W$ bits.
* Given $W$, one can select at most **seven** partitions of four
  bells and add their $\Delta$ bits.

The tests are unconditional. Neither formula proves that $\alpha$ must
always be even. The two 21-dimensional arrays are independent on the
space defined by the binary equations alone.

## The local identity

Work modulo two and index three coordinates on each four-set by its
three partitions. Put

$$
 E_{ij|kl}=\nu_{ijkl}+\nu_{jikl}+\nu_{ijlk}+\nu_{jilk}.
$$

This counts selected starts having precisely $\{i,j\}$ first and
$\{k,l\}$ next. It is symmetric in the two pairs. Both $E$ and $\Delta$
sum to zero on the three partitions of each four-set. In these
coordinates the entire asymmetry term is a dot product,

$$
                        \boxed{\alpha\equiv E\cdot\Delta.}
$$

To see this, split the 24 names on a four-set into even and odd orders,
relative to some fixed order. These correspond to the two orientations
of the complementary triple. On each side mark an unordered edge if
its two transposed counts differ in parity. The graph is empty or a
four-cycle, so opposite edges have equal bits. Denote the two resulting
triples of bits by $x,y$, assigning an edge to the partition that
contains it. Then $E=x+y$.

For a partition $ij|kl$, use an even order $iklj$. The two transpose
pairs in $\Delta$ give the bit of $x$ on $ik|lj$ and of $y$ on $il|kj$.
Using any of the other even orders with the same partition in
positions $14|23$ gives the same two partitions, since exactly the
identity and the three double transpositions fix all three partitions.
An odd order exchanges both the sides and the two partitions used.
In cyclic notation for the three coordinates this is
$\Delta=\rho x+\rho^{-1}y$, with $\rho$ a three-cycle.

The cross terms in $(x+y)\cdot(\rho x+\rho^{-1}y)$ cancel. Each
$x\cdot\rho x$ is one precisely when $x$ has weight two, and similarly
for $y$. This proves the formula on each four-set. It also proves
the stated symmetries and shows that the parity of $W$ is unchanged
on exchanging the sides, by summing $E$ over pairs from the two sides.

## The two ways to read the dot product

For each split $A|B$, define $Z(A|B)$ on the 105 partitions.
Use a one at $ij|kl$ if **both** pairs go across the split. Any
partition involving the omitted letter gives zero. There are nine
four-sets using two letters from each side. On each such four-set the
two crossing partitions give ones and the other partition gives zero.
Thus each $Z(A|B)$ has weight 18. Here $Z(A|B)$ is a vector on
partitions, unrelated to the star at an individual start.

The sum of the two crossing $E$ bits equals the third bit. Therefore

$$
                 W_{A|B}=E\cdot Z(A|B).
$$

Now $\Delta$ satisfies the [21-dimensional system](../cubes/face-rank.md#the-21-dimensional-calculation-used-twice).
Indeed $\Delta_{ij|kl}=h_{ikl}(j)+h_{ilk}(j)$ and hence its sum over
$j$ outside $i,k,l$ is zero. Every $Z(A|B)$ satisfies the same
equations. When $k,l$ cross and $i$ belongs to one side there are two
choices of $j$ on the opposite side, and otherwise no choices. Binary
elimination gives rank 21 for the 70 split vectors. So write

$$
       \Delta=\sum_{A|B\in L} Z(A|B).
       \qquad\text{Then}\qquad \alpha=\sum_{A|B\in L} W_{A|B}.
$$

For the converse, at a partition $p$ take the 105-bit vector $e(p)$
which is one on the other two partitions of its four-set, zero
elsewhere. Thus $e(p)\cdot\Delta=\Delta_p$. Let $w(p)$ be the 70 bits
$e(p)\cdot Z(A|B)$. Since each $E$ is a sum of $e(p)$, every $W$ is a
sum of $w(p)$. In any representation

$$
        W=\sum_{p\in M}w(p)
        \qquad\text{we have}\qquad \alpha=\sum_{p\in M}\Delta_p.
$$

Indeed the difference between $E$ and $\sum_{p\in M}e(p)$ is
orthogonal to every split vector, and they span the space of $\Delta$.

### A check using the six bells left

Fix the omitted bell and consider the ten bits of $W$ on the remaining
six. There are only 32 possible words. They are the constant words,
the fifteen words whose ones are the splits separating all three
pairs of some perfect matching of the six bells, and their complements.

For a direct check, one $e(ij|kl)$ has just this effect when the
omitted bell is outside the four-set. Pair $i$ with $j$, $k$ with $l$
and the two remaining bells with one another. All three pairs must
cross for $w(ij|kl)$ to give one. There are four such unordered splits.
When the omitted bell lies inside the four-set the word is zero.
The fifteen four-element words have binary rank five, and their span
contains the all-ones word. The listed words are 32 distinct members
of that span. The checker verifies the rank and membership for each
choice of omitted bell.

## Why the bounds are seven

For $\Delta$ use the 70 vectors $Z(A|B)$ as generators. For $W$ use the
105 vectors $w(p)$. Starting at zero, at each step add each generator
to each word first reached at the preceding step. Retain the previously
unseen words. The two searches finish as follows.

| Minimum summands | Words $\Delta$ | Words $W$ |
| ---: | ---: | ---: |
| 0 | 1 | 1 |
| 1 | 70 | 105 |
| 2 | 2,100 | 4,725 |
| 3 | 34,272 | 105,441 |
| 4 | 288,057 | 859,026 |
| 5 | 882,330 | 1,089,567 |
| 6 | 758,418 | 38,286 |
| 7 | 131,904 | 1 |

Both columns sum to $2^{21}$. Thus the bounds are sharp **on these
binary spaces**. The exceptional $W$ is all ones. One representation
of it uses the following seven partitions.

~~~text
12|34    13|25    16|24    17|35    27|46    36|57    45|67
~~~

The actual covers need not realise all these words. In fact the
[pinned examples](local-sign.md#reproduce) have $\Delta=0$ or $W=0$
except in kinds 5, 6, 20, 29, 37 and 60. In these six the two formulas
still give zero. For instance in kind 60 the four-set test is just
$\Delta_{13|45}$ in the supplied labelling. The asymmetry correction
is fixed throughout each family since its entire input is read from
the integer counts.

## Verification

[split_sign.py](../../python/split_sign.py) checks the formulas, ranks and six-bell
words without external data. The second command also runs both searches
and lists short representations for every example family. The tests
use Python 3.10 or later with assertions enabled.

~~~sh
python3 -B python/split_sign.py
python3 -B python/split_sign.py "$data" --bounds
~~~
