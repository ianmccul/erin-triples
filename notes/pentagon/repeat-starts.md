# Name two bells and see where they are

[The rule and circle](../../pdf/repeat-starts.pdf) · [The 22 lists](common-sixty.md) · [Download](../../downloads/repeat-starts.zip)

**Keep the 60 common starts. If the list of 120 starts with 7
in sixths has any nonidentity symmetry under renaming the bells, it is one
of the 22 we already know.** If we also insist on using exactly
ten pairings, it is one of the original eleven.

This concerns complete sets of round blocks of bobs-only Erin
Triples. We allow separate blocks with no gap. There is **no**
symmetry requirement on the other 720 starts, the front-four
counts or the calls. Each of the examples can be rung in closed
blocks. We have no new example of a single peal.

A 23rd list keeping those 60 starts would have to do two things.
It would need a new count table, by the
[check on the known tables](common-sixty.md).
And it would have to change under every nonidentity renaming,
even if we look only at its 120 rows.

[None of the 22](two-thirties.md) can occur in a true 5,039 or
a bobs-only peal, even if we vary all the other 720 starts.

## A rule for two named bells

Take a [reference row](../../data/pairing-rotations.tsv)
`abcde7g`. The pairing `ac bd eg` is one of the following five.

~~~
15 24 36     16 25 34     14 23 56     12 35 46     13 26 45
~~~

Find the one of the five containing `ab`. If it contains `cg`,
always use `cabde7g`. Those are the 60 common starts. If it
contains `ce`, allow any of three choices.

| Turns | Start |
|---:|---|
| 0 | `abcde7g` |
| 1 | `bcade7g` |
| 2 | `cabde7g` |

Name the treble and the 2nd. See where each stands in the reference
row. For each of the thirty ways the two bells can be placed, make up
any rule you like for choosing 0, 1 or 2. Each of the thirty answers
will be used twice. There are `3^30 = 205,891,132,094,649` possible
rules.

**Just six work.** One leaves the front three alone. Two use one
of the named bells. The other three use `12 35 46`, the one of
the five pairings containing both named bells.

| Mark | When to turn |
|---|---|
| None | Always 0 |
| Treble | 1 if the treble is `a` or `e`, otherwise 2 |
| 2nd | 1 if the 2nd is `a` or `e`, otherwise 2 |
| Pairing | 1 if the partner of `b` is `d`, `e` or `g`, otherwise 2 |
| Pairing | 0 if the partner is `d`, 1 if `e`, otherwise 2 |
| Pairing | 0 if the partner is `d` or `e`, otherwise 2 |

Why can we use a pairing when the rule sees just the places of
1 and 2? The two reference rows with these two bells in given
places differ by interchanging 3 with 5 and 4 with 6. This
preserves `12 35 46`. Both rows therefore put the partner of
`b` in the same place.

Any other two bells give the same six rules with the appropriate
names. Taking all choices of names recovers exactly
`1 + 6 + 3 × 5 = 22` lists.

For bells 1 and 2 the [three-question key](five-questions.md)
is especially short. At `1236574`, `1325674` and `1452673` count
the turns. The six lines of the table, in order, give `000`, `111`,
`222`, `211`, `201` and `200`.

Compare [reading two places](position-rules.md).
There we fixed two places, read the bells in them, and allowed only
turns 1 and 2. Here we fix two bells, read their places and allow all
three turns.

## What if several bells are marked alike?

Mark any subset of the six bells. Give an answer depending in
any way on **which places contain a mark**. Treat the marked
bells alike. Interchanging marked and unmarked gives the same
freedom, so we need only consider up to three marks.

| Bells marked | Patterns of places that occur | Rules that work |
|---|---:|---|
| None | 1 | Leave alone |
| One | 6 | Leave alone or use that bell |
| Two | 15 | Leave alone or use one of the three rules for the pairing containing the two |
| Three | 10 | Leave alone |

