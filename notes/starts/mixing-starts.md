# Taking starts from two different families

Can we make a peal by combining two examples? Even allowing all the
alternative starts from **two entire families** at once, we get no
new pattern of counts. The [corresponding test for 5,002](../5002/design-pairs.md) allows
all pairs of these 60 families in every labelling, together with
all 184 possible lists of omissions.

## What is a family?

After a relabelling put every six start in even parity. At the
ordered suffix `defg` there are three possible starts, related by
rotating the front three bells. A family supplies a list of one or
two allowed starts at each suffix. These lists are called $U$ in
[the count of two-block covers](../overview/two-blocks.md).

Each of the [60 examples](../block-parity/local-sign.md#reproduce) specifies 840
starts and several exchanges, each replacing four of them. Take the
union of the original starts and all the replacements. Allow any
member of this union at each of the 840 suffixes, even if it would
represent a **partial** exchange. The following observation makes
that relaxation exact for balanced choices.

* Each exchange affects eight joints. Its two sides touch the same
  joints and no two exchanges of a family share an affected joint.
* For each exchange try all 16 settings of its four switches. For
  balance to be preserved, the change in the number of sources must
  equal the change in the number of targets at each joint. Only the
  two complete settings survive. Both changes are zero on both sides.
  The checker verifies this for all 1,026 exchanges.

Thus selecting solely within one family cannot change the counts.
The [census verification](../overview/two-blocks.md) proves that these 60 families
and their images include **every** start set with one of the 34
known count patterns. It also checks that the unions are inequivalent.

## Two families in a 5,040

**Result.** Give each of the two families an arbitrary labelling and
allow reversal with odd relabelling. At each suffix take a start from
either list, switching freely between families. Allow any set of
plains and bobs matching the resulting starts. Every cover obtainable
this way has one of the 34 known integer count patterns. By the
[fixed-count result](../block-parity/local-sign.md#what-the-census-check-establishes)
none gives a peal. The resulting counts may be tested against the
whole list of 34, regardless of which two families supplied the starts.

There are 75,636 labelled families. Including repeats, the number of
unordered pairs is $75{,}636\cdot75{,}637/2=2{,}860{,}440{,}066$.
Use one order of the two kind numbers $i\le j$. Fix $U_i$ and try
$g U_j$ for $g$ in the group of 5,040 actions. On a six start the
action of an odd element includes `abcdefg` to `acbedgf`, reading
the six backwards. If $a$ fixes $U_i$ and $b$ fixes $U_j$, the
alignments $g$ and $agb$ are equivalent, by applying $a$ to the
whole problem. The checker marks all such elements for each alignment.
When $i=j$ this may include redundant tests of a pair in reverse order.

At each suffix keep one of three choices. At each joint keep a list
of the 17 possible pairs of subsets of sources and targets admitting
a matching. The 17 comprise the empty choice, six legal singletons,
nine doubles and the full joint. Require each start indicator to
agree at its suffix and both incident joints. Propagate every forced
bit, rejecting a branch if a list empties.

Stop if all counts are fixed and appear in the 8,301 labelled count
patterns, or if every surviving option belongs to a single one of the
two families. Otherwise branch on a remaining suffix. Where helpful
try a single choice and remove it if propagation already gives a
contradiction. The score for deciding which suffix to try first
plays no part in the deductions.

| Calculation | Number |
| --- | ---: |
| Pairs of kind numbers including repeats | 1,830 |
| Alignments after using the stabilizers | 598,275 |
| Search nodes including roots | 6,895,105 |
| Additional trials of a single choice | 18,317,420 |
| Unresolved cases | 0 |

A second computation using a different order of alignments took
6,892,509 nodes and 18,259,108 single trials. The numbers of
alignments agree separately for all 1,830 pairs.

## Extra starts in a 5,002

In the [393-bob calculation](../overview/weeks-5002.md#precisely-what-is-minimal),
the whole sixes use 869 possible starts on 833 suffixes. These are
exactly the union from Weeks's calling and the printed 393-bob one.
Keep the same 38 omitted rows and the position of the short group.
Permit **also** the starts in any one of the 75,636 labelled families
above, at all 833 positions. No assumption about joint counts is
made. Every true **single** round block in these lists still uses
only the original 869 choices. Thus 393 remains the minimum under
this relaxation.

Read the short group first, beginning with `3.1.3`. Its incoming
indicator is the one at `1234567`. Its outgoing indicator for the
plain or bob is the one that an ordinary six starting at `3124567`
would have. Prescribe both directly and leave out the six omitted
suffixes altogether. The usual 17 possibilities at a joint still
apply.

In each trial, use the ordinary propagation above. In addition,
form the directed graph on the 834 suffixes by giving each joint
**every** arc it can still supply in any matching on its list.
A single round block must visit every vertex from the short group
and get back to it, so check reachability both ways. If forcing an
extra start survives these tests, try further single choices and
remove every one giving a contradiction. These deductions suffice
to exclude every extra start. Across the 75,636 alignments only
580 forced trials of an extra start and 25 further single trials
were required after propagation.

The test does not assert that every possible 5,002 is covered by these
lists, or that the starting rows of a new 5,040 must be obtainable
from two known families.

## Reproduce

Use the [pinned input](../block-parity/local-sign.md#reproduce), Python 3.10 or later
and a C++20 compiler with assertions enabled. The [printed callings](../../callings/README.md#round-5002s)
supply the short-block data. For parallel runs the
last two arguments `--first i --last j` restrict the second kind
number to the specified inclusive interval.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/mix_starts.cpp -o /tmp/erin-mix
python3 -B python/mix_starts.py "$data" /tmp/erin-mix --short
python3 -B python/mix_starts.py "$data" /tmp/erin-mix
~~~

The [Python code](../../python/mix_starts.py) checks the exchanges and prepares
the data. The [C++ code](../../cpp/mix_starts.cpp) constructs the group action
and carries out the searches using [the joint lists](../../cpp/singleton_joints.hpp).
A run reports the two family numbers, their stabilizer orders, the
number of alignments, search nodes and further single trials.
