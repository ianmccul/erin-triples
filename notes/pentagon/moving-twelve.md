# Thirteen pairings for a bell that moves

[Illustrated page](../../pdf/moving-twelve.pdf) · [Ring the example](../../data/blocks-16.tsv) · [The 632 tests](../../data/moving-twelve.tsv) · [Download](../../downloads/moving-twelve.zip)

**If a renaming preserves the 840 six starts of a complete set of
round blocks of bobs-only Erin Triples, each bell it moves gives
at least thirteen different pairings.** This is best possible.
It applies separately at each end of the six. Neither the order
of ringing nor the calls have to respect the symmetry.

For instance, if swapping the treble with the 2nd and the 3rd
with the 4th preserves the set of starts, each of those four
bells has to give thirteen or more. The conclusion says nothing
about the 5th, 6th or 7th unless some symmetry moves them too.
For a fixed bell giving at most ten, see
[Five or ten](fewer-pairings.md).

## Try it on the treble

Take the 120 starts with the treble in sixths. Pair firsts with
thirds, seconds with fourths and fifths with sevenths. In the
row `2356714` this gives `25 36 47`. Count different pairings,
ignoring the order of the pairs and the order within each pair.

The [example](../../data/blocks-16.tsv) covers the extent in
sixteen separate round blocks with 336 bobs. Start from each row
in turn. Ring the indicated word three times. Each letter ends
one six, P for plain and B for bob.

| Eight blocks of 144 | Eight blocks of 486 |
|---|---|
| `BBPPPPBP` | `BBBPBPPBPPPBBPPBPBPBPBPPPPP` |
| `5671423 5672314 5673241 5674132` | `1237654 1246753 2136754 2147653` |
| `5761324 5762413 5763142 5764231` | `3125764 3147562 4125673 4136572` |

There are 24 renamings preserving these 840 starts, including
`(12)(34)`. Here is the number of different pairings for each bell.

| Bell in sixths | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| At the start | 13 | 13 | 13 | 13 | 14 | 14 | 14 |
| Before the call | 14 | 14 | 14 | 14 | 15 | 15 | 15 |

For the treble the missing pairings at the start are `26 37 45`
and `27 35 46`. Just before the call only `25 36 47` is missing.
Between them these three use every pair between `234` and `567`
once. From `5671423` the seventh six starts at `2356714`. Thus the
pairing missing before the call does occur among the starts.

Reading the blocks backwards interchanges starts and ends. Make
an odd change of names to keep the starts even. This gives an
example attaining thirteen before the calls too.

## Why is it enough to try 440 lists?

Call the moved bell 7. If we have twelve or fewer pairings,
extend the list to twelve in any way. Equivalently, leave out
just three of the fifteen possible pairings.

The bells in fifths and sevenths must be paired, and each pair
of bells occurs there because every back four occurs. A given
pair belongs to exactly three pairings. Leaving out all three
loses that pair. Two different pairs cannot be lost this way,
since at most one pairing contains both. So the number to test is

$$\binom{15}{3} - 15 = 440.$$

## Which renamings are needed?

Take a power of the symmetry which has prime order and still
moves 7, whenever possible. A single three-cycle is impossible.
Choose the four fixed bells as a back four. The three possible
starts are cycled by the symmetry but only one can occur.

We need one extra case. With a four-cycle and a swap involving 7,
the square fixes 7. Test the order-four group itself. The
[check on the possible renamings](../../python/fewer_pairings.py)
enumerates all 2,520 even permutations. It allows a change of names
fixing 7 and takes the whole cyclic group into account.

| Order | Images of `1234567` | Lists up to renaming | Successful tests |
|---:|---|---:|---:|
| 2 | `7432561` | 82 | 0 |
| 3 | `2745361` | 82 | 0 |
| 3 | `3475261` | 82 | 0 |
| 4 | `1345276` | 122 | 0 |
| 5 | `2347561` | 114 | 0 |
| 7 | `2345671` | 150 | 0 |
| **Total** | | **632** | **0** |

For each group we keep one copy of a list under the even
renamings fixing 7 and preserving that group. A start is ruled
out if any of its images puts 7 in sixths with one of the three
forbidden pairings. At each back four choose one of three starts.
At each front four we must be able to join the selected sixes
with plains and bobs. The [search](fewer-pairings.md#how-a-test-works)
uses no count table. The allowed joins need not be preserved by
the renaming.

The reverse of a six has the same internal place notation.
Relabelling after reversal carries each symmetry to one moving
the corresponding bells. This proves the bound for the other end.
A true 5,039 from a six boundary with this symmetry of its 840
starts also satisfies the bound, including the last row before
the missing call. The [argument about the gap](open-symmetries.md#why-a-new-design-cannot-add-to-these-numbers)
shows that those starts can be joined into legal round blocks.

## Repeat the calculation

The [download](../../downloads/moving-twelve.zip) uses Python 3.10
or later with assertions enabled, Bash and a C++20 compiler.
Run `bash verify.sh` to ring all sixteen blocks and check both
their symmetry and their pairings. This also checks the 632 inputs
and repeats 551 of the searches. The remaining 81 order-two cases
take much longer.

~~~sh
g++ -std=c++20 -O3 -DERIN_PROBES=52 -DERIN_COST=740 cpp/start_symmetry.cpp -o solve
python3 -B python/moving_twelve.py --solver ./solve
~~~

The last command repeats the entire calculation. Add `--only 2-074`
to repeat just the named case. The [records](../../data/moving-twelve.tsv)
give input hashes and the results. To verify the exclusions, repeat
the searches.
