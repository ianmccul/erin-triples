# Adding three patterns of odd counts

[Two other designs for 5,002](../5002/other-designs.md) ·
[The four long blocks](../../pdf/sixty-plains.pdf) ·
[The 34 patterns at 5,040](../overview/count-patterns.md)

One way of finding designs A and B was to mark the front fours
used an odd number of times in each of three full covers. Keep a
mark wherever **one or all three** of the covers have one. This
gives the marks for A and B after restoring their six missing tallies.

**How often does this work?** With the names fixed on the restored
A table, there are exactly ten ways to get its marks from three
different tables in the sample. The order of the three inputs does
not matter. A kind can occur twice with different bell names.

| Kinds of full covers | Ways to make the marks of restored A |
|:---|---:|
| 1, 15, 32 | 1 |
| 1, 34, 38 | 4 |
| 2, 27, 27 | 2 |
| 2, 34, 34 | 2 |
| 3, 16, 31 | 1 |

There are six ways to make the marks of kind 6. Five take
two different settings of kind 5 and a different setting of kind 6.
The remaining one uses kinds **3, 4 and 5**. In the original
labelling the latter works even with the counts as integers,
$n_3+n_6=n_4+n_5$. [Replacing sixty plains](../pentagon/sixty-plains.md)
explains this last identity by ringing.

## What the search covers

Write down the 840 possible orders of the first four bells, with
a 1 against each odd count and a 0 elsewhere. Addition in this
note is entry by entry modulo two. There are three sources of
input.

* The [sixty kinds](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt)
  give 34 different patterns up to the allowed changes of name.
  With all names present there are 8,301 distinct rows of marks.
* Include the row of 840 ones. It satisfies the linear equations
  for a full cover.
* Add the restored marks for A and all images, 210 more rows.
  B gives the same marks after the [change of names](../5002/other-designs.md#the-design-and-its-six-missing-tallies).

For an even change of names, relabel the orders. For an odd one
first replace `abcd` by `badc` as in a reversal. This gives 5,040
operations. The sample contains 8,512 rows in 36 classes. Try
**every sum of three rows**. Since two copies of the same row
cancel, this includes every input on its own.

At 5,040 these sums give just the original 34 patterns of integer
counts, none giving one round block. At 5,002, allow six marks
to change after making the sum. This gives just the
[156 earlier tables](../../data/near-counts.txt) and A, B and their reversals.
Only Weeks's table and its reverse admit a single block.
[The block calculation](../other-designs/near-mixtures.md#from-counts-to-blocks)
and [the two new minima](../5002/other-designs.md#why-32-and-30-are-exact)
are separate checks.

This is a result about these sums, including all choices of names.
It leaves open the possibility of different marks that cannot be
written in this way.

## Counting the triples

Sort the inputs by kind and then by their marks. Of the images
of a triple under the 5,040 operations retain the lexicographically
first, sorting the three entries after each operation. Its first
entry must already be the first of its kind. It suffices to try
operations sending one of the three to that entry. Count those
which fix the sorted triple and divide 5,040 by this number to
obtain its weight.

| Test | Representatives | Triples with the names fixed |
|---|---:|---:|
| Three different inputs | 20,633,976 | 102,752,054,720 |
| Sum is itself an input | 160 | 80,028 |

The first weight sum equals $\binom{8512}{3}$. For the two recipe
counts above keep only triples from the first 8,301 inputs. Group
them by their three kinds and the kind of their sum. Divide each
weight sum by the number of labelled versions of the result.
Every version occurs equally often by relabelling all three terms.

## Testing whether the counts can be rung

The sum of three solutions of the full binary equations still
satisfies those equations. A [six-mark change](../other-designs/near-distance.md#comparing-with-an-arbitrary-full-cover)
to get a 5,002 is possible only for 22 of the 184 omission lists.
For each of the 22 the six changes are forced. Place the omissions
as for Weeks. Try all 5,040 operations on the sum and all eleven
places for the short group, then include the reversals. Two
operations giving the same marks require just one test at this step.

For every cyclic triple of front bells there is a group of twelve
possible back fours. For each back four choose one of three rotations
of the front. Retain the fillings consistent with the marks on
arrivals and departures. At each joint require equal integer counts
and, for a singleton, a legal connection. Propagate deletions and
branch on the fillings still possible. On finding a solution, rule
out its **integer counts** and try again. All witnesses passed
an independent reconstruction of the starts and counts. There
was no second integer answer at the same marks and placement.

A shortcut makes it feasible to try the short cases with all
5,040 operations. Add the six missing tallies temporarily. Outside
the group containing the short start, the required rotations at
the missing labels agree at the two ends. A newly supplied
singleton can have one further failure at `7415326` leading to
`1734265`. The [check of the exceptions](../../python/paired_actions.py) tries
the actual six additions. Thus we may drop the group containing
the short start and ignore that single prohibition to get a
necessary test. Transport both exceptions by the inverse change
of name to test them on the unaltered sum.

When a filling loses a required partner, record the groups and
singleton tests responsible. If no filling survives, the contradiction
also excludes every placement that leaves those conditions intact.
For a branch include the reasons from both alternatives. A search
that runs out of its preliminary allowance simply leaves the case
for the exact test.

Test all 36 input classes separately. They give 34 full patterns
and 80 short tables in one direction. For the other triples,
20,633,222 representatives fail the first full test. The remaining
full tests and 150,411 short placements sent to the exact search
give no further answer. The 160 representatives returning an
input were already covered by the separate test.

## Reproduction

Use the [pinned data file](../../README.md#reproduction) as `"$data"`.
Use Python 3.10 or later and C++20 with assertions enabled on a
little-endian system. The first group of commands gives the
triples and recipe counts. The binary file needs about 165 MB.

~~~sh
d=$(mktemp -d)
python3 -B python/three_marks.py "$data" "$d/in" --extend
g++ -O3 -std=c++20 cpp/three_marks.cpp -o "$d/check"
"$d/check" list "$d/in/tuples" <"$d/in/input"
python3 -B python/three_marks.py "$data" "$d/in" --extend --recipes
~~~

The separate reference run and a positive control give the 80
tables and then the two examples A and B. The control bypasses
the shortcut for sums that are themselves references.

~~~sh
"$d/check" base all <"$d/in/input" >"$d/base"
"$d/check" single 77 3991 3993 <"$d/in/input" >"$d/control"
python3 -B python/three_marks.py "$data" "$d/in" --extend --base "$d/base" --logs "$d/control"
~~~

For the complete test allow several hours. The driver checks the
coverage of the intervals and their weights against the binary file.
The input file used here had SHA-256
`b611293c7073924272215241c9b4302eb95b99cf2b6d3e82cc512730e91c1c84`.

~~~sh
python3 -B python/run_marks.py "$d/in" "$d/out" --solver "$d/check"
python3 -B python/run_marks.py "$d/in" "$d/out" --merge "$d/log"
python3 -B python/three_marks.py "$data" "$d/in" --extend --base "$d/base" --logs "$d/log"
~~~
