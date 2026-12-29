# How few bobs could a long round block use?

The following lower bounds on bobs allow **all choices of starts,
omitted rows and calls** in a true round block of Erin Triples with
plains and bobs. They are necessary conditions. The [393-bob
calling](../../pdf/5002-393.pdf) gives an upper bound on the minimum at 5,002.
The space between 195 and 393 remains open.

| Changes | Bobs at least | Remainder modulo 3 |
| ---: | ---: | ---: |
| [5,002](path-bound.md) | **195** | 0 |
| [5,004](omission-bound.md) | **198** | 0 |
| [5,010](adjacent-runs.md#paying-for-five-missing-sixes) | **196** | 1 |
| [5,040](adjacent-runs.md) | **201** | 0 |

The [omission argument](../other-designs/near-extent.md) gives the remainders and
excludes the other lengths from 5,002 to 5,040. Here we adapt the
[sum of squares](square-bound.md) to missing sixes and to a change
in the front three at the join. The calculation below gives 192 at
5,002, 195 at 5,004 and 193 at 5,010, and uses the bound of 198 at 5,040.
[Overlapping pairs of runs](adjacent-runs.md) give the stronger bounds
in the table, with a [correction at the short join](path-bound.md)
and [an extra group at 5,004](omission-bound.md).

## The inequality for the remaining groups

Use the same 15 types of group of runs as at 5,040. A group begins
just after a bob and ends with a bob. Its type $i$ has $c_i$ bobs
and $\ell_i$ sixes. Use $D=20{,}000^2$. Let $d_i$ be the diagonal
score $V_R(R)$ of a group of type $i$. The earlier calculation
checks the following slightly tighter inequalities too.

$$
      d_i\le (107c_i/25-\ell_i)D,\qquad
      V_R(S)\le 16{,}684 \quad(R\ne S).
$$

Suppose the groups make up a circuit, or a path from $a$ to $b$
with the start $b$ itself excluded. Let $H$ be all the suffixes
outside these groups. For a group $R$ of type $i$ with initial row $x$,
read labels in the coordinate system sending $x$ to rounds. Write

$$
 T_R(H,a,b)=2\left(\sum_{s\in H}w_i(x^{-1}s)
                     +u_i(x^{-1}b)-u_i(x^{-1}a)\right).
$$

For a circuit drop the last two terms and write $T_R(H)$. The
weights $w_i$ sum to zero and the flow terms $u_i$ cancel except at
the two ends. Thus $2\sum_S F_R(S)=-T_R$. The same squared length as
before is nonnegative. For $g$ groups for which the distinct-pair
test is valid we obtain

$$
       0\le\sum_R (d_i+T_R)+16{,}684\,g(g-1).                 \tag{1}
$$

At 5,004 and 5,010 we have a circuit and $H$ is just the actual
missing list. At 5,002 we will use a path.

## A short calculation for 5,004 and 5,010

It suffices to check the six possible omission lists up to even
relabelling. Let $L=10^6$. For each list use integer prices $p_s$
on suffixes, potentials $v_r$ on even rows and a positive multiplier
$\rho$. At every candidate group $R$ starting at $x$ and ending
at the next start $y$ verify

$$
     \sum_{s\in R} p_s+v_x-v_y-20
           +\rho(d_i+T_R)/D \ \le\ Lc_i .                       \tag{2}
$$

A group cannot include a missing suffix. Its immediately preceding
and following starts must also use available suffixes, since both
adjacent calls at these cuts are bobs. All other candidates are
tested. The allowance of 20 per group takes care of rounding and
is included in the bound.

Let $B$ be the number of bobs. If $B>195$ there is nothing to
prove. Otherwise $g\le195$. Sum (2), cancel $v$ around the circuit
and use (1) to obtain

$$
 LB\ \ge\sum_{s\notin H}p_s -20\cdot195
                  -\rho\,16{,}684\cdot195\cdot194/D .
$$

| Missing suffixes | Ceiling of bound on $B$ | After the remainder test |
| --- | ---: | ---: |
| `1234 2134 5634 6734 7534` | 193 | 193 |
| `1234 2134 5643 6743 7543` | 193 | 193 |
| `1234 2534 5634 6734 7134` | 193 | 193 |
| `1234 2534 5734 6134 7634` | 194 | **196** |
| `1234 2536 4623 5137 6753 7413` | 193 | 195 |
| `1234 2537 4723 5136 6413 7653` | 194 | 195 |

## At 5,002, cut out the join

Normalize the four-change short group to start at rounds $r=1234567$.
Its successor after either call is exactly the ordinary successor of
$Y=3124567$ after that call. Thus there is an ordinary path of 834
steps starting at $Y$ and finishing at $r$. Its sources have distinct
suffixes. The end has the same suffix as the start. We may treat this
as a change of rotation from $r$ to $Y$, at no cost in bobs. Let $M$
be the six actually missing suffixes.

The path begins with $i-1$ plains and a bob, and ends in $t$ plains.
There can be at most six consecutive plains since seven would return to
the same row. Reversing and renormalizing swaps the lengths of these
two strings of plains. Use the direction with $i-1\le t$.

1. Remove the first run of length $i$, and the $t$ final plains.
2. If the last whole run before those final plains is long, remove
   it too and let $h$ be its length. Then $t\le2$ since `PPPBPPP`
   would repeat a suffix. Otherwise put $h=0$.
3. If $(i,t,h)=(1,0,0)$ remove one more whole run at the beginning
   and let $j$ be its length. Otherwise put $j=0$. This extra cut
   stops the two ends seeing different rotations of the same six.

The four numbers determine the removed suffixes $J$, the number $c$
of bobs removed and the two ends $a,b$ of the remaining path. Read
forward from $Y$ and backwards from $r$ to compute them. Reject a
repeated removed suffix. Also the first remaining start $a$ and the
last, $B_{\rm bob}^{-1}b$, must occupy two distinct suffixes outside
$J$. This leaves **54 configurations**. The remaining path is long
enough to have many runs even in the shortest case.

The remaining last run is short since consecutive long runs are
impossible. Group each long run with its short successor as before.
All neighbouring bobs assumed by the pair test are present in the
ordinary path. At its ends the test sees the predecessor of $a$ and
the row $b$. Their suffixes are different, by step 3. Thus no
comparison of two groups sees the jump from $r$ to $Y$, and (1)
applies with $H=M\cup J$.

## Paying for the two sorts of omissions separately

Split $T_R$ into $T_R(M)$ and $T_R(J,a,b)$. Suppose $B\le189$, so
$g\le189$. For each part separately call its value $T'_R$. The table
gives **nonnegative** suffix prices and arbitrary potentials with

$$
         L T'_R/D\ \le\ \sum_{s\in R}p_s+v_x-v_y+20
$$

on every possible remaining group.

* For $M$ use all groups disjoint from $M$, including both neighbours
  in the disjointness test. Even the two neighbours at the ends of
  the path are present in the original list. The 184 lists lie in
  eight orbits when we forget the labels at the short group and
  relabel $M$ alone. The check uses the larger list of 192 before
  excluding `4567`. The two endpoint potentials add at most
  $\max v-\min v$. Adding all prices, this range and $20\cdot189$
  gives at most **$11L$** in each of the eight tests.
* For $J$ use the 54 configurations. A group cannot use a removed
  suffix. Only a group starting at $a$ can have its predecessor
  removed, and only one leading to $b$ can have its next start
  removed. A group meeting the first or last remaining suffix must
  start at $a$ or lead to $b$, respectively. No following start can
  use the suffix of $a$, and only $b$ itself can follow at its
  suffix. Adding all prices, $v_a-v_b$ and $20\cdot189$ gives at most
  **$(12-|J|+107c/25)L$** in every test.

Nonnegativity lets us include even the unused suffix prices as an
upper bound. In (1) the diagonal terms divided by $D$ add to at
most $107(B-c)/25-(834-|J|)$. Combining this with the two estimates,

$$
       0\ \le\ 107\cdot189/25-834+11+12+
                    16{,}684\cdot189\cdot188/D < 0 .
$$

This rules out 189 bobs or fewer. The next count of 192 is excluded
by the [overlapping calculation](path-bound.md).

## Reproduce

[near_bobs.py](../../python/near_bobs.py) first repeats the complete group-pair
test. It then checks **2,407,649** individual price inequalities.
The 68 lines of [near-prices.txt](../../data/near-prices.txt) after the scale
give the case, $\rho$ (zero in the two upper bounds), 840 prices
in suffix order and 2,520 potentials in even-row order. Cases `c0`
to `c5` use the first table of missing suffixes above, `s0` to `s7`
use the eight least lists in their orbits, and four digits give
$i,t,h,j$. Linear programming suggested values, which were rounded
to integers. The certificate requires no optimization software.

~~~sh
python3 -B python/near_bobs.py
~~~

NumPy speeds up the scalar products. Use `--standard` to repeat the
whole calculation with the Python standard library.
