# What two singles tell us about the number of bobs

[Two-page proof and calling](../../pdf/singles-mod3.pdf) · [425 bobs and two singles](../../callings/5040-425-two-singles.txt) · [Checker](../../python/singles_mod3.py) · [Download together](../../downloads/singles-mod3.zip)

In a 5,040 of **Erin or Stedman Triples** using plains (`7`), bobs
(`5`) and exactly two ordinary singles (`567`), look at the back
three bells at the two singles.

1. They must be **the same three bells**.
2. Two of them exchange places. **One stays in the same place**.
3. That place alone tells us the number of bobs modulo three.

| Same bell in | Number of bobs | Example | Back three at the singles |
|---|---:|---|---|
| Sevenths | $3n$ | [Andrew Johnson, 393 in Erin](https://complib.org/composition/66636) | `746` and `476` |
| Fifths | $3n+1$ | [Andrew Johnson, 508 in Stedman](https://complib.org/composition/66793) | `467` and `476` |
| Sixths | $3n+2$ | [425 in Erin from the open 424](../../callings/5040-425-two-singles.txt) | `764` and `467` |

The singles in the first two examples are changes 4,843 and 5,035,
and 2,517 and 5,037 respectively, in the rows as printed by Complib.
The last example begins at a six boundary. The singles are at calling positions
58 and 687. All three examples happen to use the bells 4, 6 and 7 at
the singles. They show the three remainders **across the two methods**.

A [392 with two singles](../../peal-392.pdf) saves 33 bobs on the 425.
In the [census of two-single peals](../../two-singles.md) the same bell
in sixths allows 392. The same bell in sevenths needs at least 393.
These minima apply to the 34 known tables.

For the [case of fifths in Erin](../overview/fifths.md), the 34 known tables
allow a 4,716 and two 162s with 418 bobs. A single round block
would require a new table.

## Count both ends of each six

Count the six start and the row just before the calling position. These are
the two ends of a six. The call pairs an end of one six with an
end of the next. We may start anywhere round the block.

**Every ordered back three occurs eight times at these ends.**
To see this, read each six from its even end, whichever way it
was rung. In Erin and in either kind of Stedman six, the three even
rows all have the same back four, say `defg`. They exhaust the even
rows with that back four, so the 840 sixes use each `defg` once.
The two end rows have back threes `efg` and `dgf`. Any ordered triple
occurs four times in each list.

Fix a set of three bells, say 4, 6 and 7. Sort its six orders into
two columns.

| One cyclic order | The other |
|---|---|
| `467` | `476` |
| `674` | `647` |
| `746` | `764` |

A plain swaps fifths and sixths. A bob swaps sixths and sevenths.
Either uses one end in each column. A single takes two ends in the
**same** box. Each column contains $3\times8=24$ ends, so within
this set of bells there must be equally many singles in each column.
The same holds for every set. With only two singles this forces them
into opposite columns of one set. That proves the first two claims.

## One equation at each box

For this set of three bells let $B_x$ count bobs with $x$ in fifths
and $P_z$ count plains with $z$ in sevenths. Let $S_{xyz}$ count
singles with `xyz` at the back. At `xyz` the eight ends give

$$
              B_x+P_z+2S_{xyz}=8 .
$$

Every bob with $x$ in fifths uses this box once, irrespective of
which way the bells in sixths and sevenths were rung. Subtract the
same equation at `yxz`. The plains cancel, leaving

$$
             B_x-B_y=2(S_{yxz}-S_{xyz}).
$$

With no singles all three bob counts agree. With two, apply this
difference to the three pairs of boxes with the same last bell.

| Where the bell stays | Its bob count | The other two | Total on these bells |
|---|---:|---:|---:|
| Sevenths | $a$ | $a,a$ | $3a$ |
| Fifths | $a-2$ | $a,a$ | $3a-2$ |
| Sixths | $a+2$ | $a,a$ | $3a+2$ |

For example the singles at `764` and `467` both have 6 in sixths.
Comparing `674` with `764` gives $B_6-B_7=2$. Comparing `647` with
`467` gives $B_6-B_4=2$. Here are the actual counts.

| Example | $B_4$ | $B_6$ | $B_7$ | On these bells | On the other 34 sets |
|---|---:|---:|---:|---:|---:|
| Erin 393 | 2 | 2 | 2 | 6 | 387 |
| Stedman 508 | 0 | 2 | 2 | 4 | 504 |
| Erin 425 | 3 | 5 | 3 | 11 | 414 |

## With more singles, or an open extent

The proof works unchanged for any complete collection of round
blocks made of whole sixes. Pair the singles in opposite columns
within each set of three bells, in any way. Each pair contributes
0, 1 or 2 modulo three according as it agrees in sevenths, fifths or
sixths. Add the contributions. The answer is independent of the
pairing, since the difference equation is additive. Equivalently
weight the six box equations by the [score](bob-clock.md) $s(xyz)$,
the position of $x$ numbered from zero in the cycle starting with the
least bell. At a bob the two scores sum to 0 modulo three, at a plain
to 2 and at a single to $-s(xyz)$. Their total is zero. There are
24 calling positions on each set, giving

$$
              B\equiv\sum_{\text{singles }xyz}(s(xyz)-1)\pmod3.
$$

For an open 5,039 replace $2S_{xyz}$ by $2S_{xyz}+L_{xyz}$, where
$L$ counts the two loose ends, rounds and the last row. Thus with
plains and bobs only, ending at `2143765` puts **one** extra bob
on 6 instead of two. This counts both cyclic orders together. In
the 394 and 424 the totals on 5, 6 and 7 are respectively `1 2 1`
and `3 4 3`. Restricting to the one affected cyclic order, as in
[the reply about Wren’s rule](bob-clock.md#exactly-where-the-extra-bob-is),
gives `0 1 0` and `1 2 1`. The other cyclic order adds a constant
to all three counts.

With one single in a 5,039, the two loose ends must both fall in
one column of one set and the single in the other. The [three odd
cases](six-finishes.md) all have 5, 6 and 7 at the back, so the
single must show `576`, `657` or `765`.

The question about scoring the rows came from Wren on ringing-theory.
[Philip Saddleton's 2012 argument](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2012-June/023774.html)
counts each cyclic order separately in the bobs-only case.

## Ring the 425

Number the 839 letters of the [424](../../callings/erin-5039-callings.txt) from
one. Read the following ranges inclusively. Insert the six individual
calls as shown. Ignore the dash.

    P   305–360   S   303 down to 1   B   419 down to 362
    B   546 down to 421   B   839 down to 702   S   548–700

Start at rounds. Each calling position is preceded by `3.1.3.1.3`. The
[complete calling](../../callings/5040-425-two-singles.txt) has 425 bobs, 413 plains
and two singles. At halfway the row is `1236547`. It comes round at
5,040. This is distinct from the [round 5,002](../../callings/5002-393.txt), which
has no singles.

## Reproduce the counts

With Python 3.10 or later run `python3 python/singles_mod3.py`. It checks
both kinds of six on every starting row, constructs the 425 from the
424 and rings it. It also checks the box equations and the counts for
the four original open extents and all 28 callings in [the table](../../data/six-finishes.tsv).
Use `--pdf` with `pdftotext` installed to check all 840 printed
letters too. The optional public examples use the actual rows.

~~~sh
mkdir -p rows
for id in 66636 66793 23769 23770
do
    curl -fsSL "https://api.complib.org/composition/$id/rows" -o "rows/${id}rows.json"
done
python3 -B python/singles_mod3.py --rows rows
~~~

The program verifies all the individual changes, the alternating
quick and slow sixes in Stedman, the 5,040 distinct rows and the
return to rounds. The last two row files are optional checks with
many singles. They give 231 bobs with 126 singles in [Nigel Newton’s
Op. 7](https://complib.org/composition/23769) and 160 bobs with
180 singles in [his Op. 13](https://complib.org/composition/23770).
No search data or email is needed.
