# Recovering all 38 omissions from half the rows

Take a true round 5,002 of Erin Triples with plains and bobs. Count
changes **2, 4, 6, …, 5,002**. On each, read the three bells in
**4th, 5th and 6th place**. Six triples occur fewer than ten times.
Those triples determine all 38 missing rows, even if we do not know
where in the six the ringing began.

[Worked examples and hand proof](../../pdf/odd-places.pdf) ·
[Checking package](../../downloads/odd-places.zip) · [The four lists](../../data/5002-four-lists.tsv)

| Start and direction | Six even triples | Six odd triples | Weeks's omissions rung |
| --- | --- | --- | ---: |
| [Printed 393](../../callings/5002-393.txt) | `172 246 312 426 532 754` | `136 245 356 427 576 716` | 0 |
| [Reversed letters](../../callings/5002-reversed.txt) | `147 254 317 467 526 637` | `132 257 362 412 527 645` | 36 |
| [One earlier](../../callings/5002-earlier.txt) | `154 237 347 467 516 627` | `157 261 321 431 517 645` | 38 |
| [Two earlier](../../callings/5002-two-earlier.txt) | `146 231 371 416 521 754` | `145 256 326 417 576 736` | 32 |

All four use 393 bobs. The first and [Richard Weeks's original](https://complib.org/composition/124721)
have the same omissions. [Where to start](../../pdf/different-5002.pdf)
explains the differences. [All 210 tallies](../../data/one-stroke.tsv) give
the check for either stroke.

A tally on one stroke is normally twelve. Each whole missing six costs
three from one tally. The one remaining missing row on this stroke
costs one more. The only tally not divisible by three is `456` if
you took even changes and `547` if you took odd changes. It scores
eleven, or eight in four of the 368 cases on each stroke.

If you already know the stroke, write just the six triples with
scores under ten. If you don't, keep *every* tally under twelve.
In 352 cases the same six triples, interpreted on the opposite
stroke, can give a different answer.

## Two different ways to recover the rows

**Taking a single stroke.** At Weeks's omissions the first and
second figures of the six triples each omit the 6. The only
two-way arrow from a low bell to a high one is `24` going out and
`42` coming back. Use the rule on page 2 of the
[proof](../../pdf/odd-places.pdf) to supply the missing seventh bell at each
triple. This gives the six endings `1726 2467 3126 4265 5326 7546`.
Each gives three even and three odd rows. Add `1325476` and `3124567`.

**Taking all the rows in any order.** If the strokes are mixed up,
read places **1, 3, 5 and 7** on all 5,002 rows. Mark any order
that occurs fewer than six times. For example `1752`, `7452`
and `4152` make the triangle `1→7→4→1` at `52`. In Weeks's example
this is enough, once we know the common bell 6, to obtain the six
missing rows with even ending `5326`. Page 5 of the proof gives the
recipe, including how to recognise the two extra rows.
[All 840 tallies](../../data/odd-places.tsv)

Both methods use just the [three balances on omitted groups](../other-designs/near-extent.md).
They do not require any of the known count patterns, or a search
through callings. In particular the recipes work on all **368**
candidate lists, 184 for each possible pair of extra rows. There
is no assertion that each list can be realised by a round block.

## How many places are needed?

These comparisons use all 368 candidate lists and keep the exact
tallies, ignoring order. They concern fixed places read every time.

* On a specified stroke no pair of places gives more than 184
  different results. Three places suffice as above.
* On both strokes together no triple of places gives more than 192
  different results. Exactly twelve choices of four places distinguish
  all 368 lists. Take two places from 1–3, one from 4–5 and one from
  6–7. For places 1, 3, 5, 7 the distinct marks alone suffice.
  There are 38 marks on 336 lists and 37 on the other 32.

For each of the 67,528 unordered pairs of lists, sum the absolute
differences between the tallies. On a known stroke the least
distance is 12, attained by 364 pairs. On odd places of every row
it is 24, attained by 276 pairs. Subtracting a reading changes
the vector by one unit and miscopying a reading by at most two.
The triangle inequality therefore gives the following guarantees.

| Input | At most this many wrong readings | Or this many dropped readings |
| --- | ---: | ---: |
| Places 4, 5, 6 on a specified stroke | 2 | 5 |
| Places 1, 3, 5, 7 on all rows | 5 | 11 |

Mixtures are allowed if twice the number miscopied plus the number
dropped fits the right-hand column. This assumes the stroke was
selected **before** any readings were lost. Above these limits an
incorrect list might be closer. These procedures infer omissions
under the stated assumptions. They are not tests of truth.

## Run the checks

With Python 3.10 or later and the standard library, use the commands
below. Give the input one order per line. With `--read` a full row
is also accepted in place of a reading. Include rounds just once
when taking both strokes or the even changes. Omit rounds when
taking the odd changes.

~~~sh
python3 -B python/one_stroke.py
python3 -B python/one_stroke.py --example printed > triples
python3 -B python/one_stroke.py --read triples
python3 -B python/one_stroke.py --example reverse --stroke odd > odd
python3 -B python/one_stroke.py --read odd --stroke odd
printf '%s\n' 172 246 312 426 532 754 > six
python3 -B python/one_stroke.py --marks six
python3 -B python/one_stroke.py --table | cmp - data/one-stroke.tsv

python3 -B python/odd_places.py
python3 -B python/odd_places.py --example printed > orders
python3 -B python/odd_places.py --read orders
python3 -B python/odd_places.py --table | cmp - data/odd-places.tsv
~~~

Use `--stroke odd` with `--marks` for the six odd triples. On `--read`,
specify the stroke for error correction. For odd places use
`odd_places.py --marks` with the file of distinct marked orders.
All four examples can be generated as `printed`, `reverse`, `earlier`
or `two-earlier`. Both checkers verify the reconstructed rows against
independently generated candidate lists. The `--example` commands
ring the full changes starting from the [printed calling](../../callings/5002-393.txt).
