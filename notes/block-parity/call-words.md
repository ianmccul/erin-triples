# Four bits from the calling

Write down just the plains and bobs, with each block read round a
circle. Count occurrences of short words, allowing overlaps and
including occurrences across the end of a block. Never join two
different blocks for a count. Use the parity of each total, summed
over all the blocks.

For example, `PBPBP` contributes one to the first tally whenever a
plain is followed by a bob, plain, bob and plain. There is no need
to know which bell leads, which six is being rung, or which calls
are at Q-sets.

| Bit | Add these tallies and take the parity |
| --- | --- |
| $a$ | `PBPBP` |
| $b$ | `BBPBB` and `PBBBP` |
| $c$ | `BBPPB` and `BPPBP` |
| $d$ | `B`, `BBBB` and `BPBPB` |

**Theorem on the 34 known patterns of joint counts.** There is a
gap between the following two classes of covers.

* **No separate block of five bobs** implies **at most one** of the
  four bits is one. This includes covers with separate plain courses.
* **An odd number of blocks** implies **at least two** of the four
  bits are one.

The two assertions hold for every choice of starts and calls at
those counts. **If both assertions hold for arbitrary counts, a
bobs-only peal is impossible.** A peal would have one block and
no five-bob block. Neither assertion has been proved in that
generality.

A bob rotates five bells and fixes the last two. Thus any five
successive bobs already close a separate block of 30 changes.
None of the eight words in this test contains five bobs.

The result goes in just the indicated directions. A cover with
two bits set can have an even number of blocks. An example with
one bit set need not be a two-block cover. Here are some
[explicit callings](../../data/additive-blocks.txt). The tallies are given
before taking their parity.

| Kind | Blocks | $a$ tally | $b$ tally | $c$ tally | $d$ tally | Bits |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 6 | 2 | 58 | 0 | 28 | 550 | `0000` |
| 23 | 20 | 8 | 76 | 79 | 466 | `0010` |
| 11 | 30 | 7 | 56 | 0 | 707 | `1001` |
| 14 | 43 | 21 | 42 | 63 | 756 | `1010` |
| 50 | 43 | 19 | 23 | 35 | 505 | `1111` |

Kind 50 here passes [every additive test on individual calls](../counting/mixed-lattice.md)
shared by the known covers having no block of one call type.
The longer words detect a difference missed by all those tests.

## What the counts mean

All four bits are invariant under reading the calling backwards.
For $c$ consider each `BPPB` and look at the call immediately before
it and the call immediately after it. The two contributions to $c$
ask whether the first is a bob and whether the second is a plain.
Their sum modulo two records whether the two flanking calls **agree**.
The words for the other three bits are palindromes.

A useful shorter test on the same data is that, without a five-bob
block, **`BBB` and `PPP` have the same parity**. Equivalently, count
each bob followed two calls later by a plain. Its tally must be even.
To see the equivalence, put $u_i=1$ for a bob and zero for a plain.
Expand
$$
        \sum_i\bigl(u_i u_{i+1}u_{i+2}+
                        (1+u_i)(1+u_{i+1})(1+u_{i+2})\bigr).
$$
The constant 840 is even. Cyclic summation cancels the two adjacent
products, leaving $\sum_i u_i(1+u_{i+2})$ modulo two. The tally is
odd in the displayed kind 50. It is even in some other odd covers,
so this test alone does not give the separation.

In fact, apart from the absence of `BBBBB` itself, there are exactly
**four independent linear relations** among parities of words of
length at most five on the known covers with no five-bob block.
Here they are after taking out the automatic cyclic relations.

| Words whose tallies sum to an even number |
| --- |
| `PPP`, `BBB` |
| `BP`, `BPPPP` |
| `BBB`, `BBPBB` |
| `PBBB`, `PPBBP`, `PBBPP` |

The second one says the number of runs of one to three plains between
bobs is even. For the third, without a block of bobs, the parity of
`BBB` counts the runs of exactly three bobs. Thus $b=0$ in that class.
[Allowing separate weights for every starting row](../counting/word-windows.md)
gives a further limit on linear tests.

## The full comparison

