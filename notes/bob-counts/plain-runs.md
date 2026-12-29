# Long runs of plains in Erin Triples

There is a short hand proof that a bobs-only peal needs **at least
174 bobs**. A search using only the ends of sixes raises this to **180**.
An [integer certificate](#at-least-192-by-counting-pairs-of-runs)
raises the bound to **192** and applies to every cover with no all-plain
block. A [sum of integer squares](square-bound.md) gives **198**.
Using [overlapping pairs](adjacent-runs.md) gives **201**.
All these arguments are independent of the known examples and the
conjecture about parity.

## Two seven-call words

At the even start $r=abcdefg$ the two calls take us to $Pr=caebgdf$
and $Br=caebdfg$. A six is determined by its last four letters. Starting
from rounds, apply the calls from left to right.

| Calls | Result | Reason to exclude the word |
| --- | --- | --- |
| `PPPPPPP` | `1234567` | Same start |
| `PPPBPPP` | `2314567` | Same six with a different start |

The conclusion holds from every starting row by relabelling.
In a peal even a word straddling the end must pass this test.

**Why the second identity works.** The bob substitutes a cyclic shift
of three bells in the middle of a plain course. The three remaining
plains bring just those bells into the front three places. In particular
the three courses at a joint meet again at a common six. In the
[notation for the sign](../six-ends/boundary.md#one-product-three-different-roles),
$D=P^{-1}B$ and $r,Dr,D^2r$ are the three possible sources. The starts
$P^4r,P^4Dr,P^4D^2r$ have the same last four bells. They are the three
possible starts of that six. Each joint has its own such six since
$P^4$ is a bijection.

## At least 174 bobs by hand

Cut the cyclic calling immediately after each bob. A piece consists
of zero or more plains ending with a bob. Its length counts the bob.
A peal has at least one bob, since plains alone repeat after seven.

* Each length is at most seven, by the first identity.
* No two consecutive lengths can both exceed three, by the second
  identity applied to the bob between their strings of plains.

Group each length of four or more with its following length. These
pairs are disjoint. Keep each unpaired short length on its own.
A pair has at most ten calls and a single at most three. Thus for $b$
bobs the total deficit from five calls per bob is

$$
          5b-840=\sum_{\rm pairs}(10-i-j)+\sum_{\rm singles}(5-i).
$$

Only the pair $(7,3)$ has zero deficit. Six consecutive copies of it
are impossible. One copy, `PPPPPPBPPB`, takes `1234567` to `5673124`.
The place permutation is $(1\,5)(2\,6)(3\,7\,4)$, of order six.
Sixty calls would therefore return to the same row.

We have $b\ge168$ and [three divides $b$](../block-parity/local-sign.md#the-short-proof-of-locality).
Equality at 168 would require only copies of $(7,3)$. At 171 there
would be at least 86 groups and at least one single. In cyclic order
at least $\lceil86/6\rceil=15$ groups must have positive deficit.
A single contributes at least two, so the deficit would be at least
16. But $5\cdot171-840=15$. This proves the claim.

## At least 180 by counting prefixes

Suppose a cyclic peal uses $b$ bobs. There is a starting point such
that **every prefix** of length $j$ uses at most $jb/840$ bobs. To
see this, take any start and write $c_j$ for the number of bobs so
far. Cut at a maximum of $840c_j-jb$. The new running sum is always
nonpositive, including across the old end since the total is zero.
Relabel the bells to make the new start `1234567`.

Take any trial bound $L\ge b$. Try both calls at every position,
discarding a bob when it would make $840c_j>jL$. Discard a branch
on returning to a previously used suffix. Count the empty prefix,
and count a prefix of $j$ calls only if the $j+1$ starts so far have
distinct suffixes. A peal requires a prefix of length 839.

| Bound $L$ | Prefixes | Greatest length in calls |
| ---: | ---: | ---: |
| 168 | 86 | 59 |
| 171 | 156 | 97 |
| 174 | 4,630 | 214 |
| 177 | 2,303,632 | 344 |

The last row alone rules out every $b\le177$. Divisibility gives
$b\ge180$. Unlike a restriction on exact parts, the choice of
starting point places no symmetry requirement on the calling.

[The checker](../../python/plain_prefix.py) generates the two transitions from the
place notation and runs both tests. It uses only the standard library.

~~~sh
python3 -B python/plain_prefix.py
~~~

## At least 192 by counting pairs of runs

**Theorem by integer certificate.** In any cover without an all-plain
block there are at least 192 bobs. The proof uses a separate test on
every pair of runs and a sum in which the endpoints cancel. It works
when the runs form any number of blocks.

Cut after each bob as before. A run $R$ of length $i$ with first start
$x$ consists of the $i$ starts

$$
        x,Px,\ldots,P^{i-1}x,\qquad 1\le i\le 7.
$$

The last start takes a bob. Write $a(R)=x$ and $e(R)=BP^{i-1}x$,
the first start of the next run. The starts of all runs together
use every suffix once. The multiset of $a(R)$ is exactly the multiset
of $e(R)$. Also $\sum i=840$ and the number of runs is $b$.

### The two inequalities to check

Use the [integer table](../../data/plain-run-weights.txt). Its first column is
a suffix $s$ of four bells or an even row $y$ of seven. The next seven
columns give respectively $w_i(s)$ or $u_i(y)$ for $i=1,\ldots,7$.
On a seven-bell row the last seven columns give $v_i(y)\ge0$.

Fix a run $R$ of length $i$. Relabel the bells to make $a(R)=1234567$.
For **every** run $S$, use that same labelling to compute

$$
       F_R(S) = \sum_{y\in S} w_i(y_4y_5y_6y_7)
                         +u_i(a(S))-u_i(e(S))
              +\begin{cases}
                  v_i(a(S)),& |S|\le3,\\
                  -v_i(e(S)),& |S|\ge4.
                \end{cases}
$$

The $u_i$ terms cancel over all runs. The $v_i$ terms have
**nonnegative** sum. Every run of length at least four is followed
by one of length at most three, since otherwise `PPPBPPP` would
repeat a six with different front bells. The debit at the end of
a long run is repaid by its short successor. Two consecutive short
runs leave an extra credit at their junction. This is the improvement
over the earlier 186 bound obtained with $v_i=0$.

The two required inequalities are

1. For a reference run of each length $i$, compute
   $$L_i=\sum_s w_i(s)-F_R(R)>24000(189i-840).$$
2. For distinct runs $R,S$ that can occur together,
   $$F_R(S)+F_S(R)\le 0.$$
   The second term uses the labelling taking $a(S)$ to rounds.

Here is why this proves the theorem. For fixed $R$, summing the scores
over all $S$ uses all 840 suffixes once. After the cancellations
just proved, removing the score of $R$ itself leaves **at least** $L_i$.
Summing again and pairing the terms gives

$$
 24000\,(189\cdot840-840b)
       <\sum_R L_{|R|}
       \le\sum_{\{R,S\}}\bigl(F_R(S)+F_S(R)\bigr)\le0.
$$

Thus $b>189$. Since $3\mid b$, we obtain $b\ge192$.

### Checking the table

| $i$ | $L_i$ | Margin over $24000(189i-840)$ |
| ---: | ---: | ---: |
| 1 | −15,590,011 | 33,989 |
| 2 | −11,018,515 | 69,485 |
| 3 | −6,446,735 | 105,265 |
| 4 | −1,874,980 | 141,020 |
| 5 | 2,696,809 | 176,809 |
| 6 | 7,268,542 | 212,542 |
| 7 | 11,840,328 | 248,328 |

For the second inequality try all $7\cdot7\cdot2520$ choices of the
two lengths and the second start $a(S)$ after normalizing $a(R)$.
Exclude pairs that use a common suffix. For each run the incoming
call at its first start and the outgoing call at its last start are
bobs. All internal transitions are plains. Also the preceding start
is $B^{-1}a(S)$ and the following start is $e(S)$, and similarly for
$R$. Discard a pair if these requirements give different rows at a
common suffix or disagree on a prescribed incoming or outgoing call.
These are only necessary tests, so the list can contain extra pairs.

Of the 123,480 choices, **119,359** pass the tests. The largest sum of
the two scores is **−2**. [plain_weights.py](../../python/plain_weights.py) checks
both inequalities from the place notation using integers alone.

~~~sh
python3 -B python/plain_weights.py
~~~

The table was found by linear programming. One can use the two displayed
inequalities directly as constraints on the weights, setting the right
side of the strict inequality one unit higher. Averaging over reversal
reduces the number of unknowns. The displayed integer table incorporates
both directions, so its verification needs no reversal convention, no
optimiser and no assumption about numerical precision.
