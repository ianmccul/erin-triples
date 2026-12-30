# A different set of rows with the same music

**Move the last two changes of the 393 to the beginning.** They
are `1.3`. Keep all 834 letters in the same order. Start with a
plain at change three and finish with `3` after the last plain at
change 5,001. This recovers 32 of [Richard Weeks’s 38 omissions](https://complib.org/composition/124721)
and keeps every music total he lists. The six omissions still in
common form one whole six.

[Print the four-page note and calling](../../pdf/music-5002.pdf) ·
[Plain text](../../callings/5002-two-earlier.txt) · [Four omission lists](../../data/5002-four-lists.tsv) ·
[Lookup for all 5,040 rows](../../data/5002-row-check.tsv) · [Download and check](../../downloads/music-5002.zip)

## Choosing a start

All four 393-bob arrangements have 23 567s, all 24 657s,
Whittingtons, Queens, Tittums, Kings and Backrounds. The calls and
plains are at intervals of six changes. The position of the first
is shown below. The first three lines have the letters in the
[printed order](../../callings/5002-393.txt). The fourth has them in reverse.

| Calling | First plain | Weeks’s omissions recovered | CRUs | Four-bell runs at front | At back | 46s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Printed](../../pdf/5002-393.pdf) | 1 | 0 | 140 | 48 | 47 | 117 |
| [One earlier](../../callings/5002-earlier.txt) | 2 | 38 | 137 | 42 | 47 | 120 |
| [Two earlier](../../callings/5002-two-earlier.txt) | 3 | 32 | 140 | 48 | 47 | 117 |
| [Reversed letters](../../callings/5002-reversed.txt) | 1 | 36 | 137 | 47 | 47 | 120 |

All four use the same circular ringing, with a choice of starting
row and direction. The same four sets of omissions occur on applying
these operations to Weeks’s own 468-bob calling. A further example
inequivalent under renaming would be new.

To start two changes earlier, begin at `2314567` and rename it
rounds. Old 1 becomes 3, old 2 becomes 1 and old 3 becomes 2. All
other bells retain their names. Every ending made up entirely of
bells 4 to 7 keeps its count. In particular this preserves all the
CRUs and 46s. The count at the front needs a separate check. Every
one of the 48 possible rows with a four-bell run in front is still
rung. The one missing run at the back is now `2314567`.

~~~text
Rows missing in both
1237546  1325764  2135764  2317546  3127546  3215764
~~~

## The six that decides it

The following rule starts from **any** true bobs-only 5,002 with
the first calling position at change one. Pages 3 and 4 of the
[note](../../pdf/music-5002.pdf) give a hand proof.

Just one wholly missing group has 1, 2 and 3 at the front in
some order. In that group, are 4 and 5 together in fourths and
fifths or together in sixths and sevenths?

| How many of the original 38 are recovered? | Yes | No |
| --- | ---: | ---: |
| Start one change earlier | 32 | 38 |
| Start two changes earlier | 32 | 32 |
| Reverse the 834 letters with the usual start | 30 | 36 |

For Weeks the answer is no. His group is the six listed above,
with the last four `7546` or `5764`. Each of the 23 possible groups
apart from the one containing rounds occurs on eight of the 184
candidate lists. Seven groups give yes, sixteen give no. This is a
count of candidate lists. Whether any example in the yes column
can be rung in one block remains open.

