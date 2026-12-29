# Symmetry of the chosen six starts

[Why the last join can fail](../../pdf/joining.pdf) gives a five-page
explanation, beginning with two actual blocks.
[Details and checks](../round-blocks/joining.md) · [A sharp bound for reflection](../round-blocks/mirror-blocks.md)

The [25 December message](../overview/exact-parts.md) reported 36 kinds of
covers with five or more part ends. Here is an independent count.
A cover may consist of several round blocks. A part end acts by
relabelling all the blocks at once, and the identity is included.
We count symmetries of the set of starts even when the actual calls
at complete Q-sets break those symmetries.

**Any bobs-only peal must have a completely asymmetric set of
six starts.** Every nonidentity relabelling is excluded, including
the ones coupled with reversal. The calls at the complete Q-sets
may be chosen quite freely. Even the [signed totals around
1,260 rectangles](../cubes/signed-cycles.md) must be completely asymmetric.

Counting **all symmetries including reversal**, the classification is
complete with at least three symmetries. There are **14,529** orbits
of start sets at this threshold. Requiring the calls to respect at
least three symmetries gives **283,069,644** orbits including calls.
One application counts [two reversed blocks of 2,520](../round-blocks/reverse-halves.md)
where a 4-cycle acts with reversal on the whole cover.

