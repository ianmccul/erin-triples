# Can a long touch have exact parts?

**No true round length from 5,000 to 5,040 changes is possible in
exact parts in bobs-only Erin Triples.** The two longer challenges
below the extent are 5,004 and 5,010. Even symmetry just of the starts
of the sixes forces at least **24 separate blocks at 5,004** and
**25 at 5,010**. Both bounds are sharp.

The [classification by length](../other-designs/near-extent.md) rules out the other
lengths strictly between 5,002 and 5,040. The [full extent](../overview/exact-parts.md)
has its own proof. In all three cases a single round block with
**asymmetric** starts remains an open question.

Here an exact part repeats the same sequence of changes, with a
permutation of the bells taking each part to the next. Part ends
include the identity. This is the sense used in the
[5,040 question](../overview/exact-parts.md).

## The missing sixes limit the part ends

In Erin, fifths or sevenths is made once every six changes. Any
repeat must preserve those positions. If the touch cuts a six short
when it comes round there is exactly one shorter gap in cyclic order,
which precludes repetition. This takes care of 5,000 and 5,002.
In all other cases a period preserves six boundaries. The part end
acts on the starts by an even relabelling since each six is even.
A nontrivial relabelling preserving the starts must also preserve
the list of missing suffixes.

Use the [classification of omitted sixes](../other-designs/near-extent.md). At 5,010
there are four possible lists up to even relabelling. We record
the size of each orbit, the group of even permutations preserving
one list, and the number of symmetric sets of starts **on that
particular list**. The starts must admit a cover. We allow any number
of blocks and arbitrary calls.

| Missing suffixes | Lists | Group | Sets of starts |
| --- | ---: | --- | ---: |
| `1234 2134 5634 6734 7534` | 840 | $C_3$ | 0 |
| `1234 2134 5643 6743 7543` | 840 | $C_3$ | 0 |
| `1234 2534 5634 6734 7134` | 504 | $C_5$ | 145 |
| `1234 2534 5734 6134 7634` | 504 | $C_5$ | 0 |

In fact a permutation preserving the list commutes with the
permutation given by the first two letters of the omitted suffixes.
It must also preserve the order of the last pair on each cycle.
On the first two lists only the three-cycle and its powers survive
among even permutations. These fix 24 suffixes, at least 19 of
which are used. A fixed suffix requires its unique selected start
to be fixed, which is impossible for a nonidentity relabelling.
On the last two lists the only possibilities are powers of the
indicated five-cycle. In each case the group has prime order so
one nonidentity symmetry would imply all of them.

## The five-part calculation

