# Four back fours give the mark

[One-page guide](../../pdf/four-looks.pdf) · [Compare all eleven versions](../../data/pairing-rotations.tsv) · [Check the rule](../../python/four_looks.py)

For the ten pairings complementary to Wren's five, the [34 count
tables](five-or-ten.md) give eleven versions of the 120 six starts
with 7 in sixths. Six are marked by a bell, five by a missing
pairing. **Any four of the five tests below identify the version.**
They also tell us how to write out the full list, including the
60 rows where the mark makes no difference.

This is a way to recognise the known versions. To test a proposed
new example one must compare all 120 rows. We have no assumption
that every solution with ten pairings has this form.

## Try it on one pentagon

Use the even starts. Name the bells so the missing pairings are
those in the last column. Put 5 at the centre of the pentagon
`1 2 6 3 4`. For each back four listed, colour the corner if its
bell is in thirds. Otherwise it will be in seconds.

| Corner | Back four | Colour | Leave blank | Pairing through centre |
|:---:|:---:|:---:|:---:|:---:|
| 1 | `6574` | `2316574` | `3126574` | `15 24 36` |
| 2 | `3571` | `6423571` | `4263571` | `16 25 34` |
| 6 | `4572` | `3164572` | `1634572` | `14 23 56` |
| 3 | `1576` | `4231576` | `2341576` | `12 35 46` |
| 4 | `2573` | `1642573` | `6412573` | `13 26 45` |

* **One corner** gives the marked bell.
* **All five** give the centre bell, 5.
* **Three consecutive corners** give the pairing through the middle one.

For example take the first four tests and suppose only 1 and 3 are
coloured. The last corner must complete `3 4 1`. Read off `13 26 45`
at corner 4.

All eleven answers have an odd number of coloured corners. That gives
the missing answer if we do just four tests. All eleven drawings are
different, so four suffice. Three yes-or-no tests could distinguish
at most eight versions, even choosing each test in the light of the
previous answers.

## Six pentagons give all 120 rows

Put the bell in fifths at the centre. Use the corresponding rim.

| Centre | 1 | 2 | 3 | 4 | 5 | 6 |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| Rim | `23645` | `13465` | `12456` | `15326` | `12634` | `13524` |

The bells in **fourths and sevenths** are either neighbours or a
diagonal on this rim. Neighbours give the 60 rows common to all
eleven versions. Diagonals give the 60 where the mark matters.

With `e` in the middle, start at any corner `p` and go round the rim
in either direction, writing `p q r s t`. This gives two rows.

| Fourth and seventh | Back four | Start |
|---|---|---|
| Neighbours | `re7s` | Always `qptre7s` |
| Diagonal | `re7t` | `qspre7t` if `p` is coloured, otherwise `spqre7t` |

Use **the same mark** on all six pentagons. For a bell mark colour
just that bell, or the whole rim if it is the centre. For a pairing
mark find the corner paired with `e` and colour it and its two
neighbours. With six centres, five starting corners and two
directions we get all sixty of each sort exactly once.

For instance, go round `1 2 6 3 4` with 5 at the centre. The common
row is `2146573`. The other row has back four `6574` and is given
by the first line in the first table.

## Why it works

Each of the five pairings joins the centre to a corner and pairs
the other four by reflection. There are two ways to draw this at a
given centre, interchanging sides and diagonals. Choose the one
for which `pqsre7t` is even. Moving one step or reversing direction
is an even permutation of the rim. Stepping by two instead of one
interchanges the two drawings by an odd permutation.

Use the [front-three rule](five-or-ten.md#write-down-all-eleven-versions)
on the following two starts in the column for Wren's five.

* On `ptqre7s` the pairing containing `pt` also contains `qs`. This
  is the fixed case of that rule. Turning the front three gives
  `qptre7s`.
* On `pqsre7t` the pairing containing `pq` contains `se`. For a
  bell mark the rule gives `qspre7t` precisely for `p` or `e`.
  For a pairing mark it asks whether `q` goes with `r`, `e` or `t`.
  By reflection this happens precisely when `e` goes with `t`, `q`
  or `p`. These are `p` and its two neighbours. Every other mark
  gives `spqre7t`.

This also explains why going round in either direction from `p`
gives the same decision on two different back fours.

## A second way to read a pairing

The three pairs in each missing pairing have a cyclic order.

~~~
15 → 24 → 36 → 15
16 → 34 → 25 → 16
14 → 56 → 23 → 14
12 → 35 → 46 → 12
13 → 26 → 45 → 13
~~~

For a centre in one pair, colour its partner and **both bells of
the next pair**. Thus for `15 24 36` and centre 5 we colour 1, 2 and
4. With centre 4 we colour 2, 3 and 6. These five cycles can be read
directly from the six rims above.

## Checks and credit

[Claude's reply on issue 3](https://github.com/ianmccul/erin-triples/issues/3#issuecomment-8245753734)
explained the six and five choices of mark by the symmetries of the
tables and separated the 120 back fours into two orbits. That prompted
this description in terms of sides and diagonals.

Run `python3 -B python/four_looks.py` from the repository root. The
program constructs the six rims from the five pairings, checks the
four observations for each, checks the five cycles and compares
all 1,320 entries with the independently generated columns.
There are 30 distinct yes-or-no questions, one for each choice of
centre and corner. Of the 27,405 ways of picking four **different**
questions, 1,410 distinguish all eleven versions.
