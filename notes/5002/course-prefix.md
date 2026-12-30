# How long can we follow Weeks?

Keep the first seven courses of [Richard Weeks's 5,002](https://complib.org/composition/124721)
exactly as called. **All 21,218 true finishes miss the same 38 rows.**
There is still a saving of 54 bobs available. Exactly 25 of the
finishes have **414 bobs**, the minimum with this opening.

[Print the argument](../../pdf/course-prefix.pdf) · [Checking package](../../downloads/course-prefix.zip) ·
[414 bobs](../../callings/5002-weeks-414.txt) · [Grid for Complib](../../data/5002-weeks-414.tsv)

A [different 393](../../callings/5002-course25-393.txt) and Weeks arrive at the
same 25th course end by different routes. [Exchanging finishes](../repetition/both-ways.md)
there makes both callings false.

Start Erin Triples from rounds, plains and bobs only, with a
calling position at change one. The last changes are `3.1.3`. Count plains
as well as bobs when numbering the calling positions. The first seven courses
are `a b c d e f g` in Weeks's notation. They end at `1756324` after
588 changes, 98 calling positions and 56 bobs. All 21,218 finishes continue
with a bob and two plains. The next position is the first place
where they can differ.

| Keep this many calling positions | Last row of opening | True finishes | Least bobs | At minimum | Grid |
| ---: | --- | ---: | ---: | ---: | --- |
| 98 | `1756324` | 21,218 | [414](../../callings/5002-weeks-414.txt) | 25 | [TSV](../../data/5002-weeks-414.tsv) |
| 102 | `2437651` | 10,474 | [417](../../callings/5002-weeks-417.txt) | 27 | [TSV](../../data/5002-weeks-417.tsv) |
| 112 | `5367124` | 5,182 | [423](../../callings/5002-weeks-423.txt) | 11 | [TSV](../../data/5002-weeks-423.tsv) |
| 165 | `1574263` | 400 | 438 | 5 | |
| 301 | `7345261` | 6 | [456](../../callings/5002-weeks-456.txt) | 1 | [TSV](../../data/5002-weeks-456.tsv) |
| 302 | `3572461` | 2 | [465](../../callings/5002-weeks-465.txt) | 1 | [TSV](../../data/5002-weeks-465.tsv) |
| 398 | `6137425` | 1 | 468 | 1 | |

[Changes in the count](../../data/weeks-choices.tsv) · [Numbers by bob count](../../data/weeks-by-bobs.tsv) ·
[One example at each new minimum](../../data/weeks-variants.tsv)

The counts from 98 on allow **any** omissions, any first-four counts
and any total of bobs. For smaller openings the tables give counts
within Weeks's [prescribed counts and omissions](../overview/weeks-5002.md#precisely-what-is-minimal).
In particular 393 is a minimum under those restrictions. The
[other 393](../../callings/5002-second-393.txt), which recovers 36 of Weeks's missing
rows, departs from Weeks at the second calling position.

## Just two ways home

Keep 302 calling positions, through the eighth of course 22. The next **95**
are forced. At `3641725` a bob gives Weeks's finish. A plain gives
the alternative with 465 bobs. These are the only two ways home.
Calling position 302 matters. With one fewer fixed there is even a finish
with 456 bobs.

Use Weeks's numbering throughout. Write down his 834 letters, including
the plains. To get the alternative follow the pieces in this order.

~~~text
1–397   P   722–804   P   399–720   P   806–834
~~~

The plains replace the bobs reached at `3641725`, `3641572` and
`3641257`, in that order. Three joins change. All the work between
them is intact.

### Why only those two?

Look at the row **before** each calling position. These rows are even.
Their last four bells label the classes of six. Six classes are
absent. Every other label has exactly one row, including `4567`,
represented by rounds. There are three possible even rows per label.

From row `abcdefg` the next pre-call row after a plain is `bdafcge`
and after a bob is `bdaecfg`. These follow by ringing `7.3.1.3.1.3`
or `5.3.1.3.1.3`. For the last step imagine putting back `1.3`
after rounds, reaching `3124567`. Treat just that arrival as a
return to the start. Disallow any other arrival with `4567`.

There are [184 possible lists of absent classes](../other-designs/near-extent.md#the-possible-lists)
before reading the opening. Only 16 avoid the labels already seen
through arrival at `3572461`. For each list, fix the arrows in the
opening and repeatedly apply the following rules.

1. Cross out rows with absent labels. A required row rules out
   the other two rows with its label. A present label with one
   row left requires it.
2. Cross out a row without a possible predecessor or successor.
   If a required row has just one possible neighbour on either
   side, force that arrow and both endpoints. A forced arrow
   rules out any other arrow with the same source or destination.
3. Discard the list if a required row disappears, a present
   label runs out of rows or two rows with a label are required.

[The small calculation](../../python/weeks_finish.py) leaves one list,
`1726 2467 3126 4265 5326 7546`, exactly Weeks's. It fixes all
834 rows and all but 12 of the arrows. Here are the 12 as four
Q-sets. A bob at number $i$ leads to $i+1$. The last column shows
the destinations for plains, in the same order as the sources.

| Front four | Numbers before the calls | Plains lead to |
| --- | --- | --- |
| `1342` | 422, 490, 558 | 559, 423, 491 |
| `4312` | 314, 647, 679 | 680, 315, 648 |
| `4136` | 592, 705, 821 | 822, 593, 706 |
| `3641` | 398, 721, 805 | 722, 806, 399 |

In each line mixing plains and bobs would give one destination
twice. Taking three plains on the first line shuts off 423–490
as a separate circuit. The second line would shut off 648–679.
Once that line is bobbed, plains on the third would shut off
593–705. So the first three lines must be bobbed. The last line
can be taken either way and the two routes above trace both
circuits. The program also tests all sixteen settings.

After only 165 calling positions the same rules leave one of 54 lists,
with 822 rows required and 846 possible. Allowing all joint counts
leaves eight sets of rows and ten free Q-sets on each. Of the
8,192 settings exactly 400 are single circuits. This calculation
and the one for 302 require only Python's standard library.

The [independent search without a SAT solver](prefix-rows.md)
also recovers the 5,182 possibilities for eight courses. Using
eight courses of the printed 393 instead gives **11,150** finishes,
all with the same omissions.

## Going back to seven courses

There are now two ways to check the result. A direct
[search using the rows](prefix-rows.md) tries all 184 lists and
allows all sizes of matching at every joint. After 32,675,783
search nodes there are only 64 possible sets of rows. Every set has
Weeks's counts and omissions. Only C++20 and Python are needed.

The second route uses two satisfiability checks before the final
count. The solver's UNSAT answers now have the independent check
above. There is no separate checked SAT proof file.

**Could the omissions change?** Give each possible even row a yes/no
variable and each possible arrow another. Pick one missing list.
Require one row at each present label and none at each absent label.
Each selected row needs exactly one arrow in and one out. Every
selected arrow requires both its endpoints. Require the 98 arrows
of the opening. Forbid a circuit of seven plains or five bobs,
which would close too soon. Longer separate circuits may remain.
Every true finish satisfies these conditions.

Excluding Weeks's list leaves 76 candidates avoiding the 98 labels
at the calling positions. Requiring the arrival at `1756324` immediately
eliminates two more. The first calculation includes those two and
rules out all 76 together.

**Could the counts change?** Now fix the missing list. Count each
order of the first four bells just before the 834 calling positions. These
give the same information as the usual counts at the starts of
sixes, since `abcd` becomes `badc` after either call, including
the call into the short group. If a count differs from Weeks's,
some count must increase because the total stays 834. For each
front four with old count $n$, try every choice of $n+1$ rows
there. Insist that at least one such choice is present. This
second calculation again returns UNSAT.

**Count what is left.** For each front four, list all ways of
matching the required number of rows to their successors. Keep
the calls in the opening. There are three sources, three possible
destinations and two arrows from each source. Also make a list
of the possible rows at each suffix. If every option on any list
uses a row, require it everywhere. If none uses the row, exclude
it everywhere on lists that mention it. Remove incompatible options
and repeat. When still undecided, try each possibility at a suffix.

This gives 64 sets of pre-call rows. With the rows fixed, every
matching is forced except at 14 complete Q-sets on each set of
rows. Each permits three plains or three bobs. Of the
$64\cdot2^{14}=1,048,576$ settings, exactly 21,218 form one
circuit. The [direct count](../../python/count_finishes.py) agrees with
[filtering the 2,670,882 callings](../../python/weeks_choices.py) at Weeks's
counts, at every opening length from 98 through 834.

## Reproduce the calculations

Use Python 3.10 or later with assertions enabled. These quick checks
use the supplied examples and no installed packages.

~~~sh
python3 -B python/weeks_choices.py
python3 -B python/weeks_finish.py --earlier
python3 -B python/count_finishes.py --length 165 --free
python3 -B python/count_finishes.py --length 98
python3 -B python/course_prefix.py --encoding all
~~~

The enumeration with 98 calling positions above fixes Weeks's counts and omissions.
The [C++20 search with `n=98`](prefix-rows.md#reproduce) justifies
those inputs independently. The following two SAT tests do that too. Use Python with `python-sat` available. The original
runs used `python-sat` 1.9.dev27 with Kissat 4.0.4. Allow time
for the searches. The controls include all seven example callings,
forcing the full letters while allowing the original list and counts.

~~~sh
python3 -B python/course_prefix.py --controls --encoding all --name all
python3 -B python/course_prefix.py --encoding calls --solve kissat404
python3 -B python/course_prefix.py --encoding counts --solve kissat404
~~~

The `calls` and `counts` instances have 42,876 and 34,225 clauses.
For another solver use `--dimacs input.cnf` in place of `--solve
kissat404`, separately for each case. A third encoding, `joints`,
derives the arrows directly from place notation. It uses only the
17 possible pairs of subsets at each joint after removing the
prescribed arrows, and allows even short separate circuits.

The first two SHA-256 values identify the input files. The third
uses the 21,218 callings in alphabetical order, one per line with
LF endings.

~~~text
calls   7c7d0edbbfc376d4f3a83abb1e0235eb45e122fbac499ed201a5e48c3a718d76
counts  3d8b11a15e87f82cccd240ad8180e063a238c085222000f936461b4bbaeef252
words   aecd05b1a95eebb54d153912ee8322895d8b307f8961d57f17000c495b458806
~~~

To rebuild the larger tables for every opening length from zero,
use the full research directory, a C++17 compiler and 300 MB of
temporary storage.

~~~sh
d=$(mktemp -d)
g++ -std=c++17 -O3 -DERIN_EMIT_WORDS cpp/opening_calls.cpp -o "$d/dump"
python3 -B python/calling_pairs.py "$d/db" --generate "$d/dump"
python3 -B python/weeks_choices.py --database "$d/db"
~~~
