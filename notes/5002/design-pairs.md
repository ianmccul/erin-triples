# Looking for a different design for 5,002

[Richard Weeks's 468](https://complib.org/composition/124721) and
the [393](../../callings/5002-393.txt) can be obtained by the same two-block join.
The two blocks can be quite different. For Weeks their lengths are
3,840 and 1,200. For the 393 they are 4,860 and 180. Changing those
lengths, the starts of some sixes and the calls has still left
the same underlying design.

Use the following test of that statement. Put rounds immediately
before the first plain or bob, with `3.1.3` at the end. Count
the occurrences of each order of the first four bells just before
each of the 834 calling positions. Keep also the 38 omitted rows. Do the
same in the opposite direction by reading the letters in reverse.

Every single round block found so far has the counts and omissions
of Weeks in one direction or the other. And **every** true calling
at these counts and omissions can be [split back into two blocks](join-limits.md)
by the same rule. A new combination of bobs or a new division
into two blocks need not give a new design in this sense.

## Try taking sixes from two full families

Take [one of the 60 families](../starts/mixing-starts.md#what-is-a-family)
of ways of ringing all 5,040 rows in several blocks. Include both
sides of every exchange of starts. Bring in any second family.
Allow either direction and arbitrary relabellings, with the usual
convention that starts are even. At each ordinary six, choose
the starting row from **either** family, independently. Allow
any calls, any 38 omissions consistent with the bell counts and
any position for the short group. No ordering from the parents is
required. Even the calls at the short group are free.

**All 1,830 pairs give only Weeks's design or its reverse for a single
round 5,002.** This includes pairs of different families and a family
paired with itself in any alignment. In particular, any genuinely
different design must include at least one ordinary starting row
outside **each** such union.

The first numerical column isolates kind 6, the only known full
family that can be rung in just [two blocks](../overview/two-blocks.md#how-many-pairs-are-there).
The second includes the first. The [calculation with parities](../other-designs/short-mixtures.md)
allows a different kind of mixing.

| Search | Pairs involving kind 6 | All pairs |
| --- | ---: | ---: |
| Pairs of families | 60 | 1,830 |
| Alignments tested | 3,953 | 598,275 |
| Placements of the short group | 9,961,560 | 1,507,653,000 |
| Placements with a proposed omission list | 1,832,927,040 | 277,408,152,000 |
| Passed the price check | 11,105,223 | 4,931,933,239 |
| Survived initial propagation | 417,815 | 97,503,376 |
| Search nodes including those roots | 433,436 | 108,443,578 |
| Unresolved at the end | 0 | 0 |

A solution can appear multiple times in this calculation.
These are sizes of searches, not numbers of compositions.
A composition that uses other starts is outside this test.

## A short way to reject many choices of omissions

The following argument uses the reverse of the conventional calling.
Start with the short group at rounds and work round to it.
The standard name of an ordinary six is the final four bells of
its first row. Each of the 840 labels has three possible starting
rows. A full family supplies one or two alternatives at each. In
the union there may be one, two or all three.

A six starting at $r=abcdefg$ arrives from joint $abcd$ and
leaves at joint $caeb$. These names are the first four bells
of the start and of its successor. The short group at rounds
arrives from `1234` and leaves at `2351` instead. Relabel these
as necessary. At every joint the number of arrivals must equal
the number of departures.

Give each joint a price of zero or one. The value of a six is
the difference between the prices at its two joints, modulo two.
Require the value to be the same at every start on offer at its
label. These are linear equations on the 840 prices. Write $p_s$
for the common value at label $s$.

Since one of the full parent covers uses such a start at every
label, the sum of all 840 values is zero modulo two. Now omit
six labels $M$, and replace the whole six at label $d$ by the
short group of value $b$. Taking the difference of the two sums
gives a necessary test

$$
                \sum_{s\in M}p_s = b+p_d \pmod 2.
$$

Use 64 such tests simultaneously. Solve the homogeneous equations
by elimination, assigning a 64-bit word to each free price.
The program checks the resulting prices on **every allowed start**
and verifies the zero sum on the full set of labels. Any choice
of the free prices is safe. A missed distinction will only send
more cases on to the next step.

## Finishing each case

For each alignment try all 2,520 even images of the start of the
short group. Carry the [184 possible lists](../other-designs/near-extent.md#the-possible-lists)
along with each image. If the price check passes, delete the six
missing labels. Set the short row separately on the two sides
of its joints. Every other label requires exactly one row.

Use the [17 possible pairs of subsets](prefix-rows.md#reducing-the-choices)
at each joint. When a bit is forced at a joint or a label, impose it
also at both other places where the same bit occurs. A contradiction
rules out this choice. The initial state for the ordinary labels
starts with all the restrictions of the union. In a full family every
allowed start is actually possible somewhere in that family, so
these restrictions alone force nothing further. Only the joints
touching the seven changed labels need to start the propagation.
The calculation also checks this stable initial state directly.

Two further tests save work.

* If the size at every joint is forced, compare the 840 counts
  and six omissions with the [156 known tables](../other-designs/near-mixtures.md#from-counts-to-blocks)
  after undoing the relabelling. Only the two directions of Weeks
  ever give a single block at those tables. The remaining 154 are
  excluded irrespective of the starting rows.
* Give a label every possible outgoing arrow of every matching
  still on offer. From the short label we must be able to reach
  all 834 labels. Otherwise a single circuit is impossible.

In all remaining cases branch on an undecided label, trying
every surviving choice. A trial that makes propagation fail may
be dropped. The check reports any outstanding set of rows explicitly.

## Checking coverage

The group of 5,040 actions is the group of permutations of the
bells. For an odd permutation first read each whole six backwards.
The even row associated with `abcdefg` becomes `acbedgf` before
relabelling. The corresponding operation at the short group
reverses the omissions, also among the 184 lists.

Put one parent in the original labelling. If $H,K$ are the groups
preserving the two sets of starts, it is enough to try one
alignment $g$ for each double coset $HgK$. In the enumeration,
mark all such elements explicitly. For a separate check use
Burnside's lemma. For each cycle type $T$ in the group of bell
permutations count its occurrences $h_T,k_T$ in $H,K$ and the size
$c_T$ of the type in the whole group. The number of alignments is

$$
             \frac{1}{|H||K|}\sum_T h_T k_T \frac{5040}{c_T}.
$$

Indeed the solutions of $hg=gk$ exist only for equal cycle types,
and then form a coset of the centralizer. Some alignments may
be equivalent on exchanging two parents of the same kind. We keep
the duplicates.

## Check the calculation

Use Python 3.10 or later, C++20 and the [pinned input](../../README.md#reproduction)
as `"$data"`. Keep assertions enabled. A pair $i,j$ with $1\le i\le j\le60$
has index $j(j-1)/2+i-1$.

~~~sh
d=$(mktemp -d)
python3 -B python/design_pairs.py "$data" --input "$d/in"
g++ -O3 -std=c++20 -march=native cpp/design_pairs.cpp -o "$d/test"
ids=$(python3 -c 'print(*(j*(j-1)//2+i-1 for j in range(1,61) for i in range(1,j+1) if 6 in (i,j)))')
"$d/test" batch $ids <"$d/in" >"$d/log"
python3 -B python/design_pairs.py "$data" --audit "$d/log" --with-six
~~~

The ordered digest for these 60 pairs is
`635e3ad7a0d5919dbe8211d1110259143bbb5627904de46ccb674cb226795703`.
For the longer check use the same input and executable.

~~~sh
ulimit -s 65536
"$d/test" 0 1830 <"$d/in" >"$d/all"
python3 -B python/design_pairs.py "$data" --audit "$d/all"
~~~

The range is half open. One can also give the checker several logs
whose ranges partition the jobs. It checks each alignment count and
requires exactly one record per pair. The final digest is
`f0b0ce91331159766e2d7e123020a8b0605e47138a0f5488e5ef9ba6fdbca5b9`.
The [records of the 1,830 cases](../../data/design-pairs.log) can be checked
without repeating the long search. The records report the calculation
and do not certify the individual deductions.

[Input and independent count](../../python/design_pairs.py) ·
[Search](../../cpp/design_pairs.cpp) · [Propagation rules](../../cpp/singleton_joints.hpp)
