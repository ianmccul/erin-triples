# Can we exchange finishes at the same row?

**There is one meeting at a course end.** Compare
[Richard Weeks's calling](https://complib.org/composition/124721)
with all 40 reversed 393s, keeping the usual start. Check the 59
whole course ends at their printed positions. Only one 393 matches
at any of them. It matches just once, at `2165734` after **2,100 changes**.

[Print the proof and calling](../../pdf/both-ways.pdf) · [Checking package](../../downloads/both-ways.zip)

[The 393 that meets Weeks](../../callings/5002-course25-393.txt) ·
[Grid for Complib](../../data/5002-course25-393.tsv) ·
[Calculation](../../python/both_ways.py)

The 393 rings 36 of Weeks's 38 omissions. The two that both leave
out, `1325476` and `3124567`, are forced by the [finish](../missing-rows/different-5002.md).
Can we change the omissions again by taking one calling to `2165734`
and coming home by the other?

| First 25 courses | Finish | Bobs | Rows repeated | First example | Change numbers |
| --- | --- | ---: | ---: | --- | --- |
| Weeks | 393 | 421 | 1,236 | `4261357` | 7 and 4,073 |
| 393 | Weeks | 440 | 1,242 | `4261735` | 7 and 4,369 |

Both come round. The bob totals already give them away. Each true
5,002 must have [a multiple of three bobs](../other-designs/near-extent.md#why-the-numbers-of-bobs-have-the-indicated-remainders).
The table counts changes 1 through 5,002, leaving out the initial rounds.

## The answer for every meeting of the two families

Take any of the **2,670,882** true callings at
[Weeks's counts and omissions](../overview/weeks-5002.md#precisely-what-is-minimal).
Take any of the same number in the opposite direction, reversing
the letters and keeping the start and finish. The two callings
can have different numbers of bobs. If they reach the same row at
the same change, exchange finishes. **Each resulting 5,002 is either
false or identical to one of its parents.** This holds at any row
and in either order.

There is an even more flexible test. Write down all the rows
immediately before calling positions, plains included, in four callings.

* Weeks and the [printed 393](../../callings/5002-393.txt) give a set $A$ of 870 rows.
* Their two reverses give a set $B$ of 870 rows.
* There are 378 in common, making 1,362 different rows in all.

Consider any true 5,002 which uses only these 1,362 rows before
its calling positions. **It must stay wholly within one of the two families.**
We can choose any order, use either call from any row, change the
number of bobs and try any set of omissions. This still gives only
the two familiar lists and a minimum of 393 bobs. In particular
a third list would require some other pre-call row.

## Checking the 1,362 rows

Label a pre-call row by its last four bells. There are 840 labels.
The union $A\cup B$ has one choice at 342 labels, two at 474 and
all three at 24. Use the [184 possible lists of omissions](../other-designs/near-extent.md#the-possible-lists)
in turn. Each list leaves 834 labels and we must take one row at each.

Start with rounds. Follow both possible arrows from each candidate.
As in the [check on Weeks's opening](../5002/course-prefix.md#why-only-those-two),
temporarily complete the last group with `1.3` and make an arrival
at `3124567` lead back to rounds. Disallow any other arrival ending
in `4567`. A required row rules out every alternative with its label.
Remove a row with no way in or no way out. Require a sole remaining
choice at a label, or a sole entrance or exit of a required row.
Keep doing this, dropping a list if any requirements conflict.

The calculation needs no branching. Exactly two lists survive.

| Six whole missing labels | Rows still possible | Rows already required |
| --- | ---: | ---: |
| `1726 2467 3126 4265 5326 7546` | Exactly $A$ | 798 |
| `1472 2547 3172 4675 5267 6372` | Exactly $B$ | 798 |

In each case the remaining 36 undecided labels have two choices
apiece. The counts are forced too. Name each joint by the front
four before a calling position. The row `abcdefg` uses joint `abcd` on
exit and `caeb` on entry, since the moves from that preceding
front are the only ways of getting here. For the entry to rounds
apply the rule to `3124567`. Every joint must have equal entry
and exit counts.

Group two undecided labels together whenever their choices touch
the same joint, taking connected components. This gives nine
groups of four labels. In each try the 16 choices and compare
the changes of entry and exit counts with the reference. Only
two settings balance, changing none or changing all four. In both,
each joint count stays the same. The 512 settings of the groups
leave 20 complete Q-sets apiece. This is exactly the
[fixed-count calculation](../missing-rows/opening-calls.md). In the other direction,
the same test gives the reversed table. The checker also enumerates
all possible sets at Weeks's counts directly and verifies that their
union and its reverse are precisely $A$ and $B$.

## Why a single splice can only copy a parent

Suppose a splice is true. Take the meeting point just before a
calling position. This costs nothing. Between any earlier meeting in a six
and the next calling position, all the changes are prescribed. A meeting
after the last calling position already has an identical finish.

The new composition belongs wholly to one family. The part borrowed
from the other must therefore have **every pre-call row in the
intersection** $A\cap B$. This includes the row of the meeting.
It is either a prefix from rounds or a suffix to rounds.

Walk forward from rounds, using only the 378 common rows. Do the
same backwards, starting from `3124567` with the two extra changes
restored. Stop before repeating a label. Both ways the maximal
strings, read in the direction of the walk, are

~~~text
PBPBBBB     PPPBPP     PPPBBBBPPPP
~~~

The three strings need not extend to compositions. The important
point is that a common piece is at most eleven calling positions long.
For each of these strings and each shorter prefix, try **all**
strings of that length, allowing even repeated rows and using all
2,520 even rows. Only the very same string takes us to the same
endpoint. The checker counts the ways of reaching each row in both
directions. So the piece borrowed from the other family coincides
letter for letter with what it replaced.

## Reproduce

With Python 3.10 or later and assertions enabled, run

~~~sh
python3 -B python/both_ways.py
~~~

The [program](../../python/both_ways.py) checks the 184 lists and the nine groups
in each direction, the two searches of common paths and the 40
course-end comparisons. It rings both exchanges at change 2,100
and checks the [calling](../../callings/5002-course25-393.txt) and
[grid](../../data/5002-course25-393.tsv). No SAT solver is needed.

The total of 2,670,882 in each direction can be checked separately
with a C++17 compiler. Each of the 512 choices of rows makes a
set of 834 calling positions. Mark the 60 that belong to the twenty free
Q-sets. Follow each fixed stretch between them and reject any case
with a separate circuit wholly inside the fixed stretches. The
[program](../../cpp/both_ways.cpp) tries all settings of the twenty switches
for each remaining case, including ones where too few are bobbed.
Follow the resulting permutation from one mark. Count it exactly
when all 60 marks are reached.

~~~sh
d=$(mktemp -d)
g++ -O3 -std=c++17 cpp/both_ways.cpp -o "$d/count"
python3 -B python/both_ways.py --count "$d/count"
~~~

This gives 40 callings with 393 bobs and 400 with 468 bobs in
each direction. It does not assume a lower bound on the number
of bobs. Changing the letters to their reverse gives the same counts
in the opposite direction.