With at least three even relabellings preserving the starts, every
cover has a known pattern of joint counts. Up to relabelling and
reversal there are **10,783** such start sets. With at least three
even relabellings preserving the calls as well, there are **46 kinds**
and **278,686,384 choices including calls**. The [minimum-block
calculation](../overview/two-blocks.md#why-the-count-covers-all-34-patterns)
rules out a peal in every one of these patterns. With exactly two
even symmetries the [involution argument](../block-parity/cube-parity.md#a-symmetry-test-without-knowing-the-singleton-choices)
gives an even number of blocks. The [reversal test](#excluding-every-reversal)
completes the exclusion.

The calculations below count with all seven bells labelled unless
we explicitly count orbits. We normalize the six starts to be even.
Even permutations of the labels act directly. For odd permutations
first reverse each six by replacing $abcdefg$ with $acbedgf$, then
relabel. These two sorts of operation give the 5,040 actions of
$S_7$. Only the even ones count as part ends.

## Direct test of a group

Let $H$ be a fixed subgroup. We seek every legal choice of starts
preserved by $H$. No count patterns or example compositions are
used in this step.

1. Partition the 840 ordered suffixes into orbits. At a representative
   suffix try each of its three even starts. Take its orbit under $H$.
   Discard the choice if the orbit supplies two starts at any one
   suffix. Exactly one of the remaining choices must be used.
2. Partition the 840 joints into orbits. A reversal takes a joint
   named $abcd$ to $badc$ before relabelling, interchanging its two
   sides. For each representative joint there are **17** allowed
   local choices. There is one empty choice, six legal singletons,
   nine doubles and one full joint. Identify repeated variables and
   set absent starts to zero. A fixed suffix choice must be respected.
3. Impose all the resulting constraints simultaneously. In a partial
   assignment discard incompatible local choices. An empty list
   excludes the branch. Set any bits on which the entire remaining
   list agrees. Try all available rotations at a suffix. A trial
   giving a contradiction excludes that rotation. A fact common to
   all trials can be imposed without deciding the rotation.
4. When none of these inferences applies, split on every possible
   rotation at one undecided suffix. The score used to select that
   suffix only orders the search. On a complete assignment the
   [local matching criterion](../block-parity/local-sign.md#the-short-proof-of-locality)
   gives a cover. The checker expands each answer and rechecks all
   suffixes and all joints directly.

A further saving comes from the normalizer of $H$. Choose a small
orbit of suffix orbits under this group. Make a list of all assignments
on it, one per normalizer orbit, and retain the number of images as
a weight. There is a bijection between completions of an assignment
and completions of any one of its images. Thus a completion contributes
its weight to the labelled answer, even if it has more or fewer
symmetries than the initial assignment.

## Direct counts

Numbers in the first column are the [subgroup class numbers](../../python/parity_groups.py).
Each line is for one specified subgroup. Different lines can count
the same setting. The last column is a separate calculation with
the known families. The starts in the preceding column are allowed
to take asymmetric calls. The last column requires the calls to
respect $H$ as well.

| Class | Order | Suffix orbits | Joint count vectors | Start sets | With symmetric calls |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 67 | 8 | 105 | 8 | 80 | 780 |
| 73 | 7 | 120 | 6 | 36 | 50 |
| 75 | 6 | 140 | 13 | 412 | 77,012 |
| 82 | 5 | 168 | 16 | 793 | 527,113 |
| 83 | 4 | 210 | 13 | 1,694 | 106,646 |
| 84 | 4 | 222 | 0 | 0 | 0 |
| 85 | 4 | 216 | 8 | 4,130 | 114,722 |
| 86 | 4 | 210 | 135 | 24,030 | 51,849,414 |
| 87 | 4 | 210 | 61 | 27,160 | 34,681,484 |
| 88 | 4 | 210 | 39 | 11,112 | 419,472 |
| 89 | 4 | 210 | 48 | 9,660 | 1,179,948 |
| 90 | 3 | 280 | 177 | 90,816 | 3,307,812,696 |

A relabelling that moves just three bells fixes a suffix on the other
four and fixes no starting row there. It cannot preserve a start set.
The [subgroup calculation](../../python/start_symmetry.py) checks that every
subgroup of even permutations of order at least three either contains
such a permutation or contains a conjugate of a group in the table.
The enumeration of subgroups is explained in
[the parity proof](../starts/parity-symmetry.md#which-subgroups-have-to-be-tested).

This also covers **every** subgroup of the full symmetry group
of order at least three. The even subgroup has index at most two.
If it has fewer than three elements, the whole group must have
order four with exactly two even elements. These are classes
84, 85, 86 and 88. Class 86 is generated by the 4-cycle $(4567)$
coupled with reversal. The other three are Klein four-groups. There
is no need to assume that more than one of the four actions preserves
the direction of ringing in the first place.

Every resulting integer count vector is one of the 8,301 labelled
vectors in the [fixed-count calculation](../block-parity/local-sign.md#what-the-census-check-establishes).
This comparison is made **after** solving. A second cross-check
counts the known start sets fixed by each group. Their number
agrees with the direct enumeration.

## The three-part case

Take $g=(123)(456)$, class 90. The 76 weighted initial choices
are for the normalizer orbit through suffix `1426`. Splitting at
depth four gives 6,031 subproblems. The search visited 381,346,097
nodes in those subproblems. All 15,228 representative answers
passed the joint checks. With weights this gives 90,816 labelled
selections of starts. No information from a list of examples is
needed to find them or to test their possible calls.

[Why three parts fail](../../pdf/three-parts.pdf) gives a shorter way to rule
out a peal. Read off the total shift from the ordered first four
bells before and after each six. In the 56,676 sets with nonzero
shift, 55,140 already have a forced block of five bobs. In every
remaining set the twelve calls `BBBPPPBBBPBP` are forced three
times in succession and come round in 216. The
[separate checker](../../lean/three/README.md) includes the small catalogue
and instructions to rebuild it. Its search gives 6,120 proofs to check
because it retains every child of a split, including dead ends.
The older 6,031 subproblems above omit some dead ends.

| Total shift in the quotient | Block parity | Start sets | Fewest blocks in quotient | Fewest actual blocks with symmetric calls | Fewest with any calls |
| --- | --- | ---: | ---: | ---: | ---: |
| Zero | Even | 34,140 | 8 | 16 | 16 |
| Nonzero | Even | 56,568 | 10 | 24 | 24 |
| Nonzero | Odd | 108 | 15 | 43 | 43 |

At fixed starts only the complete Q-sets allow a choice of call.
Each change permutes three destinations cyclically and preserves the
parity of the block count. For symmetric calls, [keep the shift
on each path](three-shift.md#how-the-calculation-works). A closed
quotient circuit lifts to three circuits if its shift is zero and
one otherwise. The minima in the two columns need not occur together.

For arbitrary calls, first contract all paths between complete Q-sets.
The [block checker](../../python/three_blocks.py) lifts each remaining arc of
shift $d$ from $i$ to $j$ to the three arcs from $(i,t)$ to
$(j,t+d)$ with the second coordinate taken modulo three. It then
allows **three independent switches** at the three copies of each
complete Q-set and [minimizes the number of cycles](../overview/exact-parts.md#why-some-switches-can-be-fixed).
Any cycles already closed before lifting are counted separately.
The minima in the final column show that allowing the calls to break
the symmetry saves no blocks in any of the three classes.

In particular, a nonzero shift with odd parity leaves just 108 start
sets. Even before optimizing the remaining switches, every one of
these has at least 37 separate circuits already closed away from
the switches.

## Excluding every reversal

**No peal can have a set of six starts that is preserved on reading
backwards and relabelling.** This statement allows the calls to break
that symmetry.

An odd relabelling has even order. The power whose order is two
would also preserve the set of starts. For a double transposition,
or one transposition coupled with reversal, the
[sign argument](../block-parity/cube-parity.md#a-symmetry-test-without-knowing-the-singleton-choices)
forces an even number of blocks. The only remaining involution has
three transpositions and uses reversal.

Take $g=(23)(45)(67)$. The action is $abcdefg\mapsto g(acbedgf)$.
For a fixed suffix $defg$ the two pairs $de,fg$ must be two of
the three transpositions, in either order and either orientation.
This gives $3\cdot2\cdot2^2=24$ fixed suffixes. Each requires a
fixed start. It must have 1 leading, leaving just one legal choice
of the front three by evenness. The other suffixes are in 408 pairs.

The direct search above (class 92) has 432 suffix orbits. The
normalizer gives 22,329 initial assignments to check. The calculation
gives 1,048,705 representatives, or **1,048,710** sets of starts with
their weights. Rechecking every representative against the original
joint rules gives just twelve labelled count vectors.

| Pattern named by its first kind | Labelled sets of starts |
| ---: | ---: |
| 10 | 6 |
| 17 | 262,144 |
| 23 | 786,432 |
| 35 | 128 |

None of these four patterns permits a peal. The separate calculation
below gives the same number of start sets and 1,275,068,550 settings
when the calls also respect this particular reflection.

## Removing overlaps, and counting calls

Inside a family, independent four-six exchanges choose the starts.
For each resulting start set the choices at complete Q-sets are
independent binary choices as well. Let $G$ be the stabilizer of
the union of the permitted starting rows. A symmetry of any setting
preserves that union, by closure under exchanges. The
[accounting by families](../overview/two-blocks.md#why-the-count-covers-all-34-patterns)
proves there is no overlap between different labelled families.

Take $K\le G$. Its action on the exchange positions may interchange
the two choices. If any element fixes a position and reverses its
choices, no setting is fixed by $K$. Otherwise there is one free bit
on each orbit of positions. Indeed a choice at one position determines
all its images. Two ways to reach the same image differ by a
stabilizer element, so they agree. On complete Q-sets relabelling
and reversal preserve the plain and bob alternatives. With $e_K$
exchange orbits and $q_K$ Q-set orbits, the nonzero fixed counts are

$$
            F_{\rm starts}(K)=2^{e_K},\qquad
            F_{\rm calls}(K)=2^{e_K+q_K}.
$$

The [second checker](../../python/symmetric_census.py) computes each orbit count
by averaging the number of fixed positions over the group. For each
of the two functions recover the number with **exact** stabilizer $K$
in decreasing order of subgroup size,

$$
                 E(K)=F(K)-\sum_{K<L\le G}E(L).
$$

Multiply by the $5040/|G|$ labelled copies of the family. To count
orbits, divide the contribution with stabilizer $K$ by $5040/|K|$.
The number of part ends is $|K\cap A_7|$. To check fixed counts for
a specified subgroup instead, sum $F(K)$ over its conjugates with
the same family multiplicity, then divide by the conjugacy class size.

Here are the results from the 60 families. Each row imposes the
threshold separately on the object in that column. Kinds allow all
exchanges and Q-set changes. The other two columns identify only
relabellings and reversal.

| At least this many even symmetries | Kinds | Orbits of starts | Orbits including calls |
| ---: | ---: | ---: | ---: |
| 5 | 36 | 436 | 105,371 |
| 4 | 38 | 3,361 | 3,054,593 |
| 3 | 46 | 10,783 | 278,686,384 |
| 2 | 49 | 796,973 | 17,667,230,575,721 |
| 1 | 60 | 5,686,661,442 | 10,316,563,649,468,119,728,860,950 |

The direct check above proves completeness at thresholds three, four
and five. At the two smaller thresholds this table counts the
reference families only. Including reversal in the threshold adds
precisely the settings with two even symmetries and two reversals.
There are 3,746 additional orbits of starts and 4,383,260 additional
orbits including calls. This gives the totals at the top of the note.
The threshold for each total applies to that object separately.

## Reproduction

Use Python 3.10 or later and a C++20 compiler with assertions enabled.
Set `data` to [the pinned input](../block-parity/local-sign.md#reproduce).
Omit `--compare` for a completely independent count of starts.

~~~sh
g++ -O3 -std=c++20 -march=native cpp/start_symmetry.cpp -o /tmp/erin-starts
python3 -B python/start_symmetry.py --groups
python3 -B python/start_symmetry.py /tmp/erin-starts --cases 67 73 75 82 87 89 --compare "$data"
python3 -B python/start_symmetry.py /tmp/erin-starts --cases 83 84 85 86 88 --split 4 --jobs 4 --compare "$data"
python3 -B python/start_symmetry.py /tmp/erin-starts --cases 90 --split 4 --jobs 4
python3 -B python/start_symmetry.py /tmp/erin-starts --cases 92 --split 1 --jobs 4 --compare "$data"
python3 -B python/symmetric_census.py "$data"
~~~

For parallel work use `--split 2 --jobs 4` or a greater split depth.
The [solver](../../cpp/start_symmetry.cpp) emits the branches reached after that
many decisions, including completed branches reached earlier. Solving
the subproblems from their list of decisions preserves the partition
of all solutions. The implied bits are recomputed.
