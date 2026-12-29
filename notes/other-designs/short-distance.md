# At least 27 new six starts

A different design for a 5,002 has to change the parities of at
least **54 of the 840 joint counts** compared with **each** of the
160 tables in this sample. In particular, compared with any of their
representatives it has to introduce at least **27 ordinary starting
rows**. These are necessary conditions. The possibility of a further design stays open.

Keep the short group at rounds. Each of the 834 starts contributes
one to the count at the order of its first four bells. The short
start is fixed, including when the omitted rows change. If two sets
of starts differ in $k$ replacements, removing the old rows and
inserting the new ones can toggle at most $2k$ counts. This explains
the second bound. Changing calls can change the order in which the
starts are used, with no change at all to the 840 counts.

The result permits any omissions. It also applies to a new collection
of several round blocks with one short group, provided that its
counts and omissions differ from the [original 156 tables](../../data/near-counts.txt),
[A and B](../5002/other-designs.md) and their reverses. Only Weeks's table
and its reverse allow a [single round block](near-mixtures.md#from-counts-to-blocks).
A and B need at least 32 and 30 blocks.
The earlier [calculation from Weeks alone](near-distance.md)
excludes an improvement on 393 within 52 parity changes.

## Using the same list of differences more than once

Start with one representative of each of the original 78 reversal pairs.
A useful coincidence lets us handle most of the linear calculation
just once. For each representative an even permutation $h$ fixing
bells 1, 2 and 3 takes its six missing labels to

~~~text
1726 2467 3126 4265 5326 7546
~~~

The label of its short group is now the last four digits of $h$,
which need not be `4567`. There are eleven different placements in
the 78 examples. The [input program](../../python/short_distance.py) checks
these assertions on the actual tables.

In this labelling the short group has the same effect on the
[linear parity equations](near-parity.md#why-only-140483-tests-are-needed)
for every example. The incoming colour is `123` and the outgoing
colour is `312` at one edge. It is only the equations comparing
totals for these colours that change. For a proposed second table
the position of this short group is fixed to the same edge as in
the first table.

Subtract the two systems over the integers modulo two. The short
corrections cancel. Thus the right side is determined just by the
two lists of omissions. The first list has been made the same for
all 78 examples. For the second there are 192 sets of labels from
the bell-count equations before insisting that the short label be
retained. For each source delete the eight impossible sets which
would omit its own short label. This gives $78\times184=14,352$
comparisons.

## From a difference to a possible new table

Use the [search by weight](near-distance.md) to enumerate every
solution of each difference system with at most 52 nonzero bits.
This gives **29,269,852** pairs of a proposed second list and a
difference vector. For the 184 lists whose short label can be
`4567` the subtotal is 27,708,187, agreeing separately at every
list and every weight with the previous calculation.

Add each difference to every eligible first table of parities.
Now the position of the short group matters again. In each of the
70 cubes allow exactly the local selections that give those
parities and respect the omitted edges and that short group.
Enforce the [joint constraints](../starts/joint-parity.md#testing-a-complete-vector-of-parities).
If one selection works, run the test again requiring some integer
count to differ. This last step allows the starts to vary freely
and prevents a second integer table at the same parities from
being overlooked.

| Calculation | Count |
| --- | ---: |
| Parity tests against the 78 sources | 2,174,984,507 |
| Integer search nodes | 3,641,294,881 |
| Accepted at distance 0 | 78 |
| Accepted at distance 8 | 6 |
| Accepted at distance 12 | 5 |
| Accepted at other distances through 52 | 0 |
| Outside the list of 156 tables | 0 |

All 89 hits, including their omissions and integer counts, agree
exactly with the result of comparing the 78 sources with the 156
original tables directly.

A and B also allow exactly this relabelling. I repeated the test for
these two sources and all 184 possible target lists for each. The
same 29,269,852 differences now give **56,074,873** eligible tests.
There are 58,072,749 integer search nodes and just two hits. Both
are at distance zero, A and B themselves. Even allowing several
blocks, every other table differs from each of these two in at least
54 marks. Distance is even since the sum of the counts in both
tables is 834.

## Reproduction

Use Python 3.10 or later, a C++20 compiler and assertions. The
following small check already recovers all 89 hits, with the
exclusion limited to distance 24. Set `r=52` for the full run.

~~~sh
set -o pipefail
d=$(mktemp -d)
python3 -B python/short_distance.py --inputs "$d"
g++ -O3 -std=c++20 -march=native cpp/near_distance.cpp -o "$d/gen"
g++ -O3 -std=c++20 -march=native cpp/short_distance.cpp -o "$d/test"
r=24
"$d/gen" "$r" 0 191 --dump <"$d/changes.in" |
    "$d/test" "$d/starts.in" "$r" 0 191 >"$d/log"
python3 -B python/short_distance.py --audit "$d/log" --radius "$r"
python3 -B python/short_distance.py --extra --inputs "$d"
g++ -O3 -std=c++20 -march=native -DERIN_EXTRA cpp/short_distance.cpp -o "$d/extra"
"$d/gen" "$r" 0 191 --dump <"$d/changes.in" |
    "$d/extra" "$d/starts.in" "$r" 0 191 >"$d/extra.log"
python3 -B python/short_distance.py --extra --audit "$d/extra.log" --radius "$r"
~~~

Ranges include both endpoints. When splitting the calculation,
use the same range on the two sides of each pipe and pass every
log to the checker. It reconstructs every witness, reverses the
relabelling and compares the full collection of hits. The digest
of the ordered summary at distance 52 is
`01106549a143b00f4b622423216a0f067ae44284429217ea19e73f5bf8696998`
for the first 78 sources and
`6e0d191cd874cec7633df3036d51fdae92aa52f91c284cc5b6b746e0e18762fc`
for A and B.

[Input and audit](../../python/short_distance.py) · [Generator](../../cpp/near_distance.cpp) ·
[Integer check](../../cpp/short_distance.cpp)
