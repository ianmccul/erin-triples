# Small edits to a 5,002

Take either [Richard Weeks's calling with 468 bobs](https://complib.org/composition/124721)
or the [printed 393](../../callings/5002-393.txt). Keep the calling positions, the start
and the finish. Change any **one to 44** of the 834 letters from plain
to bob or bob to plain. **No such change gives another true round
5,002.** In particular, moving at most 22 bobs cannot change the
omissions while keeping the number of calls.

The competing word is free to have any omitted rows, joint counts
or total number of bobs. The fixed start here means there is a call
position at the first change. Even its letter can be changed. Moving
the start one change earlier is a [different operation](../missing-rows/different-5002.md).
The [comparison within Weeks's counts and their reverse](../missing-rows/opening-calls.md)
gives larger distances subject to those restrictions.

[Two 396s](../round-blocks/two-switches.md) give a positive example. Each is the other's
only neighbour through 32 letter changes, at exactly 32. They leave
out the same rows.

## Put a gap before the next disagreement

Suppose the words differ at $k$ positions with $1\le k\le D$.
Mark these positions on a circle of circumference 834. Let the
clockwise gaps between successive marks be $g_1,\ldots,g_k$.
The numbers $k g_i-834$ sum to zero. Start at a mark just after
a minimum partial sum, including the initial sum zero among the
possibilities. Every partial sum in this cyclic order is nonnegative.
Thus the $j$th **further** disagreement must be at least
$\lceil 834j/k\rceil$ places from the first, hence at least
$\lceil 834j/D\rceil$.

Try every possible first mark. Change that letter and then, while
walking round, allow the next change only when its threshold has
been reached. There is at least one permitted mark for every
possible competing word. A word can have several permitted marks,
so count distinct answers separately.

## Follow the rows

Positions are numbered 0 through 833 in the program. The transition
to position 0, just after the opening letter, goes through `3.1.3`
before the letter. Every other transition goes through `3.1.3.1.3`
before its letter. Keep this unique short transition in place even
when the first marked disagreement is elsewhere.

All post-call rows are odd. Rename the bells so that the row just
after the first marked disagreement is one particular odd row.
The renaming is even and it preserves all changes. The altered
transition into that row can be undone, so we also know the last
post-call row before returning to the mark. These two rows are
reserved at the start. Walk forward, comparing the final step with
the reserved row.

For odd post-call rows, the last four bells identify the entire
six-row class. Never use a class twice. A path with 834 distinct
classes and the specified closure is true, since each full group
visits all six of its class, and the short one visits four distinct
rows of its own. Renaming the row before the opening call to rounds
recovers the usual convention. Check every positive answer again
by ringing from rounds with the actual changes.

## Check the calculation

The records below count recursive calls including roots actually
entered. A root whose two reserved rows belong to the same class
is rejected before recursion.

| Reference | Limit | Positions tried | Recursive calls | Other words |
| --- | ---: | ---: | ---: | ---: |
| 393 | 34 | 834 | 33,153,576,737 | 0 |
| 468 | 34 | 834 | 28,941,020,474 | 0 |
| 393 | 44 | 834 | 2,967,126,021,122 | 0 |
| 468 | 44 | 834 | 2,816,143,796,954 | 0 |

Use a C++17 compiler and Python 3.10 or later, with assertions
enabled. [The program](../../cpp/letter_distance.cpp) takes a name, a tag and
the 834 letters. It needs no list of possible omissions. [The driver](../../python/letter_distance.py)
checks the reference words and complete coverage of the roots.
The [records at 44](../../data/letter-44.txt) give the count separately for each
of the 834 positions for each calling. The first command checks the
recorded totals. The C++ calculation repeats the search.

~~~sh
python3 -B python/letter_distance.py data/letter-44.txt
build=$(mktemp -d)
g++ -O3 -std=c++17 cpp/letter_distance.cpp -o "$build/letters"
python3 -B python/letter_distance.py --control "$build/letters"
python3 -B python/letter_distance.py --emit >"$build/words"
"$build/letters" 44 0 1 834 detail <"$build/words" >"$build/log"
python3 -B python/letter_distance.py "$build/log"
~~~

To distribute the search replace `0 1` by `i s` for each residue
$i$ from 0 through $s-1$ and give the checker all the resulting
files together. The control test deliberately spoils each reference
in six ways. These include a change to either end, six equally
spaced changes, and changes straddling rounds. Each of the twelve
tests recovers its original calling and no other.
