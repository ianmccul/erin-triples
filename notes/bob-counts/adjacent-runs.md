# At least 201 bobs in a peal, 196 in a 5,010

Cut just after every bob. In each round block, take each run together
with its successor. **Each run occurs twice**, once on the left and
once on the right. This overlap lets us use the length of the next
run in a [sum of squares](square-bound.md). All the final checks are
integer inequalities.

This proves that a cover of 5,040 with no all-plain block needs
**at least 201 bobs**. In particular a peal would need between
**201 and [582](bob-runs.md)**, in steps of three. At 5,010 a true
round block would need **at least 196 bobs**. Both results allow
arbitrary starting rows and joint counts. Neither asserts the
existence of such a round block.

## Which pairs occur?

A run of length $i$ from $x$ consists of $i-1$ plains and a bob.
Its successor starts at $B P^{i-1}x$. A run has at most seven sixes.
The word `PPPBPPP` repeats a six with a different start, so at least
one of two successive runs has length at most three. See the
[two seven-call words](plain-runs.md#two-seven-call-words).

A **group** is two successive runs. Its type $a=(i,j)$ is one of 33
ordered pairs with $1\le i,j\le7$ and $\min(i,j)\le3$. Write
$\ell_a=(i+j)/2$. If there are $b$ bobs there are $b$ groups.
Around all the blocks the sum of $\ell_a$ is the number $N$ of sixes
used. Each group includes the starts of both runs and excludes the
next start after the second bob.

## Cancelling terms and squares

Use the labelling taking the first start of group $R$ to rounds.
Let its type be $a$. For group $S$ in that labelling write $(y,i)$
and $(z,j)$ for the starting rows and lengths of its two runs. Define

$$
 F_R(S)=\sum_{s\ {\rm in}\ S}w_a(s)+u_a(y,i)-u_a(z,j),
$$

where $s$ is an ordered four-bell suffix. For each $a$, the integer
weights $w_a$ sum to zero over all 840 suffixes. Let $H_R$ be the
set of missing suffixes in the labelling of $R$. Since each run
occurs once on each side and each used suffix twice,

$$
              \sum_S F_R(S)=-2\sum_{s\in H_R}w_a(s).
$$

Attach a vector to each group of type $a$ starting at $x$. Its entries
are the 33 integers $v_a(x^{-1}t)$ for each of the 2,520 even rows
$t$, in a common order. As in the [earlier calculation](square-bound.md#scores-with-known-total),
a row denotes the permutation sending rounds to that row. The scalar
product for $R,S$, with $S$ of type $c$ and relative start $y$, is

$$
 K_R(S)=\sum_{t}v_a(yt)\cdot v_c(t).
$$

In particular $\sum_{R,S}K_R(S)$ is nonnegative, being the squared
length of a sum. Set $V_R(S)=K_R(S)+F_R(S)+F_S(R)$.

## Integer checks

Write $D=60{,}000^2$. The table certifies the following bounds,

$$
 \frac{V_R(R)}{D}+\ell_a\le 4.237,\qquad
 \frac{V_R(S)}{D}\le0.000012\quad(R\ne S).
$$

The exact maximum in the first test, multiplied by $2D$, is
30,502,624,650. In the second test the maximum before division by
$D$ is 41,078.

To verify the first test take the 33 groups starting at rounds. For the
second, take any of the 33 types of the second group at any even
relative start. Record the starts and the incoming and outgoing calls
of each group, the preceding start with its outgoing bob and the
following start with its incoming bob. Two records on the same suffix
must agree wherever both specify a value. **Allow overlaps** whenever
this test succeeds, including the whole run shared by neighbouring
groups. This leaves 2,568,627 ordered comparisons of distinct groups.
The test can include pairs that never occur together.

Adding up over the $b$ groups gives

$$
0\le\frac1D\sum_{R,S}K_R(S)
 \le 4.237b-N+0.000012b(b-1)
     +\frac4D\sum_R\sum_{s\in H_R}w_a(s).                         \tag{1}
$$

At 5,040 the last sum is zero and $N=840$. With $b\le198$ the right
side is at most $4.237\cdot198-840+0.000012\cdot198\cdot197<0$.
This proves the first result since the number of bobs is a
[multiple of three](../block-parity/local-sign.md#the-short-proof-of-locality).

## Paying for five missing sixes

At 5,010 the [omission test](../other-designs/near-extent.md) gives four lists up to
even relabelling. In the labelling of each list $H$, assign a
nonnegative integer price $p_s$ to each of the 840 suffixes. With
$L=10^6$, verify for every group $R$ of type $a$

$$
         8L\sum_{s\in H_R} w_a(s)
                  \ \le\ D\sum_{s\ {\rm in}\ R}p_s .
$$

Use all 33 types and all 2,520 starts except where the group or either
neighbour requires a missing suffix. This gives 317,581 inequalities
over the four lists. Each used suffix occurs in two groups and even
the prices of unused suffixes are nonnegative. Therefore the final
term of (1) is at most the sum of **all** prices divided by $L$.

| Missing suffixes | Sum of prices divided by $L$ |
| --- | ---: |
| `1234 2134 5634 6734 7534` | 15.945171 |
| `1234 2134 5643 6743 7543` | 16.101723 |
| `1234 2534 5634 6734 7134` | 15.853593 |
| `1234 2534 5734 6134 7634` | 13.789273 |

Thus with $b\le193$, the right side of (1) is at most

$$
       4.237\cdot193-835+0.000012\cdot193\cdot192+16.2
           =-0.614328 .
$$

The number of bobs is one modulo three, giving the second result.

## Reproduction

Run [adjacent_bound.py](../../python/adjacent_bound.py) with Python 3.10 or later.
NumPy speeds up the integer scalar products. The standard-library
alternative requires substantially more time.

~~~sh
python3 -B python/adjacent_bound.py
python3 -B python/adjacent_bound.py --standard
~~~

[The weight table](../../data/adjacent-weights.xz) is xz-compressed plain text.
The first line is 60,000. Types are in lexicographic order. Each
suffix line gives its name and 33 values of $w$. Each even-row
line gives its name, 33 lists of seven values of $u$ in order of
run length and 33 vectors of 33 values of $v$. The
[price table](../../data/adjacent-prices.txt) starts with $L$. Its four lines
give prices in lexicographic order of suffix, in the order of cases
above. As in the earlier calculation, numerical optimization was
used to find the tables. It is unnecessary to reproduce that step
to check the proof.
