# Five ways of pairing the bells round the 7th

[Printable note](../../pdf/sixth-place.pdf) · [Compare all 120 rows](../../data/pairing-rows.tsv) ·
[Calls for the 5,002s](../../callings/5002-openings.txt) · [Checking package](../../downloads/sixth-place.zip)

Take the row **immediately before each plain or bob**. In a 5,039
include the last row too, where the next call would go. Whenever 7
is in sixths, pair the bells in these places.

~~~text
Firsts with thirds     Seconds with fourths     Fifths with sevenths
~~~

For instance `2416375` gives `12 46 35`. The order within each
pair and the order of the three pairs do not matter. In the
393-call and 468-call 5,002s from rounds, that row appears after
six changes. In the 394-call 5,039 from `6314527` it appears after
1,895 changes and in the 424-call one from `1325476` after eleven.

All four callings give exactly **the same 120 rows** with 7 in
sixths. Only five different ways of pairing occur, each 24 times.

| Pair containing 5 | Other pairs |
|:---:|:---:|
| `15` | `24 36` |
| `25` | `16 34` |
| `56` | `14 23` |
| `35` | `12 46` |
| `45` | `13 26` |

Put 5 in the middle of Wren's pentagon `1 2 6 3 4`. Pair 5 with
any corner. The other two pairs are the corners which reflect into
one another in the line through that corner and 5.
[Six bobs](../../pdf/six-bobs.pdf) gives a separate way of recovering the
pentagon from the fully bobbed Q-sets.

## What the test proves

Use Erin Triples with plains and bobs only. Try every bell in turn
in sixths and count the different pairings of the other six bells.

* **5,039.** Start from rounds at a six boundary, with all 5,040
  rows different including rounds. If **any bell gives seven or
  fewer pairings**, it must give five. The calling belongs to the
  [97,374,548 already counted](qsets.md). Thus the last row is
  `2143765` and no plain or bob will close it.
* **5,040.** A single round extent would have to give **at least
  eight pairings for every bell**. Simply leave out its last change
  after starting at a six boundary. The test also applies at the
  other end of each six by reading the peal backwards.
