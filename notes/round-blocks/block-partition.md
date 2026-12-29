# Symmetries of two complementary sets of rows

Suppose two true round blocks of bobs-only Erin Triples give all
5,040 rows between them. Put the rows of the first in set A and the
others in set B. Forget the order of ringing. How many ways can we
rename the bells and leave A and B as they are?

**At most 14**, counting the identity, even allowing renamings that
interchange the two sets. If 14 is attained, every renaming must
preserve each side separately. The group is then dihedral, generated
by a seven-cycle and a reversal of that cycle. The bound applies to
unequal blocks too and does not assume the [known patterns](row-partitions.md)
are complete. In those patterns the largest group fixing each side
has order five.

Unlike the [test of repeated words](two-periods.md), the calculation
lets the starts and calls change arbitrarily within each set of rows.
Having the same rows is a much weaker condition than having the
same calling. These bounds concern a division into **two** circuits.
They put no restriction on the symmetry of the whole set of rows in
one 5,040.

## The objects being permuted

The 5,040 rows come in [840 sixes](suffix-symmetry.md#the-set-of-rows-and-the-set-of-sixes).
Take even starts separately in both blocks, reading backwards if
necessary. A six is named by the last four bells of an even row.
An even renaming acts on those four bells as written. For an odd
renaming first turn `defg` into `edgf`. This is the suffix at an odd
row of the same six.

If a group $K$ fixes A as a set, it fixes B too. Colour each orbit of
sixes under $K$ either A or B. A solution supplies one such colouring.
The first test below tries colourings. The second tests each side
separately and can exclude many colourings at once.

## Necessary conditions for a colouring

**Counters.** Use the [21 comparisons](../overview/exact-parts.md#two-parts),
half their sum after subtracting one, and 70 indicators of the
cyclic order of the last three bells. Each of these 92 functions of
the start has an integer change depending only on the six. For the
last group, the rear three before and after are `efg` and `dfg`
in cyclic order. The program checks independence of all entries
and calls directly.

Sum the changes over the members of each orbit. A colour class
which comes round must have total zero in every coordinate.
Each resulting equation is imposed on the A bits. The B bits then
satisfy it as the whole extent sums to zero. Clear common factors.
For an equation with negative weights, complement the corresponding
bits to put all weights on one side with a constant target. Record
the possible partial sums and disallow steps that can no longer
reach the target.

**Possible starts.** Apply the group to even starts, reversing
each six for odd group elements. On A, any one start orbit can
contain selected starts, unselected starts, or both. Record two
bits, one for each possibility. Use a separate set of bits for B.
Either value can occur on a partially selected orbit. We never
make the assumption that all decisions in an orbit agree.

For example, if a selected start occurs anywhere in an orbit,
one possible successor must also occur and there must be a
predecessor. To justify testing at just one representative, take
the image of the entire proposed circuit that brings the selected
start to the representative. The circuit still works on the same
colour, reversing direction if necessary.

The same argument works with any clause. If a literal can be false,
some other literal of the clause can be true. Apply this to the
one-start rule for each six of the colour, to the zero-start rule
off the colour and to the [17 allowed joint states](../repetition/five-bells.md#a-smaller-necessary-problem).
We keep the joint conditions for each colour separately. The result
is a relaxation. A choice passing this stage may still give no circuit.

## One full circuit on a given side

Use a variable for each of the 2,520 actual even starts and one for
each possible plain or bob leaving it. A selected six has exactly
one selected start, an unselected six none. Each selected start has
one incoming and one outgoing call. Unselected starts have neither.

For groups of order above 14 we may [forbid whole pure
circuits](suffix-symmetry.md#five-and-seven-parts) of seven plains or
five bobs. Such a circuit alone has at most 14 symmetries, and it
cannot be part of a longer circuit. For equal halves it is too
short anyway.

Any satisfying choice at this point gives a collection of circuits.
If there is more than one, take any one circuit and a six present
outside it. Forbid the simultaneous choice of all its calls and that
outside six. This clause holds for every possible single circuit,
including at other colourings. Repeat until finding a single circuit
or exhausting the possibilities.

On failure the SAT solver returns some of the assigned colour bits
which already suffice for failure. Forbid that partial assignment.
Its complement must fail too, since both colours must give single
circuits. Also forbid every image under a renaming which conjugates
$K$ to itself. A time or conflict limit never counts as an exclusion.
The program tries both sides briefly and, where necessary, goes
back to them without a limit.

## Which groups need testing?

The [subgroup calculation](../starts/parity-symmetry.md#which-subgroups-have-to-be-tested)
lists all 96 classes up to relabelling. Every group of order greater
than 14 contains a conjugate of at least one of the 25 groups below.
A colouring invariant under the larger group would also be invariant
under that subgroup. The [checker](../../python/block_partition.py) verifies the
inclusions before relying on the list.

| Order | Class numbers | Groups tested | Partial assignments excluded before taking images |
| ---: | --- | ---: | ---: |
| 60 | 15, 16 | 2 | 25 |
| 36 | 25 | 1 | 18 |
| 24 | 26–39 | 14 | 9,105 |
| 21 | 40 | 1 | 646 |
| 20 | 41–43 | 3 | 6,207 |
| 18 | 44–46 | 3 | 1,191 |
| 16 | 47 | 1 | 16,319 |

All 25 searches ended with no colourings left. The next order down
is 14, with just the one class 48, generated by `1325476` and
`2143657` in the notation giving the images of bells 1 to 7.

## Including renamings that exchange the sides

An exchange requires two equal halves. The subgroup $K$ fixing both
sets has index two in the group allowing exchanges. Thus an exchange
$x$ must normalize $K$ and $x^2$ must be in $K$. On the orbits of
sixes it must interchange pairs, fixing none. Try every such action,
identifying conjugates in the normalizer. Different renamings giving
the same action impose exactly the same colour constraints.

Require opposite colours on each exchanged pair of orbits. It now
suffices to find a circuit on one colour, since its image would give
the circuit on the other colour. The [exchange program](../../python/block_swap.py)
tests the resulting choices.

| Order of $K$ | 7 | 8 | 9 | 10 | 12 | 14 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exchange tests | 0 | 1 | 2 | 3 | 15 | 0 |

All 21 tests fail. The last, class 70 of order eight with exchange
`1235467`, took 52,557 partial assignments before taking images.
Thus whenever an exchange exists the subgroup fixing each side has
order at most six. Including the exchanges gives order at most **12**.
In particular, equality in the overall bound of 14 would require the
dihedral group above to act without exchanging the two sides.

## Reproduce

Use Python 3.10 or later with `python-sat` and assertions enabled.
The runs used version `1.9.dev27` with `cadical195`. The number
of excluded partial assignments can depend on solver choices.

~~~sh
python3 -B python/block_partition.py --coverage --groups 15 16 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47
python3 -B python/block_swap.py --coverage --groups 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 70
python3 -B python/check_block_partition.py
~~~

The last command is a positive check. It rings ten concrete pairs,
including four with five parts and two with reversed callings. It
assigns the actual orbit bits on both colours and checks each arc
against the full circuit test. As a control on odd renamings it also
tests a single plain course and a single bob orbit in the
[cover consisting of pure circuits](../cubes/orbit-rectangles.md), allowing
the remaining side to have many circuits.
