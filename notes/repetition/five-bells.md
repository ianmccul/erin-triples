# Two disagreements, five moving bells

**Theorem.** If a true round 5,040 of bobs-only Erin Triples exists,
its 840 calls differ in **at least three places** from every shorter
word repeated to fill the 840 places. The planned word may be false.
We count a change from a plain to a bob or a bob to a plain as one
alteration, wherever it is made.

For two halves there is an especially simple reading of this bound.
Write the two strings of 420 calls one above the other. Wherever the
letters disagree, at least one letter has to change to make them
identical. Changing just one at each disagreement suffices. The number
of disagreements is therefore exactly the distance to the nearest
repeated half. It is independent of where the conductor starts the
comparison on the circle.

* [Exact agreement](../overview/exact-parts.md#two-parts) and
  [one disagreement](../overview/open-extent.md#the-word-cannot-repeat-exactly-up-to-the-gap)
  are impossible by hand.
* With [two disagreements](two-departures.md), only a case moving
  five bells survives the earlier tests. The calculation here
  excludes **all 1,148** remaining choices of endpoints up to symmetry.
* If the number of repeats is even, group them into two halves.
  Otherwise it has a prime divisor 3, 5 or 7, since it divides 840.
  Grouping the copies accordingly, use the [three-part](three-intervals.md)
  or [five- and seven-part](almost-parts.md) argument. For five and
  seven parts the [stronger bound](three-alterations.md) is four.

The last step for the halves is a SAT calculation. Both translations
into clauses were independently checked, but the solver answers have
no separate proof certificates. The lower bound does not establish
that three changes can ever suffice.

**For a complete open 5,039**, starting at a six boundary and
counting the initial row, the 839 actual calls must differ in at
least **two** positions from any such repeated plan with the last
letter ignored. One disagreement between halves together with the
failed join gives a further 4,392 cases with a formal closing step.
All are excluded. This [open version](../overview/open-extent.md#how-near-to-an-exact-part)
also uses the earlier arguments for three, five and seven copies.

## Cut at the four exceptional steps

Use the two relabellings
$$
                 g=(35)(46),\qquad h=(36475).
$$
Each interval includes its first and last starts. Only the steps
*between* these starts are internal. The four exceptional steps are
the calls at the end of each interval.

| Interval | First start | Last start | Start reached by last call |
| --- | --- | --- | --- |
| $X$ | $r$ | $q$ | $a$ |
| $Y$ | $a$ | $t$ | $d$ |
| $gX$ | $d=gr$ | $gq$ | $ha$ |
| $hY$ | $ha$ | $ht$ | $r=gd$ |

As proved in the [classification](two-departures.md#a-small-classification),
both $a,d$ have rear set $347$. Choose them from the 72 even rows
with that property. This fixes $r$. To find $q$, take the two possible
predecessors of $a$ and use the one for which $gq$ can go to $ha$.
To find $t$, take the predecessor of $d$ for which $ht$ can go to $r$.
Both choices are unique.

Here is why. The three possible successors of any start differ by
rotating the last three. Give the plain, bob and auxiliary successor
$F$ the numbers $0,1,2$ in that order. At the two ends of $X,gX$
the difference between the numbers is fixed and nonzero modulo three,
since $g^{-1}h=(347)$. The same is true at the ends of $Y,hY$.
Of the three pairs with prescribed difference, exactly one uses
ordinary calls throughout. The other two are obtained by adding one
or two to **both** numbers.

Thus for an [open extent](../overview/open-extent.md#how-near-to-an-exact-part)
with one ordinary disagreement and one formal $F$ at the gap,
there are four versions for each $a,d$. Choose which pair contains
$F$ and add either one or two on that pair. All internal steps remain
ordinary. This handles a gap in either half.

## Symmetries

* **Exchange halves.** Start at $d$, which replaces $g,h$ by
  $g,h^{-1}$. Relabel by $J=(36)(45)$ to restore them. The new
  endpoints in place of $a,d$ are $Jha,Jr$.
* **Reverse.** For a start $u$ let $\bar u$ be the row after the
  first five changes with bells 1 and 2 interchanged to restore
  even parity. Each step $u\to v$ reverses to
  $\bar v\to\bar u$ with the same call. This holds for $F$ too.
  Start the reversed list at $\overline{gq}$, so the first four
  intervals run backwards through $gX,Y,X,hY$. The relabellings
  between halves are again $g,h$. The new endpoints in place of
  $a,d$ are $\bar t,\bar q$.

Both operations are involutions. Their product is another involution.
For each orbit the checker verifies all eight end starts and closure
under the two operations.

All eight suffixes must be distinct unless one interval has just
one start. In the latter case its first and last starts would be
identical. The direct check includes this possibility, counting only
one suffix for any coincident ends of the same interval. It never
survives.

| Case | All ordered choices | After checking end suffixes | Size-two orbits left | Size-four orbits left | Tests |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two ordinary disagreements | 5,184 | 4,464 | 64 | 1,084 | 1,148 |
| With one formal step | 20,736 | 17,568 | 0 | 4,392 | 4,392 |

## A smaller necessary problem

Keep $Y$ as it stands. On $X$, identify every row with its image
under $g$. This does not identify two different positions of $X$
since $X,gX$ have disjoint suffix sets. It allows us to express
the fact that both copies follow the same internal calls without
guessing which lift is taken at each position.

Write $x_s$ for selection of the suffix **pair** $\{s,gs\}$ by
$X$, and $y_s$ for selection of the individual suffix $s$ by $Y$.
Use the same convention on rows. There are
$420+840+1260+2520=5040$ binary variables. Impose the following
conditions, separately for each test in the table.

1. For each of the 840 suffixes $s$, exactly one of
   $x_s,y_s,y_{h^{-1}s}$ holds. These correspond to coverage by
   $X$ or $gX$ together, by $Y$, or by $hY$ respectively.
2. For each suffix variable, the number of selected row variables
   among its three rotations equals that variable, as integers.
3. Select the four ends $x_r,x_q,y_a,y_t$.
4. Use one joint for each ordered prefix on $Y$ and for each
   $g$-pair of prefixes on $X$. All these pairs have two members
   because $g$ fixes just three letters. At a joint take the
   three source variables and the three target variables. Replace
   the **last** start by zero on the source side and the **first**
   start by zero on the target side, for their respective intervals.
   Require that the remaining sources can be matched to the remaining
   targets by plains and bobs.

Step 4 is local. Before the substitutions it allows the familiar
17 cases, comprising an empty matching, six singleton pairs, nine
pairs of two-element sets and the full joint. For six bits, list
every minimal assignment of some bits that cannot be extended to
one of those 17. There are six of size three and twelve of size four.
Forbid each by one clause. The whole calculation uses 34,840 clauses
per test, including the first three steps.

There is no condition that the interior of either interval is
connected. For instance these tests permit extra disjoint circuits.
A genuine peal would satisfy every condition. Thus an unsatisfiable
instance excludes those endpoints, while a satisfying assignment
would require further investigation.

## A version using individual calls

[five_edges.py](../../python/five_edges.py) retains the first three conditions.
Replace the matching rule by a bit for each internal step. Delete
steps entering the first start or leaving the last, in each layer.
On $X$ keep identifying a step with its $g$-image, including its
call. Each of the remaining 7,552 bits indicates whether its step
is used. The incoming steps sum to the selected-start bit except at
the first start, and outgoing steps do likewise except at the last.
Also require a selected start to have some selected predecessor
and successor where applicable.

A path between distinct ends cannot include a whole internal cycle.
In particular, forbid selecting every step of a plain orbit or every
step of a bob orbit. This is valid after identifying the two copies
of $X$ because distinct positions on $X$ have distinct suffix pairs.
Each of these orbits has length seven or five even in the quotient.
Each length is odd and the identification is by an involution.

This gives 12,592 variables. The number of clauses is 51,236
except when two cuts remove the same cycle prohibition. There are
four ordinary cases and eight cases with a formal step having
51,237 clauses. A larger internal circuit is still permitted, so
this remains a necessary test.

## Independent check

[check_five.py](../../python/check_five.py) generates both ordinary successors
by ringing the actual changes. It finds the exceptional steps
by trying all the calls at both ends directly. It checks that
representatives and their images cover exactly the resulting
lists of ends.

For the Boolean conditions the independent calculation builds
the bipartite graphs of available calls. It takes their connected
components, enumerates injective partial maps along the edges,
and forms the corresponding truth tables. From these and the
suffix constraints it regenerates each collection of clauses.
It compares the two collections after renaming variables, retaining
multiplicities. This check has been run on all 5,540 instances.
[check_five_edges.py](../../python/check_five_edges.py) checks the second encoding
on all 5,540 cases too. It names arcs by their actual ends, constructs
the whole graph first and subtracts the affected constraints at the
cuts. It generates degree constraints from truth tables and checks
each cycle by ringing. Both checks verify translations independently
of the SAT result.

## What the solvers found

Every test with two ordinary disagreements was unsatisfiable. The
[record of tests](../../data/five-ordinary.txt) gives one successful exclusion
for each of the 1,148 cases. These runs took 165.85 CPU hours in total,
excluding discarded runs and the separate checks of the translations.

Every test with one ordinary disagreement and one formal step was
also unsatisfiable. The [second record](../../data/five-gap.txt) covers 4,392
cases, taking 935.03 CPU hours on the recorded runs. These two
calculations are independent of the catalogue of known covers.

| Letter | Conditions | Solver | Two ordinary | One formal |
| --- | --- | --- | ---: | ---: |
| J | Joint matching | Kissat 4.0.4 | 744 | 0 |
| A | Individual calls | CaDiCaL 1.9.5 | 402 | 4,350 |
| K | Individual calls | Kissat 4.0.4 | 2 | 42 |
| | | Total | 1,148 | 4,392 |

For example, ordinary case 1126, the longest recorded run, has the
following four intervals. Each pair of corresponding intervals would
have the same calls up to its last step.

| Interval | First start | Last start | Last step | Next start |
| --- | --- | --- | --- | --- |
| $X$ | 3421765 | 6257134 | Plain | 5612473 |
| $Y$ | 5612473 | 6154237 | Plain | 5621743 |
| $gX$ | 5621743 | 4237156 | Bob | 3412756 |
| $hY$ | 3412756 | 4137265 | Bob | 3421765 |

All four final steps work when rung in isolation. CaDiCaL found
that even the weaker conditions on the interiors could not hold
together. The run used 14,043 CPU seconds.

[The replay script](../../python/five_trials.py) regenerates the endpoint list
in order. For each letter it rebuilds the chosen list of clauses
and checks the aggregate SHA-256 digest against the one computed
from the 1,148 or 4,392 original input digests. This catches changes to
the instances. To repeat the exclusions themselves, run the SAT solvers.

## Reproduction

Use Python 3.10 or later with assertions. Writing a single instance
and checking the encoding require just the standard library. The
instance indices start at zero.

~~~sh
python3 -B python/five_bells.py --index 0 --dimacs /tmp/erin-five.cnf
python3 -B python/check_five.py --all
python3 -B python/check_five.py --gap --all
python3 -B python/check_five_edges.py --all
python3 -B python/check_five_edges.py --gap --all
~~~

The first two commands below check the recorded inputs. The other two
repeat the SAT runs and need `python-sat` version `1.9.dev27`.
For smaller batches use `--start` inclusive and `--stop` exclusive.
With neither option, the cases are processed sequentially.

~~~sh
python3 -B python/five_trials.py --replay data/five-ordinary.txt --inputs-only
python3 -B python/five_trials.py --replay data/five-gap.txt --inputs-only
python3 -B python/five_trials.py --replay data/five-ordinary.txt
python3 -B python/five_trials.py --replay data/five-gap.txt
~~~

To try all cases with just one solver and encoding, use the commands
below. These use `kissat404` for the joint encoding and `cadical195`
for the arc encoding. Select one case with `--index`.

~~~sh
python3 -B python/five_bells.py --solve
python3 -B python/five_bells.py --gap --solve
python3 -B python/five_edges.py --solve
python3 -B python/five_edges.py --gap --solve
~~~
