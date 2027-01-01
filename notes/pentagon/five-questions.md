# Which of the 22 lists is it?

[Try the five questions online](https://ianmccul.github.io/erin-triples/five-questions.html) · [Print the key](../../pdf/five-questions.pdf) · [Download the offline page](../../downloads/five-questions.zip) · [How the lists arise](common-sixty.md) · [Check the key](../../python/five_questions.py)

Suppose someone hands you one of the **22 known lists** of 120
six starts with 7 in sixths and the [common sixty](common-sixty.md).
How much of it do you need to read?

**Five** sixes suffice if you choose them in advance. **Four**
suffice if you choose the last one as you go. Both bounds are sharp.

Use Wren's names, with 5 at the centre of the pentagon `1 2 6 3 4`.
A question means looking up the start for one particular back four.
The three possible even rows differ by a turn of the front three.

| Line | Back four | 0 | 1 | 2 |
|---:|---|---|---|---|
| 1 | `6574` | `1236574` | `2316574` | `3126574` |
| 2 | `4275` | `1364275` | `3614275` | `6134275` |
| 3 | `5372` | `1645372` | `6415372` | `4165372` |
| 4 | `2673` | `1452673` | `4512673` | `5142673` |
| 5 | `3476` | `1523476` | `5213476` | `2153476` |

For example, if you see `2316574` at the first back four, write 1.
Read the digits down the page, keeping any leading zeros.

## A key with six entries

| Reading | Mark | Pairings used | Known table |
|---|---|---:|---|
| `00000` | None | 15 | 3 or 5 |
| `11111` | Bell 1 | 10 | 7 |
| `12222` | Bell 5 | 10 | 7 |
| `11212` | `16 25 34` | 10 | 27 or 30 |
| `10222` | `16 25 34` | 11 | 31 |
| `00222` | `16 25 34` | 15 | 32 |

Move the last digit to the front as often as needed to get your
reading from one of these six. At each step move the marked bell,
or each bell in the marked pairing, on one step in the cycle
`2 → 3 → 6 → 4 → 5 → 2`. Leave the treble alone. For example,
`10222` becomes `21022`, and `16 25 34` becomes `14 23 56`.
This is the table 31 rule with that mark.

It works because the five reference rows in column 0 follow one
another by exactly that change of bell names. The first two entries
stay put. Each of the other four gives five different readings,
and there are no overlaps. The [full rules](common-sixty.md#write-them-down)
give the other 115 starts.

A reading picks out a list **provided it is one of the 22**.
Check all 120 before claiming a match. Even then, different tables
can have the same list.

If the bell names are unknown, use [the circle test](repeat-starts.md#a-circle-tells-us-the-bell-names)
to find the right system. The [program](../../python/circle_key.py)
also gives the mark in the original names.

## Why four fixed questions cannot do it

Fix one of Wren's five pairings. Compare its rules on tables 31
and 32. On the sixty common starts they agree. On the other sixty
they agree **unless that pairing joins the bells in seconds and
fifths of the reference row**.

Those two bells belong together in just one of Wren's five pairings.
So a question can distinguish the two rules for at most one pairing.
Four questions chosen in advance always miss at least one of the five.

## How to do it in four

Read lines **1, 2 and 4** in that order. If you get `022` or `221`,
read **line 5**. Otherwise read **line 3**. Here are all the cases
in which a fourth question is needed.

| First three answers | Possible complete readings | Ask line |
|---|---|---:|
| `022` | `02220`, `02221` | 5 |
| `111` | `11111`, `11212` | 3 |
| `122` | `12121`, `12222` | 3 |
| `212` | `21022`, `21121`, `21222` | 3 |
| `220` | `22002`, `22102`, `22200` | 3 |
| `221` | `22210`, `22212` | 5 |
| `222` | `22122`, `22221` | 3 |

Three cannot always do it. Among the original eleven lists with
ten pairings, any question has at most **two** answers, even when
chosen in the light of the earlier answers. Three questions give
at most eight ways to distinguish those eleven.

If you already know you have ten pairings, **any four of the five
lines** will do. Only 1 and 2 occur, and the number of 1s is always
odd. This tells you the missing digit.

## Try it on a list

Unpack the [ZIP](../../downloads/five-questions.zip) and open
`five-questions.html` in a browser. The page works offline. It
indicates the next back four to look up. To test the whole list,
paste either 120 or 840 even six starts, separated by whitespace.
With 840 it compares the 120 with 7 in sixths. Checking the joins
and the truth of the whole calling is a separate job.

In a clone use Python 3.10 or newer with assertions enabled.

~~~sh
python3 -B python/five_questions.py --digits '10?22'
python3 -B python/five_questions.py --starts 2316574 1364275 4165372 5142673 2153476
python3 -B python/five_questions.py --html callings/five-questions.in check.html
cmp check.html callings/five-questions.html
~~~

The program rings [seven sets of round blocks](../../data/common-blocks.tsv),
checks the key against all their relevant renamings, verifies the
four-question procedure and checks all five pairs of rules used in
the lower bound. It also checks the shorter key when the rule can
see only the positions of bells 1 and 2. In that case six lists
remain, distinguished by `1236574`, `1325674` and `1452673`. No two
fixed questions distinguish all six.
