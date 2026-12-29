# Paying for the short join in 5,002

[Joining some pairs together](combined-path.md) raises this lower bound to **198**.

A true round 5,002 of bobs-only Erin needs **at least 195 bobs**.
This allows every choice of starts, calls and missing rows. The
[393-bob calling](../../pdf/5002-393.pdf) provides an upper bound, attained
with the same omissions as Richard Weeks's 468.

The calculation uses the [overlapping pairs of runs](adjacent-runs.md)
from the bound of 201 for 5,040. The main difference is that we now
have a path. All its interior runs enter two groups, while the first
and last run each enter only one. Keeping track of those two half
contributions is important.

## A path on 834 sixes

Normalize the short six to start at `1234567`. Its four changes are
`3137` or `3135`. The successor is the same as after a whole six
from `3124567` with the same call. Substitute that whole six. We
obtain a path from `3124567` to `1234567` using 834 different suffixes
as sources, with the same number $B$ of bobs. There is one jump in
rotation between the two ends. Let $M$ be the six omitted suffixes.
The [omission test](../other-designs/near-extent.md) gives 184 possibilities and shows
that $B$ is divisible by three.

Write $i-1$ for the number of initial plains and $t$ for the number
of terminal plains. Both are at most six. We can take $i-1\le t$
by reversing and renaming the bells. Indeed the
[reversal on starts](../exact-parts/start-symmetry.md) sends each ordinary step to
a reversed step of the same type. Renaming the image of `3124567` to
rounds takes the image of rounds to `3124567`.

Remove the initial run of $i-1$ plains and a bob, and the final $t$
plains. Let $J$ denote their $i+t$ source suffixes. What is left
consists of $B-1$ runs, each ending in a bob. Use adjacent runs as
ordered groups, so there are $g=B-2$ groups. There are plenty of
runs since none has length above seven. Denote the first and last
remaining runs, including their starting rows and lengths, by $A$
and $C$. Write $a,b$ for their lengths and $L$ for the $a+b$
suffixes in their union.

The word `PPPBPPP` [repeats a suffix](plain-runs.md#two-seven-call-words).
Hence $\min(i,a)\le3$ and $\min(t+1,b)\le3$. Read forwards and
backwards from the ends to determine $J,A,C$ from $(i,t,a,b)$.
Reject repetitions in $J,L$ and between them. There are **579**
possibilities. Combining with all $M$ disjoint from $J\cup L$
leaves **102,086** tests.

## Correcting the sum of squares

Use the notation $K_R(S),F_R(S),V_R(S),D$ of
[the group calculation](adjacent-runs.md#cancelling-terms-and-squares).
Here $D=60{,}000^2$. For each group $R$ take its own labelling,
sending its starting row to rounds. Let $w_R(H)$ mean the sum of
its weights on the suffixes of $H$ in that labelling. Evaluate
$u_R$ at a run by its starting row and length. Set

$$
 f_R^M=4w_R(M),\qquad
 f_R^J=4w_R(J)+2w_R(L)+2\bigl(u_R(C)-u_R(A)\bigr).
$$

Each used suffix appears twice in the groups except the suffixes of
$L$, which appear once. The weights on all 840 suffixes sum to zero.
The differences of $u_R$ telescope. This gives

$$
   -2\sum_S F_R(S)=f_R^M+f_R^J,\qquad
   \sum_R \ell_R=834-|J|-\tfrac12|L|,
$$

where $\ell_R$ is the mean length of the two runs in $R$.

The previous comparison of distinct groups required consistency on
all common suffixes, extending each group by one start at each end.
The extra predecessor comes from a bob and the extra following start
receives a bob. These are all genuine steps. The only possible
conflict is when the two ends of the extended path meet at the jump,
which here means $t=0$ and $i=1$. Only the first and last groups
can then conflict.

Allow for this pair as follows. The squared norm of any group vector
is at most 651,689,348. This also bounds a scalar product by
Cauchy–Schwarz. Test all 33 choices of the first group starting
immediately after the bob from `3124567`, and the 33 choices of the
last group ending at rounds. The maximum of $F_R(S)+F_S(R)$ is
1,052,467,106. Define $e=2(651689348+1052467106)$ when $t=0$ and
zero otherwise. This pays for both orders, retaining the usual
allowance as well.

Put $\alpha=4.237$, $\epsilon=0.000012$. Summing the previous
diagonal and off-diagonal bounds gives

$$
 0\le \frac{1}{D}\sum_{R,S}K_R(S)
 \le \alpha g-834+|J|+\tfrac12|L|
    +\epsilon g(g-1)+\frac{e+\sum_R(f_R^M+f_R^J)}{D}.       \tag{1}
$$

## Signed prices

For each of $M,J$ find integer prices $p_s$ on suffixes and
potentials $v_X$ on the 17,640 possibilities for a run $X$.
They may be negative. With $\lambda_M=0.07$ and $\lambda_J=0.04$,
check for every eligible group $R=(X,Y)$ the integer inequality

$$
        2 f_R \le 2D\lambda+\sum_{s\in R}p_s+2v_X-2v_Y.       \tag{2}
$$

The two price systems are separate. Thus the number of large tables
to compute is $8+579$ rather than 102,086.

* For $M$, neither run nor either neighbouring start may use $M$.
  The 184 lists are in eight classes under even relabelling of the
  list alone. Transport the prices and potentials back to the
  original labels after checking (2).
* For $J$, neither run may use $J$. If the predecessor uses $J$,
  or the group uses any suffix of $A$, its first run must be $A$.
  If the following start uses $J$, or the group uses any suffix of
  $C$, its second run must be $C$.

Add the two systems. For their combined prices and potentials we have

$$
 \sum_R(f_R^M+f_R^J)
  \le 0.11Dg+\sum_{s\notin M\cup J}p_s
                        -\tfrac12\sum_{s\in L}p_s+v_A-v_C .
$$

The last expression counts each suffix with its exact multiplicity.
Consequently signed prices cause no problem even when the two
systems are computed separately. If $B\le192$ then $g\le190$.
Using 190 everywhere on the right of (1) after this substitution
gives a strictly negative upper bound in every case. The next
possible value of $B$ is 195.

The run here checked 45,164,706 price inequalities, of which 628,726
were for $M$. Its largest upper bound after multiplication by $2D$
was $-27{,}706{,}148{,}395$ at $(6,6,3,2)$. Numerical iteration may
give slightly different prices. The checker requires the final bound
to be negative in every case.

## Verification

[run_prices.cpp](../../cpp/run_prices.cpp) uses a numerical iteration to propose
prices. [path_bound.py](../../python/path_bound.py) verifies (2) and all the final
bounds in integer arithmetic. The proof depends only on those checks.
The first command checks the common group inequalities. Use Python
3.10 or later, NumPy and a C++20 compiler.

~~~sh
python3 -B python/adjacent_bound.py
g++ -O3 -march=native -std=c++20 cpp/run_prices.cpp -o /tmp/erin-prices
python3 -B python/path_bound.py /tmp/erin-prices
~~~
