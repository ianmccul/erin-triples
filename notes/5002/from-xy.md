# How much of Saddleton’s 10,080 is in Weeks’s 5,002?

[Four-page note](../../pdf/from-xy.pdf) · [All 160 callings](../../data/5002-closest.tsv) ·
[The 80 in Weeks’s direction](../../data/5002-from-xy.tsv) ·
[Note, callings and checks](../../downloads/from-xy.zip)

**5,000 of the 5,002 moves.** Rename the bells in
[Philip A B Saddleton’s 2005 peal](https://complib.org/composition/44142)
by sending `1234567` to `1642357`. Almost every pair of consecutive
rows in [Richard Weeks’s 5,002](https://complib.org/composition/124721)
then occurs, in that order, in the 10,080. The two exceptions are

| From | Call | To |
|---|:---:|---|
| `1734652` | Bob | `7143625` |
| `2351746` | Plain | `3215476` |

The 5,000 moves occur in many pieces. They need not occur consecutively.
The same renaming must apply throughout.

**This is the maximum** for any true round 5,002 of Erin Triples using
plains and bobs. We can allow any design, omissions and renaming.
Exactly 160 callings attain it in the convention below. Pairing each
calling with its reverse still leaves 160 representatives. Reading the
second group of 80 backwards puts all 160 on the very same 834 six
starts as Weeks. A different design could therefore keep at most
4,999 moves.

## Where the 38 went

The 10,080 has **thirty different units**, each used twice. The units
contain every row once between them. At each exit the peal rings a plain
on one visit and a bob on the other. [The XY account](../two-extents/saddleton-pair.md)
gives the units in full.

Choose the exits as in Weeks, keeping both old stretches in this table.
There are then two separate round blocks of 1,200 and 3,840 changes.

| Old unit | From | Intermediate rows | To |
|---|---|---:|---|
| V at position 6 | `1734652` | 26 | `3215476` |
| C at H | `2351746` | 12 | `7143625` |

**Exchange the two destinations** using the bob and plain above.
The two blocks become one and all 38 intermediate rows disappear.
The two cuts go through C and V, clear of the twenty copies of
`PBBBBPBPBPBBBBP`. Ten occupy all of U. Ten begin 48 changes into V.
This explains how [the pentagon](../pentagon/twenty-open.md) survives inside an
asymmetric 5,002.

The same operation on the two [rearranged open extents](../../pdf/saddleton-pair.pdf)
gives [465 bobs](../../callings/5002-from-xy-465.txt) and [462 bobs](../../callings/5002-from-xy-462.txt).
In each extent set all three returns at H to bobs, including the unused
exit. This separates the C and U routes together from the V route.
Make the two exchanges above. The first setting gives blocks of 3,780
and 1,260 before the exchanges. The second gives 696 and 4,344.

## How to make the 160

Start with the names in the 10,080. Use the ten positions below. For
`abcde` the starts of C, U and V are `acbed76`, `acbe6d7` and
`acbe76d` respectively. These units have 156, 96 and 252 rows.

| Unit | Internal calls | Position reached | P leads to | B leads to |
|---|---|---|:---:|:---:|
| C | `PBPBBPPBPBBBBPPPPBPBBPPBP` | `edcba` | V | U |
| U | `PBBBBPBPBPBBBBP` | `baedc` | U | C |
| V | `PPBBPBPBPBBBBPBPBPBBBBPBPBPPBBPBPPPPBBBBP` | `eabcd` | C | V |

Each unit begins just after a calling position. Ring `3.1.3.1.3` before every
letter and once more at the end. P makes sevenths and B makes fifths.
Use the setting at the position **reached** for the exit. The original
peal is `(XY)⁵ (YX)⁵` with X = CUU and Y = CVV. See
[Philip Earis’s account of the peal](https://lists.ringingworld.co.uk/pipermail/ringing-theory_bellringers.org/2005-August/013685.html).

| Position | H | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|:--|---|---|---|---|---|---|---|---|---|---|
| A | 12345 | 54321 | 45123 | 32154 | 23451 | 15432 | 51234 | 43215 | 34512 | 21543 |
| B | 43215 | 51234 | 15432 | 23451 | 32154 | 45123 | 54321 | 12345 | 21543 | 34512 |

Use one row of the table throughout. At each position match the three
arrivals to the three departures. The exit table gives just two ways,
all plain or all bob. Choose ten letters, one per position.

* Put a bob at H.
* Choose the first odd position set plain. There must be one.
* Set every later even position to bob. Choose freely at the earlier
  even positions and at the later odd ones.

There are five choices and four free settings in each case, giving 80.
For A, rename `1234567` to `1642357` and use the two moves at the top
of this note. For B, rename `1234567` to `3517246` and make these moves.

| Old unit | From | Rows missed | Old destination | New destination |
|---|---|---:|---|---|
| C at 1 | `1234567` | 26 | `3615742` | `2143657` by a plain |
| V at H | `6351724` | 12 | `2143657` | `3615742` by a bob |

Ring from rounds with a calling position at change one. Ring `3.1.3.1.3` between
successive calling positions and `3.1.3` after the last. This is the convention
for the [table of 160](../../data/5002-closest.tsv). Each has 834 letters. The
internal calls after the exchanges include 447 bobs. Each B setting
adds three.

| Number of bobs | 462 | 465 | 468 | 471 | 474 |
|---|---:|---:|---:|---:|---:|
| A | 5 | 20 | 30 | 20 | 5 |
| B | 5 | 20 | 30 | 20 | 5 |

Weeks uses `BBPBPBBPBB` in A. The two settings coming from the
rearranged peal are `BPBPBPBPBB` and `BBPBPBPBPP` in A.

## Why the rule works

Follow C and U alternately round H, 1, 2, …, 9 and back to H.
C is the link from H to 1, U from 1 to 2, and so on. Either link
can be travelled in either direction. V runs separately through the
five odd and the five even positions. A bob lets you continue along
the line or stay on V. A plain turns U back and connects C to V
in both directions.

Cut the line at H. If an odd plain comes before an even plain,
take the nearest such pair. The U turns at these two positions trap
a circuit between them. If there is no odd plain the odd V circuit
remains separate. Neither circuit meets a cut in the two tables.

In every remaining case all the even plains among 1 to 9 come first.
Between successive even plains the line is a detour from the even V
circuit, returning to the same position. Between successive odd
plains it works the other way round on the odd V circuit. The stretch
from the last even plain to the first odd one has C at both ends.
It brings the whole odd circuit into the even circuit. If there is
no even plain the same stretch starts at H and brings the odd
circuit into the C route from H instead. The two ends of the line
turn back to H. Thus all thirty units lie on three routes from H,
returning by the same type as they left, C, U or V.

One cut is on the C route and one on the V route. In A they lie on
C leaving H and V leaving 6. In B they lie on C returning to H and
V leaving H. All plain at H would leave U alone. All bob joins C
to U and leaves V separate, exactly what the two exchanges require.
As a further check, the program tries all 1,024 settings in both cases.

## Why no closer imitation is possible

Number the rows of an ordinary six 0 to 5. Row 0 immediately follows
a calling position. The next five changes are `3.1.3.1.3`. Every row of the
10,080 occurs twice at a single position. This follows from the
partition by the thirty units.

In a true round 5,002 there are 833 whole sixes and one group of four
rows. To see this, the five interior changes stay in a class of six
rows determined by the back four and parity. The three even rows have
identical back four. For the three odd rows interchange places 4 and 5
and places 6 and 7 to get the same label. At the two ends of a round
block the fragments are in the same class. Together they use at most
six rows and their length is 4 modulo 6. Put them together through
the close. The interior changes alternate, giving `3.1.3`. Rotate and
rename so that this four-row group ends at rounds. It then begins
at `3215476`. This also covers a start in the middle of a six.

Suppose at most two moves are new. Compare each new group start with
its position in the old peal.

* If the parities disagree, the five interior changes of a whole six
  all differ. So starts must be at old positions 0, 2 or 4.
* A whole six starting at 2 or 4 loses both its incoming and outgoing
  calls and the interior move crossing old position 5. These are
  three different moves. A four-row group starting at 4 does the same.
* Thus all whole sixes start at 0. The four-row group starts at 2
  in A or 0 in B. All its interior changes agree with the original.
  The call **entering** it in A or **leaving** it in B is new.

Keep every old move used in the candidate. At the ten positions
complete any unmatched unit exits to entrances at that position,
temporarily allowing even the third, illegal connection. The numbers
match because each old move at a unit exit uses one of each. Keep
every internal move of every unit. This gives a permutation of all
5,040 rows containing at least 5,000 of the required moves.

Its circuits consist of whole units and have at least 96 rows each.
None can lie among the 38 omissions. Starting after each of the at
most two replaced moves, follow the permutation up to the next
retained row. This divides the 38 omissions into **at most two gaps**,
allowing a gap of length zero. The new moves connect the ends either
directly or with the destinations exchanged.

The gap at the exceptional calling position omits $m=2,8,14,20,26,32$ or $38$
rows. In A work backwards from old position 2 to 5. In B work forwards
from 3 to 0. Either way the distance is $m+1$ changes. No such gap can
be crossed directly by a single call. The following small enumeration
checks this and the possible exchanges. P and B are their own inverses.

1. Try the 840 possible rows at the specified old position. From each
   follow $m+1$ moves in the specified direction, allowing any of the
   three continuations at an exit. Test for a direct plain or bob.
2. For an exchange apply P or B at the starting row. In A the result
   must be at position 5 and in B at 0. Follow $39-m$ moves in the
   opposite direction. Check whether the two far ends are a P or B
   apart.

| Case | First gaps | Direct | Second gaps tested | Exchanges | Up to renaming |
|---|---:|---:|---:|---:|---:|
| A | 7,560 | 0 | 2,730 | 10 | 1 |
| B | 7,560 | 0 | 2,290 | 10 | 1 |

All ten answers in each case give the same graph when renamed to the
specified start. In both cases the gaps are internal to units, so the
third connections introduced for the check disappear. The lengths
are always 26 and 12. The two calls displayed in each case are
both absent from the peal. This proves the limit of 5,000 and leaves
just the two sets of ten settings already examined.

## Reproduction

Use Python 3.10 or later without `-O`. No external packages are needed.
The first script constructs the two 5,002s from the rearranged peal,
checks the 80 in A and compares one calling letter for letter with
Weeks. The second finds both cases directly, checks all 160 and compares
the complete list for A with the first route.

```sh
python3 python/saddleton_5002.py
python3 python/saddleton_limit.py
```

For an independent check on the transcription, save
[the published rows](https://api.complib.org/composition/44142/rows)
as `44142rows.json` and run `python3 python/saddleton_limit.py --rows 44142rows.json`.
The program checks all 10,081 rows including both ends. The data
in [the table](../../data/5002-closest.tsv) are also compared with every generated
calling. Use `--write` to regenerate the tables.