The [census at fixed counts](../overview/two-blocks.md#counting-kind-6) and its
[coverage check](../../python/two_blocks.py) show that the 60 supplied families
exhaust the starts and calls with the 34 known count patterns,
allowing relabelling and reversal. The two tables below give **sets**
of answers. Each displayed answer occurs.

| Without a five-bob block | Possible $abcd$ |
| --- | --- |
| 1, 2, 4, 8, 9, 13, 18, 29 | `0000` |
| 6 | `0000`, `1000` |
| 21, 22 | `0000`, `0001` |
| 23, 24 | `0000`, `0010` |

| Odd number of blocks | Possible $abcd$ |
| --- | --- |
| 14 | `0011`, `0110`, `1010`, `1111` |
| 50, 54, 56 | `1001`, `1011`, `1101`, `1111` |
| 51 | `1101`, `1111` |
| 53 | `0101`, `0111` |

The first table covers **365,322,213,972** labelled choices of starts
and calls. The second includes the [odd settings](pentagon.md) of
both sorts, with three or twelve plain courses made of singletons.
A setting is a successor permutation on all 840 sixes, with no
ordering of separate blocks or marked starting point on a circle.

On the union of the tables a cubic formula gives the answer. With
$k$ the number of blocks, compute in the field of two elements,
$$
                 k\bmod2=(a+b+ab)(c+d)+cd .
$$
This expression is one when both $c,d$ are one, or when exactly
one of them is one and at least one of $a,b$ is one. It need not
give the sign on even covers with a separate five-bob block.
For instance the displayed kind 11 gives one.

## How small can the test be?

Here all bounds refer to separating **these two classes** using
parities of words from the calling. No letter of a word includes a
bell name. The bounds already apply if one restricts the first class
further to mixed covers, in which every block contains both calls.

* **Length five is necessary.** Even knowing the parities of every
  word of lengths one through four leaves a collision between
  the two classes.
* **Four parity sums are necessary.** Allow a bit to combine any
  words of lengths one through five. Allow any final rule on the
  resulting bits, including nonlinear rules.
* **Eight distinct words are necessary with four bits.** If we are
  free to use more bits, **seven individual word parities** suffice
  and six do not. One such list is `B`, `BBPBB`, `BPBPB`, `BPPBB`,
  `PBBBP`, `PBPBP`, `PBPPB`. In that order, the answers in the first
  class are precisely the union of the following three lists. Each
  displayed variable independently takes the values zero and one.

~~~text
x 0 x y 0 z y
0 x y z x 0 z
0 x 0 y x 0 z
~~~

* **Degree three is necessary** for a polynomial over the field of
  two elements giving zero on the first class and one on the second,
  even using all word parities of lengths one through five as inputs.

### Reducing the data to 16 coordinates

Write $[w]$ for a word parity. We have
$[Pw]=[w]+[Bw]$ and $[wP]=[w]+[wB]$ by extending an occurrence
in either direction. The empty word has parity zero. Therefore
it suffices to keep the following 16 words in order.

~~~text
B
BB
BPB BBB
BPPB BPBB BBPB BBBB
BPPPB BPPBB BPBPB BPBBB BBPPB BBPBB BBBPB BBBBB
~~~

The first word is bit zero in the checker. Write $U$ for the set
of 16-bit answers without five-bob blocks and $V$ for the set with
odd numbers of blocks. Include reversals. The exact enumeration
below gives $|U|=74$ and $|V|=2,128$. Even if one excludes all
plain courses as separate blocks as well, the list $U$ is unchanged.
Its rank is 11, and the four short equations above together with
$[BBBBB]=0$ have rank five. This proves the linear count.

Form the 23,220 distinct differences $u+v$, with $u\in U$ and
$v\in V$. There is one with low eight bits zero, proving the
length bound. For the number of parity sums, the difference set
contains **all fifteen nonzero vectors** of the four-space with
the following generators as integers.

~~~text
50188  16481  51767  1834
~~~

The kernel of any map to three parity sums meets this space
nontrivially. Thus two settings from opposite classes give identical
answers to those three tests.

For the individual-word bound, after the reduction there are 53
distinct columns among the 62 words. For each difference record
all columns that see it. Every separating list must hit all these
sets. At each step take one still unhit set and branch on the first
column chosen from it, excluding its earlier columns in that branch.
Stop if there is no room or if disjoint requirements already need
more choices than remain. With room for seven columns the search
finds exactly 20 sets, all of size seven, up to identical columns.
For each such set, project all differences to its seven bits. The
vectors missed by the projection's image contain no three-dimensional
linear subspace after adjoining zero. Four sums of those seven tests
would have a kernel of dimension at least three, which proves the
eight-word bound.

For degree two, use a row for each answer in $U\cup V$ and columns
for the constant, the 16 bits and the 120 pairwise products. The
rank is 106. Adding a column for membership of $V$ raises it to 107.
This proves the degree bound.

## Exhausting the choices

Use [the independent switches](../overview/exact-parts.md#which-moves-are-included)
in a family. They include the four-start exchanges and changes of
the three calls of a complete Q-set. Their supports as changes to
the **successor map on suffixes** are disjoint. Each suffix
transition is therefore fixed or controlled by just one bit.
The transition determines the actual start and call uniquely,
which is checked on all 5,040 possibilities. Each switch has even
sign, so the parity of the number of blocks is constant on a family.

**Excluding short blocks.** For each five-bob circuit list its
required five transitions. If they are available without
contradiction they specify a partial setting of the switches.
Forbid just that setting. For mixed covers do likewise with each
of the seven-plain circuits. Split the remaining settings into
disjoint subcubes by fixing any switch forced by a one-bit
restriction and otherwise branching on either choice of a switch
in a remaining restriction. Stop when no restriction is left.
The remaining bits can then be freely chosen.

**Word counts.** From each of the 840 suffixes follow every
consistent path of five calls. The contribution to the 16 bits
on a path is multiplied by its indicator, the product of its switch
bits fixed to one and the complements of those fixed to zero.
Expand over the field of two elements. After fixing the switches
of a subcube, group free bits by joining any two occurring in
the same monomial. No connected group in these calculations has
more than fifteen bits. Enumerate the values separately on each
group, then combine the answers by XOR and the multiplicities by
multiplication and addition. This gives all the possible word
parities, including the contribution of the constant term.

A [second check](../../python/check_call_words.py) starts afresh at each suffix.
Collect **every** switch which could affect the next five calls,
then try all settings of those switches and tally the full 32 words.
The call is read by checking whether the last two bells stay
fixed. The largest local truth table has ten bits. Transform each
table by binary finite differences and compare every coefficient
after summing over the suffixes. This uses 513,237 local settings.
It also recovers the forbidden five-bob assignments by checking
the five successive suffixes directly.

### Numbers of covers

Here $H$ is the order of the family stabilizer, including odd
relabellings with reversal. A column headed “settings” refers
to a single family representative. A labelled total is that number
times $5040/|H|$. The orbit columns identify relabellings and
reversal. For each element of $H$ use its signed permutation of
the switches. A cycle with an odd number of complements gives
no fixed setting. Otherwise it has two choices until some bit
is specified, after which it has one or zero. Multiply over
cycles and sum over the disjoint subcubes. Averaging over $H$
gives the orbit count.

| Kind | Order of $H$ | No five-bob block, settings | Orbits | Mixed settings | Orbits |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 120 | 1,073,741,824 | 8,956,288 | 1,073,741,824 | 8,956,288 |
| 2 | 120 | 1,073,741,824 | 8,956,288 | 1,024 | 22 |
| 4 | 120 | 1,024 | 22 | 1,024 | 22 |
| 6 | 20 | 1,073,741,824 | 53,703,616 | 1,073,741,824 | 53,703,616 |
| 8 | 20 | 1 | 1 | 1 | 1 |
| 9 | 20 | 1 | 1 | 1 | 1 |
| 13 | 168 | 1 | 1 | 0 | 0 |
| 18 | 24 | 1 | 1 | 1 | 1 |
| 21 | 10 | 1,048,576 | 104,968 | 1,048,576 | 104,968 |
| 22 | 5 | 1,024 | 208 | 1,024 | 208 |
| 23 | 8 | 390,625 | 49,075 | 390,625 | 49,075 |
| 24 | 8 | 390,625 | 49,725 | 390,625 | 49,725 |
| 29 | 24 | 16,777,216 | 701,216 | 65,536 | 2,888 |

The two labelled totals are **365,322,213,972** without five-bob
blocks and **316,715,647,542** mixed. Up to relabelling and reversal
these give **72,521,410** and **62,866,815** respectively.

## Reproduction

The [word checker](../../python/call_words.py), [truth-table check](../../python/check_call_words.py)
and [orbit calculation](../../python/mixed_census.py) use the standard library
with Python 3.10 or later. Use the [pinned catalogue](../../README.md#reproduction)
for the last three commands.

~~~sh
python3 -B python/call_words.py
python3 -B python/call_words.py "$data" --minimum
python3 -B python/check_call_words.py "$data"
python3 -B python/mixed_census.py "$data"
~~~
