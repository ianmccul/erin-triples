# How much freedom is there at the end of 5,039?

[Short note](../../pdf/plain-bob-ends.pdf) · [718 callings](../../data/plain-bob-ends.tsv) ·
[Pairs of lead ends](../../data/two-lead-ends.tsv) · [Checks](../../python/plain_bob_ends.py) ·
[Complete package](../../downloads/plain-bob-ends.zip)

**A single non-closing finish is quite natural with an ordinary bob.**
Here is a comparison with [Erin, with and without ordinary singles](six-finishes.md). Keep the same 13 changes of Plain Bob
Triples between calling positions throughout. Just changing the set of permitted
lead ends can take us from **one** non-closing finish to **714**.

Start at rounds at a lead head. Count rounds among the 5,040 distinct
rows. Stop just before the last calling position. The numbers below count
distinct last rows. An end is non-closing if no permitted final call
takes it to rounds.

| Lead ends allowed | Possible last rows | Would close | Non-closing |
|---|---:|---:|---:|
| P and B | 3 | 2 | **1** |
| P, B and S | 6 | 3 | **3** |
| P, B and C | 359 | 3 | **356** |
| P, B, S and C | 718 | 4 | **714** |

P, B and S are the [usual plain, bob and single](https://www.pchurch.org.uk/ringing/03_methods/12399_plain_bob_triples.html)
with place notation `127`, `147` and `12347`. For comparison I allowed
one extra call C, place notation `123`. It makes places in 1, 2 and 3,
exchanging 4–5 and 6–7. The two middle lines have the same number of
choices at each lead. The choice of which bells they move matters.

## Why just one with plain and bob?

This argument works whenever the treble leads just at the beginning
and end of each lead and both choices leave it leading.

Take all 720 rows with the treble leading. Pair each lead end with the
following lead head. The 359 actual calls leave just two rows
unpaired, rounds and the last row. Now pair the same 720 rows a second
way by applying a plain to each. This pairs them all, since a change
is its own inverse and moves at least two bells.

**Start at rounds and follow the two sorts of pairs alternately.**
The only other loose end is the last row of the 5,039. Thus it must be
reachable by a plain followed by some number of pairs of the form
“actual call, plain”. We can follow actual calls either way.

With only plains and bobs each pair does nothing or rotates the three
bells in places 2, 3 and 4. Starting with a plain from rounds gives

```
1243657   →   1432657   →   1324657   →   1243657
```

Each arrow is a bob followed by a plain. The first row would come
round by a plain and the third by a bob. That leaves **1432657**.
All three are attained. A single adds the finishes `1234657`,
`1342657` and `1423657`. Only the first closes by a single.

More generally whenever the product of the two allowed changes has
order three, the same pairing argument gives at most three finishes.
For two lead ends fixing the treble, the product permutes the other
six places. Its order is at most six, so at most **four** finishes
can be non-closing. In the [table of pairs](../../data/two-lead-ends.tsv) the
pair `127` and `12345` attains four.

**Erin is a principle.** There is no fixed hunt bell to mark the
calling positions this way. The [short proof for Erin](../overview/5039-finish.txt)
uses the distribution of bells over the sixes to recover the first
four places. It gives a similarly tight restriction by a different
route. The end `2143765` therefore cannot tell us whether two
non-closing Erin extents share a design.

## Where do the hundreds of other finishes come from?

In either ordinary choice, 7 stays put and the bells in positions 5
and 6 swap. Adding S still leaves these facts unchanged. In C the bell
in seventh place moves and the old division between places 1–4 and
5–7 disappears.

Only 720 rows have the treble leading. Rounds and `1325476`, the end
of the first lead, have already occurred. This leaves 718. The 360
groups of 13 changes have even total length and each individual
change in them is odd. P, B and C each exchange two pairs. Without
S the finish must therefore be even, leaving just 359 possibilities
after excluding rounds. With S the other 359 become possible too.
Each bound is attained for every remaining row.

The [718 callings](../../data/plain-bob-ends.tsv) each use the least possible
number of Cs for their finish, even if any number of singles is
allowed. For an odd finish they use exactly one single. For an even
finish they use none.

| Minimum number of Cs | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Even finishes | 3 | 9 | 27 | 81 | 108 | 99 | 32 |
| Odd finishes | 3 | 9 | 27 | 80 | 108 | 99 | 33 |

These numbers include the ends that would come round. **Just one
occurrence of C** among the 359 calling positions, with no singles, opens
up nine fresh ends. For example the calling ending `1362745` has
its only C at lead 14.

To prove the minimum for each row, follow the alternating pairs as
before. From `1243657` try every step consisting of a call
followed by a plain. Count one for a C and zero otherwise. Keep the
least cost to each row. No step uses an actual call twice along
the path between the loose ends, so this is a lower bound. A true
calling attaining each bound proves equality. The checker calculates
all the bounds and rings every calling separately.

## How to ring and verify the examples

For every letter ring `7.1.7.1.7.1.7.1.7.1.7.1.7` then the indicated
lead end. After all 359 letters ring the same 13 changes once more.
There are $359\times14+13=5,039$ changes.

The second table compares all choices of two different lead ends that
leave the treble leading and make at least one swap. Plain hunt `1`
would repeat the start of that very lead, so omit it. There are 11
other individual changes and 55 unordered pairs. For the treble-leading
rows, the 13 internal changes together act as `1`. With 47 pairs
these links and the two calls cannot even reach all 720 such rows
from rounds. With the other eight pairs every finish permitted by the
pairing argument is realised in the table. A and B in **that table**
refer to its first and second place-notation columns.

Run with Python 3.10 or later, without `-O`. No special libraries
or network access are needed. The optional last argument prints one
calling after checking both complete tables.

```sh
python3 python/plain_bob_ends.py --end 1362745
```

The [search](../../python/make_bob_ends.py) is separate. It joins the two loose
ends by a shortest alternating path, pairs off the remaining rows
and changes whole groups of three plains to bobs where necessary
to get a single block. The checks above need only the printed letters.
