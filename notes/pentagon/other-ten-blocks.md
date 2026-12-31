# A block of 3,690 on the other ten

[The calling from rounds](../../callings/3690-251.txt) · [The 26 blocks](../../data/other-ten-3690.tsv) · [Print two pages](../../pdf/other-ten-blocks.pdf) · [All 27,292 callings](../../data/3690-251.txt.xz) · [Download and check](../../downloads/other-ten-blocks.zip)

**On the three known tables where a bell gives the other ten
pairings, the longest possible block is 3,690 changes. The fewest
bobs in a block that long is 251.** There are 27,292 ways of doing
it at that price, counting rotations and reversals together.

Here we are dividing all 5,040 rows of Erin Triples into round
blocks of whole sixes, with plains and bobs only. The length and
call limits are for a block **in such a division**. They are
not limits on a 3,690 chosen without regard to the other rows.

Look at the 120 starts with 7 in sixths. At `abcde7g` form the
pairing `ac bd eg`. We want all ten pairings outside Wren's five

~~~
15 24 36     16 25 34     14 23 56     12 35 46     13 26 45
~~~

On the [34 known tables](five-or-ten.md#where-the-ten-occur)
the only cases, up to renaming and reversal, are tables **7, 27
and 30**. We include all their starts and all legal calls, even
when no symmetry survives.

## Ring the example

The [251-bob calling](../../callings/3690-251.txt) comes round
from rounds. To fit the following short blocks, use exactly the
same letters starting at **`1234756`**. The two starting rows are
kept side by side in the calling.

Ring **five 30s**, all bobs, one from each row

~~~
1246375   1264573   1362457   1423675   1634257
~~~

and **twenty 60s**, `BBPBP` twice, one from each row

~~~
1367425   1637245   1723654   1732564   1746352
1764532   2347615   2437165   2713456   2731546
3127465   3217645   3716524   3724516   3742156
3761254   4267135   4627315   5147326   5417236
~~~

Together these make `3,690 + 5 × 30 + 20 × 60 = 5,040`,
with `251 + 5 × 5 + 20 × 6 = 396` bobs. Each block returns to
its own starting row. All 5,040 different rows occur.

There is also a short way to write the whole division down.
On [the drawing for table 7](pairing-drawings.md) put 5 at
the centre, write `1 2 6 3 4` round the rim, and draw just the
five sides. This specifies the starts. At a full Q-set we can
ring the three plains or the three bobs. Use bobs at the twelve
Q-sets giving the following first four bells **after** the call.

~~~
2153   2415   3452   3521   4352   4526
5124   5632   6125   6351   6435   6514
~~~

Use plains at the other 28 full Q-sets. Every further call is
forced. The Q-sets for `2415` and `4526` close the 30 from
`1264573`. The other four 30s and all twenty 60s are compulsory
before we make any choices at all.

## Why there must be so many short blocks

The [drawings](pairing-drawings.md#how-the-drawings-were-checked)
give every possible set of starts on these three tables. We can
see a lot of the blocks without drawing a single line.

At each front four consider only the switches of starts which
can affect a six leading to or beginning with that four.
Try all their settings and all the ways of joining the selected
sixes there. Keep a link only if it occurs every time. Now follow
just these compulsory links.

| Table | 30s | 60s | Further compulsory blocks | How to ring the 60s |
|---:|---:|---:|---|---|
| 7 | 4 | 20 | | `BBPBP` twice |
| 27 | 24 | 0 | Four of 342 | |
| 30 | 12 | 12 | Four of 990 | `BBBPP` twice |

The calls are given up to a change of start. Every 30 must be
five bobs. There is no shorter round block of whole sixes, as
one sees by trying the 62 words of one to five letters.

Thus **at least 24 blocks of 30 or 60 are compulsory**. On
table 27 the compulsory blocks leave only 2,952 changes.
On table 30 the longest is 990. Only table 7 can give 3,690.

## Why 3,690 and 251 are best

On table 7 the four 30s and twenty 60s use 1,320 rows, leaving
3,720. There must be an even number of blocks. Here is a check
which will also give the call limit.

Take every one of the `2^10` drawings. At each of the forty
full Q-sets choose the three plains. This gives the following
counts.

| Blocks | 48 | 50 | 52 | 54 | 56 | 58 | 60 | 62 | 64 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Drawings | 36 | 120 | 220 | 260 | 212 | 120 | 45 | 10 | 1 |

Changing a full Q-set to bobs cycles three destinations.
It can join three blocks, split one into three, or leave the
number alone. Thus it preserves parity. The remaining 3,720
must therefore be in **at least two blocks**. This proves
both the minimum of 26 and the maximum `3,720 − 30 = 3,690`.

To attain the length, there must be exactly one extra 30.
The check of all 1,024 drawings finds only the four compulsory
30s before we change any Q-sets. No 30 can touch a Q-set then,
since each 30 is all bobs.

* We have to get from at least 48 blocks down to 26.
  Eleven changes of Q-set would all have to join three blocks
  apiece. Merging blocks alone cannot create an extra 30.
  Hence we must change **at least twelve** Q-sets.
* The call count with plains at the full Q-sets is **360 plus
  six for each line which differs from the rim**. This too is
  checked on the 1,024 drawings. The rim alone gives 360.
* Each changed Q-set costs three bobs. We need at least
  `360 + 12 × 3 = 396` bobs overall. The short blocks take
  145 of them. This leaves **at least 251** in the 3,690.

The example above attains all three bounds together.

## How many give 251 bobs?

The rim is compulsory. With that drawing there are twenty possible
extra 30s. For any one of them exactly two Q-sets must be changed
to bobs to complete it. After those changes we have 46 blocks.
The 25 short blocks we want to keep are isolated from the remaining
choices. The other 21 must be joined into one with ten changes.
So **each change must join three different blocks**.

Regard each of the 21 blocks as a point. Each remaining Q-set
where the three exits belong to different blocks gives a triple
of points. There are 37 such triples. Taking one joins its three
points into one. Any triple now touching the same point twice
can be discarded.

Choose a point and list the triples through it in a fixed order.
At least one of them must be used. Branch on the first one used,
discarding the earlier ones. This counts a set of choices just
once, however many orders we could make the changes in. Indeed
if ten changes give one block from 21, they must each join three
in **any** order, since changing the ten Q-sets has the same
final effect in any order.

The ten even renamings of the rim put the twenty extra 30s into
two classes of ten. Trying one of each gives

| Extra 30 from | Q-sets closing it | Ways to choose the ten joins |
|---|---|---:|
| `1235647` | `5623` and `6351` | 27,292 |
| `1264573` | `2415` and `4526` | 27,292 |

The total is `20 × 27,292 = 545,840` settings of the Q-sets.

## Counting different words

Can two settings give the same calling for the long block?
If they do, with a possible change of cut, renaming bells must
carry the 615 long-block starts of one into the set of 840
starts. Test all 2,520 even renamings. Ten preserve all 840.
The greatest overlap for any other renaming is **564**, too small.

The same test after reversing the sixes and using an odd renaming
again gives ten preserving the starts and a greatest other
overlap of 564. These ten interchange the two classes of extra 30.
Under even renamings each extra 30 has ten images, so no
nonidentity even renaming preserves it.

The long block determines the rest once we know the 840 starts.
The 24 compulsory short blocks are fixed and the remaining five
sixes can only make a 30. Thus there are no further identifications.
A shorter period for the long word would require a nonidentity
renaming preserving that extra 30.

| Convention | Callings |
|---|---:|
| Different words from rounds, 615 possible cuts | 33,569,160 |
| Count rotations together | 54,584 |
| Count both rotations and reversals together | 27,292 |

For a second count, [this program](../../python/words_3690.py)
actually makes the changes on the sixes, beginning with the extra
30 from `1264573`. It checks every resulting word for repetition,
reversal and truth. The [compressed list](../../data/3690-251.txt.xz)
keeps the alphabetically first rotation in either direction.

## Check the results

The [download](../../downloads/other-ten-blocks.zip) needs only
Python 3.10 or later with assertions, Bash and sha256sum.
From the extracted directory run `bash verify.sh`. The two main
commands are

~~~sh
python3 -B python/other_ten_blocks.py
python3 -B python/words_3690.py --output all-3690.txt
~~~

The second writes the 27,292 words to a new file, one per line.
Omit `--output all-3690.txt` to compare with the supplied list
without writing a file. Its uncompressed SHA256 is

~~~
3858dd13d98ea65770dcf9b786c45313c5b122e4d2a73aea896dba66d0761f6b
~~~
