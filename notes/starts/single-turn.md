# Turning just three bells

[Two pages with the two squares](../../pdf/single-turn.pdf) ·
[Repeat all 26 checks](../../downloads/single-turn.zip)

Take all 5,040 rows of Erin Triples in one or more round blocks of
whole sixes, using plains and bobs. Count how often each ordered
front four comes up at a six start. **No turn of three bells leaving
the other four alone can preserve all 840 counts.** This holds even
when the starts and calls are allowed to change.

[Claude reported this for complete covers](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/cubes/README.md#symmetric-numbers).
We give a new check and a way to see why it makes sense to look first
at the four bells left alone. There is no assumption about a list of
known designs.

## What can the four fixed bells do?

Let the moving bells be `567` and write `n(abcd)` for the number of
six starts beginning `abcd`. The six starts are taken even. From
`abcdefg`, a plain gives `caebgdf` and a bob gives `caebdfg`.
In particular the front four of the next start will be `caeb`
either way. So `n(caeb)` also counts the starts with `abc` at the
front and `e` in fifths.

Fix an order `abcd` of `1234`. Count the starts with `abc` in
front, first by fourths and then by fifths. The three moving bells
make equal contributions in each calculation. Thus

~~~
n(abcd) + 3 n(abc5) = n(cadb) + 3 n(ca5b).
~~~

Consequently `abcd` and `cadb` have the same count modulo three.
Call this operation on an ordered four a turn of the **places**.

We also have two sums of three.

~~~
n(abcd) + n(bcad) + n(cabd) = 3
n(dbca) + n(cdba) + n(bcda) = 3
~~~

For example, the first line counts the three sixes with `d` in
fourths and the specified cyclic order of `abc` in front. Rotating
the front three changes the start of a six but leaves its six rows
unchanged. Each six must be taken once.

Now `cdba` turns to `bcad`, and `cabd` turns to `bcda`. Subtracting
the lines therefore shows that **interchanging firsts and fourths
preserves the residue**. Two turns of the places give `dcba`, so we
can also interchange seconds and thirds. A single turn interchanges
the pairs. Hence the residue depends only on the pairing

~~~
(first, fourth)   (second, third).
~~~

There are three pairings of the four bells, and each line above
contains all three. Their residues must sum to zero modulo three.
Three twos are impossible since the actual counts sum to three.
This leaves just 88 possible lists on the fixed bells.

| Residues | What the 24 counts can be | Lists |
| --- | --- | ---: |
| All 1 | Every count is 1. | 1 |
| 0, 1, 2 | The zero cannot be 3 since the 1 and 2 use up the line. Assign the three residues to the three pairings. | 6 |
| All 0 | Each count is 0 or 3. There are nine choices for each parity of the order, as explained below. | 81 |

For each parity put the twelve orders in a four-by-four square
with the third bell indexing the row and the fourth bell the
column. The diagonal is empty. The columns sum to three by the
front-three argument. The rows sum to three by counting at the
other end of a six. For a given third bell `e` of the next start
these are the three sixes with `e` in fifths and a specified cyclic
order of the front three. With only 0 and 3 available, each row and
column therefore has exactly one 3. The positions form a permutation
without fixed points. It is either one four-cycle (six choices)
or two interchanges (three choices).

Renaming the fixed bells and the moving bells separately, with
reversal for an odd renaming, reduces the 88 lists to **twelve**.
Reversal changes `abcd` to `badc` before the renaming. This
calculation only concerns necessary conditions on four bells.

To see the reversal, go backwards through every block. The new
start of a six is the last row before its call, `acbedgf`. If
the next six used to start `caeb`, the reversed join arrives at
`acbe`. Thus reversal interchanges firsts with seconds and thirds
with fourths in the count table. The reversed start is odd. An odd
renaming restores the convention of even starts. Renamings within
`1234` and within `567` preserve the condition in question since
they take the moving cycle either to itself or to its inverse.

## Where to split the last case

There is more information at the other end of the problem.
Consider the sixes with `567` in the front three places in any
order. There are 24 such sixes. For each fixed bell `d` we have

~~~
n(567d) = n(675d) = n(756d) = 1.
~~~

The counts are equal by the assumed turn and sum to three. The
same applies with the other cyclic order of `567`. Also, with `d`
in thirds and `567` occupying firsts, seconds and fourths, each
count is one by the other line sum. That settles 48 counts in
every case.

**Only for the list of 24 ones**, we can go further. For an order
`abcd` of `1234`, the one start counted at the preceding end by
`n(cadb)` has `abc` in front and `d` in fifths. So a moving bell
must be in fourths. It follows that `n(abc5)`, `n(abc6)` and
`n(abc7)`, being equal, are at least one. Apply the argument also
to the other turns of the front three. The line sum now makes
`n(abc5)` exactly one. The original equation gives `n(ca5b) = 1`
as well.

In this last case we split on the actual starts of the 24 sixes
above. For a cyclic order of `567`, put one six in each off-diagonal
square of a four-by-four board, indexed by the bells in fourths
and fifths. The order of the last two is forced by evenness.
Colour the square by the turn of the front three that starts the six.
Each row and column must use each colour once, by the 48 counts
already settled. For example, a square containing `567` with `d`
in fifths contributes to `n(75d6)` at the next join.

There are 24 colourings of a board, found by trying the six
permutations in each row and checking the columns. Together the
two cyclic orders give `24 × 24 = 576` possibilities. All
`24 × 6 = 144` renamings above are still available since the
fixed counts in this case are all one. They give **15 classes**.
In the other eleven cases we do not reduce the starts by those
144 renamings. A renaming that moves the prescribed counts might
otherwise lose a solution.

Thus we have **11 + 15 = 26** questions.

## Checking the joins

Number the 2,520 possible starts in lexical order. For each, use
one variable to say whether the start is used and two more to
say whether it is followed by a plain or a bob. Choose exactly
one start per back four. Require one incoming and one outgoing
join at each chosen start, and neither at every other start.
This is precisely a set of closed blocks. The generator also rings
the sixes from scratch and checks that the 840 sets of six rows
partition the extent.

For an ordered front four `q`, three further variables record
whether `n(q)` is at least 1, 2 and 3. Check each threshold
against both the three available starts with that front four
and the three possible starts that go there. For threshold `k`,
any `k` selected rows force it true, and any `4−k` absent rows
force it false. Only the thresholds are shared between front
fours related by the turn. There are 24 fixed front fours and
`816 / 3 = 272` moving triples. This gives

~~~
2,520 + 5,040 + 3 × (24 + 272) = 8,448 variables.
~~~

The 53,072 clauses before splitting include the line sums and
some redundant implications. Cases 1 to 11 add 120 prescribed
thresholds each. Each part of case 12 adds 264 thresholds and
24 required starts.

As a positive check the generator changes the hypothesis to two
simultaneous turns of three bells. It rings an explicit set of 16
round blocks and checks **every clause** in the corresponding
formula against those starts and calls.

## Result and limits

All 26 cases failed. CaDiCaL 3.1.1 produced proofs and a separate
C++ checker verified every addition up to the empty clause in
each case. In one run this took 4,781,698 additions and 176,607,440
references to earlier clauses. We counted a total of 240.01 CPU
seconds for the solver and 18.68 for the checker. Times and proof
lengths can vary. The proof of the split above is part of the
argument. The machine checks concern the resulting formulas.

A single turn of three bells is therefore impossible for the
integer counts of a complete set of closed blocks. In particular
it is impossible in a bobs-only round 5,040. The argument uses
every join. It does not cover a 5,039 with its one missing join,
or exclude two simultaneous turns of three. It leaves open the
general question of a bobs-only peal.

## Repeat the calculation

Use the files from [the download](../../downloads/single-turn.zip).
Each run starts from a fresh extraction. The external solver is
only needed for the last step. The proof streams are generated and
checked as they are read, so there is no need to save them on disk.

For the input generation, symmetry checks, positive example and
small tests of the checker use Bash, Python 3.10 or later, a C++20
compiler and the usual GNU command-line utilities.

~~~sh
bash verify.sh
~~~

For the complete computation, instead give the directory containing
`cadical.hpp` and the static library file. For example, from a fresh
extraction with a separate build of [CaDiCaL](https://github.com/arminbiere/cadical)
in a neighbouring directory, use

~~~sh
bash verify.sh ../cadical/src ../cadical/build/libcadical.a
~~~

The script verifies the input hashes and checks that all 26 proofs
reach the empty clause. `inputs.tsv` lists the split inputs and
`whole.tsv` the unsplit input. The first eleven image counts in
`inputs.tsv` sum to 87 lists of fixed counts. The final fifteen
sum to 576 pairs of boards for the remaining list. `steps.tsv`
records one complete run. The checksums in `SHA256SUMS` cover the
files supplied here.

The checker accepts the unit-propagation part of textual LRAT.
To justify a clause, suppose all its literals false. Consult the
specified earlier clauses in order. Each forces a single literal
until a clause has no remaining possibility. The contradiction
proves the proposed clause. Proving the empty clause settles that
case. The checker rejects missing clauses, unsupported negative
hints and a stream that ends before the contradiction.
