# When can the missing sixes be put back?

Keep the starting rows of **all the ordinary sixes** of a near-extent.
Replace a short group, if present, by a whole six of its class.
Supply starts for the missing classes and allow the calls to change.
First ask just for equal incoming and outgoing counts at every joint.
Then ask which of these balanced completions can actually be rung in
one or more blocks.

The [omission lists](../other-designs/near-extent.md) give a short test. At 5,004
it leads to a connection with the [paired 2,520s](../overview/two-blocks.md).

## A single round 5,004 would have an interesting consequence

For one of the two types of omitted list the missing suffixes,
after an even relabelling, are

~~~text
1234   2537   4723   5136   6413   7653
~~~

**If the joints `2745`, `1462` and `5671` are all in use**, a round
5,004 with these omissions would give a full cover in **one or three
round blocks**. No block in the constructed cover could consist of
seven singleton plains. Either outcome would give a new pattern of
joint counts and a counterexample to the [heptagon conjecture](../block-parity/heptagon.md).
The one-block outcome would of course be a peal.

Here is the construction. The six missing suffixes support a unique
balanced set of starts, in the following order. The letter $F$ is a
temporary mark for a forbidden successor, $F(abcdefg)=caebfgd$.

~~~text
5671234  P  7526413  F  2745136  P  4217653  F  1462537  P  6154723  F  5671234
~~~

Put this auxiliary circuit beside the 5,004. At each of its three
$F$ steps, choose one existing step at the same joint and **exchange
their destinations**. Both new steps are legal. Indeed the forbidden
pairs at a joint are a permutation of the three alternatives. If
$x\to Fx$ is forbidden, any other source at the same joint can go
to $Fx$, and $x$ can go to any other target. A joint with no other
step cannot be repaired at all at these fixed starts. The three
exchanges are independent as they involve distinct joints.

The first exchange joins the two circuits. The next splits the
resulting circuit. The third can join the two or split one of them.
More generally a cover of 5,004 in $k$ blocks gives a full cover in
$k-2$, $k$ or $k+2$ blocks. The first exchange always makes a join. Every
resulting block meeting the new sixes must use at least one of the
three joints of size two or three. If there was originally just one
block, no unchanged circuit of old sixes is left either. This proves
the assertion about singleton plains. The heptagon sum would be zero
and the block count odd.

There is a second type of omitted list at 5,004, represented by
`1234 2536 4623 5137 6753 7413`. It has **no** balanced completion
at unchanged ordinary starts. The construction says nothing against
a round block on that list, or one on the first list with a missing
join.

### Examples with two blocks

Of the 48 tables of counts at 5,004 in [the sample](../../data/near-counts.txt),
42 admit all three repairs. The other six admit none. All 48 have
the displayed type of omissions. For the two tables whose exact
minimum is **two blocks**, restoring the six starts gives the counts
of **kind 6**, the same pattern that gives the paired 2,520s. This
identifies a pattern of counts. It does not prescribe the lengths
of the two blocks or a relabelling taking one block into the other.

## At 5,010

Only one of the four types of list has a balanced completion with
unchanged starts. With omissions `1234 2534 5634 6734 7134` the
missing sixes form a complete block of five bobs from `6751234`.
Every such 5,010 can be augmented by that block. A single round
5,010 would yield a 5,010 and a 30, exceeding the [known two-block
maximum of 4,860](../overview/two-blocks.md). The other three lists require
changes to the ordinary starts if they are to be completed.

## At 5,002

Put the short group first at rounds. With its first row retained
there are exactly **four** possible lists for a balanced completion.
Each line gives the replacement for that one group, ending at the
unchanged next start. The two columns take the two possible calls
on the short group.

| Omitted suffixes | Short plain | Short bob |
| --- | --- | --- |
| `1624 2746 3124 5324 6574 7245` | `PPBBFPF` | `PPBBFPP` |
| `1672 2467 3172 4257 5372 6574` | `BFBBPFF` | `BFBBPFP` |
| `1726 2467 3126 4265 5326 7546` | `BPBBFPB` | `BPBBFPF` |
| `1742 2674 3142 5342 6254 7546` | `FFBBPFB` | `FFBBPFF` |

Changing the entry of the short class to `3124567` admits exactly
the four reversed lists. Reversal and relabelling to rounds gives
the same calculation in the other direction. The third possible
entry `2314567` gives no lists. Thus of the 184 candidates precisely
eight permit the balance step without changing an ordinary start.

The $F$ steps within each word are at different joints. Each can be
repaired exactly when that joint has at least one other step *after*
the replacement. In particular when the last letter is $F$, the
old short step at `2351` has gone, and its original joint count
must have been at least two. With $s$ forbidden steps, all repairable,
an original one-block 5,002 gives at most $s+1$ blocks, of the same
parity as $s+1$. The two cases with just one $F$ also give the
[open 5,039](../overview/open-extent.md) directly by cutting instead of repairing.
The third line with a short plain is the [Weeks example](../overview/weeks-5002.md).

## Why the lists are exhaustive

Balance is linear over the integers. Subtract the old equations
from the proposed full equations. For whole sixes alone this asks
whether the new rows have the same multiset of incoming names $r[:4]$
and outgoing names $(Pr)[:4]$. Each omitted suffix allows exactly
three rotations. Test $3^5$ or $3^6$ possibilities on each of the
four or two representative lists. Even relabelling preserves the test.

At 5,002 use the six missing suffixes and the short suffix. The
new incoming multiset minus `1234` must equal the new outgoing
multiset minus `2351`. Test $3^7$ choices for each of the 184 lists.
Each successful list has exactly one solution. Finally check the
words in the tables row by row, including the end and the locations
requiring a repair.

[The checker](../../python/near_completion.py) uses only the local files and
Python 3.10 or later. The second test relates the sample to the
[pinned 60 examples](../block-parity/local-sign.md#reproduce).

~~~sh
python3 -B python/near_completion.py
python3 -B python/near_completion.py "$data"
~~~
