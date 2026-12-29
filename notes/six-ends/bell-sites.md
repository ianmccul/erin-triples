# Testing the gap at a bell four corners at a time

Fix the treble. Let $w_1$ count even joint counts with the treble
third or fourth. At the [80 crossing corners](bell-gap.md#eighty-triples)
on the side away from the treble the three counts sum to three.
They are all one at an unchanged corner. Each other corner contributes
two to $w_1$. Write $t=w_1/2$ for the number of changed corners.

The first [search](bell-gap.md) enumerates parity lists, then
introduces the actual counts. At $t=13$ this would involve more
than 2.5 trillion labelled parity lists. Here is a second search
that uses counts from the beginning. Both use the same projection
matrices and the same final test on 840 sixes. They enumerate the
intermediate integer tables by different methods.

**Result.** All positive weights through 28 are excluded. The
402 final tests at weight 24 used 10,050 search nodes in total,
the 188 at weight 26 used 2,010, and the 1,116 at weight 28 used
1,043. Some inputs fail during initial propagation, before the first
search node. Together with the [zero case](bell-section.md), this
proves a lower bound of 30 for each bell in any hypothetical peal.

## Twenty groups

Each crossing corner has the treble and three other bells. Call
the unordered triple of those three bells its site. Each of the
$\binom63=20$ sites contains four corners. For example at the site
$234$ one corner contains the names $2314,3412,4213$.

A changed corner has nine choices. Choose which count is odd and
which count gets an extra two, starting from one at the odd
position and zero at the others. These choices include putting
all three at one position. Thus the four corners have $10^4-1$
nonempty choices before imposing any constraints. Give a choice
weight equal to the number of corners it changes.

1. Take one representative of each possible set of occupied sites
   under the 720 relabellings fixing the treble, with reversal for
   odd relabellings. Its size is between $\lceil t/4\rceil$ and $t$.
2. Assign weights of one to four to these sites with sum $t$. Keep a
   least weight vector under the stabilizer of the occupied set.
3. Once the actual choices are known, test the list of changed
   corners and their odd positions under the **remaining** stabilizer.
   Keep it if it is least. Ignore the positions of the extra twos in
   this comparison.

This chooses one representative of each parity list up to the
720 actions. All integer variants on that representative are
retained, even if the representative has symmetries. This convention
gives the same variant counts as the earlier search, although the
representative can differ.

## Two projections on each group

Use [the projected columns](bell-gap.md#eliminate-the-unprescribed-counts)
modulo 29 and modulo 3. For each site the 36 individual nonzero
corner choices span dimensions four and five respectively. Both
ranks are checked at every site. In a candidate set of occupied
sites, project the options at one site modulo the spans of **all
the other occupied sites** in both fields. A choice whose image
is nonzero cannot be cancelled. Discard it. An empty list or an
excessive sum of minimum weights can now rule out a set of sites.

After fixing the weights, order the sites for the search. Construct
a basis for the contribution vectors by starting at the **last**
site, adjoining the vectors of the penultimate site and proceeding
backwards. Do this in each field separately. Each new basis vector
is assigned to the site at which it was added. At site $i$ in
forward order the following facts hold.

* The sites later than $i$ contribute zero in the coordinates
  assigned to $i$.
* Hence the required entries in these coordinates are the
  negatives of the partial sum so far.
* Conversely, if every step makes that match, then at the leaf
  all coordinates vanish in both fields.

The sets of at most four and five residues can be encoded exactly
using at most $29^4 3^5$ keys. Store all options under their
keys, looking up the needed list at each step. The code also tests
the sum modulo two at a leaf and applies the final stabilizer test.
The choice of site order affects only the time.

## Exact counts on the 30 treble cubes

Each surviving variant specifies the 240 crossings. As in the
[first search](bell-gap.md#filling-the-side-containing-the-treble),
the 40 oriented rear triples avoiding the treble give 40 variables
$z_T$. From each $z_T$ the other five internal counts of its
matrix follow round a six-cycle. The bounds zero to three on all
six determine the interval for $z_T$. Check closure of each cycle.
There are 30 equations on these variables, each specifying the sum
of four of them.

**Solving modulo 13 is exact here.** Reject a right side outside
$0,\ldots,12$. Every sum on the left is also in that interval,
so the congruence implies the equality. The coefficient matrix
has rank 25 modulo 13. Row reduction gives five conditions on
the right sides and fifteen free coordinates. Change the choice
of free coordinates by ordinary pivot exchanges to favour narrow
intervals. Enumerate each free coordinate in its interval and
test each dependent coordinate as soon as it is determined.
This enumerates all integer tables without interval branching
on the original 40 variables.

For a quick test of a table, encode the three counts at each
cube corner by a single decimal digit. Given crossing count $y$
and a specified internal count $x$, the other count is $3-y-x$.
The digit is $x$ increased by $0,4,7,9$ according as $y$ is
$0,1,2,3$. The possible pairs give the ten digits exactly once.
Precompute the eight-digit codes of all $3^{12}$ colourings of
one cube. A bit set with $10^8$ positions marks the codes in use,
and the number of earlier set bits indexes the list of all
colourings for each such code.

If all 30 cubes have colourings, enforce the singleton matchings
on their internal joints. A success gives a witness to check on
**all 840 sixes**. The Python driver reconstructs the 480 counts
from the witness and [tests them from scratch](bell-gap.md#direct-test-on-all-840-sixes).
The remaining 360 counts and the starts on both sides are free in
this test.

## Counts

The first three columns after the weight give the number of orbits
of possible sets of sites, the number of retained weight vectors
and the number of integer variants. The last column counts tables
reaching the final test. No such table in the completed rows gives
a cover.

| $w_1$ | Site sets | Weight vectors | Variants | Integer tables | All cubes fill | Internal joints match |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 1 | 0 | 0 | 0 | 0 | 0 |
| 4 | 4 | 0 | 0 | 0 | 0 | 0 |
| 6 | 11 | 0 | 0 | 0 | 0 | 0 |
| 8 | 32 | 2 | 8 | 133,237 | 9,599 | 8 |
| 10 | 74 | 1 | 0 | 0 | 0 | 0 |
| 12 | 168 | 8 | 93 | 1,128,566 | 70,393 | 9 |
| 14 | 329 | 9 | 98 | 838,855 | 37,676 | 0 |
| 16 | 578 | 49 | 3,800 | 23,219,733 | 1,194,879 | 64 |
| 18 | 887 | 87 | 9,985 | 45,120,299 | 1,789,506 | 1 |
| 20 | 1,239 | 277 | 209,193 | 720,558,739 | 30,178,292 | 37 |
| 22 | 1,551 | 623 | 1,020,768 | 2,506,366,786 | 91,402,795 | 21 |
| 24 | 1,800 | 1,806 | 14,101,406 | 26,157,804,855 | 933,237,630 | 402 |
| 26 | 1,954 | 4,613 | 97,265,841 | 131,482,622,251 | 4,158,324,773 | 188 |
| 28 | 2,048 | 13,165 | 1,057,372,110 | 1,055,566,564,569 | 31,710,081,965 | 1,116 |

## A second check of the final test

The [saved cases](../../data/bell-witnesses.xz) contain the 1,846 lines reaching
the last column. Each determines 480 counts. The [second checker](../../python/check_bell_sites.py)
reads those counts and discards the rest of the proposed filling.
It rings the two possible calls from every even row and gives each
of the 5,040 arrows a Boolean variable. A selected start must have
one incoming and one outgoing arrow. All other rows have none. There
must be one start at each suffix. Impose the 480 counts on starts
directly and leave all other counts free.

All 1,846 tests are unsatisfiable, without a connectivity requirement.
The numbers of different lists of 480 counts up to the 720 actions
are 4, 5, 47, 1, 37, 21, 380, 188 and 1,116 in the nine nonempty
rows, in order. The duplicate tests come from retaining the integer
variants. This check uses a separate encoding of the final matching
problem. Completeness of the list still relies on the site search.

## Reproduction

Use [the Python driver](../../python/bell_sites.py) with Python 3.10 or later.
Compile [the site search](../../cpp/bell_sites.cpp) and the [suffix search](../../cpp/start_symmetry.cpp)
with C++20, with assertions enabled. For a quick check use just
`--cases 4 6 8`. The numbers are the values of $t$, half the weights.
The larger cases can take hours.

~~~sh
g++ -O3 -march=native -std=c++20 cpp/bell_sites.cpp -o /tmp/erin-sites
g++ -O3 -march=native -std=c++20 -DERIN_ALL_SUFFIXES cpp/start_symmetry.cpp -o /tmp/erin-all
python3 -B python/bell_sites.py /tmp/erin-sites /tmp/erin-all --cases 1 2 3 4 5 6 7 8 9 10 11 12 13 14 --jobs 2 --parts 32 --save /tmp/erin-witnesses.xz
~~~

To repeat just the final test, use `python-sat` (tested with
1.9.dev27) and the supplied compressed file. The same command also
works on `/tmp/erin-witnesses.xz` after the long calculation.

~~~sh
python3 -B python/check_bell_sites.py data/bell-witnesses.xz --orbits
~~~

The jobs are disjoint residue classes of the index of the set of
occupied sites. In the large runs each job also saved the witness
lines and counters so the final checks could be repeated. Changing
the number of jobs or parts leaves the table unchanged.
