# Where the twenty passages can come from

[Four-page note](../../pdf/sixty-plains.pdf) · [The four blocks](../../callings/sixty-plains.txt) ·
[The 469-bob 5,039](../../callings/open-5039-469.txt) · [All 676 joins](../../data/sixty-joins.tsv) ·
[Note, callings and checks](../../downloads/sixty-plains.zip)

**Replace one 15-letter word by a 21-letter word. Do it twenty
times.** Four round blocks totalling 4,320 changes grow into four
round blocks containing every row of Erin Triples once. The extra
720 changes absorb twenty-four little blocks of five bobs each.

The longer word has Wren's fifteen letters in the middle.

~~~text
Before      P   PBBBBP   P   PBBBBP   P
After      BPB  PBBBBP  BPB  PBBBBP  BPB
                PBBBBP  BPB  PBBBBP
~~~

Here P means `3.1.3.1.3.7` and B means `3.1.3.1.3.5`. Start
either of the first two lines at rounds. Both arrive at `2417356`,
one after 90 changes and the other after 126. So we can make
the substitution at any row without upsetting what follows.
There is a separate question of truth, answered below.

## Four lines to ring

Choose the short or long value for every star. R reads J backwards.

~~~text
H    PBPBPP
J    PBBPPBPBBBBPPPPBPBBPP
R    PPBBPBPPPPBBBBPBPPBBP
K    PBBPPBPBPPBPPPPBBPPPBPBBBBPPPPBPBBPP

*    PPBBBBPPPBBBBPP           short
*    BPBPBBBBPBPBPBBBBPBPB     long
~~~

| First row | Ring | Stars | Short | Long |
|---|---|---:|---:|---:|
| `4123657` | `(*H*J)` twice | 4 | 684 | 828 |
| `3426751` | `(*R)` five times | 5 | 1,080 | 1,260 |
| `1427653` | `(*R)` five times | 5 | 1,080 | 1,260 |
| `4167253` | `(*J*J*K)` twice | 6 | 1,476 | 1,692 |
| Total | | **20** | **4,320** | **5,040** |

In the short version, mark **every plain whose six begins
with bell 5 in sixths**. There are sixty. The marks are exactly
letters 1, 8 and 15 of each star. Replace each marked P by BPB.
The four lines now contain 80, 120, 120 and 154 bobs, totalling 474.

