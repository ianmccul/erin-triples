# Can we change the omissions by combining two known tables?

**Starting with the known tables for 5,040 and 5,002, even repeated
mixing gives no new table at either length** under the following rule.
At 5,002 always put the short group first, starting at rounds. Keep
the labelling in this convention at every step. At 5,040 allow any
even relabelling. Both directions are included.

For each start of a six count its first four bells $q$, including
the short group at 5,002. This gives a table of 840 integers between
zero and three. Take any two tables. Wherever the two integers agree
in parity, keep that parity. For example, zero and two allow either
zero or two. Where the parities differ, allow anything. Now ask for
**any** true cover of the chosen length meeting those conditions.
A cover may consist of several round blocks.

The inputs are the 8,301 labelled tables at
[5,040](../starts/mixing-parities.md) and 160 at 5,002. The latter consist of
the [original 156](../../data/near-counts.txt), [A and B](../5002/other-designs.md)
and their reverses. The calculation also checks the original sample
separately.
Mixing can give tables different from both parents. All belong to
these same collections. This makes induction on the number of steps
possible. No classification of **all** covers is assumed or proved.

## Consequences for the rows missed

The 160 tables have 22 different lists of omissions. Take the
[six missing groups of Weeks or of the reverse](../missing-rows/different-5002.md).
Apply the twelve even permutations of 4, 5, 6, 7, leaving 1, 2, 3
fixed. This gives 24 lists. Discard the two that would leave out
`4567`, the group needed for the short start. The remaining 22
are exactly the lists in the witness file.

