# Two 396s only 16 bobs apart

[Both callings](../../callings/5002-pair-396.txt) start with a plain at rounds,
use 396 bobs, and leave out [Weeks's 38 rows](../overview/weeks-5002.md).
Each is the **only other true 5,002 within 32 letter changes** of
the other, even allowing a different set of omissions, a different
number of bobs and a different first letter. Thus moving 16 bobs
takes one to the other and moving fewer cannot give a new 5,002.
This is a statement about these two callings with the short group
kept at the close. A [different pair](../../pdf/move46.pdf) moves 46 bobs
and recovers 36 of the missing rows.

## Change just two Q-sets

Look at the row immediately **before** each calling position. With either
calling we see exactly the same 834 rows, in a different order.
Here are the only six rows at which the call differs.
Count the opening plain as calling position 1.

| Row | Position in A | Call in A | Position in B | Call in B |
| --- | ---: | :---: | ---: | :---: |
| `2163745` | 388 | P | 388 | B |
| `1426573` | 481 | B | 789 | P |
| `2163457` | 610 | P | 696 | B |
| `1426357` | 696 | B | 567 | P |
| `2163574` | 748 | P | 481 | B |
| `1426735` | 789 | B | 429 | P |

With `2163` at the front put in three bobs. With `1426` at the
front take out three bobs. These are Q-sets. At each of the two
front fours the three successors are the same set of rows whether
we make three plains or three bobs. For instance at `2163` the
successors of the three rows in the order shown are `1324657`,
`1325674` and `1327645` with plains. With bobs they are `1327645`,
`1324657` and `1325674`.

To see why this still comes round in one block, cut after
each of these six calling positions. The five pieces between them
fit in the opposite order. Each piece goes **forwards**, with
only its last letter changed.

| Letters in A | Letters in B | Length |
| ---: | ---: | ---: |
| 389–481 | 697–789 | 93 |
| 482–610 | 568–696 | 129 |
| 611–696 | 482–567 | 86 |
| 697–748 | 430–481 | 52 |
| 749–789 | 389–429 | 41 |

There is a surprise when we compare the two callings *by position*.
They agree throughout calling positions **427 to 750**, although the actual
pieces are in opposite order. They ring the same 1,944 changes
starting at `7154326` and `7251463` respectively. Renaming `1234567`
to `2641537` takes every row of the first passage to the corresponding
row of the second. The calling comes back together at `4617235`
before calling position 790.

| Letters | Bobs in A | Bobs in B | Different letters |
| --- | ---: | ---: | ---: |
| 1–387 | 186 | 186 | 0 |
| 388–426 | 12 | 15 | 19 |
| 427–750 | 167 | 167 | 0 |
| 751–789 | 16 | 13 | 13 |
| 790–834 | 15 | 15 | 0 |

## How much can we change in the two passages of 39 letters?

Keep the common start, middle and finish. Fill the two gaps
freely, with any number of bobs. **A and B are the only answers.**
Even if we leave the middle free too there are just eight answers.
Five have 396 bobs, three have 393. All miss Weeks's 38 rows.

Here is a small calculation using the [same method as for the
420s](../missing-rows/move46.md). Fix just the first 387 and last 45 letters. The
402 calls still to be made take us from `2163745` to `4617235`.
Count both endpoints when listing the 403 rows we need.

* The known rows at the two ends, including the endpoints of the
  gap, use 433 different labels, the orders in the last four places.
  Just six of the [184 omission lists](../other-designs/near-extent.md) avoid them.
* For each list keep rows reachable from the first endpoint and
  able to reach the second, avoiding used and omitted labels in
  between. We get 388, 392, 393, 394, 400 and 403 distinct labels.
  Only Weeks's list has enough. It leaves 703 candidate rows.
* A row alone at its label must be used. Every row in the interior
  must have both a predecessor and a successor. Force a step when
  it is the only way in or out of a required row. Delete conflicting
  rows and steps. Repeating leaves one row at each of the 403 labels
  and 378 forced steps.
* The other 24 steps form eight Q-sets. At each, only three plains
  or three bobs give distinct successors. Try all 256 settings and
  keep the paths reaching the end only after all 402 steps.

Read the settings in order of the first four bells **before**
the call, `1243 1426 2163 2614 3641 4136 4312 6234`.

| Settings | Bobs | Letters differing from A | Keeps the middle |
| --- | ---: | ---: | --- |
| `BBPBPBPP` | 396 | 0 | A |
| `BPBBPBPP` | 396 | 32 | B |
| `PBPPBBBP` | 396 | 124 | |
| `BBPPPBBP` | 396 | 128 | |
| `PBPPBPBB` | 396 | 136 | |
| `BBPPPBPP` | 393 | 163 | |
| `PBPPPBBP` | 393 | 173 | |
| `PBPPBPBP` | 393 | 177 | |

## Removing the restriction on the two ends

[Search by letter distance](../other-designs/letter-distance.md) with all 834
positions free. For each reference the only positive result at
distance 1 through 32 is its partner. The calculation visits
16,784,567,127 recursive calls from A and 17,001,550,601 from B.
The [comparison within the two known families](../missing-rows/move46.md) also
finds this pair, together with its reversal, as the closest.

## Check

The [Python calculation](../../python/pair396.py) alone verifies the rows, the
rearrangement and the eight fillings. The C++17 search repeats
the unrestricted distance check. Use Python 3.10 or newer and
keep assertions enabled throughout.

~~~sh
python3 -B python/pair396.py
d=$(mktemp -d)
g++ -std=c++17 -O3 cpp/letter_distance.cpp -o "$d/letters"
python3 -B python/letter_distance.py --names f1,f2 --control "$d/letters"
python3 -B python/letter_distance.py --names f1,f2 --emit >"$d/input"
"$d/letters" 32 0 1 834 detail <"$d/input" >"$d/output"
python3 -B python/letter_distance.py --names f1,f2 "$d/output"
~~~
