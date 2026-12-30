# Four ticks identify the missing rows

[Four-page note](../../pdf/first-four.pdf) · [All 184 tests](../../data/first-four.tsv) ·
[Callings and checks](../../downloads/first-four.zip)

Before each plain or bob in a true 5,002 of bobs-only Erin Triples,
look at the first four places. Count the hits in **one** line below.
Each line lists six orders. Add the six counts together.

| Orders to watch | If the total is four |
| --- | --- |
| `1237 2317 3127` and `3451 4531 5341` | Exactly the omissions of [Richard Weeks](https://complib.org/composition/124721) |
| `1234 2314 3124` and `3561 5631 6351` | Exactly the omissions of the [reversed 393](../../callings/5002-reversed.txt) |

Each implication works both ways, whatever the number of bobs.
The first test gives four ticks at calling positions 261, 354, 454 and 583 in
the [printed 393](../../callings/5002-393.txt). The other test gives four at 1, 29,
91 and 353 in its reverse. Start at rounds, take the first reading
immediately, ring `7` or `5` and take the remaining readings just before
each calling position. There are 834 readings in all. The finish is `3.1.3`.
[Compare the 38 individual rows](../../data/5002-missing.tsv).

## Why two groups of three?

Write `[123]7` for the first three orders in the first test. Brackets
group the rotations of a triple, keeping its direction. Each row before
a calling position is even. Its last four places name its six. With `[123]7`
in front, exactly three labels would complete an even row, namely
`7465 7546 7654`. A true 5,002 visits each label at most once.

The [balance rules](../other-designs/near-extent.md#the-possible-lists) give six absent
labels with six different initial bells. So every group like `[123]7`
scores two or three. To get four in all, each group must score two.

For Weeks, the other group `[345]1` requires an absent label among
`1267 1672 1726`. A missing label beginning with 1 has 2 in the last
two places, excluding `1267`. Every absent label also carries the same
special bell in the last two. It cannot be 7, since another absent label
begins with 7. This excludes `1672`. Two of the 184 possible lists
contain `1726`. Exactly one also misses a label from `[123]7`.

The [table](../../data/first-four.tsv) gives the same sort of test for every
candidate list. For each list, try subsets of the six groups it leaves
short. Stop at the first size for which the chosen groups single it out.
Of the 184 lists, four need one group, 98 need two and 82 need three.
These minima concern positive tests that require every selected group
to have count two. The lists are necessary possibilities. We do not
know that each can occur.

## Two sheets for the same readings

For a reading $abcd$ mark $[abc]d$ on one sheet and $[abd]c$ on the other.
Moving backwards from a pre-call row $abcdefg$, the previous reading is
$caeb$ for either call, so its second mark is $[cab]e$. The exceptional
step back from rounds gives `2351` and the required mark `[123]5`.
Thus the first sheet counts the bell in fourths and the second the bell
in fifths with the same cyclic front triple.

Each sheet has 280 totals. Six are two, the remainder three. Each of
the six short tallies on the first sheet has a different cyclic triple,
as the program verifies for each list. Pair them with the same triples
on the other sheet. This gives the two initial bells $d,e$ of each absent
label. The remaining bells $f,g$ have just one order giving an even row.
The label yields three even rows with that ending and three odd rows
ending $edgf$. Add `1325476` and `3124567`, forced at the short group,
to obtain exactly 38 rows.

## Allow a copying error

Mark each of the 840 ordered prefixes of four bells that occurs an odd
number of times. A changed mark affects one tally on each sheet.
For two lists count how many tallies on each sheet differ in parity.
At least the larger number of individual marks must have changed.
In the last line of the table, four tallies change on each sheet.
No prefix affects a changing tally on both, so at least eight marks change.

| Shared omissions | Rows replaced | Pairs of lists | Simple lower bound on changed marks | With the ordered triples |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 36 | 13,816 | 10 | 10 |
| 8 | 30 | 2,172 | 8 | 8 |
| 14 | 24 | 572 | 6 | 6 |
| 20 | 18 | 138 | 6 | 24 |
| 26 | 12 | 138 | 8 | 24 |

Thus the minimum difference for distinct lists is at least six. A single
incorrect reading changes at most two marks. Two missing readings also
change at most two. If the received record could come from two true
5,002s under either of these error bounds, their records would be at most
four marks apart. They must therefore have **the same omissions**.
The [checker](../../python/first_four.py) can give more than one correction to the marks
but at most one list. This assumes the original ringing was true.
It does not detect every larger error or identify the mistaken position.

## The extra test with ordered triples

For every changed mark $abcd$ toggle the two ordered triples $abc$ and
$bda$. Every triple must be toggled an even number of times. Indeed,
reading backwards from the row $abcdefg$ gives $caeb$ in front at
the previous calling position, with $abc$ in places 2, 4, 1. The exceptional
step at rounds gives the same correction in both callings.

To impose both sheets and the ordered triples, group the 840 marks by
their 35 underlying sets of four bells. Within each set of 24 orders
the two sheets impose 16 equations of rank 14 over the integers modulo
two. This leaves 1,024 possible differences. Solve by elimination,
starting with the desired difference of the two sheets. Each ordered
triple is affected by four of the 35 sets. Enumerate nonzero choices of
total weight at most 24, rejecting any triple with an odd sum as soon
as all sets meeting it are accounted for. Every nonzero choice on a
set with no differing sheet entries costs at least four marks.
[Details of the enumeration](../other-designs/near-distance.md#enumeration).

| Minimum difference allowed by these equations | 6 | 8 | 10 | 12 | 16 | 18 | 20 | 24 | At least 26 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pairs of lists | 176 | 111 | 132 | 308 | 44 | 176 | 44 | 224 | 15,621 |

These are lower bounds for ringing. For example the two 393s have 364
odd counts each and **392** changed marks, even though the equations for
their two lists would allow twelve.

## The 22 lists around Weeks

The 184 lists split into classes such that the equations allow fewer
than 24 changes **exactly** for pairs from the same class. Read the six
missing labels. One consists entirely of 4, 5, 6 and 7. Call it $p$.

* If two labels begin with `13` and `31`, use those two complete labels
  as the class name. There are four classes of size 11 and four of size 12.
* If only `31` occurs and $p$ is even, put all 22 such lists together.
  This class contains both printed examples.
* If only `13` occurs and $p$ is odd, put all 24 together.
* Each of the remaining 46 lists forms a class of its own.

The 22 are obtained by taking Weeks and the reversed list, applying
even renamings of 4, 5, 6, 7 and dropping any list containing `4567`.
Leaving this class from Weeks's list at a cost of exactly 24 marks
would require `1362 2456 3562 4276 5764 7162` as the new absent labels
and one particular set of 24 changes printed by the checker. This is
a statement about the equations. With the **actual counts** of Weeks,
even 52 changes give [no different list](../other-designs/near-distance.md#changing-the-5002).

## Check it

Use Python 3.10 or newer with assertions enabled. The first command
checks the elementary bounds, both examples, and the short tests.
The files of observations may be in any order. A seven-digit row is
also accepted. Use only rows immediately before calling positions.

~~~sh
python3 -B python/first_four.py
python3 -B python/first_four.py --table | cmp - data/first-four.tsv
python3 -B python/first_four.py --example 393 >readings.txt
python3 -B python/first_four.py --read readings.txt --rows
python3 -B python/first_four.py --example reverse >other.txt
python3 -B python/first_four.py --read other.txt --rows
~~~

For the last column and the classification, add a C++20 compiler.
The Python program constructs the equations from the readings and
checks every difference printed by the C++ enumeration.

~~~sh
d=$(mktemp -d)
g++ -O3 -std=c++20 cpp/near_distance.cpp -o "$d/search"
python3 -B python/first_four.py --all "$d/search"
~~~
