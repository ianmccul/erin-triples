# The nearest different table to any of the 8,301 is at least 60 parities away

Use a bit at each of the 840 joints to say whether its count is
odd. Keep the bell names fixed when measuring distance. Start from
any of the 8,301 labelled full tables in the
[known families](../block-parity/local-sign.md). Among **all** bobs-only covers of
the 5,040 rows, even in several round blocks, another table of
integer counts must change at least **60 bits**. There are examples
at exactly 60. Both tables are known, of kinds 2 and 20.

The comparison now runs through distance 64. Within this range every cover has
a known table. There is [no peal](../overview/two-blocks.md) at any of those
tables. A peal would therefore have to change at least **66 bits**
from each known full table, and introduce at least **33 starts**
compared with any of its settings. Each change of starting row
can toggle at most two counts, and the distance is even since all
the counts sum to 840.

There is a consequence for comparisons between lengths. Every one
of the original 156 [short tables at 5,002](../other-designs/near-distance.md#testing-the-full-examples)
lies six bits from some known full table. A peal would have to
differ in at least **60 bits** from each of those short tables.
The same conclusion holds for [A, B and their reverses](../5002/other-designs.md).
Adding back their six units gives one further pattern up to
renaming and reversal. I tested all 210 images of its parities
through distance 64. No full cover occurs in that range, even
in several blocks. The 72,583,350 tests used 332,269,458 search
nodes. Thus the 60-bit bound applies to all **160 short tables**.
For the different question of another 5,002, see
[the direct comparison](../other-designs/short-distance.md).

## Enumerating differences without choosing a reference

Subtract two solutions of the [binary equations](joint-parity.md)
modulo two. At each of the 35 four-element subsets of the bells
there are 24 possible orders. The local homogeneous corner equations
allow 1,024 patterns on those 24 bits. Each subset has four faces,
indexed by its three-element subsets. A pattern contributes six
bits to each of the four faces. The exclusive or of contributions
at each face must vanish, by the colour-sum equations. These are
the same local data as in the [search near a shortened extent](../other-designs/near-distance.md).

The support is the set of four-element subsets with a nonzero pattern.
List those subsets in increasing order. Encode the earliest possible
one by the most significant bit. Keep a support only if its code is
largest among all 5,040 permutations of the bells. Every initial
segment of a largest support also has this property. Indeed the first
$k$ members of the image of the entire support come at least as early
as the image of any particular $k$ of its members. An improvement
on the initial segment would therefore improve the entire support.

A useful bound lets us stop early. Each occupied subset costs at
least four set bits. Each face met only once requires a zero
contribution from that one subset. Each such requirement costs at
least another two bits. Both claims follow by checking the 1,023
nonzero local patterns. If $n$ subsets have been chosen and $u$
faces are met once, adding $m$ more subsets can relieve at most
$4m$ of these requirements. The final weight is therefore at least

$$
          4(n+m)+2\max(0,u-4m).
$$

Minimizing over $m$ gives a bound before we even know the size of the
final support. One need only try the two integers on either side
of $u/4$.

For a surviving support, choose one pattern at each occupied subset.
Whenever this is the last subset incident to a face, its contribution
there is prescribed exactly. The program indexes the patterns by
the contributions on any of the 16 possible sets of last faces.
It keeps one representative under the group preserving the support.
For an odd permutation reverse the order `abcd` to `badc` before
renaming. This is the action obtained by reading whole sixes
backwards. Check each orbit size again from its stabilizer and
sum the sizes by weight.

## Testing the integer counts

There are 278,807,557 nonzero differences through weight 60,
in 57,455 orbits. At weight 62 there are 185,356,080 differences in
37,064 orbits. At 64 there are 1,228,910,550 in 251,115 orbits.
This gives 1,693,074,187 nonzero differences in 345,634 orbits.
Add the zero difference. For each representative
try all 15,304 possible reference fields used in this calculation.

* 8,301 fields are the parities of the known labelled tables.
* 7,002 more are obtained by an odd relabelling **without**
  reversal, discarding duplicates and fields already included.
* One field has all 840 bits set.

The last two groups need only satisfy the binary equations. The
list is closed under every simultaneous change of names with
reversal when required. Using a representative difference and all
references therefore covers all labelled comparisons. The checker
also verifies closure, including the accompanying integer tables,
under two generators of the whole group.

At each resulting field test the
[integer counts and legal matchings](joint-parity.md#testing-a-complete-vector-of-parities).
For a known reference with zero difference, require a different
integer table. Otherwise seek any integer table. After a success
repeat with that particular table excluded, to detect a second one.

| Check through weight 60 | Total |
| --- | ---: |
| Integer tests | 879,306,624 |
| Search nodes | 5,947,954,839 |
| Successful comparisons before restoring labellings | 3 |
| Labelled ordered comparisons at distance 60 | 1,260 |

Each of the three successful comparisons has 420 images. Two are
the two orders of the comparison between kinds 2 and 20. The third
starts from one of the extra fields and ends at kind 2. Thus the
8,301 genuine references give 840 ordered pairs at distance 60.
All of the numbers of labelled pairs are checked directly against
the known tables as well. The calculation does not assume that
those are all the tables of covers.

The extension through weights 62 and 64 tested another
**4,410,291,416** combinations of a representative and a reference.
There were 28,478,672,498 search nodes and no successes at either
weight. This computation uses the original reference list throughout.

## Reproduction

Use the [pinned examples](../block-parity/local-sign.md#reproduce) as `"$data"`.
Use Python 3.10 or later and C++20, keeping assertions enabled.
These commands check the two ranges separately. For a smaller example
use an upper limit of 40 on the first run and omit the second run.

~~~sh
d=$(mktemp -d)
python3 -B python/parity_radius.py "$data" --inputs "$d"
g++ -O3 -std=c++20 -march=native cpp/shell_orbits.cpp -o "$d/orbits"
g++ -O3 -std=c++20 -march=native cpp/shell_test.cpp -o "$d/test"
for r in 60 64; do
    lo=0
    if [ "$r" -eq 64 ]; then lo=62; fi
    "$d/orbits" "$r" <"$d/shell.in" >"$d/changes"
    "$d/test" "$d/changes" 0 15304 "$lo" "$r" <"$d/centres.in" >"$d/out"
    python3 -B python/parity_radius.py "$data" --orbits "$d/changes" --low "$lo" --audit "$d/out" --all-pairs
done
python3 -B python/parity_radius.py "$data" --extra --inputs "$d"
"$d/test" "$d/changes" 0 210 0 64 <"$d/centres.in" >"$d/other"
python3 -B python/parity_radius.py "$data" --extra --orbits "$d/changes" --low 0 --high 64 --audit "$d/other"
~~~

The range of reference indices is half open. We used batches of
128, shortening the last batch, and gave the checker all 120 files
together. The range of weights includes both endpoints. The
ordered digest at 60 is
`f02561eedda2e876ab1cfc74d1c570ccf4fe0b6334e341808c5164ae26ffaa09`.
For weights 62 and 64 the ordered digest is
`1d466fd223b62155cdf7071e5c17bb6b522b78f7a1ff41292d079c1aa65ff32a`.
For the 210 extra images it is
`02314c70b08e5826581984e52df0d0d559f37f7a19377606fbb8430d2b597f20`.

[Differences](../../cpp/shell_orbits.cpp) · [Integer tests](../../cpp/shell_test.cpp) ·
[Inputs and verification](../../python/parity_radius.py)
