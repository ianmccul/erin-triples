# Twelve marks out of 840

[Four-page proof including the list calculation](../../pdf/near-actions.pdf) ·
[Callings and checker](../../downloads/near-actions.zip)

**Swap any two pairs of bells in a true 5,002 of bobs-only Erin
Triples. At least twelve of the first-four counts must change
between odd and even.** Richard Weeks's 5,002 and the 393-bob
calling both attain twelve. A single swap accompanied by reversal
also requires at least twelve.

There is a striking gap in these two examples. Of the 5,039
nonidentity changes of bell names, **19 change exactly twelve
marks**. All others change **at least 210**. The gap is a property
of this design. For an arbitrary 5,002 the argument below also
shows that no change of names can preserve every mark.

## Where to look

Count the first four bells immediately before each calling position.
The usual start gives the first reading, `1234` at rounds.
After the last calling position finish with `3.1.3`. There are 834
readings. For each of the 840 orders of four bells mark it if
it occurs an odd number of times. On [Weeks's design](../overview/weeks-5002.md)
344 orders occur once and 20 occur three times, giving 364 marks.

For a comparison we can rename the bells by an even permutation.
For an odd permutation read backwards as well. This keeps all the
readings on the same stroke. When reading backwards replace
`abcd` by `badc` and then rename. A plain and a bob both have
this effect at the front. We are comparing count tables on the
chosen names. We do not reset the renamed row to rounds.

In the printed 393 exchange 1 with 3 and 2 with 6. Here are all
the mismatches. Each line gives two orders whose marks disagree.

| Order | Count | Exchanged order | Count |
| --- | ---: | --- | ---: |
| `3152` | 1 | `1356` | 2 |
| `3127` | 1 | `1367` | 2 |
| `5341` | 1 | `5143` | 2 |
| `1734` | 1 | `3714` | 2 |
| `7415` | 1 | `7435` | 2 |
| `4573` | 0 | `4571` | 1 |

Add one to each order in the first column. The 840 counts are
now unchanged by the exchange. These **same six additions** make
all 19 close comparisons exact, even as integer counts. Among
them is the five-cycle $1\to2\to6\to3\to4\to1$ fixing 5 and 7.
[One such five-cycle](../starts/five-cycle.md) already suffices to recognise
the design of a single round 5,002.
If the integer counts themselves are compared before addition,
the remaining 5,020 changes of names each disagree on at least
218 orders.

## A test with three sheets

The test uses the [balance rules on the missing groups](near-extent.md#5002).
Each whole group of six has a label `defg`, its last four bells on
the even rows. The six absent labels have distinct fourth bells.
An order like $[abc]$ denotes a cyclic triple, identifying only the
three rotations $abc,bca,cab$.

Make two sheets of 280 boxes each and a third sheet of 210 boxes.
For each marked $abcd$ toggle these boxes, reversing the state
of the box each time it is touched.

| First sheet | Second sheet | Third sheet, with no rotations |
| --- | --- | --- |
| $[abc]d$ | $[bda]c$ | $abc$ and $bda$ |

To see the rule, go backwards from $abcdefg$ immediately before
a calling position. At the next reading in that direction the first four
bells are $caeb$ under either call. That reading therefore contributes
$[cab]e$ on the second sheet and $abc$ as its second ordered triple.
The one exceptional step backwards across rounds gives `2351`
instead of `3152`. It still contributes $[123]5$ on the second
sheet, and gives `312` instead of `123` on the third.

* In a full cover every box on each of the first two sheets
  receives three readings. For each missing label $defg$ take
  the cyclic triple $[abc]$ for which $abcdefg$ is even. Turn
  off $[abc]d$ on the first sheet and $[abc]e$ on the second.
* The only lit boxes on the third sheet are `123` and `312`.
  All ordinary contributions cancel in pairs.

The same conclusions hold however often a reading occurs, since
pairs of identical readings cancel. On each admissible list the
six cyclic triples are distinct. Match triples across the first two
sheets to recover $d,e$ at every missing label. The order of
$f,g$ is now determined by the even stroke. Thus the three sheets
determine both the missing list and the ordered-triple exception.

## Why no exact match is possible

Keeping the third sheet fixed by an even renaming forces 1, 2 and
3 to be fixed separately. For an odd renaming with reversal the
two ordered triples to rename are `132` and `321`, forcing 1 and 3
to exchange and 2 to be fixed.

Write each missing label as an arrow $d\to e$ carrying $fg$.
The one letter $t$ absent from the endpoints of the arrows is
carried on every arrow. Any exact match fixes $t$. The list
calculation gives three further letters $u,v,k$. On the arrows
starting at $2,u,v$ the letter carried with $t$ is respectively
$u,v,k$. An even match therefore fixes these successively. It
must be the identity.

For the odd case the same list calculation shows there is an
arrow from 1 to 3 or from 3 to 1. Its tail carries 2 and $t$.
Reversal changes $defg$ to $edgf$. Renaming exchanges 1 and 3,
bringing the endpoints back to their original order, but reverses
the order of the two carried bells. This is impossible because
only one arrow has that starting point.

## Why five pairs of mismatches cannot suffice

Under either of the two operations in the theorem the orders move
in pairs or are fixed. Every discrepancy is one of a pair. Compare
the three sheets with their renamed versions, cancelling common
boxes. Each pair of orders can account for at most two boxes on
either of the first two sheets and at most four on the third.

There are 192 lists from the balance rules before reserving the
short label. The eight containing `4567` have to be excluded at
rounds. The three sheets depend on the position of the short group
only through its front triple, so we can use all 192 lists and
allow the short group to move. Even renamings fixing 1, 2 and 3
give sixteen cases, each with twelve placements.
All one-pair and two-pair exchanges are tested in every case.

| Change of names | Comparisons | Ruled out by counting boxes alone |
| --- | ---: | ---: |
| One swap with reversal | 336 | 296 |
| Two swaps | 1,680 | 1,624 |

For any box still required, some pair must touch it an odd number
of times. Try every such pair, toggle its boxes, and repeat.
Stop at five pairs or when the remaining budget is too small for
the number of boxes. Even permitting repeated pairs, none of the
remaining 96 comparisons succeeds. The displayed six pairs show
why the limit of five matters.

## Check the example and the bound

Run [twelve_marks.py](../../python/twelve_marks.py) with Python 3.10 or later,
keeping assertions enabled. The file needs [back_calls.py](../../python/back_calls.py),
[different_5002.py](../../python/different_5002.py) and [the callings](../../callings/5002-openings.txt).
It rings all seven examples, checks the rows, compares every change
of names, enumerates the omission lists from the balance conditions
and tests all 2,016 exchanges. No solver library is needed.

~~~sh
python3 -B python/twelve_marks.py
~~~
