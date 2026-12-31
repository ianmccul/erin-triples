# Can the starts keep the symmetries of the counts?

[Two-page explanation](../../pdf/keeping-symmetries.pdf) · [By table](../../data/keeping-symmetries.tsv) · [By renaming](../../data/fixed-renamings.tsv) · [All 1,739 groups](../../data/fixed-groups.tsv) · [Checking package](../../downloads/keeping-symmetries.zip)

In Erin Triples put all 5,040 rows into one or more round blocks
with plains and bobs. At the 840 six starts, count how often each
ordered front four occurs. Suppose we know this **table of counts**.
Can we choose the starts so that every symmetry of the table is
also a symmetry of the starts?

* **Yes on 15 of the 34 known tables.** On the other 19 the best
  possible is exactly half the symmetries.
* If we count only relabellings **without** reading backwards, we
  can keep all of them on **33 tables**. The exception is table 23.
  Three joints suffice to see the trouble there.
* On every table we can keep **at least 680 of the 840 starts in
  agreement with every image** at once. The bound is sharp on table 8.

There is a simple rule behind these figures. **If each element of a
group can be kept separately, one set of starts keeps them all at
once.** We can put different sets of starts to a vote. The interesting
part is what to do with the ties.

Everything here concerns the [34 known tables](../overview/count-patterns.md),
numbered by the first of Claude's 60 kinds giving each. The identity
counts as a symmetry. All full Q-sets can be left plain, so the calls
can also respect any symmetries kept by the starts. None of these
tables can give a single round block. Only tables 14 and 33 allow
[an odd number of blocks](../block-parity/local-sign.md#what-the-census-check-establishes),
and both [force separate plain courses](../block-parity/heptagon.md#proof-for-all-known-count-patterns).

## Two choices that keep all twenty symmetries

Take [Wren's pentagon on table 6](../pentagon/ten-lines.md).
Drawing a line exchanges four starts. There are ten lines, with
the exchanges independent. The twenty symmetries take any line
to any other. So there are just **two** ways to keep them all.
Draw nothing, or draw everything.

There are four ways if we allow only the ten symmetries without
reversal. We may also draw just the rim, or just the star. Reading
backwards with a suitable change of names exchanges these two.

## A vote among sets of starts

Use even starting rows. From `abcdefg` the five changes `3.1.3.1.3`
bring up `acbedgf`. A plain or bob then leads to a row beginning
`caeb`. Call that front four a **joint**. We distinguish the possible
starts of the six leading to the joint, its **sources**, from the
possible starts immediately following, its **targets**.

Each of the following lists has three entries.

1. The possible starts of a particular six, obtained by rotating
   the front three while leaving the back four alone.
2. The sources at a particular joint.
3. The targets at a particular joint.

Choose one entry in each list of the first sort. At each joint choose
as many sources and as many targets as the table prescribes. At count
one they must join by a plain or a bob. At count two any two sources
can be matched to any two targets. Each source misses just one target
and the missed targets differ. At count three we can use three plains.

The [finite check](#checking-the-figures) gives a useful fact. On each
known table every list is settled, or **just two of its entries vary
and we must take one of those two**. For example, across the 34
representatives there are 25,973 sixes with one possible start,
2,587 with two, and none with three. For the sides of the joints
used once the figures are 28,134, 3,388 and zero.

Now let every possible set of starts with our table have one vote.
Ask of each possible row whether it is a start. Accept strict
majorities and reject strict minorities. Each pair where we must
take one has opposite votes. Two incompatible choices cannot both
have majorities. Even a majority and a tie have at least one voter
in common.

**How to settle the ties.** Put two tied questions in the same class
if exactly the same people vote yes to both. Each has an opposite
class with the complementary set of voters. If two tied choices are
incompatible, their voters are disjoint halves of the same electorate.
So those choices are already opposites. Choosing one class from each
opposite pair now respects every rule.

## Keeping a group of symmetries

An even permutation just renames the bells. For an odd permutation
read each six backwards first, turning its last row into its start.
On the counts this takes `abcd` to `badc` before the renaming.

Take a group preserving the counts. It permutes the voters, so all
strict majority decisions respect it. For a tied class look at its
**orbit**, the classes it can become under members of the group.

* If the orbit misses its opposite, the two orbits are disjoint.
  Accept every class in one orbit and reject every class in the other.
* If the orbit contains its opposite, some member of the group
  interchanges a question and its opposite. No voter can be fixed
  by that member.

This proves the rule. It uses the binary choices above and works on
any other table with the same property. A group of odd order can
always be kept under this hypothesis. Alternatively, take one set
of starts and vote just among its odd number of images.

**Test all members of the group.** Testing generators alone can fail.
On table 23 there are 524,288 sets fixed by `(35)(67)` and 512 fixed
by `(1726)(35)`. Applying the second and then the first gives
`(16)(27)`, which fixes none.

### How many sixes must disagree?

Put a chosen set of starts beside all its images. Mark each back four
for which at least one image uses a different start. Count a back four
only once, however many images disagree.

In the second case above every six belonging to the orbit must be
marked. For each such six there is a group member taking its choice
to the opposite one. Elsewhere no marks are needed. Settle the
first kind of orbit as above and, for all the second kind, copy one
arbitrary voter. This achieves the minimum. We can even copy a voter
fixed by the largest subgroup we can keep. That attains both optima
together.

| Fewest marks under the full group | Tables |
|---:|---|
| 0 | 5, 6, 7, 10, 11, 13, 14, 18, 26, 27, 30, 34, 35, 38, 60 |
| 48 | 15, 16, 19, 31, 32, 33 |
| 72 | 20 |
| 96 | 23 |
| 120 | 1, 2, 3, 4, 28, 29, 36, 37 |
| 144 | 17, 25 |
| 160 | 8 |

## Three joints on table 23

The counts are unchanged by `(16)(27)`. There are 648 sixes with a
forced start and 192 with two choices. Look at these three joints,
each used once. Read the two alternatives before and after each slash
as 0 and 1. Letters A, B and C name choices that occur more than
once. The last column gives the one pair which cannot be joined,
source first.

| Joint | Source | Target | Forbidden |
|---|---|---|---|
| `3561` | A `5134672 / 5137624` | B `3561247 / 3561472` | 1, 0 |
| `3564` | C `5431627 / 5432671` | B `3564127 / 3564271` | 0, 1 |
| `3541` | A `5137462 / 5136427` | C `3541762 / 3541627` | 0, 1 |

For example, from `5137624` a plain gives `3561472` and a bob
`3561724`. Neither reaches `3561247`. Hence A at 1 forces B to 1.
The next two lines give B forcing C and C forcing A. **All three
choices must agree.**

Here is how to check the repeated letters. Neighbouring rows in
each line are alternatives, so the two outside rows go together.

| Choice | First row | Middle row | Last row | Lists giving the two links |
|---|---|---|---|---|
| A | `5134672` | `5137624` | `5137462` | Sources at `3561`, targets at `5137` |
| B | `3561247` | `3564271` | `3564127` | Sources at `6325`, targets at `3564` |
| C | `5431627` | `3541627` | `3541762` | Six ending in `1627`, targets at `3541` |

Now `(16)(27)` takes `5134672` to `5634127`. The latter is the
alternative to `3564127` at the six with back four `4127`.
So symmetry would require A and B to be **opposite**, a contradiction.

The least disagreement under this relabelling is 64 sixes. The same
64 suffice for all eight even symmetries. Allow the reversals as well
and the minimum goes up to 96.

## Which individual symmetries can fail?

Here the bells are named. Fix **one specified permutation** of each
type and count all labelled versions of the 34 tables. The last
column counts sets of starts, leaving choices at full Q-sets open.

| Renaming | Tables fixed | Of these, admitting fixed starts | Fixed sets of starts |
|---|---:|---:|---:|
| `(67)` with reversal | 267 | 267 | 11,833,542 |
| `(45)(67)` | 285 | 279 | 18,924,918 |
| `(23)(45)(67)` with reversal | 179 | 12 | 1,048,710 |
| `(243)(576)` | 177 | 177 | 90,816 |
| `(234567)` with reversal | 11 | 3 | 72 |

The six failures in the second line are all on table 23. The eight
tables lost in the last line already fail for the cube of the permutation,
a reversal with three interchanges. The [other cycle types](../../data/fixed-renamings.tsv)
give no more failures. Thus **on these tables it suffices to test the
members of order two**. This last shortcut is a calculation, separate
from the voting argument.

For `(23)(45)(67)` the reason for failure is especially simple.
There are [24 sixes carried to themselves](../exact-parts/start-symmetry.md#excluding-every-reversal).
Their back four consist of two of the interchanged pairs, in either
order and either orientation. Each needs the unique even start with
1 leading. On 12 tables all 24 starts are available and can be used
together symmetrically. On the other 167, at least one of the required
starts cannot be used **in any cover** with those counts.

| Required starts unavailable | 0 | 4 | 12 | 16 | 24 |
|---|---:|---:|---:|---:|---:|
| Labelled tables | 12 | 54 | 80 | 30 | 3 |

## Checking the figures

Use standard Python 3.10 or later in the repository or the extracted
[ZIP](../../downloads/keeping-symmetries.zip).

~~~sh
python3 -B python/majority_check.py
python3 -B python/keeping_symmetries.py
~~~

The input is the [34 columns of counts](../../data/first-four-counts.tsv).
The [first program](../../python/majority_check.py) builds a reference
cover from each column. It keeps all locally allowed assignments on
each list or joint, discarding any that disagree with settled entries.
For a row still in doubt it tries the opposite of the reference choice.
Only a contradiction can rule that alternative out.

At this point every remaining list is binary. Tie together the changes
required by taking one of a pair. What remains is a collection of
choices with pairs forbidden at singleton joints. Count their solutions
one connected component at a time and check that **both** values of
every undecided choice actually occur. This gives 28,658,395,895,718
sets of starts on 8,301 labelled tables.

The [second program](../../python/keeping_symmetries.py) enumerates
subgroups by adjoining one element at a time. For each it does the
vote and checks the result by ringing the sixes, including the least
disagreement and the number of symmetries kept. Separately it imposes
equality with the images and counts all the solutions. Exactly 1,044
of the 1,739 subgroups work, counting each subgroup once at each
representative, without identifying conjugates.

At a full Q-set use three plains or three bobs, one decision per
orbit of Q-sets. This gives the counts with calls. Subtract the exact
counts for all larger groups containing a given group to get the
counts having precisely that symmetry. The totals agree at all five
thresholds of the [earlier census](../exact-parts/start-symmetry.md#removing-overlaps-and-counting-calls).
In [the detailed table](../../data/fixed-groups.tsv) a generator such
as `6734512` gives the new names of bells 1 to 7 in order.

For a further check, with `python-sat` and CaDiCaL 1.9.5 available, run

~~~sh
python3 -B python/keeping_symmetries.py --sat
~~~

This uses a variable for each of the 2,520 even starting rows, before
any reduction to binary choices. It checks each row in and out, tests
all 1,739 groups and rings a witness for each success. For each
symmetry it also finds the sixes where **no** possible start can be
chosen together with its image. The union of those sixes gives the
same lower bound as the vote for every group. All these checks have
been run. The numerical comparison and the voting argument were
developed with Codex.
