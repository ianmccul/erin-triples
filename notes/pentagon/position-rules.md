# Which two places tell us how to turn the front three?

[One-page chart](../../pdf/position-rules.pdf) · [All 46 tests](../../data/position-rules.tsv) · [Python](../../python/position_rules.py) · [C++](../../cpp/position_rules.cpp) · [Download](../../downloads/position-rules.zip)

Wren asked what could happen if we held on to the 60 common starts
and made our own choices at the other 60. Suppose we also omit
Wren’s five pairings, so there are two choices at each of the
other back fours.

Choose **any two places** to read. Make up any rule you like for
each of the thirty ordered pairs of bells that can come in those
places. Use the rule to decide which way to turn the front three.
**The only lists that extend to complete round blocks are the
eleven we already know.**

This refers to an extent of Erin Triples in one or more closed blocks
of whole sixes using just plains and bobs. There is no gap. No
symmetry of the complete starts, calling or table of counts is
assumed.

If the five pairings may return, [keep just the sixty](common-sixty.md)
gives eleven more lists.

## Which places work?

Take the [reference row](../../data/pairing-rotations.tsv)
`abcde7g` in the column headed Five. The three pairs `ac bd eg`
form one of Wren's five.

~~~
15 24 36     16 25 34     14 23 56     12 35 46     13 26 45
~~~

Keep `cabde7g` in the 60 cases where the pairing containing `ab`
also contains `cg`. For each of the other 60, where it contains
`ce`, say yes for `bcade7g` and no for `cabde7g`. Read the two
places **in the reference row**, before turning it.

| Places read | Which rules can work? | Number |
|---|---|---:|
| `ae`, firsts and fifths | A bell or a pairing | 11 |
| `bg` or `cd` | A bell | 6 each |
| `bd` or `cg` | A pairing | 5 each |
| Any of the other ten pairs of places | None | 0 |

Reading `ae` gives the [two ways round a corner](paired-directions.md).
For example `1236574` and `1463572` have the same `ae`, namely
`15`. They must answer alike under any such rule.

Two more examples show the difference between a bell rule and
a pairing rule.

* `1236574` and `5263174` agree in `bg`. The bell rule asks
  whether the mark is one of `a,e`. The two rows interchange
  those two bells, so every bell mark gives the same answer
  on both rows.
* `1236574` and `3216475` agree in `bd`. The pairing rule asks
  whether the partner of `b` is one of `d,e,g`. The two rows
  interchange `e,g` without changing `b,d`.

In fact we can see all the extra choices of places directly.
The rearrangements fixing `bg` and `cd` both interchange `a,e`,
which makes no difference to a bell mark. The rearrangement
fixing `bd` interchanges `a,c` and `e,g`. It preserves the
partner test for a pairing mark. Together with the one fixing
`ae` it generates the one fixing `cg`, so that works too.

Each pair of places holds each ordered pair of bells twice on
the 60 reference rows. To require the answers to agree is
therefore to require invariance under an interchange of the two
rows of each pair. These thirty interchanges can all be made
by **one rearrangement of the places**.

## A stronger test

Consider any rearrangement of places carrying the 60 reference
rows to themselves. For example the one fixing `a,e` takes
`abcde7g` to `agdce7b`. As a second test let it **reverse all
the answers**. In the example the two directions at every corner
would then have to give opposite answers.

We tested every nonidentity rearrangement, whether it preserves
the answers or reverses them. This includes rearrangements of
order three or five which go beyond the two-place question.
**There are still only eleven lists.** None with a reversal of
all the answers works.

Thus with the common 60 kept and the five omitted, any new list
would have to break every one of these symmetries. This leaves
open a completely unrestricted choice of the 60 answers. A list
using any of the omitted pairings is also outside this test.

## Why 46 tests suffice

The 60 even renamings of the six bells preserving Wren's five
act freely and transitively on the 60 reference rows in question.
They preserve the condition defining these rows, and no nonidentity
renaming fixes a row. Given any two such rows, one rearrangement
of places takes the first to the second. Since it commutes with
renaming bells, it carries the other 59 to the other 59 as well.
This gives all 60 rearrangements, including the identity.

A rearrangement of order two fixes two of the six places and
exchanges two pairs of the others. There is one for each of
the fifteen choices of places to hold still. A nonidentity
rearrangement acts without fixed rows. Its cycles therefore
have length equal to its order, since the orders here are prime.

| Order | Rearrangements | Cyclic groups | Independent choices | Tests |
|---:|---:|---:|---:|---:|
| 2 | 15 | 15 | 30 | 30 |
| 3 | 20 | 10 | 20 | 10 |
| 5 | 24 | 6 | 12 | 6 |

For order two, test both constant and alternating answers around
each cycle. Here all cycles must obey the same convention. Odd
orders allow only constant answers. Different generators of one
group give identical tests. This gives 46 tests.

