# Five or ten when the starts have a symmetry

[One-page account](../../pdf/fewer-pairings.pdf) · [Fixed bell](../../data/symmetric-pairings.tsv) · [Moving bell](../../data/moving-bell.tsv) · [Download](../../downloads/fewer-pairings.zip)

**Take a complete set of round blocks of bobs-only Erin Triples.
Suppose a nonidentity renaming of the bells sends its 840 six starts
to themselves as a set. If a bell gives ten or fewer pairings then**

* **every renaming preserving the starts fixes that bell**, and
* **the pairings are Wren's five or exactly the other ten**,
  up to a change of names.

No count table is assumed. The calls need not have any symmetry.
The argument is a finite search. It also applies at the other end
of the six and to an open 5,039 with this symmetry of the starts.

In particular a set of starts giving eight or nine pairings, or a
different sort of ten, would have to change under **every**
nonidentity even renaming. This leaves open the possibility
of a symmetry combining an odd renaming with reversal.

## What to look for

Choose any bell and call it 7. In each of the 120 even starts
`abcde7g` form the pairing `ac bd eg`. Write each different pairing
just once. Count the occurrences of each pair of bells in what
you have written.

* With five, each pair occurs once.
* With ten, each pair must occur twice. Then the five missing
  pairings contain each pair once.

