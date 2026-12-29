# At least 198 bobs in a round 5,002

Any true round 5,002 of bobs-only Erin Triples needs **at least
198 bobs**. This includes a possible new design. The
[calling with 393](../../pdf/5002-393.pdf) supplies the upper bound in these
notes. The gap is still large.

The idea is to count how many sixes can be paid for by a given
number of bobs. A run consists of some plains, possibly none,
followed by a bob. Count a long run in the context of its two
neighbours. For example, when the run lengths are 7, 2, 6, 3, 7
we can use all five together, with **one** test that sees their
entire pattern. The rest of this note explains how to avoid
counting any contribution twice.

## From the calling to a path

Use [the reduction to a path](path-bound.md#a-path-on-834-sixes).
Replace the short group at rounds by the whole six starting at
`3124567` with the same decision. Its successor is unchanged.
There is now a path of 834 different suffixes from `3124567` to
rounds. Its number $B$ of bobs is a [multiple of three](../other-designs/near-extent.md).
The six missing suffixes form a set $M$ in a list of 184.

Remove the initial $i-1$ plains and first bob, and the final $t$
plains. By reading backwards and renaming if needed, $i-1\le t$.
These $i+t$ suffixes form $J$. There remain $B-1$ complete runs,
starting with run $A$ of length $a$ and ending with run $C$ of
length $b$. A run here specifies both its start and its length.
Write $L$ for the $a+b$ suffixes in those two runs.

There are 579 possibilities for $(i,t,a,b)$. Use lengths 1 to 7,
require $\min(i,a)\le3$ and $\min(t+1,b)\le3$ because `PPPBPPP`
would [repeat a suffix](plain-runs.md#two-seven-call-words), and
reject repetitions within or between $J$ and $L$. All positions
are fixed by reading from the ends. Require $M$ disjoint from
$J\cup L$. There are 102,086 combinations to check.

## Joining pairs of runs

Start with the $g=B-2$ overlapping pairs of successive runs.
Combine the pairs $(r,s)$ and $(s,t')$ into a triple whenever
one of the following conditions applies.

* $s$ is 2 or 3, both neighbours have length at least 4 and at
  least one has length 6 or 7.
* $s$ is 1, both neighbours have length at least 6 and at least
  one has length 7.

Here letters in the lists denote lengths. No two consecutive
middle runs can trigger this rule, so it never claims a pair
twice. Finally join triples $(r,2,s)$ and $(s,3,t')$ when all
three of $r,s,t'$ are 6 or 7. The first middle length must be
2 and the second 3, so a triple cannot be used twice either.

There are 33 types of pair, 27 types of triple and 8 types of
five runs. For a resulting group $R$ let $c_R$ be the number of
original pairs in it, respectively 1, 2 or 4. Give a suffix in
its first or last run multiplicity one, all interior suffixes
multiplicity two. Let $\ell_R$ be half the total multiplicity.
We have simply collected the original contributions, so

$$
 \sum_R c_R=g,\qquad
 \sum_R \ell_R=834-|J|-\tfrac12|L|.
$$

These identities explain the five-run example. It contributes
$7/2+2+6+3+7/2=18$, the same as the four original half-sums.

## The two inequalities for a group

Use [the same sum of squares](adjacent-runs.md#cancelling-terms-and-squares),
with 68 types and the [new weights](../../data/joined-weights.xz). Set
$D=60{,}000^2$, $\alpha=4.190D$ and $\epsilon=50{,}000$.
In the labelling taking the start of $R$ to rounds, define

$$
 F_R(S)=\sum_{s\ \mathrm{in}\ S}w_R(s)+u_R(X_S)-u_R(Y_S).
$$

The sum uses the multiplicities just given. $X_S,Y_S$ are the
first and last runs of $S$. The integer weights $w_R$ sum to
zero on all 840 suffixes. Let $K_R(S)$ be the scalar product
of the vectors for the two groups. Each vector is the concatenation
of the 68 entries for each of the 2,520 even rows, indexed in the
group's own labelling. Put $V_R(S)=K_R(S)+F_R(S)+F_S(R)$.

[The integer checker](../../python/joined_groups.py) verifies

$$
 V_R(R)+D\ell_R\le c_R\alpha,\qquad
 V_R(S)\le c_Rc_S\epsilon\quad(R\ne S).
$$

For the second inequality the groups must be compatible. Check
every relative start and both orders. Record the required starts
and calls, including the predecessor and successor as in
[the pair test](adjacent-runs.md#integer-checks). Exclude two
groups that share an original pair or include a mandatory join
across their boundary. Common runs are allowed. The 10,068,501
ordered comparisons give a maximum of 49,994 after dividing by
$c_Rc_S$ and rounding up. The largest diagonal expression divided
by $c_R$ is $30{,}165{,}010{,}126/2$.

The records at the two ends of the path can disagree if $t=0$,
when $i=1$. The predecessor at the first end and the successor
at the other have the same suffix and different rotations. For
that case alone add $e=4{,}749{,}102{,}308$ to cover the two
orders of this pair. This is the maximum over $68^2$ choices
using $2K_R(S)\le K_R(R)+K_S(S)$ and the actual two $F$ terms.
Otherwise take $e=0$.

## Accounting for the missing suffixes

Write $w_R(H)$ for the sum of the weights on a set $H$. Every
suffix of $L$ occurs once, every other used suffix outside $J$
twice. The run terms telescope at each group boundary. Thus

$$
 -2\sum_S F_R(S)=f_R^M+f_R^J,\qquad
 f_R^M=4w_R(M),\qquad
 f_R^J=4w_R(J)+2w_R(L)+2(u_R(C)-u_R(A)).
$$

The sum of the scalar products is the squared length of a sum.
Since $\sum_{R\ne S}c_Rc_S\le g(g-1)$, the inequalities give

$$
 0\le \sum_{R,S}K_R(S)
 \le g(\alpha+(g-1)\epsilon)
       -D(834-|J|-\tfrac12|L|)+e+\sum_R(f_R^M+f_R^J).
$$

To bound the last sum, find signed integer prices $p_s$ on suffixes
and potentials $v_X$ on runs. For every eligible group verify

$$
 2f_R\le 2\lambda D c_R+\sum_{s\ \mathrm{in}\ R}p_s+
             2(v_{X_R}-v_{Y_R}).
$$

The sum again counts multiplicities. For $f^M$ use $\lambda=0.07$,
excluding groups and immediate neighbours touching $M$. For $f^J$
use $\lambda=0.03$, excluding groups touching $J$. A group using
any part of $A$ or having its predecessor in $J$ must start with
$A$. A group using any part of $C$ or having its successor in $J$
must end with $C$. The [path argument](path-bound.md#signed-prices)
explains the transport of the prices for $M$.

Add the two price systems. For the combined prices and potentials
the last sum is at most

$$
 0.10Dg+\sum_{s\notin M\cup J} p_s-\tfrac12\sum_{s\in L}p_s+v_A-v_C.
$$

If this is too loose, find prices for $f^M+f^J$ directly, applying
both sets of restrictions together. This gives the same expression
with $0.07$ in place of $0.10$.

Suppose $B\le195$. Substituting $g=193$ gives an upper bound because
the expression increases with $g$. In all 102,086 cases the result
is strictly negative. This contradicts the squared length. The
next possible multiple of three is **198**.

## Reproducing the calculation

Use Python with NumPy and a C++20 compiler. Keep assertions enabled.
The C++ program proposes prices numerically. Python checks every
inequality using integers and verifies bounds on the entries before
the large integer array calculations. Only the checked inequalities
enter the proof. The full calculation can take an hour or more on
one core.

~~~sh
python3 -B python/joined_groups.py
g++ -O3 -std=c++20 -ffp-contract=off cpp/joint_prices.cpp -o price
python3 -B python/combined_path.py ./price --verbose
~~~

In the first run, 6,774 cases needed the joint pricing step.
There were 1,011,517,460 price inequalities altogether. Twice the
largest upper bound was $-363{,}261$, at $(5,6,2,1)$. Different
floating point choices of prices may change these last figures.
The final test requires every upper bound to be strictly negative.

[Groups](../../python/joined_groups.py) · [Weights](../../data/joined-weights.xz) ·
[Prices](../../cpp/joint_prices.cpp) · [Path and final check](../../python/combined_path.py)

The SHA-256 of the compressed weights is
`b11a19d886881d0a300d7eb14fb76f7de597d64e9657aa54c72e7a53521e4516`.
