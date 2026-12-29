# When can a renaming hide a change of starts?

At the four corners of each [rectangle](orbit-rectangles.md) add
the two opposite selection bits and subtract the other two. Keep
the integer answers, including signs. When renaming bells, carry
each sign with its row. For an odd renaming read the sixes backwards.

**Theorem by finite calculation.** In every cover except one design,
the 1,260 signed answers and the 840 actual starts have exactly the
same symmetry group. This includes covers with **even** numbers of
round blocks. Calls at complete Q-sets are unrestricted.

The exception is the [union of 60 plain courses and 84 bob orbits](orbit-rectangles.md#checking-the-zero-list-on-covers).
All its answers are zero. The 126 labelled versions give the same
list. Each has just $5040/126=40$ symmetries of the actual starts.

Equivalently, among the images of any one cover under the 5,040
renamings, a nonzero list of answers singles out its starts exactly.
The statement concerns renamed images of a cover. It leaves open
whether unrelated covers can give the same nonzero list.

## Reduction to orders two and four

The calculation for [odd prime orders](signed-cycles.md) and the
[triple transposition](signed-reflection.md) already gives the
result for those orders and types. To see what remains, let $g$
preserve the answers of a nonexceptional cover. Each primary
component of $g$ is a power of $g$, and $g$ is their product.
On seven bells the only possible nontrivial prime power orders
are 2, 3, 4, 5 and 7. This follows by listing the possible disjoint
cycle lengths.

There are two other types of involution, $(12)$ with reversal and
$(12)(34)$. In order four there are the two types $(1234)$ with
reversal and $(1234)(56)$. In the last two cases $g^2$ is a double
transposition. After settling the involutions we may therefore
assume in **all four cases** that
$$
                            X_{g^2r}=X_r,
$$
where $X_r$ indicates whether the even row $r$ starts a six.

## Integer or half-integer heights

Use the graph whose edge $r$ joins the plain course $C(r)$ to the
bob orbit $L(r)$. The [integer rectangle calculation](orbit-rectangles.md#signed-rectangles)
gives integers $v_i$ at the 864 vertices with
$$
                   X_r-X_{gr}=v_{C(r)}-v_{L(r)}.
$$
Adding the equation for $gr$ gives
$$
                      v_i+v_{gi}=K
$$
with $K$ constant, because the graph is connected. Subtract the
same integer at every vertex to take $K=0$ or $1$. Thus the
heights $v_i-K/2$ change sign under $g$ and are either all integers
or all half-integers.

The difference across every edge is at most one in absolute value.
In particular
$$
                   |2v_i-K|\le D(i,gi),
$$
where $D$ is ordinary graph distance. The maximum distance required
in this calculation is eight. In these four actions each vertex
orbit has length exactly the order of $g$. It suffices to store
one height per orbit. For the order-four cases it takes the same
value at opposite points.

## How to cover the cases

For $K=1$ we have $v_i+v_{gi}=1$, so at any specified $i$ one of
these integers is positive. Apply $g$ if necessary. We require
$v_i>0$ at just the first vertex listed below. There is no need to
exclude the exceptional design here. In that design $X_r$ itself is
a difference of integer labels on the vertices. Give the selected
plain courses label $1$, the selected bob orbits label $-1$ and
the other vertices label zero. If $g^2$ preserves the starts it
preserves these labels. Subtracting the labels at $gi$ from the
ones at $i$ already gives $K=0$.

For $K=0$ we need only exclude nonzero $v$, since zero means that
the original starts are unchanged. Use the [same case split](signed-cycles.md#checking-a-smaller-set-of-starting-cases)
as for odd prime orders. Take orbits of vertices under the
renamings which carry $g$ to $g$ or its inverse. They preserve
$v_i+v_{gi}=0$ and the condition of having equal signed answers.
In order four this uses $X_{g^{-1}r}=X_{gr}$.

In the first orbit containing any nonzero label we may impose
$v_i>0$ at its listed representative. All vertices of earlier
orbits receive zero. To verify that these orbits suffice, take
the equations $v_i+v_{gi}=0$ and
$$
              \sum_{r\text{ ending in }s}(v_{C(r)}-v_{L(r)})=0
$$
for each suffix $s$. The latter follow from selecting one start on
each suffix before and after the renaming. Elimination modulo 11
bounds the rational dimension from above. The last column lists
the starting bound and then the bounds after fixing each successive
orbit to zero. Use the [same vertex numbers](signed-cycles.md#checking-a-smaller-set-of-starting-cases)
throughout.

| Renaming | Representatives | Dimension bounds |
| --- | --- | --- |
| $(12)$ | 436, 72, 360 | 102, 11, 5, 0 |
| $(12)(34)$ | 390, 450, 364, 436, 76 | 98, 74, 52, 30, 8, 0 |
| $(1234)$ | 364, 393, 365, 376, 390, 4 | 48, 36, 24, 14, 4, 1, 0 |
| $(1234)(56)$ | 360, 363, 364, 365, 367, 368, 370, 376, 377, 393, 371, 380, 390, 394, 395 | 50, 46, 42, 38, 34, 30, 26, 22, 18, 14, 10, 8, 6, 4, 2, 0 |

## Result and reproduction

Each test uses the selection and joint conditions, the equation
on every edge and the displayed distance bounds. Use
[thresholds](signed-reflection.md#excluding-further-solutions) and
write $v_{gi}\ge t$ as the negation of $v_i\ge K+1-t$. For $K=0$
exclude the 126 exceptional selections explicitly. For order four
add the condition that the square fixes the selection.

There are no further solutions. Among the 126 known exceptions
the counts below can be checked by relabelling alone.

| Renaming | Starts unchanged | Changed, but fixed by the square | Changed even by the square |
| --- | ---: | ---: | ---: |
| $(12)$ | 6 | 120 | 0 |
| $(12)(34)$ | 6 | 120 | 0 |
| $(1234)$ | 6 | 0 | 120 |
| $(1234)(56)$ | 2 | 4 | 120 |

Use Python 3.10 or later with assertions enabled and `python-sat`.
The calculation uses the solver's infeasibility results. The names
in the shell command specify the images of `1234567`.

~~~sh
for g in 2134567 2143567 2341567 2341657
do
    python3 -B python/signed_twice.py "$g" 0
    python3 -B python/signed_twice.py "$g" 1
done
~~~
