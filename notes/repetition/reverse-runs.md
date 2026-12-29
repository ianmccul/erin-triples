# Ringing a long passage backwards

A complete [open extent in 5,039 changes](../round-blocks/reverse-halves.md) has
**413 ordinary calls in one direction and the same 413 in reverse**.
This is the **exact maximum**, allowing all possible choices of
starts and calls. A true round 5,002 has two such passages of **406** calls. The
[unrestricted upper bound there is 409](short-reverse.md). A
bobs-only peal of 5,040 would have to stop at **400 or fewer**.
Both upper bounds allow arbitrary starts, joint counts, numbers of
bobs and symmetries.

In this note the two passages use disjoint sets of calls. They
need not start half an extent apart. For comparison, a
[forward repeat](long-repeat.md) half an extent apart can have
at most 394 consecutive agreements in a peal.

## A round 5,002 from a passage of 196 calls

Take [word U](../../callings/reverse-calls.txt#L17). Define $V$ by the first line
below, then ring the second from rounds. Read $V^R$ as the letters
of $V$ in reverse order.

~~~text
V = U  PPBPPBPBPPBBPB  U

    PPPBPBPPBBPB   V   BPBPBPPBPP   V reversed
~~~

Use `3.1.3.7` for the **first** plain. Thereafter a letter is a
normal six with `3.1.3.1.3` followed by sevenths for `P` or fifths
for `B`. The 834 calls include **417 bobs**. This is the reverse
direction to [the 393-bob calling](../../pdf/5002-393.pdf). Reversing the
whole word gives the same omissions and joint counts as
[Richard Weeks's 5,002](../overview/weeks-5002.md).

Here are two ways to see the repetitions in the rows. Number
rounds zero and read on from rounds again when necessary.

* The two copies of $U$ begin at `1265374` and `1435672`. Exchanging
  bells 2 and 4, and 3 and 6, takes rows 70 to 1,251 to rows 1,330
  to 2,511, in order.
* Relabelling by $(2346)$ takes rows 72 to 2,511 to rows 5,005
  down to 2,566. These are **2,440 rows** on each side. The
  short group at rounds accounts for the three extra changes
  beyond the end and limits how far the rows correspond.

The [example checker](../../python/reverse_examples.py) rings both passages
in each example and checks all the rows.

## How close is the whole word to its reverse?

Place the calls on a circle. With indices starting at zero, compare
$i$ with $k-1-i$ modulo the size of the circle. Count each unlike
pair once. Fixed letters cost nothing. The free comparison chooses
the best $k$. The fixed comparison reflects the ringing at its
distinguished point.

* For the open extent add an 840th blank. Ignore any comparison
  with the blank. In the fixed comparison put the centre at the
  blank, so $k=839$.
* For the 5,002 use the order above. The fixed comparison has its
  centre in the short group, so $k=0$. The free comparison looks
  at the call letters alone and may put the short group opposite
  an ordinary one.

These tables cover the [same families and multiplicities](repeat-distance.md#how-the-count-is-obtained)
as the forward comparison. They include 97,374,548 open words
from the 34 known count patterns, and 2,670,882 callings at the
omissions and counts of Weeks. The last column restricts to 391
bobs and 393 bobs respectively.

| Changes | Centre | Least unlike pairs | Words attaining | Least bobs among these | Least unlike pairs at minimum bobs |
| ---: | --- | ---: | ---: | ---: | ---: |
| 5,039 | Free | **3** | 240 | 412 | 53 |
| 5,039 | Blank | **27** | 2 | 415 | 142 |
| 5,002 | Free | **5** | 21 | 417 | 72 |
| 5,002 | Short group | **68** | 1 | 438 | 191 |

For instance [word C](../../callings/reverse-calls.txt) has 412 bobs, with just
the pairs 411 and 420, 414 and 417, 834 and 837 unlike at $k=830$,
now numbering the **calls** from one. The blank is paired with
another call and ignored. Words D and E attain the two minima
with fixed centres. The [hand proof](call-reflections.md) gives
a lower bound for a reflection respecting the short group, even
outside these families.

For the **longest pair of passages** compare only complete ordinary
sixes, cutting at the blank or leaving out the initial short group.
The last two columns give the longest **single** passage which
itself reads the same in both directions, anywhere in these words.

| Changes | Length of each passage | Words attaining | Fewest bobs | Even palindrome | Odd palindrome |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5,039 | 413 | 30 | 415 | 20 | 39 |
| 5,002 | 406 | 21 | 417 | 18 | 39 |

## Bounds with arbitrary starts

Suppose a round 5,040 has a pair of reversed passages of maximum
length $L$. For an open extent put a formal closing step `F`
in the gap, outside both passages. It exchanges places 12, 34
and 57 and cannot be rung as a change. The same argument works
in both cases.

Read round the circle as follows. Each arrow stands for the letters
above it and its ends are six starts. The two short words $X,Y$
have lengths $m,n$ with $m+n=840-2L$. Put $\beta$ at rounds by
relabelling.

$$
 s \xrightarrow{W} \beta \xrightarrow{X} q
   \xrightarrow{W^R} r \xrightarrow{Y} s .
$$

For a start $u=abcdefg$ put $\bar u=acbedgf$. This is the row
five changes later. The internal changes and each individual call
are reversible. Consequently for one odd relabelling $g$,

$$
 q=g\bar\beta,\qquad r=g\bar s,
$$

and at every intermediate start $u$ on $W$ the corresponding start
on the other passage is $g\bar u$. On suffixes the map is

$$
                        M_g(defg)=g(edgf).
$$

### Neither connecting word can be empty or a single call

Suppose $L\ge399$. If a connector is empty, $g$ or its inverse
is the product of three transpositions by the internal changes
at its centre. If it is a single letter, the same follows from
the three transpositions of the call, including `F`.

But such a $g$ gives **24 fixed suffixes** of $M_g$. Choose two
of its three pairs in order and orient each. No fixed suffix
can be internal to either long passage since it would occur twice.
No two can occur at adjacent starts either. After `defg` the
next suffix is `bgdf`, `bdfg` or `bfgd`. Each would demand
that $d$ be paired with a bell other than $e$. The two connectors,
including their endpoints, can therefore contain at most

$$
 \left\lceil\frac{m+1}2\right\rceil+
 \left\lceil\frac{n+1}2\right\rceil
 \le (m+n)/2+2\le23
$$

fixed suffixes. This is a contradiction. In particular $L\le418$.
Moreover the first and last letters of each connector differ, or
one could extend the two passages by a letter.

### The short words determine the possible relabellings

Exchange the two passages if necessary so $m\le n$. At equality
put `F` in $X$ if present, and otherwise take $X\le Y$ in alphabetic
order. Ring $X$ from rounds. Its end $q$ fixes $g$. If $Y$ rung
from rounds ends at $v$, the actual ending is $s=rv$, using
composition of permutations. Thus

$$
        v\bar\beta = r^{-1}g^{-1}r .
$$

Try all even $r$ satisfying this equation. The $m+n+2$ starts
on the two connectors including the four ends must have distinct
suffixes. Remove these suffixes. All the rest are paired along
edges of $M_g$, since only the interiors of $W,W^R$ remain.
Every untouched orbit must have even length. Between consecutive
deletions in any one orbit, including across its end, there must
be an even number of remaining suffixes.

The [direct enumeration](../../python/reverse_runs.py) is small down through
$L=412$. In the round case nothing survives at 413 or more.
At 412 there is just one possibility.

| $g$ in one-line notation | $X$ | $Y$ | $r$ |
| --- | --- | --- | --- |
| `1524376` | `BPPBPPPP` | `PPPPBPPB` | `1524367` |

For longer connectors the [C++ enumeration](../../cpp/reverse_runs.cpp)
uses one fixed representative $G$ per conjugacy class. Place $Y$
by one even conjugation taking its reversing map to $G^{-1}$.
Try every even conjugation taking that of $X$ to $G$. Undoing the
latter relabelling recovers exactly the placements $r$ above.

An orbit must have as many deletions modulo two as its length
modulo two. Give each orbit a 64-bit key. Index the first words
by the exclusive OR of the keys of their visited suffixes.
The corresponding value for a second word, adjusted by the keys
of all odd orbits, specifies the list to try. Retain **all** words
at each index and apply the exact distinctness and interval
tests to every hit. Collisions cannot eliminate a valid pair.

### Testing the long path

Put back the four endpoints. Each suffix $u$ now available must
be used either on $W$ or as the image of a suffix on $W$. Let $x_u$
say that the first possibility holds. Then

$$
           x_u+x_{M_g^{-1}u}=1
$$

for available suffixes, and both terms are zero for unavailable
ones. This leaves alternating choices on the unbroken orbits and
fixes the choices on all the other orbits.

The [path test](../../python/reverse_path.py) imposes the following additional
conditions. A selected suffix has exactly one of its three possible
even starts selected. Select $s$ and $\beta$. Each selected start
other than $\beta$ has one selected outgoing step, and each other
than $s$ has one selected incoming step. A step must be a plain
or bob and use selected starts at both ends. The extra implications
for neighbouring starts and suffixes follow by taking one or two
steps in either direction, stopping at the appropriate end.

Forbid any complete circuit of seven plains or five bobs.
If a solution still has a separate circuit, forbid selecting all
the steps of that circuit together and solve again. A true path
survives every such deletion. The program tests a complete
413-call path from the [415-bob example](../round-blocks/reverse-halves.md)
against each version of the constraints as a positive check.

| $L$ | Round cases after pairing | Connected paths |
| ---: | ---: | ---: |
| 413 to 418 | 0 | 0 |
| 412 | 1 | 0 |
| 411 | 4 | 0 |
| 410 | 2 | 0 |
| 409 | 3 | 0 |
| 408 | 23 | 0 |
| 407 | 54 | 0 |
| 406 | 154 | 0 |
| 405 | 166 | 0 |
| 404 | 508 | 0 |
| 403 | 830 | 0 |
| 402 | 1,735 | 0 |
| 401 | 3,384 | 0 |

### The sharp result at 5,039

In the [endpoint theorem](../overview/open-extent.md#why-every-failed-finish-is-the-same),
a legal last step would give the round case already tested. Otherwise
the only possible formal last step is `F`. Put it in either connector,
once in the whole circle. The short-word test and the path test give
the following counts.

| $L$ | Cases after pairing | Cases passing the path test before circuit deletion | Connected paths |
| ---: | ---: | ---: | ---: |
| 418 | 12 | 0 | 0 |
| 417 | 32 | 2 | 0 |
| 416 | 12 | 0 | 0 |
| 415 | 74 | 0 | 0 |
| 414 | 238 | 0 | 0 |

Thus none of the 368 cases works. In the two cases passing the
initial test, CaDiCaL found eight successive disconnected solutions
apiece before exclusion. The number of solutions encountered depends
on the solver and its search order. The construction of the
[415-bob calling](../round-blocks/reverse-halves.md#the-one-missing-change) attains
413, proving sharpness.

### Why a proposed 417 breaks into pieces

Here is a way to reproduce one of the two deceptive cases without
a solver. Write $D$ for these 42 calls.

~~~text
BBPBBBBPBPPPBP BBPPPBBBPBPPPB PPBPPBPPBBPBPB
~~~

Use $g=(16724)(35)$, so $g^2=(17462)$. Ring $D$ from `4573126`
and `2375614` and from the other four images of each under powers
of $g^2$. Ring the reverse of $D$ from $g\bar u$ for each of the
ten starts $u$. These **twenty separate 252s** have 21 bobs apiece
and together use every row once. There are two orbits of ten
blocks under reversal followed by $g$.

Remove the final `BPB` of $D$ to form $W_0$ of length 39. In
the first pair of blocks the last three letters on one side and
the first three on the other are both `BPB`. The first bobs of
these triples are at the same joint. Exchange their destinations.

| Source | Original bob | New destination | New step |
| --- | --- | --- | --- |
| `1234567` | `3152467` | `3152674` | `F` |
| `1236574` | `3152674` | `3152467` | `P` |

Starting at `4573126` the new main circuit reads
$W_0$ `FPB` $W_0^R$ `PPB`. Its two connectors are exactly
$X$ and $Y$ for the 417 test. The assignment for $W$ uses
$39+9\cdot42=417$ steps. Only 39 run from the prescribed start
to rounds. The other 378 are on nine circuits. The same happens
on the reflected side. Removing `F` gives 503 legal changes on
just these two blocks, leaving 18 separate 252s. The
[checker](../../python/reverse_circuits.py) rings every row and tests the
assignment both before and after deleting the nine circuits.

## Reproduction

The examples and short connector test need only Python 3.10 or
later. The path tests use `python-sat` version `1.9.dev27`. The
first only needs the one surviving case. The second includes all
6,864 cases through 401. The last command tests the open extent,
with incremental circuit deletion. Keep assertions enabled.

~~~sh
python3 -B python/reverse_examples.py --show
python3 -B python/reverse_circuits.py
python3 -B python/reverse_runs.py
python3 -B python/reverse_path.py
g++ -std=c++20 -O3 -march=native cpp/reverse_runs.cpp -o /tmp/erin-connect
/tmp/erin-connect 401 >/tmp/erin-pairs
python3 -B python/reverse_path.py --minimum 401 --connectors /tmp/erin-pairs
python3 -B python/reverse_path.py --gap --minimum 414 --solver cadical195
~~~

For the two tables on known counts, use the
[pinned input](../../README.md#reproduction) and the same enumeration
as in the [forward test](repeat-distance.md). The checker
independently measures the examples by direct comparison and
rings them. The scan itself uses [bit comparisons and a search
of matching sections](../../cpp/reverse_scan.hpp).

~~~sh
g++ -std=c++20 -O3 -march=native cpp/repeat_distance.cpp -o /tmp/erin-scan
python3 -B python/reverse_census.py "$data" --solver /tmp/erin-scan
~~~
