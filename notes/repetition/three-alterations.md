# Three departures from a repeated calling

**Five or seven parts.** Write out any word of 168 plains and bobs
five times, or any word of 120 plains and bobs seven times.
A true round 5,040 of bobs-only Erin Triples would have to differ from
it at **at least four** of the 840 positions. They need not be in the
same place in their various parts.

The [hand argument](almost-parts.md) deals with one or two departures.
This note deals with three. The main test is particularly simple.
At one position in the proposed part we know which **five or seven**
sixes would be rung at that position across all the copies. All must
be new. In each case the search runs out of possibilities well
before reaching the end of the part.

As in the hand argument, at an altered call we can even allow the
third formal successor $F$. Thus an [open 5,039](../overview/open-extent.md)
from rounds at a six boundary, covering every row, would need **at
least three** departures in its 839 actual calls. We can put the
missing $F$ in the gap and apply the round result.

No period is assumed of the altered calling itself.

## From three altered calls to two cuts

Let $p=5$ or $7$ and $d=840/p$. A column consists of one position
$k$ in the word of length $d$, taken in all $p$ copies. Number positions
from zero and index the starts by $0,\ldots,839$. The three successors
of $abcdefg$ are

$$
       P=caebgdf,\qquad B=caebdfg,\qquad F=caebfgd .
$$

Only $P,B$ are allowed in the plan. If an alteration is made,
the new start is obtained from the planned successor by cycling
the three bells in the last three places. It remains so relabelled
until the next alteration.

Cut immediately after one of the altered calls. We can arrange that
the three gaps in cyclic order are nondecreasing. Rotating the
calling cycles the gaps, and reversing it reverses their order.
On starts, reversal reads $abcdefg$ as $acbedgf$. Conjugation by
this place permutation inverts each of $P,B,F$. The suffix $defg$
becomes $edgf$, so the condition of covering all suffixes is preserved.
Rotate or reverse the plan in the same way.

Write $t,u,840$ for the indices just **after** the three altered
calls. Thus
$$
                         0<t\le u-t\le840-u.
$$

Let $x_0$ be the actual initial row. Let $x_k$ be the row after
$k$ calls of the plan from $x_0$, and let $g$ be the relabelling
taking $x_0$ to $x_d$. It is even because each six has six odd
changes. In the plan the start in copy $\ell$ and column $k$ is
$g^\ell x_k$.

There are two relabellings $A,D$ giving the **actual** starts

$$
 \begin{array}{c|c}
 \text{index }v=\ell d+k & \text{actual start}\\ \hline
 0\le v<t     & g^\ell x_k\\
 t\le v<u     & A g^\ell x_k\\
 u\le v<840   & D g^\ell x_k.
 \end{array}                                                     \tag{1}
$$

Use composition from right to left. Both $A$ and $A^{-1}D$ are
3-cycles. The row we would reach if just the last call were restored
is $Dg^p x_0=C x_0$, where $C$ cycles the rear three bells of $x_0$.
Relabel so $C=(567)$. Therefore

$$
                   D=Cg^{-p},\qquad \text{rear set of }x_0=\{5,6,7\}.
$$

We try all even $g$ and all 3-cycles $A$, retaining $A^{-1}D$ a
3-cycle. The 72 relabellings commuting with $C$ leave the problem
unchanged. Take the least $g$ in each conjugacy orbit under these
72 and the least $A$ under those still fixing $g$. Use all 144
initial rows with the specified rear set, of either parity.

## What can be discarded before ringing any calls?

Let $h$ be the order of $g$. A gap larger than $hd$ would contain
two equal starts that far apart, by (1). Allow equality here. The
call at the end of a gap is itself altered. Also $p$ must divide
the order of $\langle g,A,C\rangle$. Every column of (1) contributes
$p$ suffixes to a single orbit of this group, and all suffixes must
be used exactly once.

