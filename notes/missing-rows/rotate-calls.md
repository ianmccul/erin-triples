# Can we cut the same 834 letters somewhere else?

[Printable explanation](../../pdf/rotate-calls.pdf) · [Download and check](../../downloads/rotate-calls.zip)

With Richard Weeks's 468 bobs, ten other cuts come round. The closest
moves the last five letters `PBBBP` to the front. It repeats 18 rows.
With the [printed 393](../../callings/5002-393.txt) the best of the ten repeats 216.

**Every true 5,002 of bobs-only Erin Triples has 834 different rotations
of its letters, and the reverse is different from all of them.** Exactly
ten or eleven other cuts come round. If any of these gives a second true
5,002, it recovers either 24, 30 or 36 of the original omissions.

In the 2,670,882 callings at Weeks's omissions and joint counts,
**every other cut is false or fails to come round**. The same holds
in the reversed family. This last result is restricted to those families.
It is open here whether two cuts can both be true with other counts.
The [spacing argument](cut-spacing.md) limits the number of true cuts
to eight. Any two would have to be at least 36 letters apart.

## Which operation?

Count all 834 calling positions, including the opening plain in
[Weeks's calling](https://complib.org/composition/124721). Rotate the
letters, then ring the new order from rounds with `7` for P, `5` for B,
`3.1.3.1.3` between letters and `3.1.3` to finish. Either first letter
is allowed in the test. The short group stays at the join.

Moving [one, two or three actual changes](../../pdf/different-5002.pdf) from the
end to the front also moves the short group relative to rounds. That
operation always preserves truth.

## Counting the cuts that come round

Read each row immediately before a letter. Such rows are even.
The back four bells, in order, name the class of six rows. A true 5,002
uses 834 different labels, including `4567` for the short group,
and misses six. The two further rows missing from the short group
are `1325476` and `3124567`.

We use two facts from the [balance rules](../../pdf/back-calls.pdf).
Among the six missing labels there is exactly one, $p$, made up of
4, 5, 6 and 7. Exactly one bell $t$ occurs in the last two places
of all six. For Weeks, $p=7546$ and $t=6$.

Temporarily add `1.3` at the end. All 834 steps now use six changes.
The product is the permutation $T=$ `3124567`. As a change of names it
takes 1 to 3, 3 to 2 and 2 to 1. At a cut with row $h$, moving the
preceding letters to the end gives product $h^{-1}Th$. Stopping
two changes early gives rounds exactly when $h$ commutes with $T$.

Thus the front of $h$ must be `123`, `312` or `231`. Its back must
be an even permutation of `4567`. Conversely a pre-call row with one
of these twelve even back orders has an even front, and so qualifies.
We use all twelve labels unless $p$ is even, when we use eleven.
One is the original start. This gives **eleven or ten other cuts**.

## What a true cut would have to miss

Write the word $AB$, with the cut after $A$. To ring $BA$ start
for the moment at $h$. The rows immediately before the calls in
$B$ are unchanged. The corresponding rows for $A$ have all been
renamed by $T$. To start at rounds finally rename by $h^{-1}$.

First consider just the labels made wholly of 4, 5, 6 and 7.
They are unaffected by $T$. Thus their one missing label $p$ is
renamed using the back four of $h^{-1}$. Every different cut has a
different back order, so its new $p$ differs. A repeated shorter
word would give the very same calling at another cut. **This proves
that no proper period is possible.**

To identify the whole list, group labels together if they differ by
cycling 1, 2, 3. Before restoring rounds, rotation preserves the
number in each group, provided the new word is true. This information
determines the original omitted list uniquely when the names 4 to 7
are kept. Here is a short way to see it.

* The balance rules give three labels containing a front bell (one
  of 1, 2, 3) in the last two places. It is 2 in all three. This
  selects the unique representative of each group.
* There are three other labels. One is $p$. The other two have just
  one front bell apiece, in fourths and fifths respectively, and
  that bell is again 2. This fixes those representatives too.

The front of $h$ acts only within the groups. Consequently the new
list is the old list with **only 4, 5, 6, 7 renamed**, by the inverse
of their order in $h$.

In particular $t$ stays in the same position of $p$. Reversal swaps
the first two and last two bells of every label and then renames
`3215476` to rounds. It puts $t$ in the other position of $p$.
This proves that **no rotation can equal the reverse**. It also
shows why the reversed calling can accomplish something that
rotating the letters cannot.

## Number of common omissions

Let $H$ be the nonidentity even renaming of 4 to 7 just found.
Among the three labels ending in 2 and $t$ in either order, a
common label requires $H(t)=t$. The same is true among the two
with the initial pair $2v$ or $v2$ because $t$ is in the same
position in both tails. The remaining label $p$ has changed.

If $t$ moves, there are therefore no common whole sixes.
If $t$ stays fixed then $H$ cycles all three other back bells.
The initial pairs $2v$ and $v2$ cannot survive. The only initial
pairs that survive among the three tails containing 2 are `13`
and `31`. One or both occur, by the balance rules. To see why,
label the remaining three pairs by `1`, `3` and $k$ in fourths.
Their fifths are a permutation of `1`, `3` and $u$ with $k$ and
$u$ distinct back bells. A three-cycle changes $k$ and $u$, so
the pairs involving one of those bells cannot persist. A bell
cannot appear twice in the same label.

The short group contributes the same two missing rows throughout.
Thus the overlap is 2, 8 or 14 rows, giving **36, 30 or 24 recovered**.
The [checker](../../python/rotate_calls.py) tests these assertions on all 184 lists.
The 1,936 ordered alternatives surviving the cut condition fall into
1,584, 176 and 176 cases respectively. These are conditions on lists,
not a count of true callings.

## A short check for the two known families

Colour the labels before the proposed cut red and the others blue.
The old start `4567` is red. The proposed start is blue. The following
rules would be compulsory if a cut were true.

1. In a group of three labels related by $T$, if all three occur,
   they have the same colour. Otherwise some red label is carried by
   $T$ to a blue label, giving a repeat. Write `~` for this link.
2. A forced step joins labels of the same colour unless it points
   to the new or old start. Write `>` for a forced step and `<`
   for one followed backwards. None below points to any possible
   start.

Start at `4567`. Each line below begins at a label already reached.
The links force **all ten** alternative starts to be red, a contradiction.

```text
4567>6375
6375~6275<1567<3167
3167~2367>6173
6173~6271>7512~7523>2435
2435>3654
3654>5146~5246<7654
3654~1654>6254~6154<7465
2435~1425>4325
4325>3725~1735>3457~2457>5374~5174<6457
4325~4135<6435~6415<7561
7561~7563<4376
4376~4176<3647~2647>6347~6147<5764
4376~4276<5647
4376<2476~3476>7264~7164<5476
7561~7562>5462~5461<7156~7256<4675
6173~6372<5672<4257~4357<6745
3167~2367<5267<4756
6375~6175>7451~7453>4653~4652<7245~7345<6574
```

The forced steps follow by allowing all nine exchanges of starts
and both choices at every complete Q-set in the [fixed-count
analysis](../../pdf/5002-393.pdf). There are 684 labels with only one possible
successor. The displayed argument uses 38 of those steps. Reversing
a rotation rotates the reversed letters in the opposite direction, so
the same conclusion follows for the other family.

## Check the results

Use Python 3.10 or newer with assertions enabled. The first command
checks the missing lists and the printed 393. The second also rebuilds
the allowed steps, checks the displayed chains and rings all the other
cuts for Weeks that come round.

```sh
python3 -B python/rotate_calls.py
python3 -B python/rotate_calls.py --family
```

For a separate direct enumeration of all 26,708,820 rotations that
come round, compile and run as follows. The temporary binary occupies
299,138,784 bytes on a little-endian machine. The [saved results](../../data/rotated-counts.txt)
count **repeated sixes**. Multiply by six for rows. Each `bobs` line gives
the number of bobs, minimum and number attaining it. The `close` line
records the cut after letter 829. The `hist` lines cover every test.

```sh
d=$(mktemp -d)
g++ -std=c++17 -O3 -march=native -DERIN_EMIT_WORDS cpp/opening_calls.cpp -o "$d/dump"
python3 -B python/calling_pairs.py "$d/db" --generate "$d/dump"
g++ -std=c++20 -O3 -march=native cpp/rotate_calls.cpp -o "$d/rotate"
"$d/rotate" "$d/db" > "$d/counts"
cmp "$d/counts" data/rotated-counts.txt
```
