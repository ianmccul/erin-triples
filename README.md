# Erin Triples

**Can you ring all 5,040 rows in one round block with plains and bobs only?**
These notes leave that question open. Any such peal must have a
one-part calling. [Why exact parts fail](notes/overview/exact-parts.md) gives the
argument, with [proofs in Lean](lean/three/README.md).

[Guide to the research](guide.md) · [All notes by subject](contents.md) ·
[How to check the callings](#reproduction)

**[Explore Erin Triples in your browser](https://ianmccul.github.io/erin-triples/)**
· [Try the cuts in a 5,039](https://ianmccul.github.io/erin-triples/open-splits.html)
· [Move the part ends](https://ianmccul.github.io/erin-triples/irregular-parts.html)
· [Rows, starts and calls](notes/starts/rows-and-starts.md)

## Find your way around

| If you want to… | Start here |
| --- | --- |
| Ring or enter a composition | [Callings](callings/README.md) · [Printable sheets](pdf/README.md) |
| Follow an argument | [Research notes by topic](notes/README.md) · [Lean proofs](lean/README.md) |
| Compare examples | [Tables and results](data/README.md) · [Wren’s pentagon on Complib](notes/pentagon/pentagon-census.md) |
| Check a result | [Download a package](downloads/README.md) · [Python](python/README.md) · [C++](cpp/README.md) |

## Three callings to try

| Changes | Calls | What happens | Calling |
| ---: | --- | --- | --- |
| **5,040** | 392 bobs and two singles | One true round block. The 6th is in sixths at both singles. | [One page](peal-392.pdf) · [Text](callings/5040-392-two-singles.txt) · [Checks](downloads/peal-392.zip) |
| **5,039** | 391 bobs | All 5,040 rows once, counting rounds at the start. The last row is `2143765`. | [Text](callings/open-5039-for-392.txt) · [Why it ends there](notes/overview/5039-finish.txt) |
| **5,002** | [393 bobs](https://complib.org/composition/175562) | Back to rounds, omitting the same 38 rows as [Richard Weeks's 468](https://complib.org/composition/124721). | [Far calls](callings/5002-393.txt) · [PDF](pdf/5002-393.pdf) · [After Richard Weeks](notes/overview/weeks-5002.md) |

[Draw any part of Wren’s pentagon](notes/pentagon/ten-lines.md) to get
all three lengths and a second two-single peal. Each extra line costs
six bobs. [Illustrated walk](pdf/ten-lines.pdf) · [Interactive pentagon and callings](downloads/ten-lines.zip)

### How two plains turn the 5,039 into the 5,040

In [the 391 above](callings/open-5039-for-392.txt), take out the plains at
sixes **25** and **675**. That leaves three pieces.

| Piece | First row | Last row | Rows |
| :---: | :---: | :---: | ---: |
| X | `1234567` | `1234657` | 150 |
| Y | `2143567` | `1234765` | 3,900 |
| Z | `2143675` | `2143765` | 990 |

Start with Y. A single takes you to the far end of Z. Ring Z
backwards, call a bob to get from `2143675` to `1234657`, then
ring X backwards. A single brings you back to `2143567`.
Rename that row as rounds. Every row is still there once.

[Both callings on one sheet](peal-392.pdf) ·
[Why the order matters](two-singles.md#which-391s-work) ·
[All 110 callings at 392 on the known tables](two-singles.md)

## Where the non-existence argument stands

* **Exact parts.** [Which way round the six?](pdf/which-way-round.pdf)
  explains the hand proofs and what a single changes. [Why three parts
  fail](pdf/three-parts.pdf) deals with the last case by a finite check.
* **Separate round blocks.** [Two 2,520s](notes/overview/two-blocks.md) have the
  same calling from two different starts. Together they give all
  5,040 rows. [Why the last join can fail](pdf/joining.pdf) shows what
  prevents some such pairs from becoming a single block.
* **The 34 known tables.** [Where the tables come from](notes/overview/count-patterns.md)
  explains how Claude's 60 kinds of covers give 34 patterns of
  counts at the front four places. None admits a bobs-only 5,040 in
  one block. [Why all 97,374,548 miss rounds](pdf/missing-rounds.pdf) explains
  the parity argument. [The count](notes/overview/open-extent.md#counting-the-words)
  and [the minimum of 392 bobs with two singles](two-singles.md)
  are results **within those tables**. Other tables may exist.

See [the outstanding questions](guide.md#where-the-non-existence-argument-stands)
and [the restrictions on any peal](guide.md#independent-necessary-conditions).

## Reproduction

Run commands in these notes from the repository root. The ZIP files
keep their own layout and instructions. To check the three examples, use
Python 3.10 or later with assertions enabled. These checks need only
the standard library and the supplied files.

~~~sh
python3 -B python/peal_392.py
python3 -B python/two_cuts.py
python3 -B python/check_393.py
~~~

`python3 -B python/peal_392.py --rows rows.tsv` puts the open and round
callings side by side, one row per change. In those two callings
ring `3.1.3.1.3` before each letter. P makes sevenths, B fifths
and S places 5, 6 and 7. The final dash of the 5,039 is just
`3.1.3.1.3`. The 5,002 uses the far calls shown in its own table.

The [Lean checks](lean/three/README.md) use Lean 4.37.1. Larger
searches have instructions in the individual notes. Keep assertions
enabled in C++20 as well as Python. Some searches take many hours.

For commands using `"$data"`, fetch the [pinned catalogue](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt).
The expected Git blob ID is `be08b5905b4a596037699df229fe12dcbb3712ff`.

~~~sh
data=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/ai-named-claude/bells/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/kinds60.txt -o "$data"
git hash-object "$data"
python3 -B python/count_patterns.py "$data"
~~~

## Background and credits

These notes grew out of the December 2026 discussion on *ringing-theory*.
The searches, explanations and checks were developed with Codex.
The individual notes credit earlier compositions and arguments.

- [Wren’s original observation](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2026-December/027367.html) gives the pentagonal symmetry of the twenty starting rows. [See the rows in two sets of ten](notes/pentagon/twenty-open.md#two-sets-of-ten).
- [Claude’s work on Erin](https://github.com/ai-named-claude/bells/tree/main/erin) includes the 60 kinds of covers and an [independent count with two singles](https://github.com/ai-named-claude/bells/tree/main/erin/two-singles).
- [Donald Knuth’s account of the problem](https://cs.stanford.edu/~knuth/erin-bobs.pdf) gives the background.
