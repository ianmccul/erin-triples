# Six bobs give back Wren's pentagon

[One-page note](../../pdf/six-bobs.pdf) · [The calling and the proof of the nine](../../pdf/qsets.pdf) ·
[Table of starts](twenty-open.md) · [All checks](../../downloads/check-394.zip)

**Pick any two fully bobbed Q-sets with different sets of four bells
in front.** In the 97,374,548 known bobs-only 5,039s of Erin Triples,
the six rows just before these bobs determine the pentagon. They
even determine the entire table of first-four counts at the six
starts, given the parity of the starting row. They leave room for
many different callings.

## Try the 394-call 5,039

Start at `6314527` as on page 3 of [the calling](../../pdf/qsets.pdf).
Use the row immediately **before** each bob.

| Six numbers | Rows | Front four |
|---|---|---|
| 247, 279, 667 | `3146275` `3146527` `3146752` | `3146` |
| 741, 773, 825 | `1243576` `1243657` `1243765` | `1243` |

The five bells in the two front fours are the five corners.
In each four, take the bell missing from the five. **Its two
neighbours are the bells in seconds and fourths.**

* `3146` misses 2, so we have 1–2–6.
* `1243` misses 6, so we have 2–6–3.
* Now 4 must go between 3 and 1. The answer is **1–2–6–3–4–1**.

If the two missing bells are adjacent we have just seen how to
finish the pentagon. Otherwise the two neighbourhoods already give
four of its five edges. Join the two ends. In either case the
answer is unique up to turning it round or reading the same cycle
in the opposite direction.

Read the **touch** backwards in the same names. The new pre-call
rows were the old rows after the bobs. Since each bob interchanges
firsts with seconds and thirds with fourths, we now take the other
two neighbours. We get the five diagonals, **1–6–4–2–3–1**.

## Why the test always works in this design

Take the [twenty round blocks](qsets.md#a-way-to-build-the-table-from-four-round-blocks).
Write U for `PBBBBPBPBPBBBBP` with `3.1.3.1.3` before each letter.
U followed by a plain takes `abcdefg` to `cdabefg`. The rows before
the two plains of U P U P therefore begin `dcba` and `badc`.
The pair in seconds and fourths is the same both times, $a$ and $c$.

Here are the **pre-call** fronts of the ten pairs. Each column on
the right contains five pairs of exits, one pair from each 192 in
that half of the original twenty blocks.

| Missing corner | Neighbours | Exits of a 192 in A | Exits of a 192 in B |
|:---:|:---:|:---:|:---:|
| 1 | 2 and 4 | `3462` `6234` | `3264` `6432` |
| 2 | 1 and 6 | `3641` `4136` | `3146` `4631` |
| 6 | 2 and 3 | `1243` `4312` | `1342` `4213` |
| 3 | 4 and 6 | `1426` `2614` | `1624` `2416` |
| 4 | 1 and 3 | `2163` `6321` | `2361` `6123` |

The entries are all the full Q-sets, one per exit. To check the
neighbour rule, just check the 192s from `6314527` and `6142357`,
one in each half. The other eight follow by turning the pentagon.
At the first, the two fronts `4136` and `3641` give the neighbours
of 2. At the second, `2416` and `1624` give the neighbours of 3.

By the [argument for nine](qsets.md#why-nine-and-why-391), at least
nine of the ten pairs have one or both exits at a fully bobbed Q-set.
Two pairs belong to each corner, hence every corner is represented.
In particular at the minimum of nine full Q-sets, the numbers by
corner must be **2, 2, 2, 2 and 1** in some order. Of the 36 choices
of two sets, just four have the same four bells in front. **All 32
others recover the pentagon.**

In the round 5,002 with Weeks's counts and omissions all ten pairs
must be opened. So every corner is represented at least twice. The
pre-call fronts in the table are the same. Here are checks directly
from the six callings, in matching names.

| Length | Calls | Q-sets by missing corner 1, 2, 6, 3, 4 | Fully bobbed | Pairs giving the pentagon |
|---:|---:|:---:|---:|---:|
| 5,039 | 391 | 2 1 2 2 2 | 9 | 32 |
| 5,039 | 394 | 2 1 2 2 2 | 9 | 32 |
| 5,039 | 424 | 4 2 2 2 2 | 12 | 56 |
| 5,002 | 393 | 2 2 2 2 2 | 10 | 40 |
| 5,002 | 462 | 4 4 3 4 4 | 19 | 144 |
| 5,002 | 468 | 3 4 3 3 4 | 17 | 115 |

## Why the whole table follows

Fix the parity of the six starts. There are $7!/2=2,520$ choices
of names with this parity. Ten preserve the table, namely the
five turns and five reflections of the pentagon. To see this
directly, the four-block construction gives the same counts under
all ten. Any further symmetry would have to preserve the twenty
full groups, and hence the pentagon just recovered. A pentagon
symmetry on five bells is even. Swapping the two remaining bells
would make it odd, so their order is fixed as well.

Consequently each of the $2,520/10=252$ tables gives a distinct
pentagon. Equivalently there are $\binom75=21$ choices of its
corners and $4!/2=12$ cyclic orders up to reversal. Once the
pentagon is known, choose any naming carrying the four-block
pentagon to it. Assign the remaining two names in the unique order
giving the required parity. Counting the starts in those twenty
blocks gives all 840 entries.

The [checker](../../python/six_bobs.py) verifies all 252 images of this table.
Each has $\binom{20}2-5\binom42=160$ usable pairs of ordered fronts.
It checks that the 40,320 pairs all give the intended pentagon and
that no pair occurs on two different tables of this design.
From the repository root run `python3 -B python/six_bobs.py`. In the extracted
directory omit `python/`. No C++
or extra packages are needed.

This says nothing about a 5,039 outside the known design. In
particular, a true 5,039 with two such pairs giving different
pentagons would be a counterexample to the design conjecture.