The bells in fifths and sevenths are always paired. All fifteen
pairs occur there since each back four occurs once. With just five
pairings, this already forces a system of five. All six such systems
are equivalent. See [the hexagon argument](eight-pairings.md#the-three-possibilities).
For an example of the second answer take the ten pairings **outside**
the following five.

~~~
15 24 36     16 25 34     14 23 56     12 35 46     13 26 45
~~~

The [earlier calculation](five-or-ten.md) starts with the 34 tables.
Here we work directly with the possible rows of a six.
The question of **which** sets of 840 starts give the answer ten
is a further question. For the known tables see
[Where the 1,153 come from](pairing-drawings.md).

## If a symmetry moves the chosen bell

The stronger bound is now [thirteen pairings](moving-twelve.md).
Here is the argument for ten, which also explains the choices
of renaming in the calculation for twelve.

Enlarge the list to any ten pairings. Of the 3,003 sets of ten,
2,058 cover all fifteen pairs of bells. We allow the ten for 7
to be entirely different from those for the bell to which 7 goes.

Which symmetries must we try? All starts are even rows, so only
even renamings can preserve this set. A single 3-cycle is impossible.
Put its four fixed bells at the back. It moves the three possible
starts of that six cyclically, and we need exactly one.

Take a power of a symmetry moving 7. If a power of prime order still
moves 7 we can use it. **One case would be missed by stopping there.**
A four-cycle on four other bells together with a swap moving 7 has
order four and its square fixes 7. We include the order-four group
itself. The checker verifies coverage directly for all 2,520 even
renamings, including every power needed.

Here a string gives the new names of `1234567`. The two forms of
order three are separate under even renamings which fix 7.

| Order | New names | Tests after renaming | Possible completions |
|---:|---|---:|---:|
| 2 | `7432561` | 360 | 0 |
| 3 | `2745361` | 360 | 0 |
| 3 | `3475261` | 360 | 0 |
| 4 | `1345276` | 540 | 0 |
| 5 | `2347561` | 524 | 0 |
| 7 | `2345671` | 694 | 0 |
| **Total** | | **2,838** | **0** |

For each line we identify two sets of ten if an even renaming
fixing 7 takes one to the other and preserves the cyclic group.
It need not preserve the chosen generator. No test allowed a
complete set of blocks. Thus every symmetry fixes the chosen bell.

There are 2,512 distinct solver inputs among these 2,838 tests.
For order four the square of the renaming fixes 7. A pairing for
7 must then be allowed both as written and after applying that
square. The 540 bounds reduce to 214 distinct inputs. The checker
still tries all 540. This explains why the quick test, including
nine fixed-bell inputs, reports 2,521 distinct inputs repeated.

## If the symmetry fixes the chosen bell

Some power has prime order and still gives a nonidentity renaming.
The possible orders are 2, 3 and 5. We again exclude a single
3-cycle. Here the actual set of pairings must be preserved by
the renaming.

First allow **at most nine** pairings. List the invariant sets
of five through nine covering all pairs. If one set we want to
test is contained in another, testing the larger one includes
every answer to the smaller one. Keep only maximal sets, up to
renaming. This matters because a set can be maximal even if it
contains fewer than nine pairings.

Next allow **at most ten** and do the same. This time set aside
any ten whose complement is a system of five. We want to allow
that answer, and have already dealt with all smaller possibilities.

| Order | New names | Maximal through nine | Maximal through ten | Set aside | Distinct tests across both steps |
|---:|---|---:|---:|---:|---:|
| 2 | `1462537` | 13 | 16 | 1 | 23 |
| 3 | `2316457` | 4 | 5 | 1 | 6 |
| 5 | `1365247` | 1 | 3 | 1 | 3 |
| **Total** | | **18** | **24** | **3** | **32** |

Seven of the 39 test labels repeat an earlier input. In all
32 distinct tests **every completion has just five pairings**.
The calculation does not need to find any completion in the
three cases set aside. In particular it does not need a count
of all ways of ringing the other ten.

## How a test works

At a back four choose one of three possible starts. Mark a
start impossible if it gives a forbidden pairing. Every row
in the same orbit under the chosen renaming must have the
same answer. At a front four consider the three starts and
the three sixes which can lead to them. Keep exactly those
selections on the two sides that can be joined by plains and bobs.

The checker builds the local conditions from place notation.
It tries all bijections between the two sides, allowing the empty
one. The symmetry concerns only the **selected starts**. It is
never imposed on those bijections. Once the starts are chosen,
the joints can be matched independently, giving disjoint round
blocks. No further test of connectivity is required.

Remove any choices incompatible with a decision already made.
If all choices at a back or front four agree on a row, decide
it and continue. A contradiction rules out that branch. Otherwise
try the remaining choices of a six in turn. The program also
looks ahead at trial choices and makes the deductions common
to all surviving trials.

For a check on the positive answers we include
[the actual choices](../../data/symmetric-starts.xz)
for one system of five per order. The program checks the back
fours and all the possible joins afresh. It renames the sets to
form the expected answer for each test and compares hashes of
the entire lists. The two familiar count tables 4 and 6 are
identified after the search. They play no part in the exclusions.

## What about a 5,039?

A true 5,039 from a six boundary contains 840 whole sixes if
we include the initial row. If a nonidentity even renaming
preserves those starts, the same starts can be joined in legal
round blocks. The [argument about the gap](open-symmetries.md#why-a-new-design-cannot-add-to-these-numbers)
uses only this one even renaming. A unique excess or a unique
failed joint would have to fix an ordered four, which is impossible.

For the other end of each six, read each six backwards and make
an odd change of names to start on even rows. The reversed internal
place notation is unchanged and each join remains a plain or a bob.
Renaming the starts before reversing has the corresponding effect
after reversing. This proves the same assertion at both ends.

## Repeat the calculation

Unpack the [ZIP](../../downloads/fewer-pairings.zip) and run
`bash verify.sh`. It checks all the saved results, repeats the
2,838 moving-bell tests and repeats the nine fixed-bell tests of
orders three and five. Python 3.10 or newer and C++20 suffice
for the main calculation. Use Python with assertions enabled.

~~~sh
python3 -B python/symmetric_pairings.py
g++ -std=c++20 -O3 -DERIN_PROBES=52 -DERIN_COST=740 cpp/start_symmetry.cpp -o solve
python3 -B python/symmetric_pairings.py --solver ./solve
~~~

The first command checks the examples, search inputs and records.
The last command repeats every exclusion and can take hours.
Use `--only '10-2-06'` after the solver name to repeat a single
label. The [fixed-bell records](../../data/symmetric-pairings.tsv)
and [moving-bell records](../../data/moving-bell.tsv) give the labels,
multiplicities and hashes of the exact inputs.

We also checked the moving-bell conclusion independently by SAT.
The [second formulation](../../python/moving_bell.py) gives separate
variables to the starts, the plains and the bobs. It covers all
the choices of ten pairings in one formula for each of the six
groups. Generate these with

~~~sh
python3 -B python/moving_bell.py cnf --moving-only
~~~

All six are unsatisfiable. We checked the six LRAT derivations
by unit propagation. These traces are not required for the
direct search and are not included in the download.
