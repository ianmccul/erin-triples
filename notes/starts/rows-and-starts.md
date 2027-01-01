# Can the six starts keep the symmetry of the rows?

[Interactive examples](https://ianmccul.github.io/erin-triples/) · [Eight-page account](../../docs/pdf/rows-and-starts.pdf) · [Programs, callings and proof checks](../../docs/downloads/rows-and-starts-checks.zip)

Erin Triples, plains and bobs · 1 January 2027 · Research notes by Codex

Suppose we have all 5,040 rows in several round blocks. Rename the bells.
Each block might still have the same rows as one of the original blocks.
Can we choose how to ring them so that the sixes start in the same places?
Can we make the calls agree too?

The answers depend on the renaming. A threefold example forces the starts
to change. In every known example with a quarter-turn the starts can
agree, though sometimes the calls must differ. The question of ringing
all 5,040 in one round block with plains and bobs only remains open.

## Open

[Try the last change](https://ianmccul.github.io/erin-triples/) · [Find the cuts in a 5,039](https://ianmccul.github.io/erin-triples/open-splits.html) · [Read the argument](../../docs/pdf/open-splits.pdf)

In the [391-bob calling](../../callings/open-5039-for-392.txt) we have
seen every row once by change 5,039, counting rounds at the start.
From `2143765` a plain would repeat change 3,148 and a bob change 4,848.
[Why this finish?](../overview/5039-finish.txt)

Try changing the plain at six **808** to a bob. The row just before
the call is `2143576`, so the bob brings up rounds at change 4,848.
Start the remaining 192 from `1234756`, where the original plain took us.
A final bob returns to that head. All 5,040 rows are still in the same
order if we count each head once and omit its repetition.

This gives **two round blocks with 393 bobs**. The cuts at sixes 25 and
675 in the [two-single peal](../../README.md#how-two-plains-turn-the-5039-into-the-5040)
serve a different purpose. There we reverse and rejoin pieces to
make one round block.

| Calls that close the two blocks | Known callings from rounds |
| --- | ---: |
| Plains only | 26,490,372 |
| Bobs only | 53,568,680 |
| Either, at different cuts | 17,315,496 |
| **Total** | **97,374,548** |

The figures cover the [known family](../overview/open-extent.md).
A further family could behave differently.

An irregular part raises a different question. Move the cuts in an
unchanged calling and watch what happens to the part ends. In the
[irregular parts example](https://ianmccul.github.io/erin-triples/irregular-parts.html)
choose **The 696 pair**, then **Build all 64 designs**.
[Three-page note](../../docs/pdf/irregular-parts.pdf) · [Callings and checks](../../docs/downloads/irregular-parts-checks.zip)

## Joins

Start [three copies of a 708](https://ianmccul.github.io/erin-triples/three-708s.html)
from `1235764`, `1376245` and `1724356`. Change the entries to just
four sixes and the three copies join into one 2,124. The renaming
(237)(456) still carries the rows onto themselves. No way of ringing
that 2,124 in one block can preserve the symmetry of the six starts.
The example belongs to a full division into 36 round blocks.

- [Three 708s and the ten altered links](../../docs/pdf/three-708s.pdf)
- [The same join in reverse](../../docs/pdf/opposite-joins.pdf) · [Explore 55 sets of rows on table 11](https://ianmccul.github.io/erin-triples/exceptional-blocks.html)
- [Four copies of a 198](https://ianmccul.github.io/erin-triples/four-joins.html) · [Why the resulting 792 cannot be filled out to the extent](../../docs/pdf/four-joins.pdf)

## Starts

Fix the quarter-turn `2341657`, cycling 1234 and exchanging 5 and 6.
Count divisions with the bells labelled, keeping only the sets of rows
in the blocks. On the 34 known tables, **64,150 divisions** have their
blocks permuted by this turn. All admit symmetric starts. On 63,894 the
calls can agree as well. On the other 256 they cannot.

For a different test, take any complete cover and compare its six starts
with those in the renamed copy. Identify a six by the back four bells at
its even start. Count how many sixes have a different entry. Separately,
for each ordered front four count how many starts begin that way.

**If any front-four count changes**, the following bounds apply.

| Quantity | Lower bound for any cover | Minimum on the 34 known tables |
| --- | ---: | ---: |
| Sixes with a different entry | 44 | 112 |
| Ordered front fours with a different count | 32 | 88 |

Different coverings attain the two known minima. The general bounds
do not assume we have found every table.

If fewer than 40 counts change, either all agree or exactly 32 change.
In the latter case **at least 48 entries change**. The 32 counts come
in two lots of sixteen on two different sets of four bells. If one lot
moves by two and the other by one, the bound rises to 72 entries.

[Ring a 1,008 in twenty ways](https://ianmccul.github.io/erin-triples/rows-and-starts.html)
or [restore symmetry in forty blocks](https://ianmccul.github.io/erin-triples/restoring-symmetry.html).
The latter experiment measures how many entries we must alter to obtain
a symmetric ringing. That is a different measurement from comparing
a ringing with its own image.

## Patterns

[Seven copies of a 150](https://ianmccul.github.io/erin-triples/seven-150s.html)
sit at the points of the Fano plane. Each line joins three copies.
Select the three lines through one point to join all seven.
[See the drawing and calling](../../docs/pdf/seven-150s.pdf).

The [tetrahedron](https://ianmccul.github.io/erin-triples/tetrahedron.html)
has 486 rows at each corner and 180 at each edge. These account for
4 × 486 + 6 × 180 = 3,024 changes. The remaining 2,016 rows are in
twelve 30s, four 162s and four 252s. [How the divisions work](../../docs/pdf/tetrahedron.pdf).

## Repeating the checks

Unpack the [main collection](../../docs/downloads/rows-and-starts-checks.zip).
Its README lists short row checks separately from the longer searches.
For the quarter-turn results start with `census.md`, `known-gaps.md` and
`through43.md`. For the additional restrictions at 32 counts see
`small-counts.md`, `two-lots.md` and `overlap.md`. Checking the saved
inputs is quick. The `--replay` options described in the notes generate
fresh proofs and run an independent checker.

The [irregular parts collection](../../docs/downloads/irregular-parts-checks.zip)
has its own README, including two checks using standard Python.
