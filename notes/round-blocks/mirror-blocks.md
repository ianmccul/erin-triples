# Twelve 60s and eight 540s

Here is a complete extent in 20 round blocks. **Twenty is the least
possible** if the set of six starts is preserved when we read the
ringing backwards and exchange three pairs of bells. At that minimum
the calls must respect the reflection too. All 20-block examples
have 432 bobs and include the same twelve short blocks, up to naming
the bells and choosing where to start each block.

The statement is about this particular sort of reflection. Other
symmetries can allow [just two blocks](../overview/two-blocks.md). The question
of a single bobs-only 5,040 with no symmetry is open.

## The ringing

Read `P` as `3.1.3.1.3.7` and `B` as `3.1.3.1.3.5`. Each given head
starts a separate round block. The treble leads at all twenty heads.

Ring **`PBBBP PBBBP`** from each of these twelve heads.

~~~text
1234567  1235476  1324576  1325467
1452367  1453276  1542376  1543267
1672345  1673254  1762354  1763245
~~~

Ring this 90-letter word $W$ from each head in the left column.
Read the letters in the opposite order for each head in the right
column. The sixes themselves are always ordinary Erin.

~~~text
BBPBBPBBPB BBBPPPBBPP PPPBBBBPPB
PBPBBPBPPB BBBPPPBBBB PPPBBBPPBB
PPPPPPBPPB BBPPPPPBBP BBPPPBBBPP
~~~

| $W$ | $W$ backwards |
| --- | --- |
| `1245367` | `1532467` |
| `1354267` | `1423567` |
| `1432576` | `1254376` |
| `1523476` | `1345276` |

The short blocks have six bobs each, the long ones 45. So the
figures are $12\times60+8\times540=5,040$ changes and
$12\times6+8\times45=432$ bobs. [Ring them out](../../python/mirror_example.py)
with `python3 -B python/mirror_example.py`. This check uses the place
notation and checks every row individually.

## The meaning of reflection

Take $g=(23)(45)(67)$ and start at even rows. In any Erin six the
five internal changes take $abcdefg$ to $acbedgf$. The five changes
read the same in either direction. If we go backwards, then rename
by $g$, our new starting row for this six is therefore
$$
                  R(abcdefg)=g(acbedgf).
$$
An arrow from $a$ to $b$ becomes one from $Rb$ to $Ra$, with the
same call. For instance $R(1245367)=1532467$. This is why the two
columns work. The shorter word brings us from `1234567` to `1237654`
in five sixes. Both starts are fixed by $R$. Five more sixes bring
us back to rounds.

For the lower bound we require only that $a$ is a start if and only
if $Ra$ is a start. We allow the actual calls at corresponding
six ends to differ. Any other exchange of three pairs gives the
same count by an even change of name.

## The short obstruction

