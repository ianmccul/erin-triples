# Twenty full Q-sets and the two tables they allow

[Illustrated explanation, page 3](../../pdf/count-patterns.pdf#page=3) ·
[Parker's calling checked](../../python/parker_10817.py) ·
[Exhaustive test](../../python/twenty_fronts.py)

**Take a true 5,039 of Erin Triples with plains and bobs only, starting
at a six boundary.** Look at all 840 rows immediately before the
calling positions, counting the last row too. Choose five bells and put them
round a pentagon. For each choice of four of the five, two bells are
near the missing corner and two are far.

If **every order far, near, far, near occurs three times in front**,
the entire table of first-four counts is forced. It is the one in the
[394](../../callings/open-5039-394.txt), up to names. In particular at least nine
Q-sets must be bobbed in full. The assumption concerns the rows at
the Q-sets. There is no assumption that any of them is bobbed.

This replaces the [earlier test of forty fronts](back-three.md#when-do-we-know-the-design)
by twenty. The proof makes no assumption that the 34 tables are all
there are. **A bobs-only peal, or a 5,039 outside the known design,
would have to miss at least one of the twenty triples on every pentagon.**

## Parker's alternative

Wren's order is `12634`. Leave out 2, so the two near bells are
1 and 6 and the far ones are 3 and 4. The orders in question are
`3146 3641 4136 4631`. There are four for each of five choices
of missing bell.

[Joseph W. Parker's peal](https://complib.org/composition/10817),
first rung on tower bells on 5 June 1909, has 360 bobs and 98 singles.
Claude [identified the underlying sixes as kind 2](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/weak-solutions.md#few-loops).
Take the even end of each six. Rename Parker's `1234567` to
`1243765`. The table and that of the 394 from `6314527` have the
following counts. Each line applies **to all twenty orders** of
its type on the five bells.

| In relation to the missing corner | One front | Parker | 394 |
| --- | --- | ---: | ---: |
| Far, near, far, near | `3146` | 3 | 3 |
| Near, far, near, far | `1364` | 1 | 2 |
| Far, near, near, far | `3164` | 2 | 1 |
| Each of the other three types | | 0 | 0 |

Parker has six pentagons with the twenty threes. Here they are in
**his original names**. The tenor is always outside.

| Outside | Round the pentagon |
|:---:|:---:|
| `17` | `24635` |
| `27` | `14365` |
| `37` | `15426` |
| `47` | `12356` |
| `57` | `12643` |
| `67` | `13254` |

Every pair of these pentagons shares four full fronts. Each of
Parker's 60 full fronts belongs to exactly two pentagons. In the
394 there is just one pentagon, allowing rotation and reflection.
The [small checker](../../python/parker_10817.py) derives both statements from
the two callings.

## How the twenty threes force the choice

Work with the rows before the calls. Rename the five bells to
`12634` in their chosen order. Name the two outside bells 5 and 7
in whichever order makes the pre-call rows even. Since all sixes
run `3.1.3.1.3` before the calling position, reading backwards from these
rows gives 840 six starts. Their back fours occur once each, as
the three even rows of a six with a given back four exhaust all the
even rows with that back four.

At a fixed front `abcd` there are three potential rows. A plain or
bob followed by `3.1.3.1.3` takes `abcdefg` to `bdafcge` or
`bdaecfg`. The three rows with front `abcd` lead to three
destinations. Each source misses just one of them. Put these three
forbidden pairs opposite one another.

Select exactly one pre-call row per back four. At each front the
counts on the two sides must agree. A gap must use the same group
of destinations. To see this, try a closing plain and put the
weights `3 2 4 1 0 0 0` on the seven places at the six starts in
the forward direction. From start to start each front bell loses
one and the bell in fifths gains four. Every ordered back four is
used once, so each bell is in fifths 120 times and in front 480
times. Each ends at its original weight. This fixes the first four
places at the close. It works as well with other closed blocks
alongside the open one.

A double selection always has a legal matching, as does a triple.
On a singleton allow its forbidden partner at most once in the
entire set. This includes every possible position of the gap, even
when all singletons match legally.

The twenty prescribed fronts use all three rows each, on both
sides. This fixes 120 distinct pre-call rows. Strike out all other
rows with those back fours. At each near, far, near, far front
one side now has only two possible rows and the other side has
a row already prescribed. Thus its count is one or two.

The remaining step is a finite search. The [checker](../../python/twenty_fronts.py)
first enforces the restrictions just given in Boolean clauses. No
connectivity or known tables enter the following two tests.

1. Pair each of the twenty near, far, near, far fronts `abcd` with
   `cdab`. For each pair ask in turn whether the two counts can be
   1 and 2, then 2 and 1. All twenty tests are unsatisfiable.
2. This leaves ten binary choices. All $2^{10}-2=1,022$ mixed
   assignments are unsatisfiable.

For each of the two uniform cases require at least one of the 840
counts to differ from the proposed table. Both searches are
unsatisfiable. The table for all ones is Parker's and that for all
twos is the 394's. Every branch was checked, without reducing by
symmetry or imposing a time or conflict limit.

## Why Parker cannot give a 5,039

For Parker's table, even before checking the calls, the
[seventy local lists](../../python/check_394.py) give 40 fixed choices and 30
binary choices. One filling has 30 independent four-six exchanges
and 60 full Q-sets. All $2^{30}$ settings of the exchanges have
the same counts and admit legal matchings. This accounts for
every possible filling, including those in which the gap might
have been at a singleton. In particular none needs a forbidden
singleton.

The [minimum calculation](../../python/check_kinds.py) removes choices whose
gain cannot outweigh the circuits they cost. It leaves 20 fixed
circuits and ten independent groups, each with minimum three circuits.
The total is at least **50**. A single open path visiting the entire
extent would close either legally, giving one circuit, or by an
exchange of two destinations, giving two. The latter works at a
double or triple with exactly one forbidden connection. A second
forbidden connection cannot be used. This rules out Parker's table.

The remaining case is exactly [the table of the 394](qsets.md).
The count of 97,374,548 callings from rounds and the range of nine
to nineteen fully bobbed Q-sets therefore apply under the twenty
requirements alone. A closed peal with those requirements is
impossible, by omitting its last change.

## Reproduction

Use Python 3.10 or later and keep assertions enabled. The first
test only uses the standard library and the files here. The second
uses the `python-sat` package with CaDiCaL. The backtracking check
in [forty_fronts.cpp](../../cpp/forty_fronts.cpp) independently verifies the
all-twos conclusion.

~~~sh
python3 -B python/parker_10817.py
python3 -B python/twenty_fronts.py --progress
~~~

For separate tests use `--only mixed`, `--only one` and `--only two`.
The tests do not depend on one another. The solver's negative answers
are computational evidence checked by running the solver. No formal
proof assistant is required or claimed for this calculation.