Delete the five missing suffixes and their fifteen possible starts.
Take the remaining suffixes modulo the five-cycle. This leaves
$835/5=167$ choices of one of three starts. A joint, the first four
places of the target, has three possible sources and three possible
targets before deletions. The five-cycle acts freely on the 840 joint
names as well. Impose the [17 possible matches](start-symmetry.md#direct-test-of-a-group)
at each of the 168 representative joints with all deleted variables
fixed at zero. The direct search uses only these constraints.

For the third list there are 145 solutions, with seven different
vectors of joint counts. For the fourth there are none. Each solution
is expanded and tested individually on the full set of joints.

At a joint with three selected sources, called a complete Q-set,
we may choose three plains or three bobs. All other matches are
unique. Erase the steps at every complete Q-set. The circuits that
remain are forced. If anything was erased, at least one additional
block will be needed. Changing the calls on any Q-set multiplies the
successor permutation by a three-cycle, so the parity of the number
of blocks is fixed even if the calls break the symmetry. For these
solutions it is always odd.

| Sets of starts | Complete Q-sets | Forced circuits | Bound for arbitrary calls | Minimum with symmetric calls |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 40 | 23 | 25 | 25 |
| 4 | 40 | 28 | 29 | 31 |
| 2 | 40 | 33 | 35 | 37 |
| 2 | 0 | 27 | 27 | 27 |
| 4 | 0 | 35 | 35 | 35 |
| 2 | 0 | 43 | 43 | 43 |
| 128 | 0 | 73 | 73 | 73 |
| 1 | 0 | 143 | 143 | 143 |

With the calls also symmetric, 40 complete Q-sets give eight
independent choices in the quotient. Of $137+8\cdot 2^8=2,185$
ways to choose starts and calls, 56 attain 25 blocks. This proves
the sharp lower bound and rules out exact parts at 5,010.

The third missing list has another useful feature. From `6751234`
ring five consecutive bobs. This comes back to the same row, using
exactly the five missing suffixes. Thus **any** true round 5,010
with this list, even an asymmetric one, would give a cover of 5,040
in two blocks of 5,010 and 30 changes.

## The three-part calculation at 5,004

The two possible lists up to even relabelling are

~~~text
1247 2357 3167 4572 5673 6471
1274 2375 3176 4527 5637 6417
~~~

Each represents 840 lists. In this labelling both have the same
even stabilizer generated by $(123)(456)$. Thus the only possible
number of exact parts is three, with 278 sixes per part. The
corresponding search has 278 choices and 280 joint tests. Reversal
followed by an odd relabelling pairs some initial assignments. On
six specified suffix orbits there are $3^6=729$ initial choices, of
which 27 are fixed and the rest paired. Retain 378 representatives
with multiplicities one or two.

Splitting these choices at depth five gives 88,840 and 87,547
subproblems. The two searches returned 1,112 and 12,033
representatives. After restoring the multiplicities the first list
has **1,200** sets of starts with **12** different vectors of counts,
the second **21,954** with **39**. For each list these are counts
on the one specified labelling.

| First omission | Total shift | Parity | Sets of starts | With symmetric calls | Least forced | Least in quotient | Least with symmetric calls | Least with any calls |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `1247` | Zero | Odd | 256 | 2,048 | 52 | 23 | 59 | 57 |
| `1247` | Nonzero | Even | 496 | 1,059,840 | 13 | 14 | **36** | **36** |
| `1247` | Nonzero | Odd | 448 | 5,312 | 28 | 17 | 39 | 39 |
| `1274` | Zero | Even | 5,168 | 7,078,656 | 4 | 10 | 26 | 26 |
| `1274` | Nonzero | Even | 14,546 | 1,081,221,312 | 0 | 10 | **24** | **24** |
| `1274` | Nonzero | Odd | 2,240 | 66,528 | 36 | 17 | 43 | 43 |

Here “with symmetric calls” counts pairs consisting of a start
set and a symmetric calling. The rightmost four columns count
blocks, taking each minimum separately. A symmetric calling attains
36 blocks in 19,872 ways on the first list and 24 blocks in 1,536
ways on the second. There are even 1,024 sets of starts on the
second list with **no** circuit forced away from the Q-sets.
All of them still require at least 48 blocks.

To see the role of the shift, contract the forced paths in the
quotient by $g=(123)(456)$. A path ending at the $g^j$ translate of
the next representative has shift $j$. Add the shifts on joining
paths, working modulo three. A closed quotient path of shift zero
lifts to three blocks, and one of either other shift lifts to one.
Track the three numbers of closed paths separately. To allow the
calls to break symmetry, lift the contracted paths and optimize
the three copies of each switch independently as in the
[full calculation](start-symmetry.md#the-three-part-case).

There is also a short independent test of the total shift. Use
either of the [two formulas at 5,040](three-shift.md) and **add one**
modulo three at 5,004. Indeed the clock contribution from a missing
suffix orbit depends only on the suffix. Summing it on the two deleted
orbits gives $-1$ on either list. The [checker](../../python/three_blocks.py)
tests this on the three possible starts of each deleted orbit and
checks both corrected formulas against the shifts of the actual
paths. A three-part round block would require nonzero total shift,
odd parity and just one quotient circuit. Even restricting attention
to the two nonzero odd rows, at least 17 quotient circuits are needed.

## Keeping the counts and changing the starts

An additional test keeps just the omitted suffixes and the integer
joint counts of **some** symmetric start set. Every starting row
and every call may then change. The minima for the three lists
remain exactly the same. We have no proof that symmetric counts
must always admit a symmetric start set.

| First omission | Count vectors | Bound from forced arcs alone | Needing a further check | Minimum blocks |
| --- | ---: | ---: | ---: | ---: |
| `1234` at 5,010 | 7 | 3 | 4 | 25 |
| `1247` at 5,004 | 12 | 7 | 5 | 36 |
| `1274` at 5,004 | 39 | 21 | 18 | 24 |

The [short checker](../../python/near_symmetric.py) reads one [witness](../../data/near-symmetric.txt)
per vector in the [same format as the mixture test](../other-designs/near-mixtures.md#from-counts-to-blocks).
It checks the symmetry and all the joins, then proves the bound anew
without using the specified choice of starts. On lines 4, 7, 10 and
32 the masks 19, 11, 0 and 87 respectively attain the bounds.
Use the low bit first, one bit per orbit of complete Q-sets in order
of the least joint name in each orbit. One means bob.

First close up every circuit forced by the local matching and
suffix rules. If the bound still needs proof, enumerate each
cube's fillings at the given counts with the missing edges removed.
Only singleton joints can forbid a pair of fillings. Prune by
temporarily choosing one filling and propagating all consequences.
Enumerate the remaining choices on each connected group of cubes.
For the 27 cases needing this step, the joints affected by changing
one group's starts are disjoint from those affected by any other
group and from all complete Q-sets. The checker tests this explicitly.

Each group or Q-set now gives a list of independent routings with
the same sources and destinations. Contract arcs common to all choices.
If the alternatives at every group differ by even permutations, round
the budget down to the required parity. Otherwise keep both parities.
Try to come in below the stated minimum by [joining pairs of
regions](../overview/exact-parts.md#why-some-switches-can-be-fixed). Keep the
cheapest internal cost at given ends, discarding an alternative only
when its extra cost cannot be recovered outside. Every open path
must ultimately enter a circuit.

## Reproduction

[near_parts.py](../../python/near_parts.py) constructs all lists, checks their
stabilizers and generates the constrained choices from scratch.
The [solver](../../cpp/start_symmetry.cpp) uses no catalogue of examples.
The Python checker expands every reported answer, verifies the
matches and traces the circuits again. Keep assertions enabled.

~~~sh
python3 -B python/near_extent.py
python3 -B python/near_parts.py
python3 -B python/near_symmetric.py
g++ -O3 -march=native -std=c++20 cpp/start_symmetry.cpp -o /tmp/erin-starts
python3 -B python/near_parts.py /tmp/erin-starts
~~~

The much larger 5,004 calculation can be split into separate branches.
Limiting the number of trials for choosing a branch only changes the
order and amount of search.

~~~sh
g++ -O3 -march=native -std=c++20 -DERIN_PROBES=45 cpp/start_symmetry.cpp -o /tmp/erin-5004
python3 -B python/near_parts.py /tmp/erin-5004 --length 5004 --split 5 --jobs 8
~~~
