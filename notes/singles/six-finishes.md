# Six ways to finish 5,039 of Erin Triples

[Two pages with the calling](../../pdf/six-finishes.pdf) · [24 examples and four complete 5,040s](../../data/six-finishes.tsv) · [Checks](../../python/six_finishes.py) · [Download together](../../downloads/six-finishes.zip)

With plains and bobs only, the [short argument](../overview/5039-finish.txt)
leaves one possible last row that cannot be brought round. Allow
the ordinary single `567` as well and there are **exactly three**.
One single is enough to get either new finish.

Start at rounds at a six boundary. Count the initial rounds among
the 5,040 distinct rows. Each P, B or S represents `3.1.3.1.3` followed
by `7`, `5` or `567` respectively. For an open 5,039 ring 839 letters
then `3.1.3.1.3`. For a round 5,040 ring 840 letters.

| Singles in the 839 | Last row | What brings it round |
|---|---|---|
| Even | `2143657` | P |
| Even | `2143576` | B |
| Even | **`2143765`** | None |
| Odd | `2143567` | S |
| Odd | **`2143675`** | None |
| Odd | **`2143756`** | None |

The examples that close with P or B already contain two singles.
Whether either is possible with **no** singles is the open problem
of a bobs-only 5,040.

## Why these six are the only possibilities

Add a trial plain. Divide the original rows into 840 groups, each
consisting of the start of a six and the five rows before the next
calling position. In each group the front three and the pair in fourths and
fifths keep their membership.

A given bell occurs 720 times in each place. Among the 840 starts,
therefore, it is in the front three $3\times720/6=360$ times. If it
is in fourths $D$ times and fifths $E$ times, then
$D+E=2\times720/6=240$.

Each of P, B and S takes `abcdefg` to a row beginning `caeb`. So $E-D$
is the change in membership of the front four between rounds and
the trial row. It is at most one in absolute value and even. Thus
$D=E=120$ for each bell.

Give the places weights $3,2,4,1,0,0,0$. A bell gains four from
fifths, loses one from the front four and otherwise has no change.
Its total gain is $4\times120-(360+120)=0$. This puts `1234` back
in place in the trial row. Undo the plain to get `2143` at the front.
The single is even, every other change odd. The parity of the number
of singles now tells us which half of the table applies. Undo each
possible closing change on rounds to get the third column.

## Make all six from the 394

Use the [first calling](../../callings/erin-5039-callings.txt), printed in full on
page 2. Number the letters from one. Ranges include both ends. A dash
means the final five changes alone.

1. The original 394 from rounds ends at **`2143765`**.
2. Ring **1–531, S, 839 down to 533, dash** for **`2143675`**.
   Change 3,191 is `1234765`. The plain at letter 532 took us to
   `2143675`. A single takes us to the old last row `2143765`. Now
   read the last 1,848 rows in reverse order. This works because
   each call is self-inverse and `3.1.3.1.3` is a palindrome.
3. Reverse the 839 letters of step 2, then add the dash, for
   **`2143756`**. This reverses the path with the bells renamed to
   start at rounds. The new last row is the inverse of `2143675`.

To make the other three, first make a round 5,040 with **393 bobs
and two singles**. Read these ranges from the original 394, with no
dash.

    1–9   S   475 down to 33   P   839 down to 477   S   11–31   P

Putting plains at 32 and 840 closes two separate blocks of 192
and 4,848 changes. Cut the plains at 10 and 476.

| Cut | Before | After |
|---:|---|---|
| 10 | `2463571` | `4236751` |
| 476 | `4236571` | `2463751` |

Each column is a pair joined by a single. Ring the longer block
backwards, going in and out by these two singles. They are at 10
and 818 of the resulting 840.

Now omit any one letter, start at rounds with the next and read
cyclically up to the cut. Append the dash. We have cut a round
block at one change and renamed the bells. The missing letter brings
the result round. Choose P, B or S to obtain the other three endings
in the table.

## Check every example

Run `python3 python/six_finishes.py` with Python 3.10 or later. The script
uses the standard library. It checks all 15,120 local transitions
and the 5,040 distinct rows of every example. It reads the original
391, 394, 406 and 424, repeats the construction with each, and
compares all 28 results with [the table](../../data/six-finishes.tsv). Use
`--pdf` to check the typeset letters with `pdftotext` as well, or
`--write` to regenerate the table.

For comparison, [Plain Bob Triples](plain-bob-ends.md) has the same
counts with the usual calls, for a different reason. In Erin the
[argument about the bob count](bob-clock.md) assumes plains and bobs
only.
