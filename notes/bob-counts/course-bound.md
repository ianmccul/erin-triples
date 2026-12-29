# How many bobs could a peal of Erin Triples use?

**Counting active courses bounds the number of bobs in a peal between
147 and 588, inclusive, in multiples of three.** The later [plain-run argument](adjacent-runs.md)
raises the lower bound to 201, and the [bob-run argument](bob-runs.md)
reduces the upper bound to 582. There are 840 calls. Here and throughout a plain course
means a whole orbit of seven sixes, or 42 changes.

The two bounds apply separately to [covers](../block-parity/local-sign.md). Write
$b$ for the number of bobs, $f_P$ for the number of blocks consisting
entirely of plains, and $f_B$ for the number consisting entirely of bobs.
Then

$$
 b+f_P\ \ge 146,\qquad (840-b)+f_B\ \ge 252,\qquad 3\mid b.
$$

For example, a cover with 624 bobs has at least 36 separate all-bob
blocks. A peal has neither kind of short block. The bounds are
necessary conditions. Their endpoints need not be attainable.

## Count the courses that supply starts

As in the [sign calculation](../block-parity/local-sign.md#the-short-proof-of-locality),
at an even start $r=abcdefg$ put

$$
 P r=caebgdf,\qquad B r=caebdfg.
$$

The 2,520 possible starts fall into 360 orbits of length seven under
$P$ and 504 orbits of length five under $B$. Call an orbit **active**
if at least one of its starts is selected. This allows a single start
in a course that is never rung as a whole.

Every active $P$-orbit either supplies a bob or is itself a whole
plain block. Indeed, if every selected start in it takes a plain,
iteration selects the full orbit and closes the block. The analogous
statement holds for active $B$-orbits and plains. Thus $b+f_P$ and
$(840-b)+f_B$ bound the respective numbers of active orbits from above.

At each oriented triple $[dfg]$ the numbers of plains at the three
choices of fourth-place bell are equal, by the local permutation
argument. Hence the total numbers of plains and bobs are both divisible
by three.

## At least 252 active bob orbits

A bob fixes the last two bells $fg$. For a fixed ordered pair there
are 20 possible sixes, one for each ordered pair $de$ of remaining
bells. The 60 possible even starts belong to 12 bob orbits.

Take $fg=67$, since every other ordered pair is an even relabelling
of this one. Write down the five pairs $de$ in each orbit, ignoring
their order. Iterating $B$ gives the following list.

~~~text
12 24 31 45 53      12 25 34 41 53      12 23 34 45 51
13 21 35 42 54      13 25 32 41 54      13 25 34 42 51
14 21 35 43 52      14 23 31 45 52      14 23 35 42 51
15 21 32 43 54      15 24 31 43 52      15 24 32 41 53
~~~

For each of the $\binom{12}5=792$ choices of five orbits, count the
different pairs in their union.

| Size of union | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Choices | 60 | 72 | 180 | 240 | 120 | 120 | 0 |

So at least six bob orbits are active for each ordered pair $fg$.
There are 42 pairs, giving at least 252 orbits.

## A hand bound of 139 active plain courses

Each suffix has three possible starts, in three distinct plain courses.
At least one of these courses must be active. The following argument
only uses this covering property.

Fix the set of active courses and apply a uniformly random even
relabelling to it. Write $X_r$ for the indicator that the **course**
containing $r$ is active after relabelling. In this note it measures a
course, whereas the sign note uses an indicator for a single start.
Every $X_r$ has mean $p$, the fraction of active courses.

Write $U=1234567$. The joint probability that the courses containing
$U$ and $r$ are both active will be denoted by $a,b',c$ respectively
for $r=1234675,1256473,1256347$. The prime distinguishes $b'$ from
the total bob count.

Here are the pair identifications used below. A pair of courses is
unchanged by starting either course at any of its seven rows. To
compare pairs, take each possible row of either course to rounds by
relabelling, and use the least row obtained in the opposite course.
In this way the three representatives above are just the three least
rows for the pairs in question.

| Courses compared with the course of $U$ | Joint probabilities, in order |
| --- | --- |
| 5341726, 3451726, 4531726 | $a,a,b'$ |
| 3271546, 7321546, 2731546 | $c,b',b'$ |
| 1267345, 1632475 | $b',b'$ |

The two courses in the last row have joint probability $c$ with one
another. Any two distinct courses through the same suffix have joint
probability $a$, by relabelling their common six. Each of the first
two rows lists all three starts at one suffix.

Four inequalities now suffice.

1. At a suffix let $N$ be its number of active courses. Since $N$ is
   1, 2 or 3, $(N-1)(N-3)\le 0$. Taking expectations and using
   $\mathbb E N=3p$ and $\mathbb E\binom N2=3a$ gives $2a\le3p-1$.
2. For suffix 1726 take the mean of $X_U(N-1)\ge0$. This gives
   $2a+b'\ge p$.
3. For suffix 1546 take the mean of $(1-X_U)(N-1)\ge0$. This gives
   $2b'+c\le4p-1$.
4. In the last row of the table the two events that the course of
   $U$ and the indicated course are both active have union of probability
   at most $p$ and intersection of probability at most $c$. Hence
   $2b'-c\le p$.

The first two imply $b'\ge1-2p$ and the last two give $4b'\le5p-1$.
Thus $13p\ge5$. This is at least $\lceil360\cdot5/13\rceil=139$
active courses, giving at least 141 bobs for a peal.

## An integer certificate for 146 active plain courses

The stronger bound uses the same idea with two indicators at a time.
For each suffix $s$ let

$$
 D_s=\sum_{r\text{ ending in }s} X_r-1.
$$

All $D_s$ are nonnegative. This time average over both even relabellings
and odd relabellings coupled with reversal. This preserves the covering
property. The last row of a six is $acbedgf$, so reversal maps all
three starts at a suffix to starts at a common suffix. It reverses
the order of each plain course and an odd relabelling restores even
starting rows. There is no assumption that the set of active courses
is symmetric.

Each line of [the certificate](../../data/course-bound.txt) consists of a positive
integer $w$, two signed rows $u,v$ and a suffix $s$. Put $L(r)=X_r$
and $L(-r)=1-X_r$. Summing the 243 lines gives the following identity
after averaging.

$$
 \sum w\,\mathbb E[L(u)L(v)D_s]
   =134588070664391379\,p-54351342229342691 .
$$

To verify it, expand each product and delete repeated factors because
$X_r^2=X_r$. Name each monomial by its set of courses up to the 5,040
maps. All coefficients for pairs and triples cancel exactly. The
constant and the single-course coefficient are the two integers shown.
The left side is nonnegative, so

$$
 360p\ge
 \frac{360\cdot54351342229342691}{134588070664391379}
 >145.
$$

Hence at least 146 courses are active. This proves the lower bound
of 147 bobs when there is no complete plain block.

The weights were found by linear programming on averages of products
of up to three indicators, then solving for the coefficients in exact
arithmetic. Only the displayed identity and nonnegativity are needed
to check the result. The [checker](../../python/check_course_bound.py) constructs
the courses from the place notation, verifies the hand calculation
and sums the integer certificate. Run it with Python 3.10 or later.
It uses no census data or external packages.

~~~sh
python3 -B python/check_course_bound.py
~~~
