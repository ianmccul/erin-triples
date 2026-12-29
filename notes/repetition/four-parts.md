# Why changing two calls cannot rescue four parts

Suppose an 840-call word of plains and bobs is obtained by altering
two calls of a shorter word repeated an integer number of times.
For it to be a true round 5,040 of Erin Triples, **the shorter word
must have length 420**. The two halves must disagree at exactly two
positions. The [two-interval reduction](two-departures.md) and the
[five-bell calculation](five-bells.md) now exclude that possibility
too. This note gives a separate argument for four parts that needs
none of the five-bell SAT tests.

Indeed a prime divisor 3, 5 or 7 of the number of repeats would
allow us to group the original repeats into [three](three-intervals.md),
[five or seven](almost-parts.md) copies. If the number is divisible
by four, group them into four copies. This note deals with those.

## Two relabellings between halves

Let $L=210$ and ring four copies of any planned word of length $L$.
Cut just after the second alteration so that the actual changes to
the calling occur at calls $k$ and 840, with $1\le k\le420$.
If $k=420$ the same two planned letters have been changed in the same
way. The actual halves would agree, already [impossible](../overview/exact-parts.md#two-parts).
Otherwise the halves disagree precisely at these two positions modulo 420.

Write $H$ for the initial row and $\gamma$ for the relabelling carrying
$H$ to the result of one planned part. With even starts, $\gamma$ is
even. The actual starts agree with the plan up to the $k$th start,
then are relabelled by a 3-cycle $D$ for the rest of the calling.
If we restored only the last call, the result would be
$$
                   D\gamma^4 H=C H
$$
where $C$ cycles the last three bells of $H$. Use even relabelling to
put $C=(576)$. The order of products is from right to left.

The four actual suffixes in each column of the plan belong to one
orbit of $\langle\gamma,C\rangle$. Its size must be divisible by four.
The 3-cycle test on $D=C\gamma^{-4}$ leaves 832 of 2,520 possible
$\gamma$. The orbit test leaves the following numbers.

| Cycle lengths of $\gamma$ | Number | Reason for exclusion |
| --- | ---: | --- |
| 2, 2 | 84 | Repetition 420 starts apart |
| 3 | 12 | Four-bell case between halves |
| 2, 2, 3 | 36 | Four-bell case between halves |
| 2, 4 | 630 | Two-part comparison with a discrepancy |
| 5 | 36 | Comparison on four-column partitions |

For the first row use $840-k>420$ consecutive starts with the same
relabelling of the plan. For the next two, the relabellings between
corresponding starts of the two halves are
$$
           g=D\gamma^2,\qquad h=D\gamma^2D^{-1}
$$
on the first $k$ and last $420-k$ starts respectively. In each case
the pair is conjugate to the [excluded four-bell case](two-departures.md#excluding-the-four-bell-case).
The checker tests the conjugation directly.

## An argument by hand for all 630 elements of order four

Here $\gamma^4=1$ and $D=C$. Let $v(s)$ be the number of visits to
suffix $s$ in the unaltered 840 less one. This function is invariant
under $\gamma$. Its sum on each $C$-orbit is zero because the
alterations only relabel starts within that orbit.

For a pair of bells $i,j$ let $\phi_{ij}(s)$ be 1 if the usual
[comparison](../overview/exact-parts.md#two-parts) flips on that six, 0 otherwise.
It depends only on where the two bells occur in the suffix, counting
absence as a possibility. Define an **integer** sum
$$
                 W_{ij}=\sum_s v(s)\phi_{ij}(s).
$$
Every $W_{ij}$ is even. The planned word closes, so the comparison
returns to its initial value, and the complete extent contributes 240
flips. The following further facts follow by relabelling.

* $W_{\gamma i,\gamma j}=W_{ij}$ by invariance of $v$.
* $W_{ij}=0$ if both bells lie outside the three letters $T$ of $C$.
* For $i$ outside $T$, $\sum_{j\in T}W_{ij}=0$. Also
  $\sum_{\{i,j\}\subset T}W_{ij}=0$.

In the last two statements the function multiplying $v$ is invariant
under $C$.

Write the 4-cycle in $\gamma$ as $(abcd)$. For either opposite
pair, say $a,c$, the first 420 calls of the plan interchange the
two bells. Hence they give an odd number of flips. The second
420 give the same number because $\gamma^2$ interchanges this pair.
Subtracting 240 shows
$$
                         W_{ac}=W_{bd}\equiv2\pmod4.
$$
Thus $T$ meets both opposite pairs. This is impossible.

* If $T$ contains three of the four letters, put $a$ outside $T$.
  Then $W_{ac}=-W_{ab}-W_{ad}=-2W_{ab}$, a multiple of four.
* Otherwise $T$ contains two adjacent letters, say $c,d$, and
  another letter $f$. All adjacent pairs have weight zero since
  $W_{ab}=0$. If $\gamma$ moves $f$, it interchanges it with a
  letter outside $T$. Then $W_{af}=W_{b,\gamma f}=0$. If $\gamma$
  fixes $f$, the sum within $T$ gives $0=W_{cd}+W_{cf}+W_{df}=2W_{af}$.
  Either way, summing from $a$ to $T$ now gives $W_{ac}=0$.

No truth assumption on the original word, or restriction on the
spacing of the two changes, was needed for this part of the proof.

## The 5-cycle

The 36 remaining choices are conjugate under the even permutations
fixing $C$ by conjugation. Put $\gamma=(34567)$. Then $D=(347)$.
Let $s$ be the planned suffix in a column of the first part.
For brevity write a map for its image of $s$. The four actual
suffixes in the column must form one of the following sets.

| First difference | First $r$ columns, called $X$ | Remaining columns, called $Y$ |
| --- | --- | --- |
| $k\le210$, $r=k$ | $1,D\gamma,D\gamma^2,D\gamma^3$ | $D,D\gamma,D\gamma^2,D\gamma^3$ |
| $k>210$, $r=k-210$ | $1,\gamma,D\gamma^2,D\gamma^3$ | $1,D\gamma,D\gamma^2,D\gamma^3$ |

Discard any set with fewer than four elements. In each orbit of
$\langle\gamma,C\rangle$ we must partition its suffixes by these
sets. With $k\le210$ there is no partition even on the orbit of
`1234`. Suppose $k>210$. Let $A$ be the planned row after the first
$r$ columns. The support of $D$ is the rear of $\gamma A$, so
the rear set at $A$ is $367$.

**Count how many of 6 and 7 are beaten by 3 in the two-part
comparison.** At $H$ the count is zero since 3 is in the front
four and 6, 7 in the rear. At $A$ the three are at the rear,
where the comparison is cyclic, so the count is one. Therefore
the $X$ columns must give an odd sum of changes in this counter.
Its change modulo two at each planned suffix is independent of
the rotation and of the call.

For each orbit enumerate partitions. Pick a suffix still to be
covered and try each compatible column containing it. Keep two
counts of completions according to the parity from the $X$ columns.
An $X$ column which flips the count interchanges the two answers.
Even if two columns cover the same set, retain both options.

| Orbit size | Orbits | Even partitions per orbit | Odd partitions per orbit |
| ---: | ---: | ---: | ---: |
| 20 | 12 | 60 | 0 |
| 60 | 10 | 11,160 | 0 |

Thus every orbit contributes an even total, contradicting the required
change of one.

## A gap at the finish

Suppose the first 839 calls of a four-part plan are changed at
one position to give an [open 5,039](../overview/open-extent.md) visiting all
rows. Fill the gap with the unique successor giving rounds, even
if it requires the formal third successor $F$. There must be two
alterations in total. With only one, cutting after it gives identical
419-call strings in the two halves, which is
[impossible](../overview/open-extent.md#the-word-cannot-repeat-exactly-up-to-the-gap).
The same observation rules out $k=420$ by cutting after the gap.
If there is only one alteration and the gap was filled with an ordinary
call, the cut also follows an ordinary call.

All the other arguments above use only that a change of successor
cycles the rear bells, apart from the four-bell case. The
[extended four-bell check](two-departures.md#one-formal-call)
covers one use of $F$. So the four-part exclusion applies also to
an open extent with a single altered call among the 839. Combining
just this proof and the exclusions for three, five and seven copies
leaves period 420 to test separately.

## Reproduction

The [short checker](../../python/four_parts.py) verifies the classification, tests
the comparison at each suffix, and counts all the partitions. The
four-bell search uses the [separate two-interval checker](two-departures.md#reproduce).

~~~sh
python3 -B python/four_parts.py
g++ -O3 -march=native -std=c++20 cpp/two_departures.cpp -o /tmp/erin-four
python3 -B python/two_departures.py --solver /tmp/erin-four
python3 -B python/two_departures.py --input | /tmp/erin-four --open
~~~
