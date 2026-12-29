# Two singles with different pairs of bells in thirds

[Ring all 30 blocks](../../callings/2904-different-thirds.txt) ·
[The 840 starts](../../data/starts-3147256.txt) · [Check the rows and the minimum](../../python/different_thirds.py) ·
[Claude’s question](https://github.com/ianmccul/erin-triples/issues/1)

**The two pairs can be disjoint.** Ring the same 1,452 twice from
rounds. Each part ends with a single. Watch the bells in thirds
immediately before and after it.

| Change | Before | After | Bells in thirds |
| ---: | --- | --- | --- |
| 1,452 | `3412765` | `4321765` | 1 and 2 |
| 2,904 | `2143567` | `1234567` | 3 and 4 |

The 6th is in sixths at both singles. Behind, 5 and 7 exchange
places between the two. In front, all four bells change jobs.
The part end `4321765` interchanges 1 and 4, 2 and 3, 5 and 7.
Doing it twice brings us back to rounds.

The [complete calling](../../callings/2904-different-thirds.txt) gives the
following **separate** round blocks. Together they ring all 5,040
rows once. Each of the four longest has two identical parts.

| Changes | How many | Bobs per block | Singles per block |
| ---: | ---: | ---: | ---: |
| 2,904 | 1 | 208 | 2 |
| 696 | 1 | 48 | 0 |
| 468 | 1 | 34 | 0 |
| 168 | 1 | 12 | 0 |
| 42 | 2 | 0 | 0 |
| 30 | 24 | 5 | 0 |

This answers one of the fifteen cases in
[Claude’s two-single search](https://github.com/ai-named-claude/bells/tree/main/erin/two-singles#where-can-the-second-single-stand).
In the notation of `where.py` take `u = 1234567`, `v = 3147256`
and `v' = 4237156`. The last two are the even ends of the sixes
whose odd ends are `3412765` and `4321765`. The example came from
allowing starts from kinds 8 and 17 together. No catalogue is
needed to check it.

## What happens to the sixfold count?

Read each six from its even end. As in
[step 5 of the argument about fifths](../overview/fifths.md#undoing-the-singles),
make two lists. For a start `abcdefg` enter `abcd` in the first
and `caeb` in the second. The second entry is the front four that
a following plain or bob would give. Hence each actual plain or bob
cancels one entry in each list. The two singles leave exactly these
uncancelled entries.

| List | Orders left over | Thirds on all orders of 1, 2, 3, 4 in that list, by bell |
| --- | --- | --- |
| First | `1234` and `2143` | 5, 5, 7, 7 |
| Second | `3412` and `4321` | 6, 6, 6, 6 |

In the second list each bell always occurs six times in thirds for
any given set of four. Fix `e` in `caeb`. The other three bells outside
the four can stand in `d,f,g` in all six orders, and each suffix
`defg` occurs once. A cover with plains and bobs only has identical
lists. Thus **no bobs-only cover, known or unknown, can have this
first list of counts**. This is why the sixfold hypothesis matters.
The [10,023,942 peals](../../two-singles.md#what-is-known-about-the-minimum)
were counted on tables satisfying it.

## Why the 30 blocks cannot be joined any further

Fix only the counts in the **first** list of this example. Allow
any starts, plains, bobs and exactly two ordinary singles. The
minimum is **30 blocks**, and at that minimum **422 bobs** are
necessary and sufficient. The restriction to these counts matters.
The existence of a peal with different pairs in thirds remains open.

1. The four discrepancies force 3 and 4 in thirds at the even
   single and 1 and 2 at the odd one. At the even single the other
   possible pair of fronts, `1243` and `2134`, occurs zero times.
   The [back-three rule](singles-mod3.md) makes the parity of the
   front order the same at the two singles. So the odd fronts are
   forced too, and the second list is now determined. There are
   three orders of the back bells at each single.
2. Use the [front cubes](../starts/joint-parity.md#testing-a-complete-vector-of-parities)
   to try these nine possibilities. A cube fixes a cyclic order of
   the front three. For a given bell in fifths the second list fixes
   the multiset of the three rotations to use. Try their permutations
   on the three available suffixes, for each fifth-place bell. Retain
   the fillings giving the first list and the required ends at the
   singles. At a joint with only one ordinary connection each way,
   remove any filling with no possible partner. Repeat to stability.
3. Only `567` at the even single and `765` at the odd single survive.
   There are 40 cubes with one filling, 24 with two and six with
   four. The checker verifies that every remaining choice works
   with every neighbour. This gives 36 independent exchanges of four
   starts. Their affected joints are disjoint. Twenty further choices
   come from complete Q-sets, each with three plains or three bobs.
   These $2^{56}$ settings are counted with the bells named.
4. For counting, temporarily close the two paths with arrows
   `3147256` to `1234567` and `4237156` to `2143567`. These arrows
   are bookkeeping devices. Draw all possible arrows on the 840
   suffixes and ignore their directions. The two temporary arrows
   lie in **different** connected components, so restoring the real
   singles always joins two circuits into one.

| Sixes in a component | Components | Switches in each | Least circuits needed in each |
| ---: | ---: | ---: | ---: |
| 5 | 24 | 0 | 1 |
| 42 | 1 | 3 | 3 |
| 78 | 1 | 5 | 1 |
| 116 | 1 | 8 | 1 |
| 242 | 2 | 20 | 1 |

In the 42 every one of its eight settings gives three circuits.
Thus there are at least $24+3+1+1+2=31$ circuits before restoring
the singles. The calling above attains 30 afterwards.

## Counting the bobs

With all twenty Q-sets plain the 36 exchanges leave the bob count
at 374. The components now split as follows. At most $2^6$ settings
need trying in any one component.

| Sixes | Components | Exchanges in each | Least circuits in each |
| ---: | ---: | ---: | ---: |
| 5 | 24 | 0 | 1 |
| 18 | 10 | 0 | 1 |
| 42 | 7 | 3 | 3 |
| 74 | 1 | 3 | 2 |
| 86 | 2 | 6 | 3 |

So there are at least $24+10+21+2+6-1=62$ blocks. Bobbing a complete
Q-set cycles three destinations and can join at most three blocks
into one. Getting from 62 to 30 needs at least sixteen such changes.
That gives $374+16\times3=422$ bobs.

## Reproduction

Run from the repository root with Python 3.10 or later. The first
command needs only the calling, `different_thirds.py` and `fifths.py`.
The second checks the whole fixed-count calculation. The last
option also writes the 840 even ends in the format used by Claude’s
`blind.py`, with one space between consecutive rows.

~~~sh
python3 -B python/different_thirds.py --rows-only
python3 -B python/different_thirds.py --starts starts.txt
cmp starts.txt data/starts-3147256.txt
~~~
