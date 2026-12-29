# Trying to beat 393 by mixing two full patterns

Imagine starting with two labelled 5,040 covers. Wherever their
joint counts have the same parity, insist on that parity in the
shorter composition. For instance if one count is zero and the
other two, either zero or two is allowed. If the parities differ,
allow *any* count. No conditions are imposed on starts or calls
beyond the rules of Erin. Even the omitted rows can change.

The two inputs come from the 8,301 labelled vectors of 840 counts
in the [known full patterns](../starts/mixing-parities.md). The shorter lengths
to check are [5,010, 5,004 and 5,002](near-extent.md). Unlike the
[Weeks comparison](near-parity.md), both reference vectors are for
the entire extent.

**All 9,959 comparisons up to symmetry are complete.** The only
way to make a **single** round block in this search is at
5,002, with the counts and omissions of Weeks in one direction or
the other. Thus [393 bobs](../overview/weeks-5002.md) is a minimum under this
restriction. The unrestricted minimum remains open.

We can feed all 156 tables found at 5,002 back into the search.
[Combining any pair](short-mixtures.md) of short or full tables
with the short group fixed at rounds produces no new tables at
5,002 or 5,040.

## From counts to blocks

The [witness file](../../data/near-counts.txt) gives examples of **361**
combinations of an omission list and integer counts. These are
exactly the answers from the search. For whole sixes
we normalize the list and counts under even relabellings. With a
short group, begin it at rounds. Here the directions are counted
separately. A line gives the length, five or six omitted suffixes,
and 70 ternary words as in [the pair calculation](../block-parity/pair-sign.md#reproduction).
Use colour zero at each omitted edge, and the incoming colour at
the short group.

Each example gives a collection of closed blocks. The
[short checker](../../python/near_count_check.py) tests the starts supplied,
then allows all choices of starts and calls at the same counts.
Here is what prevents a single round block.

| Test | 5,010 | 5,004 | 5,002 |
| --- | ---: | ---: | ---: |
| At least one separate circuit forced by the local matches | 156 | 44 | 146 |
| The possible joins divide into two disjoint groups | 0 | 0 | 8 |
| Exact minimum of 49 blocks | 1 | 0 | 0 |
| Exact minimum of 48 blocks | 0 | 2 | 0 |
| Exact minimum of two blocks | 0 | 2 | 0 |
| Weeks, including reversal | 0 | 0 | 2 |
| Total | 157 | 48 | 156 |

To test for a forced circuit, give each joint every possible set
of matches with the prescribed count. At each used suffix keep
exactly one possible start in each local option. Mark any start
that occurs in every remaining option at its joint or suffix, and
eliminate any start that cannot occur. Restrict the options to
respect these decisions until stable. Every arc present in all
the surviving options at a joint is compulsory. For the second
test put an undirected edge between the two suffixes of **every**
remaining possible arc. In all eight cases there are two connected
components, of 414 and 420 sixes. No calls can get from one to
the other. In fact the [exact minimum is three blocks](../5002/near-cuts.md)
in all eight cases. One [explicit construction](../round-blocks/four-quarters.md)
leaves precisely the same rows unrung as Weeks.

For the five whole-six cases still to check, enumerate all fillings
of each [front cube](../starts/joint-parity.md) at the specified counts,
deleting the missing edges. Test compatible pairs at the singleton
joints, including the implications of temporarily fixing one cube
as in [the local certificate](../block-parity/paired-certificate.md). This leaves
only independent choices of two fillings, on either 30 or 10 cubes.
No joint touches two changes of filling or both a change of filling
and a complete Q-set. Thus the matches on the suffixes are given by
a base permutation and independent changes with disjoint domains
and disjoint ranges.

* With 30 choices, [reduce the switches](../overview/exact-parts.md#checking-all-60-minima)
  and count the cycles that can be settled immediately. The rest
  fall into ten groups of three binary choices each. Test all eight
  settings of each group. This gives the minima 49, 48 and 48.
* With 10 choices there are 19 further choices at Q-sets. The
  base has even sign on the 834 suffixes. Every change has even
  sign. Thus the number of blocks is always even. The checker
  supplies a two-block setting in each case. The [three repairs](../5002/near-completion.md)
  extend both to full covers with the counts of kind 6.
* At Weeks's counts the [independent cost proof](../overview/weeks-5002.md#precisely-what-is-minimal)
  gives 393 bobs with equality attained. Reversal preserves the
  number of bobs.

## Which parity vectors must be tested?

Work with the [770 binary equations](near-parity.md#why-only-140483-tests-are-needed)
on 840 counts. Write $D$ for the joints on which the two input
parities differ. For any allowed omissions and short group solve
for the difference from the first input, using just the columns in
$D$. The dimension quoted above is the nullity of this restricted
matrix and is independent of the omissions.

First use simultaneous relabelling and reversal, and interchange
of the two comparisons, as in [the full calculation](../starts/mixing-parities.md).
This leaves 9,959 representative pairs. The omissions can have
**any labelling relative to the pair**. For the short case allow
each of the 2,520 possible short starts with each of the 184 lists,
applying the relabelling that takes rounds to that start.

| Length | Choices of omissions and short start | Consistent systems over all comparisons |
| --- | ---: | ---: |
| 5,010 | 2,688 | 124,636 |
| 5,004 | 1,680 | 112,588 |
| 5,002 | 463,680 | 6,857,419 |

Thus of $9{,}959\cdot468{,}048=4{,}661{,}290{,}032$ linear systems,
7,094,643 are consistent. Eliminate the varying columns once per
pair. Compute the residual vector for each single deletion or change
of colour, then add the residuals for the list. A nonzero linear
projection suffices to reject a system. The checker also compares
the entire vector whenever the projection is zero.

There are 218 pairs with no consistent systems. The 9,324 nonempty
comparisons of dimension at most twelve give 6,882,430 systems and
245,011,744 parity vectors with multiplicity. For each vector,
[restore the missing edges](near-parity.md#the-integer-checks),
try the cube colourings and check integer matches at all joints.
If any succeed, search again with **only that integer count vector**
excluded. None of these second searches succeeds. There are 36,004
hits before removing duplicates, giving the 361 cases above.

## The 417 larger comparisons

For each comparison act on the omissions by the subgroup of $S_7$
preserving the restrictions on parity. This may be larger than the
stabilizer of either input. A permutation with reversal maps a joint
$abcd$ to $badc$ before relabelling. It sends an omitted suffix
$defg$ to $edgf$ and a short start $abcdefg$ to $cbaedgf$. This last
row is the one after `3.1.3`. Reduce only by these verified actions.

| Method | Pairs | Consistent systems | Representatives of systems |
| --- | ---: | ---: | ---: |
| Split at one bell | 281 | 58,248 | 10,246 |
| Direct search on starts | 1 | 528 | 33 |
| Ordinary parity enumeration | 135 | 153,437 | 84,649 |

For 281 comparisons all 240 counts with one particular bell third
or fourth must be odd. Split the cubes into 30 with this bell in
front and 40 without it. Every omission has the bell in the last
pair and the short group, if any, has it outside the front three.
Consequently the crossing slots at the 40 cubes still come in
triples of odd counts summing to three. All these counts are one.

The two sides can therefore be solved independently, deferring
just the singleton restrictions between sides. As in
[the full calculation](../starts/mixing-parities.md), the homogeneous
generators computed by elimination each act on only one side.
There are at most 15 independent bits on the 30 cubes. On the 40
cubes use ordinary enumeration up to 17 independent bits. In the
two larger cases, of total dimensions 25 and 41, solve at the level
of starts on the 40 cubes. Require exactly one selected end at each
crossing, and the allowed matches and parities at every internal
joint. Retain a witness for each different integer table, then
pass just the resulting parities to the next step.

Try every pair of surviving parities using **all** cube colourings
again, now requiring legal matches on both sides and across the
split. This tests 332,784 combinations, giving 494 hits, all already
in the table. In the separate direct search use the same
[start constraints](../exact-parts/start-symmetry.md#direct-test-of-a-group)
on the whole problem without imposing symmetry. The 33 representatives
take 88,386 nodes and give no covers.

The other 135 comparisons use 524 batches to enumerate all
7,462,526,976 parity vectors with multiplicity on their 84,649
representatives. There are 2,095 hits. Together the searches give
$36{,}004+494+2{,}095=38{,}593$ hits before normalization and
duplicate removal. Every hit gives one of the 361 combinations in
the witness file. Conversely, every one of the 361 is recovered.

## Reproduction

The short commands test the 361 witnesses and the block obstructions
without running the parity search. Use Python 3.10 or later.

~~~sh
python3 -B python/near_count_check.py
python3 -B python/check_393.py
~~~

The longer commands use [the pinned data](../block-parity/local-sign.md#reproduce)
and a fresh directory for intermediate results. The driver
covers all dimensions up to 41. Allow many CPU hours.
It can resume an interrupted run using the same directory. Keep
assertions enabled.

~~~sh
g++ -O3 -std=c++20 -march=native cpp/near_mixtures.cpp -o /tmp/erin-mix-near
g++ -O3 -std=c++20 -march=native -DERIN_ALL_SUFFIXES -DERIN_PROBES=40 cpp/start_symmetry.cpp -o /tmp/erin-tables
work=$(mktemp -d)
python3 -B python/near_mixtures.py "$data" /tmp/erin-mix-near /tmp/erin-tables "$work" --jobs 4
~~~

[near_mixtures.py](../../python/near_mixtures.py) builds the restricted matrices,
checks the orbits and compares the surviving tables with the
witness file. [near_mixtures.cpp](../../cpp/near_mixtures.cpp) performs the
linear and colouring tests using [near_domains.hpp](../../cpp/near_domains.hpp).
The direct tests use [start_symmetry.cpp](../../cpp/start_symmetry.cpp) in its
`--tables` mode. A branch can stop at its first solution only when
all of its joint counts have already been determined.