* **5,002.** Begin with a calling position at rounds and end with `3.1.3`.
  If any bell gives seven or fewer pairings, a single round block
  has [Richard Weeks's design](../overview/weeks-5002.md) or its reverse. In
  the original direction the 7th gives five. With the letters
  reversed from rounds the 6th gives six. The extra pairing
  `13 24 57` occurs just at rounds.

The calculation is exhaustive **under this condition**, with no
assumption on the design. The open question is whether the condition
has to hold. An affirmative answer for every true bobs-only 5,039
from a six boundary would settle the count and rule out a bobs-only
5,040 in one round block.

At **exactly eight**, [three patterns remain](eight-pairings.md).
Each singles out a unique system of five, either wholly present
or wholly absent.

## Why five is the least possible

At a six start the ordered back four is `defg`. The row before the
call has back four `edgf`. Three alternate rows of the six agree
on `defg` and exhaust all rows of their parity with this back four.
The 840 six starts therefore use each back four exactly once. So do
the rows before the calling positions, counting the gap.

Hold a bell in sixths. Any two other bells occur together in fifths
and sevenths **eight times**, in either order with four choices for
fourths. At 5,002 there are six missing back fours and the short
group still has its back four at the calling position. Even if we lose six
of those eight occurrences there are two left. This covers all
fifteen pairs of the six other bells. Each pairing supplies just
three pairs.

If there are only five pairings they must use the fifteen pairs
once each between them. This is enough to recover **every row**
with the given bell in sixths from its back four, when present.
The bells in fifths and sevenths determine the pairing. The bell
in fourths then determines seconds. The last two bells go in
firsts and thirds in the order giving the required parity.

There are only six possible collections of five pairings. Here is
one count. The first pairing can be chosen in fifteen ways and the
second, sharing none of its pairs, in eight. Together they form a
hexagon of alternating edges. The unused pairs form two triangles
with three corresponding vertices joined across. In a splitting
of those edges into three pairings, each pairing must have one edge
of each triangle and the edge joining the two remaining vertices.
Thus the completion is unique. Divide $15\times 8$ by the
$5\times4$ ways to choose the first two. All six collections are
equivalent even under even changes of name. Taking each possible
bell in sixths therefore gives 42 tests.

## The calculation at 5,039

Take even six starts. Testing the rule on those starts is equivalent
by reversal to testing it on the rows before the calls. When
reversing, rename the first row back to rounds. Nothing in the test
specifies which bell must be in sixths or which pairing system it
must use.

Use one Boolean choice for every even row. At each ordered back four
select one of its three possible starts. A six from `abcdefg` gives
`caebgdf` or `caebdfg`. As shown by the [weight argument](qsets.md#the-twenty-exits)
the formal link at the gap always has the same front `caeb`.

At each ordered front take the subset of selected sources and the
subset of selected destinations. They have equal sizes. There are
twenty possibilities, seventeen of which allow legal matchings.
The other three consist of one source with its only forbidden
destination. Allow at most one such exception over all fronts.
This check permits any number of circuits, and includes a possible
5,040.

### If the pairing count is five

We know 120 of the starts. The group of even changes of name
preserving these 120 has order sixty. Take as possible targets
the seven different labelled tables obtained from [two tables](twenty-open.md#a-converse-without-assuming-the-catalogue).
One has the counts of kind 4 and six have the counts of kind 6.
The targets are used only as a stopping test when the counts are
already forced.

At every local choice remove assignments contradicting a known
bit. When every surviving assignment has the same value for a bit,
set it. If all remaining assignments at one front require the gap,
exclude that possibility everywhere else. In a branch where
none of the seven tables is forced, try both choices at an
undecided bit. A trial forcing a contradiction or a target can be
discarded. The test of the 120 starts takes 544 nodes and finds
no eighth table. The same test also excludes an eighth table
when **any six** of the 120 might be missing. Thus any 114 of the
120 suffice, without first finding a particular set of 114. For
the largest three steps the exhaustive counts are

| Starts allowed to be missing | Subsets | Representatives |
|---:|---:|---:|
| 4 | 8,214,570 | 137,352 |
| 5 | 190,578,024 | 3,176,310 |
| 6 | 3,652,745,460 | 60,887,906 |

The 1,024 jobs split the work by triples of missing starts. Each
larger subset belongs to the job for its first three in sorted order.
The [checking package](../../downloads/sixth-place.zip) contains their totals. The
checker sums the orbit sizes and compares each total with the
corresponding binomial coefficient.

At kind 4, enumerating the local choices leaves twenty forced
circuits of 162 changes. A single gap cannot join them. The six
other tables are equivalent. The [calculation from the 394](qsets.md#the-small-calculation-on-the-starts)
gives exactly 1,024 sets of starts, none requiring a forbidden singleton.
All resulting paths are counted from the two-circuit covers and no
setting gives a peal.

There is also a direct check on the original observation. In common
names, the 1,024 sets of starts have 800 rows common to them all and
880 rows in their union. At the start and the pre-call end of each
six, both the intersection and the union give all fifteen pairings
for each of 1 through 6, and exactly the displayed 120 rows for
the 7th at the corresponding end. Sixty of the 120 six starts
belong to Wren's twenty passages.

### Could it be six or seven?

List all $k$-element subsets of the fifteen possible pairings and
keep those covering all fifteen pairs of bells. Group by the even
permutations of the six bells. Test each representative by the same
rules on selected rows and the gap. For each pairing a bit says
whether any of its 24 rows is selected. Require exactly the
prescribed subset. The tests use a SAT solver.

| Pairings | Possible subsets | Representatives | Result |
|---:|---:|---:|---|
| 5 | 6 | 1 | Seven candidate tables as above |
| 6 | 75 | 2 | None |
| 7 | 465 | 5 | None |

## The calculation at 5,002

In the usual position the short group starts at `3215476`. Three
internal changes bring up rounds. Two more, if rung, would give
`3124567`. Thus the call made at rounds is entered as though
we were approaching `3124567` and is left at rounds. No ordinary
six may arrive at rounds at a calling position by the full five internal
changes. The [balance rules for 5,002](../other-designs/near-extent.md#5002) leave
184 possible lists of six absent back fours.

The first check works directly with even pre-call rows. The two
possibilities from `abcdefg` to the next calling position, doing a whole
six, are `bdafcge` and `bdaecfg` after a plain or bob respectively. Apply the
short-group correction above. For each back four use one possible
row, or none when it is absent. At each front require a legal
matching, with no gap. This permits several circuits.

* An [independent Python check](../../python/five_pairings.py) fixes exactly
  the rows implied by the five pairings at each occupied back
  four. All $184\times42$ trials together yield 512 sets, all
  with Weeks's counts and omissions.
* A [C++ search](../../cpp/pairing_round.cpp) allows each of the 75
  possible collections of **six** pairings in turn. It forbids
  only the rows outside the specified collection. Hence the
  preceding answers turn up more than once. It checks all
  $184\times7\times75=96,600$ cases. There are 6,656 outputs,
  including ten appearances of each five-pairing answer.
* A [separate SAT check](../../python/pairing_sat.py) represents the 184
  omission lists by a choice of one list. It tests all
  $7\times465=3,255$ exact collections at seven, with no answer.

All the nonempty cases have 512 sets of pre-call rows each. Here
are their absent back fours immediately before the calls. The
other two omitted rows are `1325476` and `3124567`.

| Pairings | Bell | Six absent back fours | Result |
|---:|---:|---|---|
| 5 | 7 | `1726 2467 3126 4265 5326 7546` | Weeks |
| 6 | 6 | `1472 2547 3172 4675 5267 6372` | Reversal |
| 6 | 6 | `1625 2456 3125 4257 6745 7325` | Forced 30 from `1436275` |
| 6 | 7 | `1642 2564 3142 5274 6745 7342` | Forced 30 from `1237546` |

Every set is replayed by trying all possible matchings at each
front. In the last two lines the five successive bobs at the
indicated row are forced, returning to the same row in a separate
circuit. Only the first two lines can supply a single round block.

## Reproducing the results

Use Python 3.10 or later, with assertions enabled. The opening
comparisons and the direct five-pairing check at 5,002 use the
standard library.

~~~sh
python3 -B python/sixth_place.py --profiles
python3 -B python/five_pairings.py --all --compare
python3 -B python/pairing_supports.py
~~~

The next commands use C++20. Use a compiler supporting
`__uint128_t`, for example GCC on x86-64. The first test with
argument 0 is quick. The extended test with argument 4 takes
longer, as does the 5,002 case at six pairings.

~~~sh
g++ -O3 -std=c++20 cpp/sixth_place.cpp -o extent
python3 -B python/sixth_place.py 0 --solver ./extent
python3 -B python/sixth_place.py 4 --solver ./extent
# The six-miss run is much longer.
python3 -B python/sixth_place.py 6 --solver ./extent
g++ -O3 -std=c++20 cpp/pairing_round.cpp -o short
python3 -B python/pairing_check.py input 6 masks.in
./short <masks.in >short.log
python3 -B python/pairing_check.py short 6 short.log
~~~

For the remaining checks we used `python-sat` 1.9.dev27 with
CaDiCaL 1.9.5. These are computational exclusions. The checks on
the logs verify the coverage of cases and the returned results.
They do not supply independent formal proofs of unsatisfiability.

~~~sh
python3 -B python/pairing_open.py 6 7 >open.log
python3 -B python/pairing_check.py extent 6 open.log
python3 -B python/pairing_check.py extent 7 open.log
for b in 1 2 3 4 5 6 7
do
    python3 -B python/pairing_sat.py 7 "$b" >"seven-$b.log"
done
python3 -B python/pairing_check.py exact 7 seven-*.log
~~~
