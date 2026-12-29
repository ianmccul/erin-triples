# What if two covers agree on some of their odd counts?

Pick **any two** of the 8,301 labelled count vectors in the
[known patterns](../block-parity/local-sign.md#what-the-census-check-establishes).
At each joint on which the two counts have the same parity, require
that parity. Everywhere else allow anything. For example, agreement
between zero and two allows either zero or two. Agreement between
one and three allows either one or three.

**Result by enumeration.** Every bobs-only Erin cover obeying these
restrictions has one of the known 34 patterns of **integer** counts.
Hence none is a single round block. The starts and the calls need
have no symmetry. All starts are allowed, including starts outside
both examples. The [test on mixtures of starts](mixing-starts.md)
imposes a different condition.

Equivalently, let $S$ be the set of joint parities of a hypothetical
peal. For every two known vectors $A,B$ there must be a joint at
which **both** of them differ from $S$. The 8,301 sets of discrepancies
with $S$ must intersect pairwise. No proof that this is impossible
is implied by the calculation.

## Counting the cases

Use the 5,040 [actions on joint names](parity-symmetry.md).
Take one representative $a$ of each of the 34 types of first
example. Among images of the second type take one representative $b$
per orbit under the stabilizer of $a$. Use only pairs of types in
increasing order, including equal types. Weight each result by the
orbit size of $a$ times the orbit size of $b$ under that stabilizer.
Double the weight for distinct types. This gives **9,959 cases**
covering all $8{,}301^2=68{,}906{,}601$ ordered pairs.

Write $\nu(a)$ for the vector of odd counts. The parities to test
are of the form $\nu(a)+w$, where $w$ is supported on the differences
between $\nu(a)$ and $\nu(b)$. For each front cube, at each corner
the three counts sum to three, and for each colour its total on the
incoming corners equals its total on the outgoing corners. Impose
the homogeneous versions of these equations on $w$ modulo two.

For **9,958 cases** the dimension is at most 25. Run the
[integer search](joint-parity.md#testing-a-complete-vector-of-parities)
on every parity vector. It assigns the three front rotations to
each cube's twelve edges, requiring matching counts and legal
singleton pairs at each joint. A known parity vector also needs
this test. Its branch can be excluded as known only once all 840
integer counts are forced to match the reference.

These cases took 117,740,436 tests with 604,003,296 search nodes.
They contain 20,001 occurrences of reference vectors, counted with
repetition across cases. No other vector survived.

## Why the large case splits

For one alignment of kinds 28 and 32, representing 210 ordered
pairs **in that order**, the dimension is 41. Here the 240 joint
names $q$ with the treble in third or fourth place are all odd.
Each has count **one**. Indeed when $q=abcd$ its two front triples
are $abd$ and $abc$ up to cyclic rotation. At the end where the
treble is absent from the front, all three counts at that corner
have the treble in the specified place. Three odd counts adding
to three must all be one.

Split the 70 cubes into the 30 with the treble in front and the
40 without. The 240 names just described are precisely the joints
between the two sides. Temporarily omit their matching conditions,
retaining count one. The remaining 240 and 360 joints, respectively,
lie wholly on one side. The space of changes splits into two parts.

| Treble in front | Dimension | Vectors | Search nodes | Surviving parities |
| --- | ---: | ---: | ---: | ---: |
| Yes | 15 | 32,768 | 111,260 | 317 |
| No | 26 | 67,108,864 | 1,324,535,350 | 13 |

Restore all the matching conditions. Test each of the $317\cdot13
=4{,}121$ combinations by the full integer search, starting afresh
so no choice of the earlier fillings is assumed. This takes 58,335
nodes. Only four integer vectors work, the two initial ones and
two images of kind 27. This completes the last case.

## A restriction on every cover

**At most one bell can have an odd count at every joint where
it is in third or fourth place in the joint name.** Equivalently,
at least six different bells must occur in the last two places
of names with even counts. This result needs no input from the
known examples. Combined with the [gap at one bell](../six-ends/bell-gap.md)
it gives at least 90 even joint counts in every cover. Using the
[full classification at zero](../six-ends/bell-section.md) raises this to 106.

Suppose both 1 and 2 had the property. Retain just the 50 front
cubes containing at least one of those bells. Each joint leading
outside has count one by the corner argument. Inside, the only
possible changes from the all-ones parity vector are on names
with a 1 or 2 in the first two places and neither in the last two.
These names touch only retained cubes. Setting the changes to zero
outside therefore preserves all homogeneous equations for an actual
solution. Their space on the retained joints has dimension eight.
Testing all 256 possibilities on those 50 cubes takes 688,962 nodes
and leaves none. The 20 other cubes and the legality of the
crossing pairs were not needed.

With just one specified bell, the 15-dimensional space in the first
line of the table is already the **whole** space on its 30 cubes
under this condition. Thus the same 317 possibilities bound this part
of any such cover. Under the 720 actions fixing that bell they form
seven orbits. The counts of even joints here refer to the 240 joints
having that bell in first or second place.

| Even joints | 0 | 48 | 96 | 96 | 144 | 192 | 240 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Orbit size | 1 | 30 | 15 | 120 | 120 | 30 | 1 |

## Reproduce

Use [mix_parities.py](../../python/mix_parities.py), [parity_search.cpp](../../cpp/parity_search.cpp)
and Python 3.10 or later with assertions enabled. The first test is
short and self-contained. For the others use the [pinned
examples](../block-parity/local-sign.md#reproduce). The last large search is the
26-bit side. Keep all logs until the join has completed.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/parity_search.cpp -o /tmp/erin-mix
python3 -B python/mix_parities.py --two-bells /tmp/erin-mix
work=$(mktemp -d)
p="$work/mix"
python3 -B python/mix_parities.py "$data" "$p" --parts 2
for i in 0 1
do
    /tmp/erin-mix --affine < "$p-$i.dat" > "$p-$i.log"
done
python3 -B python/mix_parities.py "$data" "$p" --verify "$p-0.log" "$p-1.log"
for i in 0 1
do
    /tmp/erin-mix --split < "$p-side$i.dat" > "$p-side$i.log"
done
python3 -B python/mix_parities.py "$data" "$p" --join /tmp/erin-mix "$p-side0.log" "$p-side1.log"
~~~
