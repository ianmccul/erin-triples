# How far apart could two true cuts be?

Rotate the **834 letters** of a true bobs-only 5,002. Keep the position
of the short group fixed at the close. Ten or eleven other cuts must
[come round](rotate-calls.md). How many could be true?

**At most seven cuts could be true, including the original.**
Two true cuts must be at least **36 calling positions apart** in either
direction. If both callings start and end with a plain they must
be **more than seven courses apart**. A course here means 14 letters.

The bounds allow all omissions, calls and counts. We know no example
with even two true cuts. At [Weeks's counts](../../pdf/rotate-calls.pdf) we know
that only one is true. Moving actual changes through rounds, as in the
[example recovering all 38 rows](../../pdf/different-5002.pdf), is a different
operation that moves the short group too.

## The short passage

Write the calling $AB$ and try cutting it after $A$. Let $n$ be the
number of letters in $A$. Complete the last group temporarily by adding
`1.3`. Every step now consists of a plain or bob followed by `3.1.3.1.3`.
The complete word takes rounds to $T=$ `3124567`. When changing bell
names, $T$ sends 1 to 3, 3 to 2 and 2 to 1.

Let $h$ be the row at the cut. To come round with $BA$ it must start
with `123`, `312` or `231`. Write $a=0,1,2$ respectively, so the front
order is given by $T^a$. Let $S$ be the set of $n$ back-four labels
visited **before** the letters of $A$ and $M$ the six missing labels
in the original. The label of $h$ belongs to neither $M$ nor $S$.

Ring $BA$ temporarily from $h$. The labels of $B$ are unchanged and
those of $A$ become $TS$. By the [rule for a true cut](rotate-calls.md#what-a-true-cut-would-have-to-miss),
before restoring rounds we must have

$$
                 (M\cup S)\setminus TS=T^a M .
$$

Group the labels into orbits under $T$. There are 24 singletons,
the orders of 4, 5, 6, 7, and 272 triples. Call the singletons *pure*.
One missing label is pure. The other five belong to five distinct
triples. Every other triple must be wholly in $S$ or wholly outside it.
In each triple with missing label $s$ the possibilities are forced.

| $a$ | Front at cut | Members in $S$ | Number per triple |
| ---: | --- | --- | ---: |
| 0 | `123` | None | 0 |
| 1 | `312` | $Ts,T^2s$ | 2 |
| 2 | `231` | $T^2s$ | 1 |

For example, in the third line we must have $T^2s$ in $S$ so that
$TS$ fills $s$, and we must keep $Ts$ out so that $TS$ leaves $T^2s$
empty.

## Checking every passage up to 98

Walk from rounds, taking both possible letters at every step. Stop at
any repeated label. Charge once for every orbit touched, charging its
whole size. Write $C$ for this running total. At a qualifying cut
the table requires $C=n+5a$. Thus, for a search up to length $D$,
**stop whenever $C>D+10$**. This is the only extra pruning used by
the `--simple` version. At each possible end try all 184 lists.
The five incomplete triples must account for the entire excess $C-n$.

The faster version also uses the following lower bounds. A candidate
with $a=0$ needs at least $C$ steps. With $a=1$, if $c$ of its five
special triples have already been touched, deduct $3c$ and add ten,
the total number of visits required in those five. With $a=2$ add five
instead. Take the largest possible $c$ over the lists for each bound.
Counting an already impossible list only weakens the bound. Stop if
all three lower bounds exceed $D$.

| Lengths in letters | Passages and lists passing the test |
| --- | ---: |
| 1 to 35 | 0 |
| 36 | 8 |
| 37 to 41 | 0 |
| 42 | 4 |
| 43 to 84 | 18,564 |
| 87 | 13,900 |
| 90 | 25,892 |
| 93 | 40,400 |
| 96 | 85,400 |
| Other lengths through 98 | 0 |
| **Total** | **184,168** |

These are necessary conditions on one passage. They do not supply a
completion. Every passage in the table ends with front order `231`.
Just **six** have a plain as both first and last letter, all at length
96. Each leads to a contradiction in the rest of the ringing.

To check those six, keep all three even rows at each ordinary label
except omissions. At `4567` keep just rounds. A step into this label
must reach `3124567` when completed, so represent it as going to rounds
and delete all other steps into that label. Fix the displayed passage,
including its row at the cut. Delete conflicting steps. Now

1. choose a row if it is the last candidate at its label and delete
   the alternatives to any chosen row,
2. delete any row with no possible predecessor or no possible successor,
3. if a chosen row has just one possible step in or out, require that
   step and its other endpoint and remove all conflicting steps.

It is impossible to delete a required row, to choose two at one label
or to lose every candidate for a label. This disposes of all six cases.
Two cuts that each give a calling beginning and ending with a plain
would require the intervening passage to begin and end that way.

## From a pair to a bound of seven

Suppose we have several true cuts on the circle. Consider the gaps
between successive cuts, applying the argument above with each cut
in turn as the start. In a gap write $p$ for the **number** of pure
labels it uses. There are 23 in total. A cut only changes the names
of whole triples and the positions within them. Thus over all the
gaps the last column of the first table sums to two, the two actual
visits to each partly missing triple. There is either one gap with
$a=1$ or two with $a=2$. All other gaps have $a=0$.

At most one gap can have fewer than 96 letters. This follows from a
small additional detail of the enumeration. Write $t$ for the bell
in the last two places of all six missing labels. Its position in
the pure missing label stays fixed through all the true cuts, whose
missing lists are all different. For gaps shorter than 96 the following
are the only possibilities.

| Position of $t$ in the pure missing label | Forced list |
| --- | --- |
| Last | At the cut starting the gap, `1426 2564 3126 4756 5267 7326` |
| Next to last | At the cut ending the gap, `1672 2467 3172 4257 5372 6574` |

### A gap with front `123`

Here $S$ is closed under $T$. Thus $n-p$ is divisible by three.
In fact **$n\ge118$**. For this case we can dispense with the
whole missing list. Run the direct search from rounds, charging
one on first seeing a pure label and three on first seeing a
non-pure orbit. Reject a repeated label. Stop if this cost exceeds
117. At any possible endpoint with front `123` and label still
unused, equality of the running cost and the length is necessary.
None of the 20,972,208,293,668 visits in the split calculation
gave such a nonempty passage.

### Add up eight gaps

Choose eight true cuts if there are that many. If there is one
gap with $a=1$, the other seven need at least 118 calling positions each.
The total is then at least $7\cdot118+36=862$. If there are two
gaps with $a=2$, the remaining six each need at least 118
calling positions and at most one of the two shorter gaps can cost less
than 96. So even in this case we need

$$
                   6\cdot118+36+96=840
$$

calling positions. There are only 834. This proves the bound of seven.

## A shorter calculation giving eight

Just the search to 98 already gives $n\ge99$ for a gap with
$a=0$. Here $p$ can be
neither one nor three. To see this, let $[xyz]$ denote a cyclic
triple. A step at label $defg$ takes $[dfg]$ to $[efg]$, with either
call. For triples consisting of bells 4 to 7, the total contribution
of any complete $T$-orbit of three steps vanishes modulo three.

For the pure steps draw the 24 directed edges $[dfg]\to[efg]$.
They are distinct. The eight vertices split into two sets of four.
The even orders $defg$ go from the first set to the second and the
odd orders go the other way. Both endpoints of the gap are in the
first set since both rows start `123` and are even.

The first pure step, at rounds, is even. Balancing departures and
arrivals in the second set modulo three shows that the counts of
even and odd pure steps are congruent modulo three. This rules out one.
With three, all three must be even and must finish at the same vertex.
They would start at three distinct vertices, leaving at least one
imbalance outside the two endpoints. This rules out three.

Consequently $2n+p\ge204$. For $n=99$ we need at least six pure labels,
for $n=100$ at least four, and for larger $n$ at least two.

### Add up nine gaps

If there were nine or more true cuts, select nine. At least seven
of the gaps have $a=0$. Of the remaining two, one has at least
36 letters and the other at least 96. Both start with a pure label.
Summing $2n+p$ gives at least

$$
               7\cdot204+(2\cdot36+1)+(2\cdot96+1)=1694 .
$$

Only $2\cdot834+23=1691$ is available. This proves the weaker bound of eight.

## Reproduce

Python 3.10 or newer with assertions enabled verifies the length-36
result directly, including the eight surviving passages. For the full
search add C++20 with assertions enabled. The default search visits
402,638,937,126 partial passages. The Python audit checks every surviving
word against the set equation. It also tests the two forced lists, the
six propagation arguments and the arithmetic of the pure labels.

~~~sh
python3 -B python/cut_spacing.py
d=$(mktemp -d)
python3 -B python/cut_spacing.py --input "$d/lists"
g++ -std=c++20 -O3 -march=native cpp/cut_spacing.cpp -o "$d/search"
"$d/search" 98 <"$d/lists" >"$d/all"
python3 -B python/cut_spacing.py --audit "$d/all"
~~~

The ordered digest is
`36264195015136683a7c17cc87205823eec8ad8cd51cdb4847b500e7a2e33e2d`.
For the direct cost bound alone, append `--simple` to the search
arguments. To split the work use `98 i k` for each $0\le i<k\le256$
and give the audit all the files. The allocation uses the first
eight letters. Allow several CPU hours.

I repeated the search with the direct bound alone in 64 pieces.
It visited 1,955,518,371,146 partial passages. All 184,168 lines
of surviving passages agreed after sorting with those from the
32 pieces of the default search. The audit gave the same digest.

### Check the stronger bound

[whole_passage.cpp](../../cpp/whole_passage.cpp) uses the zero-excess test
for front `123`. The [checker](../../python/whole_passage.py) compares its
answer through 38 with a direct Python walk using place notation,
both unsplit and in seven pieces. The 117-letter search takes
substantially longer than the earlier tests. The counts above
include visits in the repeated prefixes in 256 pieces. The
pieces can be run independently.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/whole_passage.cpp -o "$d/whole"
python3 -B python/whole_passage.py --control "$d/whole"
for i in $(seq 0 255)
do
    "$d/whole" 117 "$i" 256 > "$d/gap-$i.log"
done
python3 -B python/whole_passage.py --audit "$d"/gap-*.log
~~~

The ordered digest for the split counts is
`4ac6ceb3f2eb07f52d76935edd280a0bbfcf32271cb7bcef70570f68b73f070d`.