Only **two** of the 160 tables permit a single round block.
They have Weeks's omissions or their reverse. The
[check at fixed counts](near-mixtures.md#from-counts-to-blocks)
accounts for 154. The [four further cases](../5002/other-designs.md)
need at least 30 blocks each. The minimum of 393 bobs therefore holds
for every single 5,002 produced by this rule. For 5,040
[none of the known tables](../block-parity/local-sign.md) allows a single block.

There is a necessary condition on any new table. Compare its joint
parities with each of the 8,461 tables, in this same convention.
For each comparison list the joints with different parities. **Any
two of the 8,461 lists of differences must intersect.** Otherwise
the new table would be allowed by the corresponding pair.

## The calculation

Pairs of full tables were already checked at
[5,040](../starts/mixing-parities.md) and [5,002](near-mixtures.md).
For the other comparisons, first split the original 156 short tables into 78
reversal pairs. Take the first direction of one as the left input.
For two short inputs use the other direction of that pair or either
direction of each later pair. The total is $78^2=6{,}084$. Two
identical inputs can impose only stronger conditions than any pair
containing that input. For a full second input take all 8,301
possibilities, giving $78\times8{,}301=647{,}478$ comparisons.
Simultaneous reversal preserves the test in both cases.

Here S means a 5,002 and F a 5,040. Each number of parity vectors
and each number accepted includes repetitions across input pairs
and possible lists. For a short output we test **all 184 lists**
at every pair. For a full output there are no omissions to select.

| Inputs | Output | Linear systems | Soluble | Parity vectors | Accepted | New |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S, S | S | 1,119,456 | 12,101 | 2,825,759 | 12,184 | 0 |
| S, F | S | 119,135,952 | 868,310 | 460,049,821 | 647,843 | 0 |
| S, S | F | 6,084 | 377 | 296,674 | 205 | 0 |
| S, F | F | 647,478 | 647,478 | 350,144,038 | 660,539 | 0 |

For two short inputs the linear systems alone narrow the 184 lists
to the 22 above. For one short and one full they leave 58. The
integer test is needed to eliminate the other 36. For example, among
the 647,478 mixed comparisons, 353 have two possible short tables
and six have three. Of the 6,084 pairs of short tables only 197
allow a full table, of which eight allow two.

**First test.** Let $A$ be the 770 by 840 binary matrix of the
[front cube balances](near-parity.md#why-only-140483-tests-are-needed).
Write $a,b$ for the two reference parities. For each possible output
right hand side $t$, solve $Az=t+Aa$ using just the columns where
$a$ and $b$ differ. Each solution gives output $a+z$. For each
input pair the nullity is independent of $t$. It is at most 17 for
two original short inputs and 23 for an original short and a full input.
For A or B it can reach 24.

**Second test.** For each resulting vector, enumerate the options at
each of the 70 front cubes. Remove missing edges and make the
correction for the short group if needed. Require integer agreement
at the two ends of each joint and legal matches where the count
is one. The [local constraints](../starts/joint-parity.md#testing-a-complete-vector-of-parities)
give a search over all assignments. On finding a solution we exclude
its entire table of integer counts and search again. No second table
was found for any surviving vector with its list fixed. The test
allows every arrangement of starts and calls.

Each of the original 156 input tables can also be recovered from a full table
by subtracting one at each of six joints. The [six changes of
parity](near-distance.md#how-to-see-the-22-by-hand) are uniquely
determined by its omissions. The Python check verifies this relation
on the **integers**, as well as checking the 22 lists by relabelling.
This does not imply that the starts can be kept when restoring the
six omitted groups.

## The two additional designs

Put [A and B and their reverses](../5002/other-designs.md) at the head of
the list of 160. Use A and then B as the first input. For two short
inputs the additional comparisons number $159+157=316$. For a
full second input they number $2\times8{,}301=16{,}602$.

| Inputs | Output | Linear systems | Soluble | Parity vectors | Accepted | New |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| S, S | S | 58,144 | 629 | 84,557 | 632 | 0 |
| S, F | S | 3,054,768 | 21,639 | 39,253,576 | 16,609 | 0 |
| S, S | F | 316 | 23 | 24,665 | 3 | 0 |
| S, F | F | 16,602 | 16,602 | 38,269,748 | 16,602 | 0 |

All 316 short pairs give just the two inputs at 5,002. Three
also give a table at 5,040. In the 16,602 comparisons with a full
second input that input is always the only answer at 5,040.
Seven of these comparisons permit one additional short table.

All four extra short tables use the same six additions after
aligning the names. In these cases the additions give a balanced
table which cannot be rung, even in separate blocks. The mixing
test works without assuming such a restoration succeeds.

## Reproduce

Use the [pinned data file](../../README.md#reproduction) for `"$data"`,
Python 3.10 or later and a C++20 compiler supporting 128-bit integers.
Keep assertions enabled. The two comparisons with a full input
take much longer. Omit `--cross` for a quick audit of the enumeration
logs. With it the Python code independently solves every linear
system, checking the nullity and every list admitted by elimination.

~~~sh
d=$(mktemp -d)
g++ -std=c++20 -O3 -march=native cpp/short_mixtures.cpp -o "$d/mix"
python3 -B python/short_mixtures.py --input "$d/ss.in"
"$d/mix" 0 78 <"$d/ss.in" >"$d/ss"
python3 -B python/short_mixtures.py --audit "$d/ss" --cross
python3 -B python/short_mixtures.py --full "$data" --input "$d/sf.in"
"$d/mix" 0 78 <"$d/sf.in" >"$d/sf"
python3 -B python/short_mixtures.py --full "$data" --audit "$d/sf" --cross

python3 -B python/short_mixtures.py --restore "$data" --input "$d/ssf.in"
"$d/mix" 0 78 --restore <"$d/ssf.in" >"$d/ssf"
python3 -B python/short_mixtures.py --restore "$data" --audit "$d/ssf" --cross
python3 -B python/short_mixtures.py --full "$data" --restore "$data" --input "$d/sff.in"
"$d/mix" 0 78 --restore <"$d/sff.in" >"$d/sff"
python3 -B python/short_mixtures.py --full "$data" --restore "$data" --audit "$d/sff" --cross
~~~

The two integers are the first index and the exclusive upper bound.
Disjoint ranges can be audited together. The digest covers the
ordered list of comparisons, dimensions, possible targets and
numbers of survivors. In table order the four digests are

~~~text
3666e890bad4ff74b1e725582f1f8e6de356c8327cea3c481f051d2e178bb861
ae2cdb88442eecc756f237f87c7e1ca4db75cfd2fba504639663816264f7a49d
a8a6fd6bc86207a73ed7f2ae4d185d816255df56738b9d50fa244aeb1a293866
b9b78bc3db9d86cb4b4229b8f595538185bedc4d1c1aa082fbcbf20125fb7961
~~~

For the extra comparisons use the same commands with three changes.
Compile with `-DERIN_EXTRA`, include `--extra` in each Python command,
and run the executable on `0 2` instead of `0 78`. This covers just
the additional pairs. The four extra digests in table order are

~~~text
7945466148b6259453fc6962ef5f8c268fb2fb7d72989ccde3770d11b6a08832
be75a0f31a9cee8497090e4eb3bdeb68bebc2d4c33b9c58f34e41ebf310aa867
db20f81d701f5f72647755d909c4275bf904ab68682d329f10990ffc31b83eca
1e2ab21c3c31f49f98826d985e5aaa6c6925b5b94bd820d8e4ba3aba56ae7d96
~~~

[Input preparation and verification](../../python/short_mixtures.py) ·
[Enumeration](../../cpp/short_mixtures.cpp) ·
[Short groups](../../cpp/near_domains.hpp) · [Integer test](../../cpp/parity_domains.hpp)
