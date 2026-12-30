# Can a ringer tell which 5,002 it is?

Suppose the conductor loses the calling for
[the 393](../../callings/5002-393.txt). Two ringers remember where their bells
were at every change. Could they have rung exactly those lines in
some *other* true 5,002 of Erin Triples with bobs only?

**No, whichever two bells they rang.** The answer is the same for
[Richard Weeks's 468](https://complib.org/composition/124721).
This calculation allowed every set of missing rows. With a
restriction on those rows and the counts at the joins, **one
ringer** can do it with much less information.

[Print the explanation](../../pdf/two-lines.pdf) · [Programs and data](../../downloads/two-lines.zip)

## What one bell can tell us

Number the **bobs only**, beginning with 1. The treble in the
printed 393 makes fifths at these 58 bobs.

~~~text
 10  12  16  19  26  30  34  37  48  51
 55  69  71  79  90  93  97  99 113 122
124 134 138 148 174 178 181 192 195 201
209 211 214 225 228 232 258 268 272 282
284 287 298 301 305 320 322 326 329 340
351 355 358 369 372 376 380 391
~~~

This list alone identifies **both the calling and the bell** among
all [2,670,882 callings with Weeks's counts and omissions](../overview/weeks-5002.md)
and all their [reverses](different-5002.md). Use the usual start
with the first calling position at the first change and finish `3.1.3`.

We do not have to tell the checker the total number of bobs, the
number of intervening plains, or which way we are reading the
calling. The same statement holds for **each** of the seven bells
in **each** of the 5,341,764 callings. The lists have between 49 and
73 entries. There is also a second way to number the list, just as
effective.

| Which positions are numbered? | First ten entries for the treble |
| --- | --- |
| Just the bobs | 10, 12, 16, 19, 26, 30, 34, 37, 48, 51 |
| All 834 positions, including plains | 15, 20, 25, 30, 43, 56, 69, 74, 91, 96 |

The second version can be read off the treble's line alone. At a
calling position a bell stays in fifths only when there is a bob.
Thus two different callings in this collection must give **all
seven bells different work**. For the first version the ringer
also needs to hear and count the bobs.

### How this was checked

The [fixed-count argument](../overview/weeks-5002.md#precisely-what-is-minimal)
leaves nine groups of four sixes that can be exchanged independently,
and ten pairs of Q-sets. For each pair call `BP`, `PB` or `BB`.
Two plains would leave a separate block of 32 sixes. Keep only
the settings that join all the sixes in one circuit.

[The program](../../cpp/one_bell.cpp) rings each of these callings from
rounds in both directions, using the place notation. It checks
the 834 different last fours after calls and the return to rounds
after the final `3.1.3`. It records the bell that actually made
fifths at each bob.

For either system of numbering, replace a list $I$ by the integer

$$
            \sum_{i\in I} 3^{i-1} \pmod {2^{64}}.
$$

Sort all $7\cdot 5,341,764 = 37,392,348$ numbers. There are no
equal neighbours, in either calculation. Equal lists would
necessarily have equal numbers. Thus the check is conclusive
even though taking the remainder can in principle give the same
number for different lists. On an identification request we
also compare the lists themselves.

## What if the missing rows can change?

Keep **two** particular bells in exactly the same places at every
change. We made 21 tests for each of 43 reference callings.

| Reference | Callings | Pairs tested | Pairs with any other answer |
| --- | ---: | ---: | ---: |
| Richard Weeks, 468 bobs | 1 | 21 | 0 |
| The [423](../../callings/round-5002.txt), read in the usual direction | 1 | 21 | 0 |
| The [417](../../callings/reverse-calls.txt), also in the usual direction | 1 | 21 | 0 |
| Every minimum at Weeks's specified counts and omissions | 40 | 840 | 0 |
| Total | 43 | 903 | 0 |

The other calling could have **any** omitted rows, any counts and
any number of bobs. In particular, to change the omitted rows of
the printed 393 or of Weeks's own 5,002, **at least six bells
must change their work**. We have not proved that one fixed line
is enough in this unrestricted comparison.

### Why two lines are useful

At a plain the last three bells in `abcdefg` become `feg`.
At a bob they become `egf`. The first four positions change in
exactly the same way, to `badc`. So the two ringers can distinguish
the calls if either bell is in the back three. Only when **both
bells are in the front four** can we change the call without
disturbing either line.

For example, at the first change of the 393 the alternatives from
rounds are `2143657` and `2143576`. The treble and second do the
same thing either way. For this pair the 834 letters include
238 places where we have to consider both answers.

Cut immediately before each of these undecided calls and read
round through the finish. Between cuts, from immediately after
one undecided call to just before the next, all changes are now
known. Any other version of a piece has to be the very same rows
with some bells renamed. The two watched bells must retain their
names. The renaming must be even, since every row at a given
change number has the same parity. That gives just $5!/2=60$
possibilities for each piece.

* At a cut we can carry on using the same names. Or we can
  undo the old call and take the other one. This cycles the
  names of the last three bells and determines the new
  renaming. Going backwards gives the inverse cycle.
* The piece containing the row after the last call is fixed.
  The last three changes back to rounds force that row to be
  `3215476`.
* Look at the **last four bells immediately after each call**.
  They must all be different ordered fours. Each such row is
  odd, so its last four label one class of six under the
  alternating changes `3` and `1`. A repeat would use that
  class twice, even if one visit were the short final piece.
  Conversely this test and the fixed finish give truth.

[The search](../../cpp/two_lines.cpp) gives every piece its list of
possible renamings. Whenever the list shrinks, remove any
impossible neighbours on either side. A piece with only one
choice left also rules out every choice anywhere else that
repeats one of its last fours. If no more can be removed,
pick any undecided piece and try **every** remaining choice.
Thus no alternative is lost. The [recorded search](../../data/two-lines-results.tsv)
visited 51,438,589 nodes over the 903 comparisons. Each comparison
gave the starting calling as its sole answer.

### Starting elsewhere in the six

The [end argument](../other-designs/near-extent.md#the-two-ends-of-the-block)
allows zero, one, two or three changes before the first call.
The possibilities are the empty sequence, `3`, `1.3` and `3.1.3`.
Each of our reference callings has a plain at **both** ends.
For each starting position, test the other three positions
with either first call. Before the earlier of the two second
calls, every bell has already done something different.
[The Python check](../../python/two_lines.py) makes these short comparisons.

If we both start at the same position, move the opening fragment
to the end and name the new start rounds. That fragment has the
same internal changes in both callings. Hence two matching lines
would still match, possibly with new names. Likewise reversing
the order of the letters means reading the changes backwards
from `3215476`, then reading the last `3.1.3` backwards and
renaming the start to rounds. The same two-line result therefore
holds for each of the 43 in **either direction at any of the four
starts**. The one-bell lists above use the usual start.

## Repeating the checks

Use Python 3.10 or later and a C++20 compiler with assertions
enabled. The Python scripts need only the standard library.
Run these commands from the repository root. In the extracted ZIP,
omit `python/` and `cpp/`.

~~~sh
python3 -B python/two_lines.py
c++ -std=c++20 -O3 cpp/two_lines.cpp -o two_lines
python3 -B python/two_lines.py ./two_lines --reference 393 --pair 12
python3 -B python/two_lines.py ./two_lines
~~~

The first command checks the reference words, start positions
and recorded results. The third repeats one search. The last
repeats all 903 and takes much longer. The identifiers `m01`
through `m39` name the other minimum callings in the order
returned by [Erin5002](../../python/erin5002.py).

~~~sh
c++ -std=c++17 -O3 cpp/one_bell.cpp -o one_bell
python3 -B python/one_bell.py --bobs
python3 -B python/one_bell.py ./one_bell --bobs
python3 -B python/one_bell.py ./one_bell --bell 7
~~~

Either invocation with the executable repeats both numbering
checks, using about 600 MB, then looks up the chosen example.
Use `--find` followed by a complete increasing list of numbers
to identify an unknown bell and calling in this collection.
Add `--bobs` to count only bobs. A list with no match says
nothing about callings outside the collection.