This includes [Wren's question about three marks](combined-marks.md).
If only turns 1 and 2 are allowed for the variable rows there is
no such rule using three bells marked alike. With two marked alike,
the first pairing rule still works. Wren's particular rule for
two marks fails. Distinguishing the two restores the two bell
rules as well.

## A circle tells us the bell names

How do we recognise the common sixty without having to guess
the right bell names? Start with any even row `abcde7g` in the
list. Drop the 7 and sit the six remaining bells in that order
round a table. Take alternate edges.

~~~
ab cd eg     bc de ga
~~~

These two pairings share no pair. So they [determine a unique
system of five pairings](eight-pairings.md#the-three-possibilities)
covering all fifteen pairs once. Score one for that system.

For instance, `3126574` gives `13 26 45` and `12 34 56`, both
in Wren's five. The row scores for Wren's system. Indeed, the
common starts are **exactly the rows scoring for that system**.
To see this, write the row as `cabde7g` using the letters of
its reference row. The two alternate pairings become `ac bd eg`
and `ab de cg`. These are precisely the two requirements for
a common start.

There are six systems. Each gets 60 of the 360 possible rows.
At any back four the three rows score for different systems,
since their first alternate pairings are different but all
contain `eg`. In the 120 rows selected, a score of **60** means
we have that system's entire common sixty.

| Rule used for the other 60 | Six scores, in decreasing order |
|---|---|
| Leave alone or mark a bell | `60 12 12 12 12 12` |
| Any of the three rules marking a pairing | `60 15 15 15 15 0` |

In the second line the mark is the one pairing shared by the
system scoring 60 and the one scoring zero. This gives another
way to read the mark. To check it, use the variable reference
row `abcde7g`. The systems scoring for turns 0, 1 and 2 share
with Wren's five respectively the pairing joining `b` to `c`,
`a` and `d`. Check this on `1236574`, `2316574` and `3126574`.
The renamings preserving the five take this example to all sixty.
None of the three pairing rules ever chooses the
system sharing its mark. The renamings fixing the mark move
the remaining four systems transitively, giving 15 apiece.
For a bell mark a rotation about that bell cycles the other
five systems, giving 12 apiece.

These scores are a quick test. To compare all 120 rows use
[the checker](../../python/circle_key.py).
It finds the names to use for the [printed key](../../pdf/five-questions.pdf).

## Why three searches suffice

A renaming preserving the 120 starts must fix 7. It must be even,
since all the starts are even rows. Of the 360 even permutations
of the other six bells, 60 preserve the five pairings. Call this
group `H`. It preserves the 60 common starts and acts freely and
transitively on the other 60 reference rows.

What about the other 300? Each would give another system scoring
60. But every pair of systems competes at **24 back fours**.
Each of the 120 back fours contributes three pairs of systems.
All fifteen pairs occur equally often, since we can rename any
system into Wren's and a five-cycle there permutes the other
five. Thus each pair occurs `120 × 3 / 15 = 24` times. The two
scores together can be at most `60 + 60 − 24 = 96`. This argument
uses no assumption about the missing pairings.

Among the 59 nonidentity elements of `H` are 15 of order two,
20 of order three and 24 of order five. For each order, all the
cyclic groups of that order are equivalent under `H`. It suffices
to try one of each, with the same choice of turn on each orbit
of reference rows.

| Order | Renaming | Independent choices | Lists that work for this renaming |
|---:|---|---:|---:|
| 2 | `(35)(46)` | 30 | 6 |
| 3 | `(123)(465)` | 20 | 7 |
| 5 | `(23645)` | 12 | 2 |

For order two the orbits are exactly the pairs of rows with 1 and
2 in the same places. For order three the two fixed pairings give
three rules each, with leave alone as the seventh. For order five
there is one fixed bell and no fixed pairing.

For a subset of marked bells, the subgroup preserving the subset
has size respectively 60, 10, 4 or 6 for zero through three marked
bells. Each such rule therefore has a nonidentity symmetry.
The checker tests the table of rules above directly on the 22 examples.

## Counting the lists without repetitions

The 60 renamings act on the 60 questions without any fixed question
for a nonidentity renaming. A subgroup of size `k` has `60/k`
orbits, giving `3^(60/k)` lists constant on its orbits. In decreasing
order of subgroup size, subtract the numbers of lists whose exact
symmetry group properly contains this subgroup. This leaves the
number with exactly that subgroup of symmetries.

There are 59 subgroups including the trivial one. Adding the counts
for the other 58 gives **3,088,401,707,165,301 distinct lists**.
If we allow just two answers the same calculation gives
16,116,276,856. The latter agrees with the ordinary (no interchange
of answers) part of the two-place calculation. The families there
and here need not be the same.

## How the exclusions were checked

The program constructs the rules for a six from the place notation.
At each back four choose one of the three turns. At each front
four choose one of the seventeen selections on the two sides
that can be joined by plains and bobs. When the remaining selections
agree on the presence or absence of a row, make that choice and
continue. This is done after every new choice of turn.

There is one more saving. For each of the three renamings there
is a second one in `H` interchanging its orbits in pairs. The
checker finds it and tests the interchange. With `(35)(46)` the
second renaming is `(12)(46)`. It swaps the places of the two
named bells in each question.
It is enough to search the earlier of a word of turns and its
image, counting both if different. The check includes the weights
of discarded branches.

| Order | Lists left by forced choices | Representatives | With examples | Search nodes |
|---:|---:|---:|---:|---:|
| 2 | 144,811,560 | 72,414,531 | 5 | 85,126,452 |
| 3 | 172,619 | 86,608 | 4 | 699,544 |
| 5 | 350 | 191 | 2 | 2,120 |

For each representative with an example, the program rings a
complete set of round blocks and verifies the renamings.
For every other representative the program tries to complete the
other 720 starts. A search node can rule out a turn only if it
contradicts a local requirement or if trying every remaining turn
of a six rules it out. The scoring heuristic affects which six
is tried next. No count table is used to prune a search.

## Reproduction

The [download](../../downloads/repeat-starts.zip)
requires Python 3.10 or later with assertions enabled, and a C++20
compiler for repeating searches.

~~~sh
python3 -B python/circle_key.py
python3 -B python/repeat_starts.py
g++ -std=c++20 -O3 cpp/repeat_starts.cpp -o starts
python3 -B python/repeat_starts.py --solver ./starts --order 5
~~~

The first command checks the circle rule. Give it a file of 120
or 840 even six starts separated by spaces or newlines for an
actual comparison. The second command checks the arithmetic,
group actions, examples and saved records. The last two repeat
the shortest search.
Omit `--order 5` to repeat all three. A full repetition takes hours.
For order two there are 3,321 jobs identified by their first eight
digits, for order three 45 by their first four digits. Specify
`--order 2 --prefix 00000000` for just one job. Adding `--filter`
repeats the forced choices without the completion searches.

In [the compressed records](../../data/repeat-starts.tsv.xz)
each hash covers the representatives left by forced choices for
one job, as successive decimal numbers followed by newlines. Read
the word in base three, double it and add one if the representative
stands for two words. The node count can vary with compiler options.
The records check coverage and the identity of the cases tested.
The exclusions rely on the program. Rerun it to check them.