Here is why a single group is enough. Call 4 to 7 the high bells.
Read the block backwards from the final rounds, to start the short
group with an even row. Write `defg` for the last four of each
even start. Every odd row of that six has `edgf` there instead.
The [balance rules](../other-designs/near-extent.md#5002) imply that one high bell
`t` is in the back pair of all six missing groups. Its partner is
2 three times, and each of the other high bells once.

In a group with two high bells at the back, neither `d` nor `e`
can be 1 or 3. For example, suppose `d` is 1. The unordered triple
of `d,f,g` must occur among the six triples of `e,f,g`. As 1 is
never in the back pair, the match needs `e` equal to 1, with the
same companion for `t`. This is impossible since that companion
occurs just once.

Of these three groups with high last pairs, one has `d` equal to 2,
one has `e` equal to 2, and the remaining one has four high bells.
Write its first pair as `uk` and its last pair as `v,t` in either
order. The other two groups have first pairs `2v` and `v2`.
Indeed the triple containing `u,v,t` must be matched with the group
having companion `u` and `e` equal to `v`. The triple with `k,v,t`
needs companion `k` and `d` equal to `v`.

Going one or two earlier replaces 2 by 1 in this description. Hence
only the group with all four high can be common. On reversal the
special bell `t` changes, so a common back pair would again have
to be high. The new `v` also differs from the original one. This
rules out both `2v` and `v2`.

Moving two earlier fixes all four high bells. Moving one earlier or
reversing interchanges 4 with 5 and 6 with 7. The relabelling is odd,
so the two places within each pair must also be exchanged to obtain
the even label. This preserves exactly the groups in the yes column.
Finally add the two missing rows of the short group for reversal only.
This proves the table.

## Limits on the music of any 5,002

One run must be missing. With the usual start, the final `3.1.3`
forces the omission of `3124567` and `1325476`. At the other position
of the short group the corresponding pair is `2314567` and `3215476`.
[The six-row argument](different-5002.md) applies to all four
positions. In either pair the first row ends in `4567`. A complete
extent has 48 four-bell runs at each end. Hence **95 is the maximum**
counting both ends. The printed 393, Weeks’s 468 and the new version
all attain it.

There is more information in the [184 possible lists](../other-designs/near-extent.md).
They include all omissions of any true round 5,002 of bobs-only Erin
Triples with the usual start. Take each list and move the start zero,
one, two and three changes earlier. There are 184 sets with each of
the two forced pairs, 368 in all. Some may be impossible.

* **Whittingtons, Tittums, Kings and Backrounds have to occur.**
  Queens is missing from just eight candidate lists, all with the
  usual pair. We have no 5,002 omitting it.
* At any one of the four positions of the start, **3,664 specific
  rows** occur on none of the omission lists. Allowing all positions,
  **2,426 rows** are guaranteed by this test alone. These are lower
  bounds on the number forced.
* The possible totals from this test are 20 or 23 567s, 21 or 24
  657s, 137, 140 or 143 CRUs, 44 or 47 runs at the back, and 117 or
  120 46s. Of the 184 lists for either forced pair, 44 give 137 CRUs,
  92 give 140 and 48 give 143. We have no example with 143.

These results count rows, so we can check them without knowing
the calling. Begin with the extent and subtract the contributions
of the 38 missing rows in turn. For CRUs count the six endings
`457 467 547 567 647 657`, with the cover bell understood. A
four-bell run means four consecutive bells in ascending or descending
order. A row with runs at both ends contributes at both ends. Count
`46` in the last two places. The named rows are listed explicitly
on the [calling](../../callings/5002-two-earlier.txt).

Even without knowing the starting position we can
[recover the 38 from just one stroke](../../pdf/odd-places.pdf). On changes
2, 4, …, 5,002 read places 4, 5 and 6. The six triples occurring
fewer than ten times give the whole list. [All four cases](odd-places.md)

## Reproduce the tables

The [program](../../python/music_5002.py) verifies the 834 calling positions and rings
each example from rounds. It checks that the 5,002 changes reach
5,002 different rows ending at rounds, then compares the direct
music count with subtraction from the extent. The optional Weeks
check rings his complete calling too. Python 3.10 or later suffices.

~~~sh
python3 -B python/music_5002.py --weeks
python3 -B python/music_5002.py --row 1325476
python3 -B python/music_5002.py --row 1357246
~~~

The first four number columns of the [lookup](../../data/5002-row-check.tsv)
are change numbers for the 393s. Count final rounds as change 5,002.
A blank means the row is omitted. The last two columns count
candidate lists omitting that row, out of 184 per column. A zero
rules out an omission. A positive entry is a necessary test only.
