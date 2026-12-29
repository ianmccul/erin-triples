# Exact parts in bobs-only Erin Triples

[Which way round the six?](../../pdf/which-way-round.pdf) is an illustrated
introduction. See also [the effect of singles and the distinction between
exact parts and separate round blocks](../exact-parts/singles-and-parts.md).

The two hand proofs in the 25 December 2026 ringing-theory post stand up.
Both are now [checked in Lean](../../lean/README.md), including the passage
from a repeated list of sixes to the relabelling at the part end.
The [remaining reduction](../../lean/remaining.md) now also has a Lean proof.
There is one computational input to the headline conclusion. An exact three-part
with part end of type $(abc)(def)$ is excluded by the search reported in
[Haythorpe and Johnson, Table 1](https://arxiv.org/pdf/1702.02623#page=11)
and described in [Johnson's SAT paper](https://www.floc-conference.org/publications/preprint/pp38/open#page=11).
There is now an [independent calculation](../exact-parts/start-symmetry.md#the-three-part-case)
here. It finds all 90,816 sets of starts fixed by a specified double
3-cycle. They require at least 16 round blocks, even when the calls
can break the symmetry. For the impossibility of a peal alone,
[a short test](../../pdf/three-parts.pdf) uses the part end and just two
forced blocks. The [checkers](../../lean/three/README.md) include a
proof in Lean of the reduction from an arbitrary exact repeat to
the finite conditions.

The [near-extent calculation](../exact-parts/near-parts.md)
also rules out exact parts for every true round length from 5,000
to 5,038 changes.

If the 5,040 is divided into two separate round blocks, their only
possible common numbers of parts above one are [two and five](../round-blocks/two-periods.md).
The [row-set argument](../round-blocks/suffix-symmetry.md) shows why the five-part
answers cannot use two different groups of part ends.

There is also a [hand proof for near repetitions](../repetition/almost-parts.md).
Even changing two individual calls in a five- or seven-part plan cannot
give a peal. A single alteration is impossible for any proper period.
The [three-part case](../repetition/three-intervals.md) requires at least three
alterations. See also [three altered calls in five or seven parts](../repetition/three-alterations.md)
and [two disagreements between the halves](../repetition/two-departures.md).
The [five-bell calculation](../repetition/five-bells.md) excludes the last possibility
for two halves. Thus **every** proper repeating plan needs at least
three alterations. The [four-part result](../repetition/four-parts.md) gives an
independent exclusion for four copies.

The [long interval test](../repetition/long-repeat.md) also bounds the number of
consecutive calls which can agree between halves, without limiting
the number of disagreements elsewhere. For the comparison with
the calling in reverse, see [reflections](../repetition/call-reflections.md) and
[long reversed passages](../repetition/reverse-runs.md).

There are two further results below.

* There is a short algebraic reason why **no mod-3 counter of the form used
  in the post** can deal with the remaining three-part case.
* For the [60 supplied kinds of round blocks](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/weak-solutions.md),
  all the listed best block counts are exact minima under the specified moves.
  This includes the five previously given as trial values.

Neither conclusion rules out a bobs-only extent with an irregular plan or no
part structure. The census and the argument about exact parts are independent.

## The common idea

Start the cycle at a six boundary and relabel so the starting row is even.
A six uses the changes `3.1.3.1.3` followed by `7` (plain) or `5` (bob).
The three even rows of a six have the same ordered last four bells, with
the front three rotating. These three choices of entry give the same set of
six rows. Thus an extent visits each of the $7·6·5·4=840$ suffixes once.
See [Knuth, pp. 2–3](https://cs.stanford.edu/~knuth/papers/erin-bobs.pdf#page=2).

| Starting row | Next start after a plain | Next start after a bob |
| --- | --- | --- |
| Erin or slow Stedman `abcdefg` | `caebgdf` | `caebdfg` |
| Quick Stedman `abcdefg` | `abecgdf` | `abecdfg` |

In an exact $n$-part the same word of calls repeats, and a relabelling $g$
takes each part to the next. Its order must be $n$, since an earlier return
repeats a row. Six boundaries align because the changes making fifths or
sevenths occur exactly every sixth change. Grouping the parts in batches of
$n/p$ gives an exact $p$-part for any prime $p$ dividing $n$. Only 2, 3, 5
and 7 need checking.

Seek a counter $F$ on starting rows with $F(gr)=F(r)+1$ modulo $p$.
Require its change to depend only on the six, regardless of entry and call.
Then the change is constant on each orbit of sixes. In an exact $p$-part
each orbit has size $p$ and the first part visits one representative of
each. The sum of those changes must be 1.

### Two parts

The part end is even, since each six contains six odd changes. An even
involution on seven bells interchanges two pairs. It fixes only three bells,
so it cannot fix a suffix of four. Choose one interchanged pair $x,y$.

Here is a shorter derivation of the [post's comparison table](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/two-part.md).
Use the order $3<1<2<4<5<6<7$ with just the comparison of 5 and 7
reversed. Take $F=1$ when $x$ beats $y$ and 0 otherwise.

1. The plain differs from the bob by rotating places 5, 6, 7 at the next
   start. That rotation preserves all comparisons, since the last three
   form a directed triangle.
2. A bob advances along $3\to1\to2\to4\to5\to3$ and fixes 6 and 7.
   In the unmodified order only comparisons between 5 and one of 3, 1, 2, 4
   change. The reversed comparison adds just two cases, the pair $\{5,7\}$
   and its preimage $\{4,7\}$.

There are $2·5·4·3=120$ suffixes for the pair in front and fifths,
and $2·5·4=40$ each for $\{4,5\}$, $\{5,7\}$ and $\{4,7\}$.
Hence 240 flips in the extent and 120 in the first part. But the relabelling
swaps $x$ and $y$, demanding an odd number. This also rules out every even
number of exact parts.

For a symmetric set of round blocks, two blocks exchanged by $g$ contribute
an even number of flip orbits, since a complete block returns the counter to
its starting value. A block fixed by $g$ is rotated by half its length and
contributes an odd number. The total is 120, so an even number of blocks are
fixed. The rest come in pairs. This explains why a cycle in the reduced
two-part graph must lift to two separate blocks.

### Five and seven parts

Use the [post's average](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/exact-parts.md).
Label the moving bells modulo $p$ so $g$ adds one. Average the labels of
the moving bells in the first four places. There are between two and four,
so division works in either field. In all four transitions in the table,
$d$ leaves the first four and $e$ joins them.

There is a simple cancellation directly on suffixes. Pair `defg` with
`edfg`. They have the same front set, and the two averages are interchanged.
This pairing commutes with $g$ and hence pairs whole orbits with opposite
increments. A self-paired orbit would have increment zero. The sum is zero,
contradicting the required one. This applies to Stedman too.

| Order | Sixes in a part | Orbit counts for increments 0, 1, … |
| --- | ---: | --- |
| 5 | 168 | 24, 36, 36, 36, 36 |
| 7 | 120 | 0, 20, 20, 20, 20, 20, 20 |

## Why the counter argument stops at three

A [full classification](../exact-parts/additive-counters.md) gives all 91 parameters
of the counters in the email over any additive abelian group. Below
is the shorter argument for this particular obstruction. If the
increment may depend on the call there are 231 parameters and a
[four-count test](../exact-parts/additive-counters.md#a-four-count-test-for-three-parts)
for total shift. A [noncommutative extension](../exact-parts/group-counters.md)
shows that even an order-sensitive counter in any nilpotent or
metabelian group cannot detect a fixed shift if it must ignore the call.

A single 3-cycle fixes all 24 suffixes formed from the other four bells,
which would force repeated sixes. That leaves $g=(123)(456)$ up to
relabelling. The first four might be $\{1,2,3,7\}$, so a counter depending
only on that set cannot advance. The following argument allows **any**
function of the starting row with values modulo 3.

Equal increments after a plain and a bob imply equal values on their
successors. Since the bob is a bijection on even rows and the successors
differ by rotating the last three, the counter is a function $F(abcd)$ of
the ordered first four. Equal increments for entries `abcdefg` and
`bcadefg` give

$$
 F(abcd)-F(bcad) = F(caeb)-F(abec) = U(a,b,c).
$$

The common value depends only on $a,b,c$. For any two choices of $d$,
choose an $e$ outside both and the front three. The remaining two bells
can always be ordered to obtain an even row.

Now go round this square, using the two expressions for $U$ alternately.

$$
 abcd \longrightarrow bcad \longrightarrow cdab
      \longrightarrow dacb \longrightarrow abcd.
$$

The differences telescope, giving

$$
 U(a,b,c)+U(c,d,b)+U(c,d,a)+U(a,b,d)=0.
$$

Swap $a,b$ and subtract. For fixed $a,b$, write $H(c)=U(a,b,c)-U(b,a,c)$.
Then $H(c)+H(d)=0$ for every distinct $c,d$ outside the pair. Taking three
different arguments forces $2H(c)=0$, hence $H(c)=0$ modulo 3.

But $g$ takes `1237` to `2317`, so $U(1,2,3)=-1$. Its inverse takes
`2137` to `1327`, so $U(2,1,3)=+1$. This contradicts $H(3)=0$.

This excludes the proposed counter. A [counter with a correction](../exact-parts/three-shift.md)
recovers the shift from just 16 joint counts. Even known odd covers
can have nonzero shift, so that test alone is insufficient. It leaves
open other ways to prove
the three-part result by hand. As a cross-check, elimination over the
field of three elements gives 91 free parameters for the per-six
increment condition, and an inconsistent system once the shift is imposed.

## The census and the five trial values

The input is [one representative per kind](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
For each representative, the checker rings all 5,040 rows and verifies
the permutation of the 840 sixes. Its cycles are the separate round blocks.
For example, the supplied kind 6 has blocks of 32 and 808 sixes (192 and
4,848 changes). The [full two-block calculation](two-blocks.md) also
gives 30 and 810, or two blocks of 420 using the same word. In an exact
two-part the first 420 sixes would run straight into the relabelled
second 420, closing only at the end.

The smallest minima are 2, 4, 14 and 16, for kinds 6, 21, 22 and 18
respectively. All other listed kinds need at least 20 blocks. The following
are the five counts that the author reported as best found by trial.

| Kind | Binary choices initially | Fixed blocks after reduction | Independent pieces, written as count × (switches, minimum blocks) | Exact minimum |
| ---: | ---: | ---: | --- | ---: |
| 2 | 90 | 20 | 10 × (3, 3) | **50** |
| 20 | 72 | 21 | 4 × (3, 3) and 3 × (6, 1) | **36** |
| 23 | 48 | 12 | 2 × (12, 4) | **20** |
| 24 | 48 | 12 | 2 × (12, 4) | **20** |
| 29 | 66 | 12 | 4 × (3, 3) and 1 × (18, 4) | **28** |

### Which moves are included?

A joint groups the three possible source rows with the same ordered
first four bells in their successors. Its three possible targets have
those first four bells. The two calls give each source two targets.
With starts chosen, the selected sources must match the selected targets
bijectively. The checker tries all the local matchings. A complete joint
has two choices, all plain or all bob, giving a Q-set switch.

An exchange is the four-six move in the [author's definition](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/weak-solutions.md).
The test uses all 1,260 relabellings of this move in both directions.
The result concerns that precise rule, regardless of other uses of the
term “twin-bob linkage”.

* For every representative, the initially legal exchanges affect disjoint
  joints, each uniquely matched before and after. The available Q-sets are
  separate. Hence any combination of switches works.
* To exclude a newly enabled exchange, take any other move whose four inputs
  could occur. Enumerate all settings of switches touching any joint affected
  by that move. These are the only switches that can change its inputs or
  affect its legality. None of these tests enables an additional move.
  Induction now covers arbitrary sequences of moves.
* Relabelling and reversal preserve the move system. Reversal takes the last
  row of each six as its new start and interchanges bells 1 and 2 to restore
  even parity. The checker verifies this transformation on moves and calls.
  Therefore these operations preserve the minimum.
* The union of all reachable starting rows is invariant under switches.
  The 60 unions are distinct even after relabelling and reversal. Any
  relabelling that fixes a setting preserves its union. For each union the
  checker constructs a setting realizing its whole group of even relabellings
  by choosing exchanges in orbits and taking the complete Q-sets plain.
  Exactly 36 of the 60 have group order at least five.

A [separate direct enumeration](../exact-parts/start-symmetry.md) confirms completeness
at three or more part ends. The 36 kinds at five or more part ends give
105,371 covers up to relabelling and reversal when the calls are retained.
At four or more there are 38 kinds and 3,054,593 such covers.
At three or more there are 46 kinds and 278,686,384 such covers.

### Why some switches can be fixed

Regard each switch as choosing one of two ways to connect a fixed set
of inputs to a fixed set of outputs. The affected sources are disjoint
between switches. Follow all forced paths, setting aside any closed blocks.

A region of switches now has some internal cycles and a bijection $P$
from its open entrances to its exits. Suppose one setting has $a$ internal
cycles and another has $b$ and bijection $Q$. Keep everything outside the
region fixed. The number of external cycles can change by at most

$$
 d(P,Q)=m-\#\text{cycles}(QP^{-1}),
$$

where $m$ is the number of exits. Indeed, this many transpositions suffice
to change $P$ to $Q$, and each can join two cycles or split one in two.
Thus if $b-a\ge d(P,Q)$, setting $Q$ cannot improve on setting $P$ for
**any** completion. Ties can be discarded when looking for a minimum.

For example, in kind 2 each of the 60 Q-set switches would create one
internal cycle while exchanging just two exits. The best it can do is
break even. Fixing all 60 leaves 20 closed blocks and ten independent
three-switch pieces. All eight settings of each piece give three blocks.
So even with the original $2^{90}$ choices the answer is $20+10·3=50$.

After this reduction, direct enumeration of the five rows of the table
takes 278,864 component settings in total. Independent pieces contribute
additively, so there is no need to multiply their search spaces together.

### Checking all 60 minima

A second computation joins regions in pairs. For each resulting entrance
to exit map, keep the least internal cycle count, then apply the same
transposition bound. This is exact because outside choices can only see
the open paths and the number of cycles already closed. The order of
joins affects the time required.

For each remaining component the checker verifies that each switch changes
the successor permutation by an even permutation. The number of cycles
therefore has fixed parity. Given a setting with $k$ cycles, an improvement
must have at most $k-2$. A partial choice already exceeding that budget
can be dropped. Each open path still needs to belong to a cycle, so when
any path remains at least one more cycle is required. The representatives
supply matching upper bounds for every minimum.

## Reproduce

Use Python 3.10 or later with assertions enabled. Both scripts use only the
standard library. The census command uses a temporary copy of the public
input pinned to the revision checked.

```sh
python3 -B python/check_parts.py
data=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/ai-named-claude/bells/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt -o "$data"
python3 -B python/check_kinds.py "$data" --enumerate-five
```

The input's Git blob ID is `be08b5905b4a596037699df229fe12dcbb3712ff`.
The second script prints a row per kind and checks the answers against the
block counts in the data. Omitting `--enumerate-five` skips just the extra
direct enumeration of the five trial values.
