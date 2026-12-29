# A three-part counter that can remember order

In the [ringing-theory argument](../overview/exact-parts.md), a counter changes by
an amount depending just on the six. Can it detect a three-part end
if we let the **order** of these changes matter?

Write $g=(123)(456)$. Take a group $G$, a function $F$ on the even
rows and an element $h_s$ for each six $s$. Ask for
$$
                 F(Pr)=F(Br)=h_s F(r)
$$
whenever $r$ is a start of $s$. Thus changing the order of two sixes
can change the result. We want the part end to have a fixed effect, say
$$
                 F(gr)=F(r)t \qquad\text{for every }r.
$$
We can also ask for $F(gr)=tF(r)$ instead.

**Result.** In either version, if $t$ is central then $t=1$, even
in a noncommutative group. In an arbitrary group $t$ must lie in every
term of the lower central series. In particular **no nilpotent group
works**. This includes all finite groups of prime power order.
For **either** shift there is a further obstruction. The shift
belongs to the second derived group $G''$. This rules out all
metabelian groups, including the invertible affine transformations
of a line over any field. The [right](#a-right-shift-in-a-metabelian-group)
and [left](#a-left-shift-in-a-metabelian-group) versions need different
arguments.

This is a limitation on the method. It does not exclude three parts
by itself. A counter allowed to distinguish a plain from a bob can
already give a [nonzero shift](additive-counters.md#a-four-count-test-for-three-parts)
in an abelian group.

## Two relations

First suppose $t$ is central, so the two versions coincide.
Certainly $t^3=1$. Since $Pr$ and $Br$ differ by rotating the last
three bells, and $P$ is a bijection, $F(abcdefg)$ depends only on the
first four bells. Denote it by $X_{abcd}$.

Left multiplication by $h_s$ preserves the ratio of two values taken
in the following order. Apply the bob to $abcdefg$ and $bcadefg$ to get
$$
 X_{abcd}^{-1}X_{bcad}=X_{caeb}^{-1}X_{abec}.
$$
For given $a,b,c$, any distinct remaining $d,e$ work, since $f,g$
can be put in the order making the row even. Choose a common $e$
when comparing two values of $d$. Hence both ratios depend on just
$a,b,c$. Write the ratio as $[abc]$.

Multiplying around a triangle and around the square
$abcd,bcad,cdab,dacb,abcd$ gives
$$
\begin{aligned}
 [abc][bca][cab]&=1,\\
 [abc][cdb][cda][abd]&=1 .
\end{aligned}
$$
The square uses the two descriptions of a ratio alternately.

The part end preserves the ratios, so $[g(a)g(b)g(c)]=[abc]$.
Taking the fourth letter to be 7 also gives
$$
 [123]=[456]=t,\qquad [132]=[465]=t^{-1}.
$$
We shall only need ratios on the other six bells.

## A calculation on six bells

We show
$$
                         [126][453]=t^{-1}.                    \tag{1}
$$
In the following table each three-digit input denotes a triangle
and each four-digit input a square. Apply $g$ as needed to individual
brackets to put their first letter at 1 or 4. Products are read
left to right. A product equal to 1 can be cyclically rotated.

| Input | Product equal to 1 |
| --- | --- |
| 1325 | $t^{-1}[142][143][135]$ |
| 135 | $[135][162][432]$ |
| 1236 | $t[143][142][126]$ |
| 1624 | $[162][165][163][164]$ |
| 1643 | $[164][436][431][163]$ |
| 4351 | $[435][432][436][431]$ |
| 1462 | $[146][435][432][142]$ |
| 165 | $[165][462][435]$ |
| 1465 | $[146]t^{-1}[462][145]$ |
| 1456 | $[145]t[453][146]$ |

Put $Y=[142]^{-1}[162][432][142]$.
The first two lines give $[142][143]=t[162][432]$. The third gives
$$
               [126]^{-1}=t[143][142]=t^2Y.
$$

The next four lines give
$$
       [162][165]=[436][431]=[142][146].
$$
Using the triangle 165 and the square 1462 we also have
$[165][462]=[435]^{-1}=[432][142][146]$. Thus
$$
\begin{aligned}
 [146][462][146]^{-1}
  &=[142]^{-1}[162][165][462][146]^{-1}\\
  &=[142]^{-1}[162][432][142]=Y .
\end{aligned}
$$
The last two lines give $[453]=t^{-2}[146][462][146]^{-1}=tY$.
Comparing with $[126]^{-1}$ proves (1).

Repeat (1) with the names $123456$ replaced first by $132654$ and
then by $132546$. Both substitutions reverse the two cycles in $g$,
so the same proof uses $t^{-1}$ in place of $t$. We obtain
$$
           [134][652]=t,\qquad [136][542]=t.
$$
Now $[652]=[463]$ and $[542]=[461]$. Since $t$ is central we can
reverse the two factors in the second product as well. The square
1346 gives
$$
             1=[134][463][461][136]=t^2.
$$
As $t^3=1$ this proves $t=1$.

## Removing the centrality assumption in nilpotent groups

Write $\gamma_1=G$ and $\gamma_{i+1}=[G,\gamma_i]$. If $t\in\gamma_i$,
its image in $G/\gamma_{i+1}$ is central. The same counter equations
hold in that quotient, so the calculation gives $t\in\gamma_{i+1}$.
Induction proves the assertion. The argument applies to either side
for the part end. Taking inverses also covers counters whose six
increments act on the right.

[The small checker](../../python/group_counters.py) constructs the table from the
triangle and square, checks the cancellations in order and repeats
them with both substitutions. It needs no data file.

~~~sh
python3 -B python/group_counters.py
~~~

## A right shift in a metabelian group

Let $G'=[G,G]$ and $G''=[G',G']$. A group is metabelian when
$G'$ is abelian, or equivalently $G''=1$. Start with the version
$F(gr)=F(r)t$, with the six increments acting on the left.

### A group with 37 generators

Retain the triangles and squares on the six moving bells. For the
right shift the bracket equations are now
$$
       [g(a)g(b)g(c)]=t^{-1}[abc]t,\qquad
       [123]=[456]=t,\quad [132]=[465]=t^{-1}.
$$
The last four equations still hold by taking the fourth letter to
be 7. Each of the 120 brackets belongs to one of 40 orbits. Use a
symbol for the least triple on each of the 36 remaining orbits,
plus a symbol $t$. Let $R$ be the group given by these generators,
the relation $t^3=1$ and all the triangles and squares after
substitution. Every counter as above gives a homomorphism from $R$
to $G$, so it suffices to prove $t\in R''$.

Use five integer coordinates, one for each of the ordered pairs
$12,14,15,16,45$. Write $e_{ab}$ for a unit vector if $ab$ lies on
the orbit of that pair under $g$ and the negative of a unit vector
if $ba$ lies on that orbit. Assign weights
$$
              w(t)=0,\qquad w([abc])=e_{ca}+e_{cb}.
$$
These add to zero on every relation. The abelianization of $R$
is free of rank five. To check this, write down the exponent sums
of the relations and eliminate over the integers. There are 32
pivots, all units. The weights also have rank five, hence the
kernel of the weight map is precisely $R'$.

### Why translated walks work

Work in $R/R''$. For each attainable weight $v$, choose a word
$A_v$ having that weight, with $A_0=1$. Attach a label to each
directed edge from $v$ to $v+w(x)$ for a generator $x$ by the rule
$$
                     A_v x A_{v+w(x)}^{-1}.
$$
All the labels have weight zero, so they commute. Every $t$ edge
is a loop of order dividing three. A walk spelling a relation from
any vertex returns there, and its edge labels multiply to one by
cancellation. Thus each walk gives a linear equation on the labels.
At the origin the $t$ loop has label $t$ itself.

The [checker](../../python/metabelian.py) uses the 131 integer vectors of even
coordinate sum and squared length at most four. Unattainable vertices
can be ignored, as no edge connects them to the origin's component.
There are 2,219 edges here. Trace every relation that stays inside
this set, starting at every possible vertex. This gives 4,694
distinct rows of signed edge counts.

An integer combination of 1,212 of these rows cancels **every**
ordinary edge exactly. The coefficients on all $t$ loops except
the one at the origin are multiples of three, while the one at
the origin is prime to three. Hence $t=1$ in $R/R''$, as required.
To verify the combination the checker expands the row operations
and sums the original rows again. Only columns for $t$ loops may
be reduced modulo three. Reducing every column would lose the
conclusion for groups containing elements of order nine.

~~~sh
python3 -B python/metabelian.py
~~~

## A left shift in a metabelian group

Suppose instead that $F(gr)=tF(r)$. The ratio of the two values
is unchanged by $g$, so $[g(a)g(b)g(c)]=[abc]$. There is a catch
in applying the first calculation. Take the fourth letter to be 7.
Then

$$
  [123]=X_{1237}^{-1}X_{2317}=X_{1237}^{-1}tX_{1237}.
$$

The analogous formulas for $[132],[456],[465]$ give conjugates of
$t^{-1},t,t^{-1}$ by **different elements**. We cannot simply use
$t$ in place of every conjugate of $t$. The following argument keeps
all four separate.

### All seven bells

Form a group $L$ with a generator for each triple up to the action
of $g$. This gives $210/3=70$ generators. Impose the triangles and
squares above on all seven bells. The four generators

$$
      [123],\quad[132],\quad[456],\quad[465]
$$

each have cube one, directly from the triangles. All these relations
hold in any counter satisfying the left-shift condition.

Use the same weight formula $w([abc])=e_{ca}+e_{cb}$, this time for
the seven ordered pairs

$$
            12,\quad14,\quad15,\quad16,\quad17,\quad45,\quad47 .
$$

For example $e_{27}=e_{17}$ and $e_{72}=-e_{17}$. Every triangle
and square has weight zero. Just the four generators displayed above
have weight zero. The check on exponent sums gives 63 integer pivots
of absolute value one. Thus the abelianization of $L$ is free of rank
seven. The weights have rank seven too, so their kernel is $L'$.

### A sum that leaves one loop

Use the [translated walks](#why-translated-walks-work) in $L/L''$.
Here each of the four special generators gives its own loop at every
vertex. The desired equality follows if we can add whole walks so
as to cancel all ordinary edges exactly and leave one copy of a
single loop, working modulo three **only on the loops**.

The [list of coefficients](../../data/left-shift.xz) does this. It consists
of 11,523 translated triangles and 50,102 translated squares. In each
line the first item gives $abc$ or $abcd$, the next seven integers give
the starting vertex in the order of pairs above, and the last integer
is the multiplier. Use the following steps in order.

| Line starts with | Steps |
| --- | --- |
| $abc$ | $[abc],[bca],[cab]$ |
| $abcd$ | $[abc],[cdb],[cda],[abd]$ |

The [checker](../../python/left_shift.py) starts from an empty table. At each
step it adds the multiplier at the key (generator, current vertex)
and then adds the weight of the step to the vertex. It checks that
every walk returns to its start. There are 59,969 keys in all.
Every ordinary entry vanishes over the integers. Reducing the loop
entries modulo three leaves just $[123]$ at the origin, with
coefficient one.

Therefore $[123]\in L''$. Its image under any counter is conjugate
to $t$. Since $G''$ is normal, **$t\in G''$** follows, as claimed.

~~~sh
python3 -B python/left_shift.py
~~~

### Finding the coefficients

Start with all walks staying among the 659 vertices of even coordinate
sum and squared length at most four. There are 18,810 distinct
nontrivial equations on 19,824 edge labels, counting the four loops at
each vertex. Eliminate the ordinary entries by integer row operations.
For two entries $a,b$ in one column, multiples $b/d,-a/d$ cancel it
where $d=\gcd(a,b)$. Keep track of the original rows throughout.
Choosing pivots divisible by the lowest possible power of three helps
to retain information on the loops.

Once the ordinary entries have gone, use linear algebra modulo three.
Any resulting equation between loops can itself be translated.
Reusing some equations at other vertices produces a single loop.
Expanding the operations gives the supplied list of original walks.
Only the final addition of walks is needed for the proof.

These obstructions concern the existence of a counter. The separate
[three-part census](start-symmetry.md#the-three-part-case) excludes
the peal.
