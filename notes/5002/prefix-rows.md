# Counting all the finishes without a SAT solver

After the first **seven courses** of Richard Weeks, all **21,218**
finishes have the same 38 omissions. A full search on rows,
with no restrictions on the counts at joints, gives the same result
as the independent satisfiability checks.

Follow the first **eight courses** of
[Richard Weeks's original](https://complib.org/composition/124721).
At `5367124`, after 672 changes, there are **5,182** true ways to
finish the 5,002. The minimum of **423 bobs** is attained eleven
ways. [An example](../../callings/5002-weeks-423.txt) · [Grid for Complib](../../data/5002-weeks-423.tsv)

A different opening changes the count. After the first eight courses
of the [printed 393](../../callings/5002-393.txt), **11,150** finishes are possible.
Eight of them use 393 bobs. Again they all leave out Weeks's 38 rows.

This is a second way of [checking the continuations](course-prefix.md), using
only the individual rows before the calls. It needs neither a
catalogue of compositions nor a SAT solver.

## Reducing the choices

Temporarily put `1.3` after the final rounds so every calling position is
followed by `3.1.3.1.3`. The calling positions run from rounds to `3124567`.
Count the row just before each calling position. All 2,520 even rows are
available to try. Keep one bit per row saying whether we use it.
For each of the [184 lists of omitted labels](../other-designs/near-extent.md#the-possible-lists)
do the following.

* A label is the final four bells of a row. Exactly one of its
  three bits must be set, or none if it is omitted. Require rounds.
* The steps from `abcdefg` go to `bdafcge` or `bdaecfg`. Group
  sources by `bdac` and destinations by places 1, 2, 3 and 5.
  Each joint has three sources and three destinations. Each source
  misses one destination and these three exceptions are different.
  Line up each source with the destination it misses.
* On the destination side alone, take the bit of rounds at `3124567`
  and put a zero at rounds. This accounts for the two un-rung changes.
  Mark each given arrow of the opening. Require both its ends
  and remove both from this one matching problem. In particular
  the arrival at the end of the opening is required.

Write down the possible subsets at each joint. The two sides must
have equal size. With one on each side we must also avoid the
forbidden pair. With two on each side there is always exactly one
matching. Either both common diagonals are forbidden, forcing the
crossed matching, or just one is forbidden and determines both edges.
With all three on each side, the only possibilities are the three
plains and the three bobs. So there are just

$$
               1+6+9+1=17
$$

possible pairs of subsets. This includes the empty pair.

Keep these 17 possibilities, and the three possibilities at each
present label, as short lists. When a row bit is set or cleared,
delete the choices contradicting it on all relevant lists. Whenever
all remaining choices on a list agree on another bit, propagate that
bit in turn. An empty list rules out the case.

If anything remains undecided try both values of a bit. If one
trial fails the other is forced. Otherwise branch, keeping both
trials. To choose a branch the program looks at how much the two
trials forced. The limit on such probes affects only the order of
the search. There is no limit on the number of branches.

## From rows to the actual calling

The [C++ search](../../cpp/prefix_rows.cpp) outputs all surviving sets of rows.
The [Python check](../../python/prefix_rows.py) constructs both arrows at every
row directly from place notation. It tries every matching consistent
with the rows and with the prescribed calls. Only complete Q-sets
with no prescribed arrows can leave a choice. Following each choice
from rounds gives a finish exactly when all 834 rows are visited
before returning to rounds. A second circuit would leave part of
the extent unreachable.

The following totals are for the indicated numbers of calling positions
kept from Weeks, including plains. Each line is an independent
search through all 184 lists. The only list surviving in each is
`1726 2467 3126 4265 5326 7546`. All surviving sets of rows have
the same first-four counts, which are checked after the search.

| Keep | Search nodes | Row sets | Free Q-sets per set | Settings | Single circuits | Minimum |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 98 | 32,675,783 | 64 | 14 | 1,048,576 | 21,218 | 414 |
| 112 | 586,791 | 32 | 13 | 262,144 | 5,182 | 423 |
| 120 | 10,288 | 32 | 13 | 262,144 | 5,182 | 423 |
| 130 | 1,725 | 16 | 12 | 65,536 | 1,928 | 429 |
| 140 | 301 | 16 | 12 | 65,536 | 1,928 | 429 |
| 165 | 15 | 8 | 10 | 8,192 | 400 | 438 |
| 302 | 1 | 1 | 4 | 16 | 2 | 465 |

The search with 98 calling positions made 42,286,255,926 trials within those
nodes. In the separate search on the opening of the 393, 112
calling positions take 2,040,061 nodes and 2,594,733,816 trials. There
are 128 sets of rows and 14 free Q-sets on each. All 2,097,152
settings are tried. The greatest number of bobs among the
single circuits for that opening is 450, attained twice.

Sort the words alphabetically, one per line with LF endings.
The 21,218 callings have SHA-256
`aecd05b1a95eebb54d153912ee8322895d8b307f8961d57f17000c495b458806`.
The 11,150 callings with the other opening give
`b4f3a76af118a114ae7c5a5a2f03e84e3fcfcd4900ac9798c8a935e00aec091b`.
The 5,182 after eight courses of Weeks give
`9b87cecc40a966b8b670e92092d616435efbeae51114277591567b21ab4b116c`.
The counts for Weeks agree with the [table](../../data/weeks-choices.tsv)
from calling position 98 on. The last line
also has a [short direct argument](../../pdf/course-prefix.pdf#page=2).

## Reproduce

Use Python 3.10 or later and C++20. Keep assertions enabled. Use
`n=165` for a quick check or `n=112` for all eight-course finishes.
Use `n=98` to repeat the longer seven-course calculation. To try
the 393, set `n=112` and add `--name 393` to both Python commands.

~~~sh
d=$(mktemp -d)
g++ -O3 -std=c++20 -march=native cpp/prefix_rows.cpp -o "$d/count"
n=112
python3 -B python/prefix_rows.py --length "$n" --emit >"$d/input"
"$d/count" <"$d/input" >"$d/log"
python3 -B python/prefix_rows.py --length "$n" "$d/log"
~~~

The [checking package](../../downloads/course-prefix.zip) includes two complete
outputs for a quick check of the individual settings and final
totals. From within its directory run

~~~sh
python3 -B python/prefix_rows.py --length 98 weeks98.rows
python3 -B python/prefix_rows.py --length 112 --name 393 printed112.rows
~~~

These recheck the saved answers. Recompile and run the enumeration
as above to check that it omitted none.

To run one list at a time, give its number, 0 to 183, to the
executable. Give all the resulting files together to the Python
check. The second argument of the executable, if supplied, sets the
probe limit. Its default is 1,000.

At 834 calling positions each of the seven supplied callings gives one
set of rows and exactly one circuit. The controls use the same
two programs.

~~~sh
for name in 468 393 417 423 m01 m03 m05
do
  python3 -B python/prefix_rows.py --length 834 --name "$name" --emit >"$d/input"
  "$d/count" <"$d/input" >"$d/log"
  python3 -B python/prefix_rows.py --length 834 --name "$name" "$d/log"
done
~~~
