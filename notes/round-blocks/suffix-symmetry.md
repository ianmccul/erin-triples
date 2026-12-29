# How symmetric can the rows of a single block be?

Take one true round block of bobs-only Erin Triples. Forget the
order of ringing, the calls and the choices of six start. Keep
just the **set of rows**. Let $G\le S_7$ be all the relabellings
taking that set onto itself, and $K=G\cap A_7$.

| Repeated parts in the block | Even symmetries of the rows | All symmetries of the rows |
| --- | ---: | ---: |
| Two | At most 36 | At most 36 |
| Five | Exactly 5 | At most 10 |
| Seven | Exactly 7 | At most 14 |

These bounds are sharp. The first row allows four or six parts too.
The five- and seven-part result has a hand proof. It is especially
useful for [two separate blocks covering the extent](two-periods.md).
The two-part result uses a finite check on subgroups and a small table
of integer identities. None of the arguments uses a catalogue of covers.

For two blocks forming an extent, [the common group of their row
sets](block-partition.md) has order at most 14, without requiring
any exact repetition. If any renaming interchanges the two sets,
the order is at most 12 including those interchanges.

## The set of rows and the set of sixes

Read each block in the direction giving even six starts. The six with
start $abcdefg$ consists of six rows, with the even ones having suffix
$defg$. The [three possible entries](../overview/exact-parts.md#the-common-idea)
give the very same set. There are 840 such sets, partitioning the
extent. A relabelling preserves the set of rows of the block exactly
when it preserves the chosen subset of the 840 sixes.

An even relabelling acts on $defg$ in the usual way. For an odd one,
first replace $defg$ with $edgf$ and then relabel. This accounts for
the odd rows of the six becoming the even ones. In particular two
complementary sets have **identical** groups $G$ and $K$.

## Five and seven parts

Suppose the part end is a $p$-cycle $g$, for $p=5$ or $7$. Write
$H=\langle g\rangle\le K$. The claim is that $K=H$.

Number the moving bells $0,\ldots,p-1$ so that $g$ adds one.
Use the [mean of the moving labels in front](../overview/exact-parts.md#five-and-seven-parts)
in the first four places, modulo $p$. At a six starting in $abcdefg$
the four bells change from $\{a,b,c,d\}$ to $\{a,b,c,e\}$. Both
denominators are nonzero. The increment $\delta$ depends on $defg$
alone and is constant on each $H$-orbit. The sum of the increments,
once per used orbit, is **one**. This is the change in the mean over
one part.

If $u\in K$ normalizes $H$ with $ugu^{-1}=g^j$, then it acts on the
moving labels by $z\mapsto jz+c$. It takes the used orbits to themselves
as a collection and multiplies the sum by $j$. Hence $j=1$. In $A_7$
the centralizer of $g$ is just $H$. For five bells the only extra
possibility in $S_7$ interchanges the other two, which is odd.
Consequently $N_K(H)=H$.

### Why a larger even group is impossible

Here is an elementary transfer argument. Choose a representative $r_i$
of each coset $r_iH$ in $K$. For $a\in K$ write

$$
a r_i = r_{\pi_a(i)} g^{e_i(a)},\qquad
T(a)=\sum_i e_i(a)\pmod p .
$$

Multiplying two such equations shows that $T$ is a homomorphism.
The cycles of length $p$ of $\pi_g$ contribute zero because $g^p=1$.
A fixed coset would have $r_i^{-1}g r_i\in H$, so $r_i\in N_K(H)=H$.
Thus exactly one coset is fixed and $T(g)=1$.

The kernel $L$ is normal in $K$ with index $p$. Its order is prime
to $p$ since $p^2$ does not divide $|A_7|$.

* For $p=7$, $K$ is transitive on seven bells. The orbits of $L$ all
  have equal size, dividing both 7 and $|L|$. Thus all have size one.
* For $p=5$, suppose a prime $q$ divides $|L|$. Conjugation by $g$
  fixes some Sylow $q$-subgroup of $L$, since their number divides
  $|L|$ and is prime to five. On that subgroup the identity is the only
  element commuting with $g$, as $L\cap H=1$. Its order must therefore
  be one modulo five. The possible orders from
  $|A_7|/5=2^3\cdot3^2\cdot7$ are $2,4,8,3,9,7$. None works.

So $L=1$ in both cases and $K=H$. This gives $|G|\le 2p$.
A circuit of five bobs and one of seven plains attain the corresponding
bounds. Their powers rotate the circuit. Reading the circuit backwards
and relabelling from the last internal row to the initial row supplies
an odd symmetry.

[The checker](../../python/suffix_symmetry.py) also verifies the group step by
adjoining an arbitrary even permutation $x$ outside $H$. It checks
that $\langle g,x\rangle$ contains an element conjugating $g$ to a
different generator. Replacing $x$ by $h_1x^{\pm1}h_2$ with $h_i\in H$
leaves 62 tests for five bells and 34 for seven.

## Two parts

Let $g$ be the half-turn, an even involution, and let $xy$ be one of
the two pairs it interchanges. Use the [comparison counter](../overview/exact-parts.md#two-parts)
for $xy$. Write $D_{xy}(s)$ for its **signed integer** increment at
suffix $s$. The increment is independent of the choice of start and
of the call. Reversing the two labels negates it.

Partition the 840 suffixes into $G$-orbits $O$. Each is a union of
pairs under $g$. Put

$$
f(O)=\tfrac12\sum_{s\in O}|D_{xy}(s)|\pmod 2,\qquad
d_{ij}(O)=\sum_{s\in O}D_{ij}(s).
$$

The sum of $f$ over the used orbits must be **one**, since the
comparison reverses in one part. For every pair $ij$, the sum of
$d_{ij}$ over the same orbits must be **zero as an integer**, since
the whole block closes.

There are 22 conjugacy classes of subgroups of $S_7$ of order greater
than 36. One has no even involution. For the other 21 we check each
conjugacy class of even involutions inside the group. Conjugating by
an odd element of the group corresponds to relabelling the block and
reading it backwards, again a valid block with the same set of rows.
For all but three groups $f$ vanishes on every orbit. Here are the
exceptions and the identity that excludes each one. Group numbers
are those of [the subgroup enumeration](../../python/parity_groups.py). Permutations
are written as images of `1234567`.

| Group | Generators | Half-turn | Compared bells | $f$ on each orbit, modulo two |
| ---: | --- | --- | --- | --- |
| 12 | `1243675`, `3514276` | `1534276` | 2,5 | $d_{12}$ |
| 14 | `1234576`, `2315647` | `1235476` | 4,5 | $d_{14}$ |
| 16 | `1234675`, `1245367` | `1235476` | 4,5 | $(d_{12}+d_{13}+d_{23})/4$ |

The division in the last row is exact on each orbit. The checker
tests the numerator modulo eight. Summing any row of the table over
the used orbits gives zero, contradicting the required one.

At order 36 the same check eliminates group 22 directly and group
25 using $(d_{12}+4d_{14})/4$. Both remaining classes are attained.
[The two callings](../../callings/suffix-examples.txt) give one half each. Repeat it
once to return to the initial row.

| Group | Length | Bobs | Start | Half-turn | Even symmetries | All |
| ---: | ---: | ---: | --- | --- | ---: | ---: |
| 23 | 3,240 | 246 | `1236457` | `1235476` | 18 | 36 |
| 24 | 3,456 | 336 | `1234567` | `1243576` | 36 | 36 |

The checker rings the words from the place notation, tests truth
and closure, then tries all 5,040 relabellings on the actual rows.

~~~sh
python3 -B python/suffix_symmetry.py --quick
python3 -B python/suffix_symmetry.py
~~~

The second command includes the full subgroup calculation.
