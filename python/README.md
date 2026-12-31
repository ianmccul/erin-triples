# Python checks and searches

[Erin Triples](../README.md) · [C++ programs](../cpp/README.md) · [Lean proofs](../lean/README.md)

Use Python 3.10 or later and keep assertions enabled. Run the commands
in the notes from the repository root. For example, to check the two
linked callings, the 393 and the examples with forty singles, run

~~~sh
python3 -B python/peal_392.py
python3 -B python/two_cuts.py
python3 -B python/check_393.py
python3 -B python/pentagon_census.py
python3 -B python/pentagon_cuts.py
~~~

These checks use the standard library. [The public row comparison](../notes/pentagon/pentagon-census.md#check-the-figures)
takes an optional folder of downloaded data.

| Start with | What it checks |
| --- | --- |
| [peal_392.py](peal_392.py) | The open 391 and the round 392, row by row |
| [open_5039.py](open_5039.py) | Other open extents |
| [ten_lines.py](ten_lines.py) | [Draw any part of Wren’s pentagon](../notes/pentagon/ten-lines.md), check the 71 shapes and ring all 284 callings |
| [open_symmetries.py](open_symmetries.py) | [Which 5,039s have at least three symmetries?](../notes/pentagon/open-symmetries.md) Recount all 72 shapes with [open_symmetries.cpp](../cpp/open_symmetries.cpp) |
| [eight_pairings.py](eight_pairings.py) | [Three possibilities at exactly eight pairings](../notes/pentagon/eight-pairings.md) and coverage of the solver tests |
| [pairing_circles.py](pairing_circles.py) | [Sixty circles give all the eights](../notes/pentagon/sixty-circles.md). Check 360 sets and 70 drawings. |
| [pairing_tables.py](pairing_tables.py) | [Wren’s five or the other ten](../notes/pentagon/five-or-ten.md), starting from the 34 tables alone |
| [symmetric_pairings.py](symmetric_pairings.py) | [Five or ten when the starts have a symmetry](../notes/pentagon/fewer-pairings.md). [Search inputs](fewer_pairings.py) · [Positive examples](low_counts.py) · [Separate SAT check](moving_bell.py) |
| [moving_twelve.py](moving_twelve.py) | [Thirteen pairings for a bell that moves](../notes/pentagon/moving-twelve.md). Rebuild 632 tests, repeat the exclusions and ring the 16 blocks. |
| [pairing_drawings.py](pairing_drawings.py) | [Where the 1,153 come from](../notes/pentagon/pairing-drawings.md). Draw lines or arrows to get all 840 starts and ring the round blocks. |
| [other_ten_blocks.py](other_ten_blocks.py) · [words_3690.py](words_3690.py) | [3,690 on the other ten pairings](../notes/pentagon/other-ten-blocks.md). Count the minimum callings and ring all 27,292 from rounds. |
| [four_looks.py](four_looks.py) | [Four back fours give the mark](../notes/pentagon/four-looks.md). Generate all eleven versions from six pentagons and check the four tests. |
| [combined_marks.py](combined_marks.py) · [three_bells.py](three_bells.py) | [Combining the eleven marks](../notes/pentagon/combined-marks.md). Check 1,024 lists, two example covers and each step of Wren’s hand proof. |
| [paired_directions.py](paired_directions.py) | [The two ways round a corner](../notes/pentagon/paired-directions.md). Check the 25,193 classes and repeat either stage of the search. |
| [position_rules.py](position_rules.py) | [Rules using two places](../notes/pentagon/position-rules.md). Count the lists without overlaps and repeat the 46 tests. |
| [common_sixty.py](common_sixty.py) | [Keep just the sixty](../notes/pentagon/common-sixty.md). Ring seven examples, check the 34 tables and test 5,559 rules. |
| [five_questions.py](five_questions.py) | [Which of the 22 lists is it?](../notes/pentagon/five-questions.md) Verify both bounds and build the offline key. |
| [repeat_starts.py](repeat_starts.py) | [Name two bells and see where they are](../notes/pentagon/repeat-starts.md). Check the group and the 3,367 searches. [Find the names](circle_key.py) from 120 or 840 starts. |
| [two_thirties.py](two_thirties.py) · [break_thirties.py](break_thirties.py) | [Two thirties for a marked bell](../notes/pentagon/two-thirties.md). Rule out the 22 lists for a peal or a true 5,039. |
| [paired_thirties.py](paired_thirties.py) | [Looking both ways](../notes/pentagon/paired-thirties.md). Test all 59,049 choices at one ending by two methods. |
| [four_4410s.py](four_4410s.py) | [Four 4,410s and twenty-one 30s](../notes/round-blocks/four-4410s.md), from the counts in table 11 |
| [marks_and_lines.py](marks_and_lines.py) | [Twenty-one blocks become one](../notes/round-blocks/marks-and-lines.md). Check all 273 joins in seven disjoint 234s and the fourteen remaining trials. |
| [fourfold_counts.py](fourfold_counts.py) | [Four symmetries force a known table](../notes/starts/fourfold-counts.md), seven searches and 145 examples |
| [majority_check.py](majority_check.py) · [keeping_symmetries.py](keeping_symmetries.py) | [Voting among sets of starts](../notes/starts/keeping-symmetries.md) and checking all 1,739 subgroups of the count symmetries |
| [same_starts.py](same_starts.py) | [182 open extents on the exact 840 starts of the 391](../notes/overview/open-extent.md#how-many-sets-of-six-starts) |
| [check_393.py](check_393.py) | The 5,002 and the lower bound on Weeks’s design |
| [saddleton_pair.py](saddleton_pair.py) | The rearrangement into two open extents |
| [count_patterns.py](count_patterns.py) | The 34 tables from [Claude’s catalogue](../README.md#reproduction) |
| [different_thirds.py](different_thirds.py) | [Different pairs in thirds](../notes/singles/different-thirds.md) and the minimum of 30 blocks at those counts |
| [count_peals.py](count_peals.py) | The [two-single enumeration](../two-singles.md), with C++ |

The programs share imports, so leave them together in this directory.
The supplied examples are in [callings](../callings/README.md) and
[data](../data/README.md). For an interactive Python session, start
`PYTHONPATH=python python3` from the root. Some of the larger
searches use additional libraries or a compiled solver. See the
[notes by subject](../contents.md) for the commands and assumptions.
