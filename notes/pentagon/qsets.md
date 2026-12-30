# From twenty blocks to 391 bobs

[Printable note](../../pdf/qsets.pdf) · [Check from the 394](../../python/check_394.py) ·
[All results by bob total for 5,039](../../data/5039-qsets.tsv) ·
[For 5,002](../../data/5002-qsets.tsv) · [Download the checks](../../downloads/check-394.zip)

**Can an open 5,039 of Erin Triples have fewer than nine Q-sets
bobbed in full?** Take plains and bobs only, starting from rounds at
a six boundary. Count rounds among the 5,040 distinct rows and finish
at `2143765`. For the known design, nine is best possible. The
question about another design is open.

Here is a quick way of comparing callings. Immediately before each
bob, record the first four bells in order. Count the entries made
three times. In the 394 starting at `6314527` for instance, the rows
before calls 741, 773 and 825 are `1243576`, `1243657` and `1243765`.
So `1243` is one such entry. The three back bells turn in a cycle.
Calling all three plain instead gives the same three destinations in
a different order.

| Length | Bobs | Fully bobbed Q-sets | Start |
| ---: | ---: | ---: | --- |
| 5,039 | 391 | 9 | `5126374` |
| 5,039 | 394 | 9 | `6314527` |
| 5,039 | 424 | 12 | `1325476` |
| 5,002 | [393 after Richard Weeks](https://complib.org/composition/175562) | 10 | rounds |
| 5,002 | 462 | 19 | rounds |
| 5,002 | [468 by Richard Weeks](https://complib.org/composition/124721) | 17 | rounds |

The starts let us compare **the same bells** in different callings.
Renaming the first row to rounds leaves the counts alone.

[Six bobs give back Wren's pentagon](../../pdf/six-bobs.pdf) shows how to
recover the pentagon from two of those entries. [Proof](six-bobs.md)
and [check](../../python/six_bobs.py) for all 252 labellings.

## A way to build the table from four round blocks

Use Wren's pentagon with `1 2 6 3 4` round the outside. In each of
the following four blocks ring `3.1.3.1.3` before each P or B.
P makes sevenths, B makes fifths. R reads V backwards.

~~~text
U = PBBBBPBPBPBBBBP
V = PPPBPPBPPPPBBPPPPPBPPBPBPB
R = BPBPBPPBPPPPPBBPPPPBPPBPPP
~~~

| Half | Start | Calling | Halfway | Changes | Bobs |
|---|---|---|---|---:|---:|
| A | `6314527` | U P U P | `1463527` | 192 | 20 |
| A | `1623547` | R R | `2413567` | 312 | 16 |
| B | `6142357` | U P U P | `4261357` | 192 | 20 |
| B | `1325476` | V V | `3165472` | 312 | 16 |

Take the four lines in all five rotations of the pentagon. Fix 5 and
7. The twenty round blocks so obtained contain **all 5,040 rows once**
and have 360 bobs. In counting a block include the first row only
once. Each half contains five 192s and five 312s.

Record the first four bells at the beginning of each six. This gives
the very same counts as ringing the 394 or 424 from the names above.
These 840 counts, up to naming the bells, define the **known design**
in this note. We can now put the letters of the open callings aside.

## The twenty exits

A six from `abcdefg` always goes to a row beginning `caeb`.
For each ordered front there are three possible sources and three
destinations. At a given source the two legal links are P and B.
The third, F, is useful for marking a gap.

~~~text
P    caebgdf
B    caebdfg
F    caebfgd
~~~

Just before the calling position the row is `acbedgf`. Thus the pre-call
front `acbe` and the next six's front `caeb` name exactly the same
group. Use either convention throughout a check.

For completeness, a gap must behave in this way. Start the 5,039 at
a six boundary and try a final plain. Give the seven places weights
`3 2 4 1 0 0 0`. Each bell in the front four loses one, the bell in
fifths gains four. The three alternate rows beginning with each six
start have the same ordered back four. They exhaust the rows of
that parity with that back four. So the 840 starts use every ordered
back four once. Each bell appears 120 times in fifths and 480 times
in the front four. Its net change of weight is zero. The trial result
therefore starts with the original front four. At the back only the
three cyclic orders are possible by parity. If P and B both fail to
close, the missing link is F.

At each group the occupied sources and destinations have equal
numbers. List the matchings with P and B.

* At a group used once there is one matching, unless F is needed.
  The local check below excludes that exception on these counts.
* At a group used twice there is exactly one legal matching.
  Exchanging its two targets gives one F if the original calls
  agree, two Fs if they differ.
* A group used three times gives a full Q-set. Its legal matchings
  are PPP and BBB. A matching containing just one F has one P
  and one B. Interchanging the targets of the F and B restores
  PPP. Interchanging the targets of the F and P restores BBB.

Thus in a 5,039 with these counts we can put in F, then exchange
two targets to restore a legal cover. The exchange splits the
circuit in two. Conversely an exchange of the indicated sort
between **different** circuits joins them into one open path. At
a full Q-set we count only the repair to PPP, avoiding duplication.

## Why nine, and why 391?

The check below has two consequences. All ten 192s survive when the
full Q-sets are plain, whatever the other choices. The twenty exits
after U belong to the twenty different full Q-sets. Indeed U followed
by P takes `abcdefg` to `cdabefg`, so doing it twice closes a 192.

* The two circuits before joining can contain at most one separate
  192. Two would leave other rows uncovered. For at least nine pairs
  of Us, one exit must therefore be a bob. It costs three bobs to
  turn its Q-set. We chose PPP at the repair if the gap itself was at
  a full Q-set. Hence all nine bobbed Q-sets remain in the open path.
* **Another six bobs are necessary.** With all ten groups of four
  starts in their cheapest positions we have precisely the two halves
  A and B above. Each full Q-set lies wholly within one half. Changing
  PPP to BBB cycles three destinations, so preserves the parity of
  the number of circuits in that half. Each starts with ten and
  must retain at least two. To have only two in all we must make
  at least one exchange of four starts, costing six bobs.
* The join saves at most two bobs. It replaces two bobs by a plain
  and the gap, or two plains by a bob and the gap. Thus the minimum
  is at least **360 + 6 + 9 × 3 − 2 = 391**. Taking the four strips
  below achieves it.

There is a small check on the other end of the range too. For
each of the 1,024 choices of the starts, set every full Q-set to
BBB. The smallest circuit count is four. So at most nineteen can
be fully bobbed in the open extent. The largest possible total is
therefore **360 + 10 × 6 + 19 × 3 + 1 = 478**. There are twenty
callings attaining it.

In the round 5,002 with Weeks's start, omissions and first-four
counts, all ten 192s have to be opened. The [corresponding calculation](../overview/weeks-5002.md#precisely-what-is-minimal)
gives nine independent exchanges of four starts, and 363 bobs with
all Q-sets plain at the cheapest setting. This gives **363 + 10 × 3
= 393**. The two minima concern the stated families.

## Get the 391 directly from the 394

Use the 839 letters of the 394, numbered from 1. Take out the
three bobs at 7, 32 and 85. The four strips are

| Strip | Letters | First row | Last row | Rows |
|---|---:|---|---|---:|
| W | 1–6 | `6314527` | `1562347` | 42 |
| X | 8–31 | `5126374` | `3641257` | 150 |
| Y | 33–84 | `6314275` | `1562473` | 318 |
| Z | 86–839 | `5126437` | `3641725` | 4,530 |

Each strip starts and ends with `3.1.3.1.3`. Ring **X P W P Z P Y**,
keeping each strip the right way round. This starts at `5126374`
and keeps 5,036 of the 5,039 directed changes. The three new joins
are plains. Ring the same letters from rounds to finish at `2143765`.

## The small calculation on the starts

This is the finite part of the proof of the lower bound. It can
be checked without the enumeration of 97 million paths.

Let $n(abcd)$ be the first-four counts from the twenty blocks.
Work with the parity of the six starts in the example. Group the
840 back fours by the cyclic order of the front three, e.g.
`125`, `251` and `512` form one group. There are 70 groups each
holding twelve back fours. In each group take the twelve back fours
in increasing order. Label each with 0, 1 or 2 to specify which
of the three rotations to put in front.

For a fixed fourth bell `d` we know the three multiplicities
$n(abcd)$, $n(bcad)$, $n(cabd)$. List the arrangements of those
three labels. Combine them for the four possible fourth bells.
Keep only the fillings for which the outgoing counts at `caeb`
also agree with $n$. This test is local since `cab` is a rotation
of `abc`.

The rotations and reflections of Wren's pentagon preserve $n$.
That leaves these eight little calculations. The first solution
in each row comes from the twenty blocks above.

| Group | Copies | Fillings tried | First | Second |
|---|---:|---:|---|---|
| `123` | 10 | 18 | `222 112 000 102` | |
| `124` | 10 | 81 | `100 202 211 200` | |
| `125` | 10 | 162 | `112 001 220 021` | `211 010 022 210` |
| `127` | 10 | 162 | `121 210 110 202` | |
| `135` | 10 | 162 | `022 121 100 021` | `220 112 001 102` |
| `137` | 10 | 81 | `001 202 022 101` | |
| `157` | 5 | 81 | `011 220 110 202` | `110 220 101 202` |
| `175` | 5 | 81 | `200 112 002 121` | `002 112 020 121` |

For the second choice at `125` the following links would be
compulsory. In each case the front occurs only once and the
partner group has no choice. Each link needs F.

~~~text
2714563 -> 1257634     2513764 -> 1275643     2517463 -> 1245637
~~~

Likewise for the second choice at `135`.

~~~text
3216574 -> 1352746     3716542 -> 1357426     3516724 -> 1375246
~~~

We have at most **one** gap. Thus both alternatives fail, along
with all their images. Only the last two lines of the table are
free. Each second choice exchanges four starts. Try all
$2^{10}=1,024$ combinations. At each one the matchings work at every
group with no F, the base cost with all full Q-sets plain is
$360+6i$ for $i$ exchanges and the ten original 192s are unchanged.
The numbers of circuits are always even, hence stay even as any
Q-sets are turned. This also rules out a peal on this table.

## Frequency and the count from rounds

| Fully bobbed Q-sets | Open 5,039s | Round 5,002s |
| ---: | ---: | ---: |
| 9 | 1,227,224 | 0 |
| 10 | 7,295,840 | 88,536 |
| 11 | 18,179,312 | 357,842 |
| 12 | 25,669,088 | 657,296 |
| 13 | 23,062,800 | 712,488 |
| 14 | 13,976,320 | 506,006 |
| 15 | 5,870,808 | 245,546 |
| 16 | 1,713,556 | 82,106 |
| 17 | 335,804 | 18,354 |
| 18 | 41,200 | 2,526 |
| 19 | 2,596 | 182 |
| **All** | **97,374,548** | **2,670,882** |

The percentages are ratios of totals. For 5,039 there are
3,628,405,176 such bobs among 42,142,713,764 (8.609804%). For
5,002 there are 103,240,296 among 1,159,164,558 (8.906440%).
For the 5,002 we use just the direction of Weeks's original.

For 5,039 retain the sixty sources at the twenty full Q-sets. Trace
every fixed path up to its next such source. No other circuit is
left over. Try each of the $2^{20}$ settings on the resulting sixty
objects. When there are two circuits count every legal exchange
between them. The ten relabellings preserving the table reduce the
1,024 sets of starts to 136 representatives. Weight each by the
number of distinct images. At the given labelling there are
37,655,176 two-circuit settings and the following numbers of joins.

| Repair | Labelled paths |
|---|---:|
| Two plains | 264,903,720 |
| Two bobs | 535,686,800 |
| Three plains | 173,154,960 |
| **Total** | **973,745,480** |

Each word occurs ten times. Indeed, any two paths with the same
letters differ by a relabelling taking one initial row to the
other, necessarily preserving the table. Conversely each of the
ten relabellings changes the initial row. Rename to rounds and
divide by ten. Reversal is counted separately.

## Run the checks

Use Python 3.10 or later with the standard library. The first three
checks need only Python. The first starts from the four blocks.
The second starts afresh from the letters of the 394, and admits
one forbidden singleton when trying combinations of fillings.

~~~sh
python3 -B python/pentagon_blocks.py
python3 -B python/check_394.py
python3 -B python/six_bobs.py
~~~

For both frequency tables use C++20 as well. Leave assertions on.

~~~sh
c++ -std=c++20 -O3 cpp/check_394.cpp -o count394
python3 -B python/check_394.py --solver ./count394 --output open.tsv
cmp open.tsv data/5039-qsets.tsv

c++ -std=c++20 -O3 cpp/count_5002.cpp -o count5002
python3 -B python/check_5002_q.py --solver ./count5002 --output round.tsv
cmp round.tsv data/5002-qsets.tsv
~~~

The open count uses no catalogue. Its scope is **one first-four
table**. For the separate question of which of the [34 known
tables](../overview/count-patterns.md) can yield a 5,039 see [the full check](../overview/open-extent.md).
The two frequency files give a separate line for each bob total.
In the open file, the columns counting intact and split passages
sum to the total, as do the columns counting fully bobbed Q-sets.
The two breakdowns overlap.