When $h=p$, the unaltered plan must repeat **some** orbit of suffixes
in a single copy. Indeed $g$ is a $p$-cycle. Each suffix orbit has
size $p$ and there are $d$ of them. Taking one of each would give
zero for the total increment of the [average of the moving
bells](almost-parts.md#the-discrepancy-of-the-unaltered-list), whereas
the end $g x_0$ gives an increment of one. If the longest gap
$840-u$ contains more than $p/2$ whole copies, two columns from
that repeated orbit would both take more than half the same orbit
in those copies, followed by the common relabelling $D$. This is
impossible.

There are two more exclusions when $h=p$, so $D=C$.

* If $A=C^{-1}$, all the relabellings of the plan are powers of $C$.
  The discrepancy $v$ of the plan is $g$-invariant and sums to zero
  on every $C$-orbit, exactly as in [the hand proof](almost-parts.md).
  That proof only uses these conditions and the increment of one.
* At seven, let $E$ consist of the bells fixed by both $A$ and $C$.
  In the other cases $|E|=3$ since two 3-cycles whose relative
  permutation is a 3-cycle share two or three letters. If all six
  nonzero differences along $g$ occur in $E$, the ordered pairs
  in fourths and fifths give the [same contradiction](almost-parts.md#seven-parts).
  The only triples missing a difference are three-term arithmetic
  progressions modulo seven. Indeed two of the three unordered pairs
  must have the same difference up to sign. These pairs share one
  endpoint, which must be their midpoint.

Here are the counts with just these reductions. The last line counts
orders and copy indices for the two cuts, before specifying their exact
positions.

| Remaining choices | Five copies | Seven copies |
| --- | ---: | ---: |
| $(g,A)$ up to relabelling | 191 | 244 |
| After group order and capacity for three gaps | 155 | 130 |
| After discrepancy tests | 146 | 72 |
| Cases for the column search | 747 | 504 |

## Searching for the first part

Write $t=id+a$ and $u=jd+b$ with $0\le a,b<d$. Take all possible
$i,j$ and the two orders $a\le b$ and $b<a$, subject to the gap
tests above. The code first records all allowed pairs of residues.
When a cut is at zero it affects the very first column.

For a column $k$, put $f=[k\ge a]+2[k\ge b]$. Thus $f$ starts at
zero before the first column, acquires its two bits in the specified
order, and ends at three. Both can be acquired at once. By (1) the
$p$ actual suffixes in a column are determined by **just $f$ and
the suffix of $x_k$**. For a suffix $s$, call that list $L(f,s)$.
Always discard a list with an internal repetition.

A bit can be acquired only if its 3-cycle moves the rear set of
$x_k$. For bits one and two the cycles on the unaltered row are
respectively

$$
                g^{-i} A g^i,\qquad g^{-j} A^{-1}D g^j.
$$

We only check the set of three letters. This allows either orientation,
as required when $F$ is permitted.

Starting with $x_0$, at each column try every permissible acquisition
of bits and then both $P$ and $B$ for the **unaltered** word. Reject
a list that uses a suffix of a previous list. If we have specified
only the first cut, the second must still be attainable at some later
position. After both cuts check that the pair of residues was allowed.

### Two savings

1. Two different lists are incompatible if they overlap. A list
   cannot be used twice. If a list $L$ is used, every suffix must
   still be supplied by a list compatible with $L$, allowing $L$
   itself. If no such list exists, delete $L$. If all such lists
   are incompatible with $M$, record that $L,M$ cannot occur
   together. Iterate these implications. At this stage only, we
   may permute the four suffix places together. This commutes with
   relabelling, hence preserves the incidences used in this test.
2. Work backwards from the required end $g x_0$ for a short distance,
   using $P^{-1},B^{-1}$ and undoing cuts at the permitted rear sets.
   Retain a whole level of at most 64 possibilities, stopping before
   a larger level or after 14 steps. Ignore the precise timing of
   the cuts in this backward check. Discard a forward branch if
   **every** possible ending already conflicts with it in a list
   or in the order of the bits. If any branch reaches the end of
   the prefix with even one compatible ending, the program reports
   an undecided case. It never treats such a case as excluded.

The forward search must therefore include a prefix of any genuine
solution. Both savings can only reject branches that cannot occur
in a solution.

## Results

| Copies | Cases | Excluded by incompatibilities alone | Prefixes tested | Longest prefix | Minimum needed |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 747 | 148 | 283,089,569,913 | 100 | 154 |
| 7 | 504 | 6 | 148,508,185 | 49 | 106 |

The minimum needed allows the longest possible backward check of
14 columns. **Neither search reaches it.** The prefix lengths refer
to this search with all its necessary conditions, including compatibility
with an ending. They give no bound on an unrestricted true touch.

## Reproduction

[Case enumeration](../../python/three_alterations.py) and [column search](../../cpp/three_alterations.cpp)
need Python 3.10 or later, C++20 and assertions enabled. Neither
uses a file of known examples. The five-part run is much larger.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/three_alterations.cpp -o /tmp/erin-columns
python3 -B python/three_alterations.py 7 --solver /tmp/erin-columns --jobs 4
python3 -B python/three_alterations.py 5 --solver /tmp/erin-columns --jobs 4
~~~

The option `--input` prints the cases for the C++ helper. The final two
integers on a line give a half-open interval of indices of the initial
row. For a distributed run split these intervals as desired and pass
the collected output to `--verify`. It checks that the cases and the
initial-row intervals are complete, with no overlaps.
