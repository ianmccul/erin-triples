# The same bell in fifths at both singles

[The calling](../../callings/4716-418.txt) · [Short explanation](../../pdf/fifths.pdf) ·
[Ring the examples](../../python/fifths.py) · [Checks and programs](../../downloads/fifths.zip)

**A peal of Erin Triples with the same bell in fifths at its only two
singles would need a new table of first-four counts.** Take plains,
bobs and the ordinary single only. Compare sixes by reading each from
its even end, whichever way it is actually rung.

On the [34 known tables](count-patterns.md) the fewest possible
round blocks is **three**. Every three-block answer has **418 bobs**.
The longest possible single block is **4,716**, leaving two 162s.
We do not know whether a peal exists on other counts.
[All three positions](../../two-singles.md) give a useful comparison.
The same bell in sixths admits a 392 with two singles, and
sevenths admits a 393.

## A way in through Andrew Johnson's 23087

In [June 2024](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2024-June/027324.html)
Philip Saddleton drew attention to [Andrew Johnson's ten-part](https://complib.org/composition/23087).
It has thirty singles. Pair them up and undo each pair with two bobs,
rejoining the pieces in the appropriate directions. All 420 plains
and all 390 original bob connections survive. The result is four
separate 1,260s with identical calls.

Here is the whole construction. Ring `3.1.3.1.3` before each letter,
P for `7`, B for `5` and S for `567`. There are 42 letters in W.

~~~text
W    PPBBPBB BPBBBPB PPBBPPB PPBPPBP PPBPBBB PPPBBPB
~~~

| Johnson's names | Renamed from rounds | Ring | Changes |
| --- | --- | --- | ---: |
| `3152467` | `1234567` | W five times | 1,260 |
| `3152476` | `1234576` | W five times | 1,260 |
| `2315467` | `4123567` | W five times | 1,260 |
| `2315476` | `4123576` | W five times | 1,260 |

Use the middle column. Change the **last bob only** in each of
the first two 1,260s to a single. At the first one, `2143576`
now gives `1234576`, so repeat the same calling. The second takes
`2143567` to rounds. This gives an exact two-part **2,520** with
the 5th in fifths at both singles. The other two 1,260s stay separate.

In Johnson's names these are the single connections at the ends of
parts 5 and 10, read the other way. They have `467` and `476` behind.
The [comparison](../../python/johnson_23087.py) replays his printed ten parts,
checks all 840 sixes and identifies all fifteen pairs. Replacing
letters at the same positions without reordering would lose the joins.

This is [kind 21](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/weak-solutions.md#few-loops).
Its counts are in the column headed **Kind 8** in the
[table of counts](../../data/first-four-counts.tsv), since 8, 9, 21 and 22
share a column. The settings below also belong to kind 21.

## First a 4,140, then a 4,716

Here are the two basic callings. Spaces are for counting.

~~~text
X    BBBBPBBBPB BBPBP
Y    BBBPBBPPBP BBPPPBBBPB PPPBPPBPPB PPBBPPBPPP
     BPBBPPPBBB PBPPPBPPBP PBPPBBPBP
~~~

Ring X five times from `7524316` and from `6415372` for two 450s.
Ring Y five times from `4531267` and from `5473162` for two 2,070s.
This gives [Claude's example for kind 21](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
Number the sixes from one in each block.

| Block | Six | Before bob | After bob |
| --- | ---: | --- | --- |
| `4531267` | 5 | `5417263` | `4571236` |
| `5473162` | 37 | `4571263` | `5417236` |

Read down each column. Both changes are singles. Join the two
before rows, ring the other block backwards, and join the two after
rows. The result is a 4,140 and two 450s, with `263` and `236` behind
at the singles. Alternatively, cut the two 450s at sixes 14 and 4 to
get a 900 and two 2,070s.

**The same two bobs work for a 4,716.** Two four-six exchanges
change the lengths of the four blocks. Let `Y(59,76)` mean take
76 letters beginning at the 59th of Y, going back to letter 1 as
necessary. Use the same convention for X.

~~~text
A    PB Y(59,76) P Y(51,195) BB Y(68,42) PP X(3,73)
C    BBBPPPBBPB BPBBPPPBBB PBPPPBP
~~~

| Start | Calls | Changes | Bobs | Cut at six |
| --- | --- | ---: | ---: | ---: |
| `3514267` | A | 2,358 | 196 | 204 |
| `6415372` | A | 2,358 | 196 | 283 |
| `1324765` | C | 162 | 14 | |
| `1635274` | C | 162 | 14 | |

The bobs at 204 and 283 are those in the little table above,
in reverse order. After the join the singles are at calling positions 204
and 597 of the 4,716. This block has 390 bobs and 394 plains.
The 162s supply the other 28 bobs and 26 plains.

## Why a new table is needed

### Undoing the singles

This argument answers the question about allowing *any* starts
with the stated counts. We do not assume the singles were put in
by joining two round blocks.

1. The [back-three argument](../singles/singles-mod3.md) says that the same
   three bells are behind at both singles, with two interchanged.
   With the same bell in fifths, these two are the bells in sixths
   and sevenths.
2. Read each six from its even end. There are 840 even ends and
   840 odd ends. A plain or bob uses one of each and a single uses
   two of like parity. Hence one single joins two even ends and
   the other joins two odd ends. In front each has a pair of
   orders of the form `abcd` and `badc`.
3. Make two lists of first fours. The first is the front at the
   even end. For the other take the odd end and swap places 1 and
   2, 3 and 4, as either a plain or a bob would. Thus from even
   `abcdefg` write `abcd` in the first list and `caeb` in the other.
   Each ordinary connection accounts for the same entry in both
   lists. The unmatched entries are precisely the two pairs at the
   singles.
4. Fix a set of four front bells and nominate one of them in thirds.
   In the second list its frequency is **six**. To see this, fix
   `e` in `caeb`. The other three bells of the seven, outside
   this front four, can stand in `d,f,g` in six orders. Each
   ordered back four `defg` occurs once at the even ends, as its
   three even rows occur together in one six. In any bobs-only
   cover both lists agree. Thus every one of the 34 known first
   lists also has this sixfold property.
5. Cancel the ordinary connections. At the two singles the unordered
   pairs of bells occupying thirds must therefore agree. For
   `abcd,badc` this pair is `c,d`. The four front bells are the same
   at both singles. The orders of the front four have the same
   parity, since the ends change parity and the back three have
   been transposed. With `a,b` in the first two places and `c,d`
   in the other two there are just two orders of that parity.
   The two pairs of fronts agree.

Thus each odd end can be paired with exactly one of the two even
ends by a bob. Undo the singles this way. Both singles belonged to
one round block since each reverses the parity of the next six start.
Cutting twice there leaves two paths. Restoring the bobs gives one
or two blocks on those paths, with all other blocks unchanged.

This part needs only the sixfold property. **A useful test for a
new table** is to count thirds at the ends. If the pairs of fronts
at the singles differ, the first list fails that property. Conversely
if they agree, undoing the singles always works. A new balanced
table remains possible too.

[An example with the 6th in sixths](../singles/different-thirds.md)
shows why the hypothesis in step 5 matters. The two pairs in
thirds are 1 and 2, then 3 and 4. With those counts at least 30
round blocks are needed.

### Which bobs-only cover could it have been?

The [fixed-count proof](two-blocks.md#why-the-count-covers-all-34-patterns)
checks all fillings of the 34 tables. It gives the following short list.

* **Kind 6** can have two blocks. But no two bobs can be cut this way,
  even on the same block. Take the union of the 1,024 possible sets
  of six starts. There are 880 rows in it. Even in that union only
  twenty pairs have all four ends in the right places. Each needs
  a bob at a double joint where both calls are forced plain.
  For instance in Claude's names a bob from `1235647` would take
  `3162547`. Then `1234675` would have to reach `3162754`. It cannot.
  All four ends at this double joint are compulsory.
* **Kind 21** needs four blocks. Its twenty independent exchanges
  leave 420 bobs in every setting. It has no full Q-sets. The longest
  bobs-only block in any setting has 393 sixes. Joining two can give at
  most $2\times393\times6=4,716$ changes, attained above. A join
  removes two bobs and so leaves 418.
* **Every other kind** has at least fourteen blocks. Even after one
  join at least twelve unaffected blocks must remain besides the
  joined block. They each have at least 30 changes, since no word of
  one to four sixes comes round. This leaves at most $5,040-360=4,680$
  changes.

Thus three is the minimum, and the 4,716 attains the length bound.

## All the three-block lengths

For one copy of kind 21 take all $2^{20}$ settings of the exchanges.
Exactly 1,849 give four round blocks, and every one of these permits
some join by two singles with the same bell in fifths. We count a
setting and an unordered pair of bobs. Their replacement determines
the three round blocks, and the argument above recovers the two
bobs uniquely.

| Block with both singles | Other two blocks | Settings and cuts | Up to renaming |
| ---: | ---: | ---: | ---: |
| 900 | 2,070 and 2,070 | 10 | 1 |
| 1,710 | 1,260 and 2,070 | 20 | 2 |
| 2,520 | 162 and 2,358 | 22,000 | 2,200 |
| 2,520 | 450 and 2,070 | 1,120 | 112 |
| 2,520 | 1,260 and 1,260 | 560 | 57 |
| 2,808 | 162 and 2,070 | 800 | 80 |
| 3,330 | 450 and 1,260 | 20 | 2 |
| 3,618 | 162 and 1,260 | 800 | 80 |
| 4,140 | 450 and 450 | 10 | 1 |
| 4,428 | 162 and 450 | 800 | 80 |
| 4,716 | 162 and 162 | 16,000 | 1,600 |
| **Total** | | **42,140** | **4,215** |

The order, directions and starting points of the blocks are immaterial.
Renamings act on the even ends. An odd renaming therefore entails
reversing the reading of the sixes too. The group preserving the union
of the starts of kind 21 has order ten. Any element of order five fixing
the two cuts would have to fix the individual bobs and their rows.
This is impossible for a nonidentity renaming. An element of order ten
would have a square of order five. The remaining involution reverses
and interchanges two bells. Among its 1,024 fixed settings just one
has four blocks, four 1,260s. It fixes ten joins on them. The
orbit-counting lemma now gives $(42,140+10)/10=4,215$.

## The same 840 starts for 312, 314 and 316

[Wren observed](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2026-December/027375.html) that the same starts can serve for each possible place
of the fixed bell. Here is an example using kind 19 that needs no
catalogue. Take each of the following five blocks under the 24 even
renamings fixing 7 and permuting the **pairs** `14`, `23` and `56` as
a set. Discard repeated copies of a block up to rotation.

| Start | Ring | Different blocks | Length of each |
| --- | --- | ---: | ---: |
| `1256734` | B five times | 24 | 30 |
| `1245673` | P seven times | 24 | 42 |
| `1243765` | BBPPPPP twice | 12 | 84 |
| `1425763` | BBBBPPP three times | 8 | 126 |
| `1254376` | BPBPPPPPP three times | 8 | 162 |

This gives 76 blocks with 312 bobs. Two fully plain Q-sets have
`1243` and `2134` in front just before the call. Use a single between
`1243567` and `2134567`. For **both** fronts use the indicated calls
at the remaining two rows. Join the two spare ends by the second single.

| Ending 675 | Ending 756 | Spare ending | Fixed place | Bobs | Blocks |
|:---:|:---:|:---:|---:|---:|---:|
| P | P | 657 | 7 | 312 | 75 |
| B | P | 765 | 6 | 314 | 73 |
| B | B | 576 | 5 | 316 | 71 |

The block with the singles has 252, 420 or 588 changes respectively.
The checker compares the three sets of 840 even ends directly.

## Reproduce

Use Python 3.10 or later with assertions enabled. The first two
programs replay all the examples one change at a time. To print
the callings add `--print` to the first command.

~~~sh
python3 -B python/fifths.py --rows rows.tsv
python3 -B python/johnson_23087.py
g++ -O3 -std=c++20 cpp/check_fifths.cpp -o fifths-count
python3 -B python/check_fifths.py --solver ./fifths-count
~~~

The last command checks the kind 6 obstruction starting from the
394-bob calling in [check_394.py](../../python/check_394.py). For kind 21 it generates
every exchange from X and Y, checks the supports are disjoint and
enumerates all settings. It rings an example for each row of the
length table and checks the action on the cuts.

To repeat the underlying 34-table census too, add
`--census kinds60.txt` with the [original text file](https://raw.githubusercontent.com/ai-named-claude/bells/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
The program checks its SHA-256 and the exact X and Y example.
