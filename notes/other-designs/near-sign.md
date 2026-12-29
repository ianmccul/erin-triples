# The five-pair sign with missing sixes

The [parity rule for a full cover](../block-parity/pair-sign.md) also works for
5,010, 5,004 and 5,002 after adding a correction. At most **twelve
individual joint counts** are needed for the correction. Calling
changes on complete Q-sets still preserve the parity of the number
of blocks.

There is a warning for the main proof. With just six sixes missing
we can have **an odd number of blocks, odd five-pair sum, and no
plain course**, all at once. In this example even the correction
vanishes. Any proof for 5,040 must use something we lose with those
omissions.

## A 5,004 in 39 blocks

[The 39 lines](../../callings/odd-5004.txt) give one starting row and the cyclic
word of plains and bobs on each line. They omit precisely the six
suffixes

~~~text
1247   2357   3167   4572   5673   6471
~~~

Each line comes round to its own initial row. The 5,004 rows are
distinct. The calling uses 486 bobs and is preserved as a whole by
$(123)(456)$. Here are the lengths in sixes.

| Length | 5 | 10 | 21 | 27 | 36 | 48 | 72 | 84 | 126 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Blocks | 21 | 3 | 1 | 4 | 4 | 3 | 1 | 1 | 1 |

Every block contains a bob. There are 12 complete Q-sets.
Deleting their steps leaves 28 circuits already closed, so there
is no hope of a single block with these starts. Bobbing all Q-sets
gives 43 blocks. The omissions have the type requiring
[at least 36 changes of joint parity](near-distance.md) from **every**
cover of 5,040. That is also the type with no balanced completion at
[unchanged starts](../5002/near-completion.md).

## Computing the correction

For 5,002 put the short group first at rounds. Use the true starts
on entry, a set $Y$. Use the starts on exit, a set $X$, obtained by
replacing `1234567` by `3124567`. The latter gives the correct
successor on treating the short group like a whole six. With no
short group $X=Y$.

Compute the five pairs of [the full rule](../block-parity/pair-sign.md) as follows.

| Term | First start | Second start for $abcdefg$ | Set containing the second |
| --- | --- | --- | --- |
| $z$ | $X$ | `caebfgd` | $Y$ |
| $u$ | $X$ | `bcafegd` | $X$ |
| $v$ | $Y$ | `bcadgef` | $Y$ |
| $l$ | $X$ | `ecbdafg` | $X$, unordered pairs |
| $m$ | $X$ | `ecbfagd` | $X$ |