For the five rules marked by a pairing there is also one group
of order three. Its generator sends `abcde7g` to `cedag7b`.
It is the product of the two rearrangements fixing `ae` and
`bd`. The bell rules have no such symmetry of order three.
No rule of order five gives a completion.

## How many different lists?

Simply adding the sizes would count some lists many times.
For instance the list with no yes answers is unchanged by every
rearrangement. The numbers of distinct lists covered are

* **16,116,276,856** for a nonidentity rearrangement preserving
  the answers,
* **32,221,388,536** allowing it to reverse all the answers too.

Here is one way to check the count. Take any subgroup of size `k`.
Its orbits on the 60 rows all have size `k`. To give answers
unchanged under the subgroup choose one bit on each orbit, giving
`2^(60/k)` ways. When we allow reversal we may also specify which
subgroup elements reverse all the answers. These choices multiply
as signs, so either all signs are positive or the positive ones
form a subgroup of index two. Conversely each such choice works,
since no nonidentity element fixes a row. Hence multiply by one
plus the number of index-two subgroups.

In decreasing order of subgroup size, subtract the numbers with
each strictly larger stabilizer containing the subgroup in question.
This gives the numbers with that exact stabilizer. The program does
this for all 59 subgroups. The totals above count everything except
a trivial stabilizer in the respective calculation.

For a numerical check the same inclusion and exclusion can be
written as one short sum. Each subgroup contributes the coefficient
below times `2^(60/k)`. Multiply by the last column if reversals
are allowed.

| Size `k` | Subgroups | Coefficient per subgroup | Allowed sign choices |
|---:|---:|---:|---:|
| 2 | 15 | 1 | 2 |
| 3 | 10 | 1 | 1 |
| 4 | 5 | −2 | 4 |
| 5 | 6 | 1 | 1 |
| 6 | 10 | −3 | 2 |
| 10 | 6 | −5 | 2 |
| 12 | 5 | −4 | 1 |
| 60 | 1 | 60 | 1 |

The coefficient is one minus the sum of the coefficients of the
proper nontrivial subgroups it contains. For example a group of
size four contains three of size two. So its coefficient is
`1 − 3 = −2`. This ensures that each list with a nontrivial
stabilizer contributes exactly once.

## Checking completions

For each of the 46 tests choose one bit per cycle of reference rows.
Try both answers and put in the required starts. Check at each step
that it remains possible to choose one turn of each six and to
match the selected starts at each joint by plains or bobs. Use every
choice forced by the remaining local possibilities. If any local
list becomes empty, all completions of this partial colouring fail.

Keep the least number in each class of colourings under renaming
the bells. We can sometimes make this reduction before completing
the colouring. Compare the known initial bits with their image,
stopping at the first undetermined place on either side. If the
image is already smaller, no completion can be least. The option
`--full` postpones this comparison until the whole colouring is
known. Renaming can interchange the two rows of a cycle in the
alternating tests. The program then complements the corresponding
bit.

Test each surviving representative against
[the actual examples](../../data/mark-blocks.tsv).
For every other representative fix its 120 starts and search over
the remaining 720 sixes. No condition on the other starts depends
on the rearrangement being tested.

In the 46 tests we had 81,515,231 lists left after propagation,
in 1,365,041 classes. Seven classes have examples and 1,365,034
were excluded by the searches. Our run took 1,906,584 nodes.
These figures **include overlaps** between the 46 tests. For
example the five lists marked by a pairing occur in four of the
tests. The counts of distinct lists above remove the overlaps.

The condition on the joins is the one used in
[the thirty-corner calculation](paired-directions.md#how-it-was-checked).
The program rings the changes to generate all 17 legal selections
at every joint. It imposes neither an order of calling nor a
limit on the number of blocks.

## Repeat the calculation

Use [the download](../../downloads/position-rules.zip)
with Python 3.10 or later and a C++20 compiler. Run `bash verify.sh`
in a fresh extraction to repeat all 46 searches. To run just one
test use, for instance,

~~~sh
g++ -std=c++20 -O3 cpp/position_rules.cpp -o rules
g++ -std=c++20 -O3 -DERIN_ALL_SUFFIXES cpp/start_symmetry.cpp -o starts
python3 -B python/position_rules.py --filter ./rules --solver ./starts --only ae
~~~

[The results](../../data/position-rules.tsv)
give the test names in the first column. A trailing minus sign
requires opposite answers. The second column gives the rearrangement
of `abcdefg`, with `f` always standing for the 7th. The SHA256 is
for the list of surviving representatives and their class sizes
before testing the remaining sixes. Search node counts can vary
with compiler and options.

With no arguments `python3 -B python/position_rules.py` checks the
group calculation, counts the lists and verifies the positive
examples. Repeating the exclusions requires the two C++ programs.
