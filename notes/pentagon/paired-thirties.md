# Looking both ways at the two thirties

[Turn the rows online](https://ianmccul.github.io/erin-triples/paired-thirties.html) · [Two pages](../../pdf/paired-thirties.pdf) · [The common sixty](common-sixty.md) · [The 22 lists](two-thirties.md) · [Check the arithmetic](../../python/paired_thirties.py) · [Download](../../downloads/two-thirties.zip)

Why look only at what a six can lead to? Asking what it **came
from** sometimes settles a bob that looking forwards would miss.

[Download the interactive page](https://raw.githubusercontent.com/ianmccul/erin-triples/main/callings/paired-thirties.html)
and open it in a browser, or extract it from the ZIP. It works
offline. Choose a step to see the actual starts and turn the
front three to see how the calls change.

Suppose a bobs-only peal of Erin Triples keeps the sixty starts
common to [the eleven marks](five-or-ten.md#write-down-all-eleven-versions).
For each of the other sixty back fours choose one of the three
possible starts. Start with [the column headed Five](../../data/pairing-rotations.tsv)
and turn its front three `abc` to `bca` once, twice or not at all.
We place no restrictions on the other 720 starts.

| Necessary condition on these sixty choices | Peal | True 5,039 |
|---|---:|---:|
| At least this many single turns | 12 | 11 |
| At least this many double turns | 12 | 11 |
| At most this many left unturned | 24 | 26 |
| Bobs among the sixty **common** starts | 36 to 48 | 35 to 48 |

This applies to **any** choice of the sixty, even an undiscovered
one. The figures are bounds. We do not know whether a peal can
satisfy them all. A 5,039 starts at a six boundary and has 5,040
different rows, counting the starting row.

## A bob seen from behind

Here are three six starts. The [pairing mark](two-thirties.md#the-original-pairing-rule-on-tables-27-and-30)
`15 24 36` gives all three.

~~~
1246375      4132675      1234675
~~~

The first can bob to the second. To see that it **must**, ask
where the second and third could have come from.

| Start | From a plain at | From a bob at |
|---|---|---|
| `4132675` | `1247356` | **`1246375`** |
| `1234675` | `2417356` | `2416375` |

The bottom right is another turn of `1246375`. The two starts
ring the very same six rows, so it is out. The bottom line
therefore takes the plain. That rules out the plain above it,
again because the back four is the same. Hence the bob.

For the moment this assumes both incoming calls exist. We deal
with a possible gap below.

## Put two boxes against each bob

The sixty common starts form twelve circuits of five under bobs,
two at each ending `7g`. Take the two with `75` at the back.
Call them A and B. Read down each column of common starts and
back to the top. The variable row beside a start tells us
where to look for its corresponding turn.

| Step | A common | A variable | B common | B variable |
|---:|---|---|---|---|
| 0 | `1246375` | `2346175` | `1423675` | `4623175` |
| 1 | `4132675` | `1632475` | `2164375` | `1364275` |
| 2 | `3461275` | `4261375` | `6231475` | `2431675` |
| 3 | `6324175` | `3124675` | `3642175` | `6142375` |
| 4 | `2613475` | `6413275` | `4316275` | `3216475` |

Each step is a possible bob from a common start X to the next
one Y. Give it a **way out** box for X and a **way in** box
for Y. At the first step of A the way in box is the one we
just used.

* Put a tick in **out** for each other selected start with
  the same bells in seconds and fourths as X.
* Put a tick in **in** for each other selected start with
  the same bells in thirds and fifths as Y.

In both instructions use only rows ending `75`. A tick in
**either** box forces the bob. Two in **one** box are impossible.
One in each box forces the same bob in two ways.

To check the rule, take a start `abcde7g`. Look at the last four
bells in the possible next and preceding starts.

| Direction | Plain | Bob |
|---|---|---|
| Next | `bgd7` | `bd7g` |
| Preceding | `7cge` | `ec7g` |

The starts counted by a box are competing with the common start
for the same two sixes. The bob already has its common start
at the other end. Any competitor has to take the plain.
Another one would need that same six too.

Each circuit needs **at least one step with both boxes empty**.
Otherwise we have forced five successive bobs, a separate 30.

## A quicker way to make the ticks

Write A and B as two strings of five digits, one for each variable
row above. Each digit is its number of turns. Count positions from
zero. Here is the rule for step `i` of A. For B exchange the letters.
Take all subscripts modulo five.

| Box | One tick if | One tick if |
|---|---|---|
| Out | `A[i] = 2` | `B[4−i] = 0` |
| In | `A[i−2] = 1` | `B[2−i] = 0` |

For instance at step 0 of A the out competitors are `4236175` and
`3216475`. They are the double turn of A0 and the unchanged B4.
The in competitors are `1234675` and `2431675`, the single turn of
A3 and the unchanged B2. All ten steps can be checked in the table.

If only single and double turns are allowed, we can do the count
in our heads. To leave the boxes empty we need a 2 followed by a 1
on reading alternate positions round the circuit. Any mixed
string does that. There are `2^5 − 2 = 30` such strings per circuit,
so **900** choices for the two together. A circuit of five has at
most two such changes, so at least three of its bobs are compulsory.

## Allowing the gap

If a 5,039 comes round with a plain or a bob, close it first.
Otherwise the [missing link](../overview/open-extent.md#recovering-the-first-four-bells)
takes `abcdefg` to `caebfgd`. The bell in sixths changes.
Consequently, of the two starts at the gap, **at most one**
has 7 in sixths. At most one ending `7g` can be affected.

If a competitor has no way out because it is the last six, erase
its out tick. If it has no way in because it is the first, erase
its in tick. What if the last six is the common X itself? Then at
most one competitor can take the plain and there can be no in tick
forcing the bob. We can allow this by erasing its single out tick,
if any. The same argument backwards handles Y being the first.

Thus we can erase **at most one tick in all twelve circuits**.
Even if a variable row contributes two ticks, the missing call
can excuse just one of them.

## How many pass this test?

For each possible last bell we have ten digits to choose.
The following [short check](../../python/paired_thirties.py)
tries the `3^10 = 59,049` strings. First allow separate 30s.
Then require both circuits to have a step free. Finally try the
same requirement with at most one erasure.

| Unturned rows | No clash | Both circuits can be broken here | Allow one erasure |
|---:|---:|---:|---:|
| 0 | 1,024 | 900 | 1,020 |
| 1 | 1,280 | 320 | 3,200 |
| 2 | 1,040 | 405 | 2,415 |
| 3 | 660 | 80 | 1,180 |
| 4 | 350 | 20 | 360 |
| 5 | 160 | 0 | 120 |
| 6 | 65 | 0 | 10 |
| 7 | 20 | 0 | 0 |
| 8 | 10 | 0 | 0 |
| 9 | 0 | 0 | 0 |
| 10 | 1 | 0 | 0 |
| **Total** | **4,610** | **1,725** | **8,305** |

The 1,725 include 120 choices forcing six bobs, 640 forcing
seven and 965 forcing eight. Every one has at least two single
and two double turns. In the last column there is still at
least one of each and at least five compulsory bobs after the
erasure. We can never have more than eight bobs on the ten
common starts without closing a 30.

The 60 even renamings preserving Wren's five carry this calculation
to each of the other five endings. For a peal we therefore have
at least `6 × 6` bobs on the common starts and at most `6 × 4`
unturned variable rows. In an open 5,039 one ending can need
only five bobs and can have up to six unturned rows. This proves
the bounds at the top.

This is a local test. In particular **1,725 is not a count of
peals**. The program checks the result a second way. For each
choice it makes the actual plain and bob links to and from these
twenty starts. It looks for repeated uses of a six, then for
closed 30s. For the gap it also tries omitting each incoming
or outgoing link in turn.

## The last five lists in the search

For the original pairing mark `15 24 36` both strings read
`12211`. This gives the following on **each** circuit.

| Step | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Out | 0 | 1 | 1 | 0 | 0 |
| In | 1 | 1 | 1 | 0 | 0 |

Steps 1 and 2 stay bobbed even if we can erase a tick.
In circuit A, step 0 can escape only by losing an incoming
call to `4132675` or `1234675`. The missing links into
those two rows would start at `1245367` and `2415367`
respectively.

**The second of these is impossible.** Both `2516473` and
`2415673` are on the list. A bob from `2516473` would give
`1245673`, a wrong turn of `2415673`. If `2415367` is last,
`2516473` must therefore go plain to `1245367`. That is
another turn of the proposed last six.

Hence to break circuit A we must have a plain at `6324175`
or `2613475`, or a gap after one of those two starts or
`1245367`. This is the
[division used in the 6,512 tests](two-thirties.md#how-to-break-a-30).
The short proof uses only the stated starts and the possible
plain, bob and missing links.