At each of these lengths the missing suffixes have **distinct**
cyclic triples $T=[dfg]$. The same triples occur as $[efg]$ among
the missing suffixes. This follows by inspection of the
[lists](near-extent.md#the-possible-lists). Match each missing
suffix $defg$ to the unique missing suffix $bxyz$ with $[xyz]=T$.
Let $h$ be the number of cycles of this matching on the missing list.

At $T$ put $i=e$, $j=b$. The local matrix $n_{uv}$ counts sixes
with $[dfg]=T$, fifths $u$ and second place $v$ in $X$. It also
counts the corresponding entries in $Y$. Each off-diagonal cell is
a single joint name.

* For $i=j$ put $D_T=0$.
* Otherwise order the two remaining letters $a,c$ so that $ijac$
  followed by $T$ is an odd permutation. Put
  $D_T=1+n_{ia}+n_{ai}$ modulo two.

**Theorem.** If $k$ is the number of round blocks,

$$
             k\equiv z+u+v+l+m+h+\sum_{\text{missing }T}D_T\pmod2 .
$$

For the examples below the 5,002s are normalized to put the short
group first. All three examples have $h=1$.

| Example | $z$ | $u$ | $v$ | $l$ | $m$ | Five-pair sum | Correction mod 2 | Blocks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Weeks | 295 | 249 | 306 | 205 | 377 | 1,432 | 1 | 1 |
| [393 bobs](../../callings/5002-393.txt) | 313 | 249 | 306 | 206 | 376 | 1,450 | 1 | 1 |
| [5,004](../../callings/odd-5004.txt) | 345 | 288 | 282 | 156 | 360 | 1,431 | 0 | 39 |

For Weeks and the 393 the correction adds one to the counts at
`3475 4357 1543 5134 5714 7541 7321 3712 4137 1473 2351 3215`.
Their sum is 12. The 5,004 has sum three on its corresponding list.

## Proof

Include the matching of missing suffixes in the permutation of the
840 suffixes. Its sign exponent is $k+h$. Interchange the first two
letters of every output suffix. As in the [full proof](../block-parity/local-sign.md#the-short-proof-of-locality)
this preserves the sign and gives a permutation on twelve slots for
each $T$. In each permutation at most one source and one target are
missing, and they are matched to one another. A short group still
occupies exactly the same slot on entry and exit.

### A direct argument when the two outside letters differ

At a deficient triple, suppose $i\ne j$. Temporarily fill the missing
outgoing slot $d$ in row $i$ with colour $j$, and the missing incoming
slot $x$ in column $j$ with colour $i$. The hypothetical exit and
entry are $ajcdifg$ and $caijxyz$. This choice uses the indicated
order of $a,c$ by evenness. It only fills two local tables.

If the added match is legal, the full local five-pair rule applies.
If it is forbidden, add one to that rule. At a singleton the extra
one cancels the illegal pair counted in $z$. With other matches
present, exchange its target with another target there. Both new
matches are legal and the exchange changes the sign once.

Write $O_s$ for the old slot $s$ of row $i$, $I_s$ for the old
slot $s$ of column $j$. Comparisons with an empty slot are false.
Subscripts run cyclically around $T$. Putting in the new slots
adds the following terms modulo two.

* $u$ gains $[O_{d+1}=c]+[O_{d-1}=a]=1+[O_{d+1}=j]+n_{ia}$.
* $v$ gains $[I_{x-1}=c]+[I_{x+1}=a]=1+[I_{x-1}=i]+n_{aj}$.
* $l+m$ gains $n_{ac}$, by the complementary-pair rule.
* $z$ gains $[O_{x-1}=j]+[I_{d+1}=i]+[x=d+1]$. The last term
  cancels the extra one for a forbidden match.

The four slot indicators sum to zero. For $x=d-1$ they cancel in
pairs. For $x=d$ they count each side of the same joint. For
$x=d+1$ just two can be nonzero. Source $d+1$ at this joint can
only use target $d$, and conversely, because the other two slots
are absent. Finally $n_{aj}+n_{ac}=1+n_{ai}$ modulo two by the full
row sum at $a$. This gives exactly $D_T$.

### The coincident case and an independent check of both cases

Order the four outside letters as $0,1,2,3$ so that followed by $T$
they form an even permutation. When there is an omission take $i=0$
and $j=0$ or 1. Number the three slots in cyclic order starting at
any one of them. Write $\nu$ for the local matrix reduced modulo two.

Use the [stable sorts](../block-parity/local-sign.md#an-explicit-formula) on occupied
slots. The crossing contribution is $K=\sum_{r<s,p>q}\nu_{rp}\nu_{sq}$.
A double joint contributes the mixed indicator and the two omitted
slot numbers modulo two. The latter terms are one for each side
with the same colour in positions 0 and 2. This also works at a
triple joint, since the two sides then contribute two. The mixed
indicator summed over the doubles equals $z+B$, where
$B=\sum_{r,p}\binom{n_{rp}}2$. Indeed a double contributes one or
two forbidden pairs, a triple contributes three.

To include the row sorts, consider two occupied positions in one
row with colours $a,b$ read in numerical position order. Number the
three available colours in increasing order. Add the inversion,
the equal-colour term for positions 0 and 2, and the contribution
to $u$ or $v$. The sum is

$$
 [a\text{ middle}]+[b\text{ middle}]
       + (r\bmod2)[a\ne b]+[\text{positions }0,2].
$$

Here $r$ is the outside letter indexing the row. For adjacent
positions, compare the two orders of any two different colours.
The cyclic direction is reversed for odd $r$, on both sides since
$v$ reads slots backwards. For positions 0 and 2 the direction
reverses once more and equality gives the same extra one.

Sum the unequal-colour terms to give $G$, the sum of products
of pairs of different entries in rows and columns 1 and 3 of $\nu$.
The middle-colour terms survive just at the two shortened rows.
The positions term and the sign for inserting the missing match
give $i+j$ in total. Indeed if the omitted positions are $d,x$,
insertion gives $3i+d+3j+x$ while the positions term gives
$[d\ne1]+[x\ne1]$. Thus for $j=0,1$ the remaining contribution is
$D=\nu_{02}+\nu_{2j}+j$, with $D=0$ in a complete table.

Finally $H=l+m$ locally is the sum of $\nu_{ij}\nu_{pq}$ over
odd orders $(i,j,p,q)$ with $i<p$. It remains to compute
$K+G+H+B+D$. Put $(x,y,z,t,w)=(\nu_{12},\nu_{13},\nu_{21},\nu_{23},\nu_{31})$.
The row and column sums give
$\nu_{32}=x+y+z+t+w+[j=0]$, with the last term zero for a complete
table. They then determine the rest. For $N=12$ or $11$ occupied
slots, use $B=(N-\sum\nu)/2$ modulo two. Substitution gives

| Missing slots | $K+G$ | $H+B$ | $D$ | Total |
| --- | --- | --- | --- | --- |
| None | $1+x+t+w$ | $1+x+t+w$ | 0 | 0 |
| $i=j=0$ | $1+y+w$ | 0 | $1+y+w$ | 0 |
| $i=0,j=1$ | $x+z+t$ | $1+y+w$ | $y+t+w$ | $1+x+z$ |

In the last row $a=3$ and $1+x+z=1+\nu_{03}+\nu_{30}$.
This proves the formula in every case.

[The checker](../../python/near_sign.py) tests all 32 binary matrices in each
row of the table, both cyclic directions, the 39-block example,
both 5,002s and the 361 [near-extent examples](../../data/near-counts.txt).
It uses just the local files and Python 3.10 or later.

~~~sh
python3 -B python/near_sign.py
~~~
