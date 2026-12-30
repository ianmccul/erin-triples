# How much symmetry could a different 5,002 have?

The [two-family search](../5002/design-pairs.md) starts with examples of
5,040. Here is a separate restriction on a 5,002 **whatever its
origin**.

**If two different nonidentity changes of bell names preserve the
starts of the ordinary sixes wherever both sixes occur, a single
round block has Weeks's design or its reverse.** We include changes
of name that require reading backwards. Even one symmetry suffices
if it has order greater than two.

This does not require the actual calls to respect either symmetry.
Nor does it require the missing sixes to be carried into one another.
The comparison is only made where a whole six on each side is
present. No test is made at the short group.

| Calling | Just renaming | Renaming with reversal |
| --- | ---: | ---: |
| [Weeks, 468 bobs](https://complib.org/composition/124721) | 9 | 10 |
| [Printed 393](../../callings/5002-393.txt) | 1 | 0 |
| 417 in [the sample](../../callings/5002-openings.txt) | 1 | 2 |
| 423 in the same sample | 0 | 0 |

For example, in the printed 393 exchange bells 1 and 3, and bells
2 and 6. Whenever the resulting six is an ordinary one in the
composition, its start is the image of the start you used.
The counts in the table exclude the identity. Having at most one
such symmetry leaves room both for the known examples and for a
possible new design.

## What is being compared?

Use the [short group at rounds](near-extent.md). Count each
ordinary six in the direction `3.1.3.1.3` then plain or bob. This
puts the 834 rows being compared at the positions just before
calling positions in the usual printed calling, traversed in reverse order.
The label of the six at `abcdefg` is `defg`. There are three possible
even starts at every label. Set aside the six omitted labels and
`4567`. Call these seven the holes.

For an even permutation $g$ of the bells, apply $g$ to the row.
For an odd one, first change `abcdefg` to `acbedgf`, the other end
of the ordinary six, and then apply $g$. Write $T$ for the resulting
map. It permutes both the 2,520 possible starts and the 840 labels.

Let $S$ be the set of 833 actual ordinary starts. The test is

$$
 r\in S,\quad \text{label of }Tr\text{ outside the holes}
     \quad\Longrightarrow\quad Tr\in S .
$$

With holes, the transformations passing the test need not be assumed
to form a group. In particular **we do not infer a third symmetry by
multiplying two of them** at this stage.

## A small test using the ends of paths

Let $e_q$ be a unit vector indexed by a joint name $q$ of four
bells. Give an ordinary start and the short group the respective
values

$$
 w(abcdefg)=e_{abcd}-e_{caeb},\qquad C=e_{1234}-e_{2351}.
$$

These record entry minus departure. Whatever the calling, every
joint is balanced, so $\sum_{r\in S} w(r)=-C$. For an even change of
names $T$ permutes the coordinates by $g$. For an odd one it sends
$e_{abcd}$ to $-e_{g(badc)}$, exchanging the two sides of each
joint. In both cases $w(Tr)=Tw(r)$.

Follow $T$ on labels. A cycle with no hole requires some start that
comes back to itself at the end of the cycle. Its contribution to
the difference of the two balance sums is zero.

Cut the other cycles at the holes. Each nonempty path begins with
some row $r$ at the label immediately after a hole. The one choice
of $r$ determines the whole path. Call the image of its last row
$z$. That is a row at the next hole. Cancelling all the internal rows
in the difference of the two sums gives the necessary equality

$$
           \sum_{\text{paths}}(w(r)-w(z))=TC-C .
$$

There are at most seven paths, so at most $3^7=2,187$ trials per
case. A weighted sum of this equation modulo $2^{64}$ rejects most
trials. Every survivor is checked again in all 840 coordinates over
the integers. The choice of weights cannot exclude a solution.

There are 184 lists of omissions. Reversing and renaming to start
at rounds interchanges them in 92 pairs. It conjugates any symmetry
to one of the same order, so use one direction per pair. With 5,039
nonidentity operations this gives 463,588 cases. The test on cycles
leaves 360,548. Balance leaves **14,143**, each with a unique
choice on the paths.

## Putting back the seven sixes

Ask whether the seven holes admit a choice $A$ of seven starts
with $\sum_{r\in A} w(r)=C$. The [direct test](../5002/near-completion.md#at-5002)
tries all $3^7$ possibilities. Only four lists up to reversal
allow this, each in just one way.

In **every** surviving case with such a choice, $T$ permutes the
union of $A$ and the rows on the paths. Check this directly on
the short list of rows determined so far. Every unbroken cycle is
invariant already. Thus $S\cup A$ is a balanced full selection
with an actual symmetry of the starts.

One point still needs attention. A balanced choice is legal except
possibly at a joint of size one whose sole step is the forbidden
$abcdefg\to caebfgd$. In the direction used by the checker the
seven include `3124567`, which supplies precisely the old departure
of the short group. Only the arrival at `1234` has been changed.
At any other joint a newly forbidden singleton must have *both*
ends among the seven. List these possible faults, including `1234`
as a precaution. A symmetry of the full selection must take a
forbidden singleton into a forbidden singleton. Delete any name
from this short list whose image leaves the list, and repeat.
An empty list proves legality.

| Operation | Legal addition guaranteed | Possible fault remains | No balanced addition |
| --- | ---: | ---: | ---: |
| One transposition with reversal | 84 | 0 | 0 |
| Two transpositions | 412 | 0 | 0 |
| Three transpositions with reversal | 327 | 37 | 43 |
| Order 3 | 1,096 | 0 | 0 |
| Order 4 | 3,212 | 0 | 0 |
| Order 5 | 1,856 | 0 | 8 |
| Order 6 | 2,744 | 0 | 0 |
| Order 7 | 2,556 | 0 | 0 |
| Order 10 | 1,768 | 0 | 0 |

The entries count surviving boundary conditions. They need not
give complete blocks.

## The exceptional cases

For each of the eight order-five cases with no addition, identify
all the start indicators required equal by $T$ on the ordinary
labels. Set an indicator to zero if its class contains two different
starts at one label. Require the boundary choices, one start per
ordinary label, and a legal matching at each joint. The short group
occupies the entry at `1234567` and the departure at `3124567`.
This is exactly the [17-choice test](../5002/prefix-rows.md#reducing-the-choices).
Exhausting these smaller problems gives **no solutions**, even
allowing separate round blocks.

If no addition exists, the only cases now left concern the
43 reflections in the table. Compare every pair with the same list
of omissions. There are 36 pairs. Require the equalities for both
reflections, using the same test. All 36 give contradictions by
propagating forced choices alone, without any branching.

## Finishing the argument

For an operation of order at least three, the full selection is
therefore legal, with a group of at least three symmetries. If
there are two distinct involutions, the preceding check gives the
same unique addition for both. Their product acts on the **full**
selection. If legality is still in doubt, both are reflections
with three transpositions. Their product is a nonidentity even
renaming. It too passes the original partial test, since the full
selection agrees with the short one at every ordinary label.
The table gives a legal addition for every surviving even renaming
on these four lists. By uniqueness it is this very same addition.

Now apply the [classification for full selections with at least
three symmetries](../exact-parts/start-symmetry.md#direct-counts). Every such
selection belongs to a known full family, including all the possible
exchanges of starts. We have kept all 833 ordinary starts. The
[short calculation with starts from a full family](near-families.md)
then gives just Weeks's counts and omissions, up to reversal, for
a **single** round 5,002. This finishes the proof.

## Checking the numbers

Use Python 3.10 or later and C++20 with assertions enabled. These
calculations of the paths and exceptions require no catalogue of
full covers. The two results used in the last paragraph have their
own, longer, reproduction instructions.

~~~sh
d=$(mktemp -d)
g++ -O3 -std=c++20 cpp/short_symmetry.cpp -o "$d/paths"
g++ -O3 -std=c++20 -DERIN_ALL_SUFFIXES cpp/start_symmetry.cpp -o "$d/solve"
python3 -B python/short_symmetry.py "$d/paths" "$d/solve"
~~~

The path records in order have SHA-256
`e4b8ed02304a6184a9f127c12cab65528fa1833bfdc8bab7f405246330ebfc72`.

[Path test](../../cpp/short_symmetry.cpp) · [Verification](../../python/short_symmetry.py) ·
[Branching solver](../../cpp/start_symmetry.cpp)