For this reflection there are
[1,048,710 possible sets of starts](../exact-parts/start-symmetry.md#excluding-every-reversal).
They have the following simple property, which by itself excludes
a peal.

* Either twelve separate 60s are forced, with the cyclic word
  `PBBBP` twice,
* or at least 24 separate 30s of five bobs are forced.

Both can happen together. These blocks are unavoidable whatever
the calls at complete Q-sets. To check a proposed forced arrow
$a\to b$, verify that $a,b$ must both be present. It suffices that
the other destination of $a$ is impossible, or that the only other
source which can supply $b$ is impossible. The test can often be
applied once across a large family of starts.

Here are the five families used in the calculation. A row includes
all its images under even renamings commuting with $g$. The two
columns for settings count all choices of starts and of calls.

| Family | Labelled copies | Sets of starts | Settings with arbitrary calls | Settings with symmetric calls | Least blocks either way | Common forced blocks |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| A | 6 | 393,216 | 25,769,803,776 | 100,663,296 | 20 | 12 × 60 |
| B | 1 | 262,144 | 4,398,046,511,104 | 1,073,741,824 | 36 | 24 × 30 |
| C | 6 | 393,216 | 25,769,803,776 | 100,663,296 | 20 | 12 × 60 |
| D | 2 | 128 | 128 | 128 | 96 | 12 × 60 and 48 × 30 |
| E | 6 | 6 | 6 | 6 | 144 | 84 × 30 and 60 × 42 |
| **Total** | **21** | **1,048,710** | **4,449,586,118,790** | **1,275,068,550** | **20** | |

The minimum in each of A and C is attained by 256 sets of starts
per labelled copy. Each has just **one** choice of calls giving
20 blocks, and the calls are symmetric. That gives
$2\times6\times256=3,072$. At 22 blocks there are 49,152 settings
and none keeps the calls symmetric.

## What the 3,072 settings look like

The twelve 60s are each taken into themselves under reflection.
The remaining eight blocks make four pairs. The table gives one
length from each pair in changes. The counts are for the specified
$g$ with all seven bells labelled. Rotating a block or listing the
blocks in a different order does not create a new setting.

| Four pairs | Settings |
| --- | ---: |
| 516, 516, 564, 564 | 24 |
| 516, 528, 552, 564 | 192 |
| 516, 540, 540, 564 | 144 |
| 516, 540, 552, 552 | 384 |
| 528, 528, 540, 564 | 384 |
| 528, 528, 552, 552 | 384 |
| 528, 540, 540, 552 | 1,344 |
| 540, 540, 540, 540 | 216 |

## How the five lines of input suffice

Each line of [mirror-five.txt](../../data/mirror-five.txt) specifies one
setting of starts. To read the digits, take the even rows $r$ for
which the last four of $r$ are at most the last four of $Rr$ in
lexicographic order. Sort by last four and then by row. The 1,296
rows come in 432 triples. Digit 0, 1 or 2 picks a member of a
triple. Include its reflection as well.

1. Check all 840 local matchings. Find every legal
   [four-six exchange](../overview/exact-parts.md#which-moves-are-included)
   in that setting. They change disjoint groups of starts, touch
   disjoint joints and leave the set of complete Q-sets unchanged.
   The checker verifies these properties on the rows. Thus each
   selection of exchanges works. The reflection pairs the exchanges
   without fixed points. Doing both or neither in each pair gives
   16, 18, 16, 6 and 0 independent choices respectively.
2. Apply the 24 even renamings commuting with $g$, retaining one
   copy per distinct union of possible starts. Verify disjointness
   of the 21 retained families as follows. Represent a set of
   starts by its binary membership vector. Each paired exchange
   adds a fixed vector modulo two. Two families could overlap only
   if the difference of their starting vectors were a sum of their
   exchange vectors. Small binary eliminations exclude every overlap.
3. The sizes now add up to the independent direct search total
   of 1,048,710. This proves exhaustion. No assertion about the
   completeness of the 60 known kinds is needed. The total from
   the direct search is essential to that inference.
4. At all incomplete joints the matching is unique. The remaining
   Q-sets give 16, 24, 16, 0 and 0 independent binary choices
   respectively. For symmetric calls pair them by reflection.
   At each stage of the count retain the ends of unfinished paths
   and the number of circuits already closed. When two pieces are
   joined, connected paths concatenate and closed circuits add to
   the count. Sum multiplicities whenever the records coincide.
   The final records have no open ends, giving the full distribution
   by number of blocks.

### A second count at the minimum

Families B, D and E are already excluded by the short blocks. In A
or C fix one of the $2^{16}$ settings of the paired exchanges. Cut
at each of the 16 complete Q-sets. The 48 paths end at the 48
sources awaiting calls. For each path enter its endpoint against
the source that would lead to it with a plain. A bob simply reads
one of the other entries in the same group of three.

In either family there are only **16 different tables** as we
vary all 65,536 settings. Keep count of the circuits completed
away from the cuts. For each table try all 65,536 assignments of
the actual calls at the cuts. The resulting block counts, including
those away from the cuts, agree exactly with the first method.
Every setting attaining 20 is then rung out from the place notation.

### Reproduction

Python 3.10 or later suffices for these checks. Run from the project
directory with assertions enabled.

~~~sh
python3 -B python/mirror_example.py
python3 -B python/mirror_blocks.py --histogram
python3 -B python/mirror_direct.py
~~~

[The first count](../../python/mirror_blocks.py) takes under a second here.
[The second](../../python/mirror_direct.py) takes about two minutes on one
core. To check the independent total of 1,048,710, see
[the full search](../exact-parts/start-symmetry.md#reproduction). The separate
[Lean calculation](../../lean/mirrors/README.md) concerns block parity.
Its conclusion is independent of the number of solutions in this table.