The short version, together with the twenty-four 30s, is kind 5 of
[Claude's catalogue](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
The long version is a setting of kind 6. In the
[thirty-four patterns of counts](../overview/count-patterns.md) this is the
one that gives the known open extents.

## A 5,039 from the four lines

Start with the long version. At a six starting `abcdefg`, either
decision gives the same next front four, `caeb`. Change to plains
the **three bobs that send 1326 to the front**.

| Six start | With a bob | Now with a plain |
|---|---|---|
| `3614275` | `1326475` | `1326547` |
| `3615247` | `1326547` | `1326754` |
| `3617254` | `1326754` | `1326475` |

The same three destinations are used in a different order. This
turn of a Q-set joins three blocks and leaves **1,260 and 3,780**.

1. Begin at `1234756`. After the five internal changes of the six
   beginning `2417356`, ring a plain instead of the bob. This gives
   `1234675` and takes us into the other block.
2. Stop after the five internal changes of the six beginning
   `2416375`. Leave its bob unrung.
3. Rename `1234756` to `1234567` throughout. The finish is `2143765`.

The two bobs at the final join would have brought each block
round separately. The new count is $474-3-2=469$. In the
[calling from rounds](../../callings/open-5039-469.txt) the joining plain is
number 210. Make it a bob and put another bob at the end to get
the two original blocks, with 120 and 351 bobs.

There are twenty Q-sets in the long version. Try turning just
one, then joining by changing one call and leaving one unrung.

| Blocks after one turn | Choices of Q-set |
|---|---:|
| 828 and 4,212 | 8 |
| 1,260 and 3,780 | 8 |
| 1,692 and 3,348 | 2 |
| 828, 942, 1,260 and 2,010 | 2 |

In each two-block case try every pair of sources, one per block,
sending the same four to the front. Exchange the two destinations.
The new connection on one side must be a plain or bob and the
other must be the missing link. Start immediately after that link.
The [1,352 choices](../../data/sixty-joins.tsv) give **676 distinct callings**
from rounds, each obtained twice. There are 594 with 469 bobs
and 82 with 472. They are included in the
[97,374,548 known words](twenty-open.md).

## Why the substitutions work together

Count the first row of a passage but leave out its last row, which
also begins the next passage. The twenty stars are at these rows,
grouped in fours.

~~~text
1427653   4123657   4167253   1463257
2417356   4216357   4237156   2436157
3426751   4321756   4376251   3471256
4612753   6413752   6472153   4673152
4732651   7431652   7462351   4761352
~~~

From `abcdefg` the other three in its group have place orders
`2137564`, `2154367` and `1257364`. The two middle orders are
involutions whose product is the last. Thus the first row in any
of the five lines can serve as a model for the comparison.

Ring the long word from any one of the four. Of its 126 rows,
six come from the short word at the same start, 42 from the
second start and 42 from the third, taking the four in the
relative order just given. Making this replacement requires both
those other short words to go too. Follow the same rule once more
and the fourth must go.

The four long passages use all 360 rows of the old four and
**one complete six from each of the twenty-four 30s**. The five
groups take different sixes. Thus we may replace any collection
of whole groups without falseness in the four main blocks. Those
are the only choices. Once we use even one group we must set
aside all twenty-four 30s. All five groups absorb them completely.

## A second view, six by six

There is a useful identity behind this example. In the labelling
of the original file, the [four columns](../../data/first-four-counts.tsv)
for kinds 3 to 6 satisfy

$$
                  n_3+n_6=n_4+n_5
$$

at all 840 entries. These are the **actual counts**. For instance
at `1234` they are $1,2,1,2$, giving $1+2=2+1$. The same operation
takes kind 3 to 4 and kind 5 to 6.

Write $xP$ for the next six start after ringing a plain from $x$.
Let $D$ be the sixty marked starts in the short version. Generate
them without the four lines by starting at `1246753` and repeatedly
taking the bells in orders `4352167` and `4253761` until no new
row appears. The same sixty plains occur in kind 3.

For each $x$ in $D$ let $y$ be $x$ in order `5342761`. The
sixty split into twenty cycles of three under this operation. Now
$xBPB=yP$. Here is one cycle.

| $x$ | Old $xP$ | $xB$ | $xBP$ | New $xBPB$ |
|---|---|---|---|---|
| `1246753` | `4172365` | `4172653` | `7461325` | `6734125` |
| `7462351` | `6734125` | `6734251` | `3627145` | `2316745` |
| `3624157` | `2316745` | `2316457` | `1243765` | `4172365` |

Take the sixty plains out and put these sixty longer routes in.
Their destinations are simply cycled. The two additional starts
on each route use precisely the sixes borrowed from the 30s.
To see this, take $x$ in orders `5312467` and `3451726`.
These are $xB$ and $xBP$ with their first three bells rotated.
They give the same six rows in each case. From the first old
start a bob gives another first old start, now using $x$ in order
`4352167`. From the second it does the same with `4253761`.
These two sets of sixty therefore form two lots of twelve 30s.

This operation preserves the parity of the number of round
blocks. We remove 24 circuits. Expanding an arrow into a path
leaves the circuit count alone, and each three-way exchange
amounts to two swaps of destinations. Each swap either joins two
circuits or divides one.

In kind 3 the twenty 126s become twenty 162s. The thirty 60s
are untouched. In kind 5 we get the four long lines above.
[Both starting collections](../../callings/sixty-sources.txt) use exactly the
same old and new arrows for the operation. This proves the
identity even at individual moves for those settings. At the
level of counts, the four-start exchanges and turns of Q-sets
make no difference. The checker also compares the exchanges
on both sides and verifies that the replacement still works
with any of the thirty exchanges in kind 3 or ten in kind 5.

## Finding the twenty

Of the sixty starts $x$, take the twenty with bell 4 in third
or fifth place. There is one in each cycle of three. They are
exactly the seventh starts in the twenty passages with Wren's
letters, one passage per star. Take $x$ in order `2417356` to
get the beginning of that passage. Rename `1234567` to `6135742`
to match the [twenty starting rows](../../data/5002-twenty.tsv) in Weeks's
direction. Kinds 4 and 6 share a
[recognition test on sixth place](sixth-place.md).

## Repeat the checks

Use Python 3.10 or later and leave assertions enabled.

~~~sh
python3 -B python/sixty_plains.py
python3 -B python/open_5039.py --bobs 469
~~~

The first command rings the short and long versions, checks every
row of the five groups of four and replays all 676 words. Add
`--kinds kinds60.txt` for the direct comparison with the
[original file](../../README.md#reproduction). The second command
rechecks the printed 469 and its division into two blocks.
