# Two thirties for a marked bell

[Two illustrated pages](../../pdf/two-thirties.pdf) · [The 22 lists](common-sixty.md) · [Looking both ways](paired-thirties.md) · [Checks](../../downloads/two-thirties.zip)

**None of the 22 lists of 120 starts with the 7th in sixths can
occur in a bobs-only peal or a true 5,039 of Erin Triples.**
All 22 do occur in complete sets of separate round blocks.

We use even six starts. A 5,039 begins at a six boundary, with its
first row counted as one of the 5,040, and ends after the internal
changes of the last six. We make no assumption on the other 720
starts, the table of counts, the order of the sixes or the symmetry
of the calls.

There is a particularly short proof for the six lists obtained by
marking a bell. It needs only twenty of the 120 starts.

## Three starts settle a call

Suppose `1246375`, `4132675` and `4236175` are starts.
Take the first and third of these.

| Six start | Plain gives | Bob gives |
|---|---|---|
| `1246375` | `4132567` | **`4132675`** |
| `4236175` | **`3412567`** | `3412675` |

A bob from `4236175` gives `3412675`, a wrong turn of `4132675`.
The two rows differ only by turning the front three. Starting
from either rings exactly the same six rows. So `4236175` must
go plain to `3412567`. That rules out `4132567` too, as it is
another turn of the same six. Hence **a bob at `1246375`**.

## Mark the 5th

Look at the twenty starts ending in `75`. Read down each bold
column and back to the top. Every line is the calculation above
with the bells renamed. The row beside each bold start plays the
part of `4236175`.

| First 30 | Beside it | Second 30 | Beside it |
|---|---|---|---|
| **`1246375`** | `4236175` | **`1423675`** | `2463175` |
| **`4132675`** | `3162475` | **`2164375`** | `6134275` |
| **`3461275`** | `6421375` | **`6231475`** | `3241675` |
| **`6324175`** | `2314675` | **`3642175`** | `4612375` |
| **`2613475`** | `1643275` | **`4316275`** | `1326475` |

For a check, write any bold start as `abcde75`. The row beside
it is `cbeda75`. Bobs give `caebd75`, the next bold start, and
`ecabd75`, a wrong turn of it. Plains give `caeb5d7` and `ecab5d7`,
again two turns of the same six.

So each of the two bold columns gives a **separate block of 30**.
In a 5,039 there is no call at the last six. That can spoil
the argument for at most one line of one column, since the
twenty starts are distinct. The other 30 still closes.

This proves the obstruction from the twenty starts alone.
To see why we have them, take the even rows `abcde75` whose
pairing `ac bd e5` is one of Wren's five.

~~~
15 24 36     16 25 34     14 23 56     12 35 46     13 26 45
~~~

These are the rows ending in `75` in the
[column headed Five](../../data/pairing-rotations.tsv).
In the [marked-bell rule](common-sixty.md#write-them-down) the
5th at the back cannot be in firsts or fifths. So we always
turn the front three twice, from `abcde75` to `cabde75`. This
gives exactly the twenty starts above. Renaming proves the same
result for any marked bell.

## Twelve possible 30s

All 22 lists share the same sixty starts. The other sixty
are chosen by turning the front three of a reference row
zero, one or two times. Each of these choices is made at a
different back four.

Bobs take the common sixty to one another in twelve circuits
of five, two at each ending `7g`. Take one start in such a circuit
and write down two more rows by rotating the bells in firsts,
thirds and fifths.

| Start | Plain gives | Bob gives |
|---|---|---|
| `abcde7g` | `caebgd7` | `caebd7g` |
| `cbeda7g` | `ecabgd7` | `ecabd7g` |
| `ebadc7g` | `aecbgd7` | `aecbd7g` |

The first bob destination is the next start of the circuit.
So if **either** of the other two starts is present, it forces
a plain there and a bob at the first. If both are present, their
plains clash. As before, these deductions apply wherever the
outgoing calls in question are made.

As `abcde7g` runs over the sixty common starts, the second line
gives just the sixty choices with **two** turns at the variable
back fours, and the third line gives those with **zero**.
For instance `1246375` has `4236175` beside it, two turns of
`2346175`. Its other possibility is `3216475` itself. One can
check the correspondence on these two rows, since the 60 even
renamings preserving the five pairings carry `1246375` to all
sixty common starts.

This gives a test for **any** list that keeps the sixty.
Each circuit must lose at least one of its five bobs. So at most
48 of the sixty common starts can be bobbed. Every zero or double
turn supplies a plain that forces a different one of these bobs.
In a 5,039 the missing call can excuse at most one of the plain
or bob requirements. Thus we must turn **at least twelve** of
the sixty variable rows **once** in a peal, or **at least eleven**
in a 5,039. For a peal at least two of those single turns must
occur at each ending `7g`. In a 5,039 just one ending can fall
short by one.

[Looking backwards as well as forwards](paired-thirties.md) proves
the same lower bounds for double turns. It leaves at most
24 of the sixty variable rows unturned for a peal, or 26 for
a 5,039. Applied to the example below, the backwards argument
settles a third bob in each circuit by hand.

## Applying the test

The numbers in the last column count only 30s detected by the
forward argument, with all calls present. The table numbers
identify [the rules](common-sixty.md#write-them-down). We use no
count table to rule out a peal.

| Rule for the variable sixty | Lists | Turned once | Bobs forced among the common sixty | Complete 30s forced here |
|---|---:|---:|---:|---:|
| Leave alone | 1 | 0 | 60 | 12 |
| Mark a bell | 6 | 20 | 40 | 2 |
| Mark a pairing, table 32 | 5 | 0 | 60 | 12 |
| Mark a pairing, table 31 | 5 | 12 | 48 | 0 |
| Mark a pairing, tables 27 and 30 | 5 | 36 | 24 | 0 |

The first three lines therefore go out by hand. For the last two
there are only two rules to check, because the five choices of
marked pairing are equivalent by renaming. Mark `15 24 36`.
Both calculations require the starts given by the rule but do
not assume that any renaming preserves the **other** starts.

## What to do with a possible gap

At each ordered back four select exactly one of the three even
starts. Give every selected start one way out and one way in.
The links from `abcdefg` are

| Link | Destination |
|---|---|
| P | `caebgdf` |
| B | `caebdfg` |
| F | `caebfgd` |

F is a marker for a missing call. A peal uses no F. For a true
5,039 put a link back to the starting row. The
[argument by place weights](../overview/open-extent.md#recovering-the-first-four-bells)
shows that this link is necessarily P, B or F. Use F at most
once. In particular a 5,039 closable by a plain or bob is included.

Five successive bobs would bring back the same six start after
30 changes. For each of the 504 such circuits require at least
one of its five bob links to be absent. These are necessary
conditions. We can still have separate circuits of other lengths.

## The table 31 rule

At the variable reference row `abcde7g` look up the partner
of `b` in `15 24 36`. If it is `d` leave the row alone. If it is
`e` turn once. Otherwise turn twice. This forces four of the
five bobs in each of the twelve circuits in a closed set of blocks.

Here is a short computer check that allows the gap. Specify the
first two bells of the row following the gap. There are 42 possible
ordered pairs. The twelve even renamings preserving the 120 starts
reduce these to `12`, `13`, `15`, `17` and `71`.

For each case allow **any number** of F links going to rows with
that first pair, including none. Start with the 120 known starts.
Where just one choice is needed, once it is made rule out all
others, and if only one remains take it. If four bobs of a 30 are
forced, rule out the fifth. In all five cases these steps alone
lead to a contradiction. The [checker](../../python/two_thirties.py)
also rings the seven complete examples in separate round blocks,
allowing the 30s, to check the rules in the other direction.


## The original pairing rule on tables 27 and 30

Turn once if the partner of `b` is `d`, `e` or `g`, twice otherwise.
The forward argument forces two of the five bobs in each circuit.
The [backwards argument](paired-thirties.md#the-last-five-lists-in-the-search)
accounts for the third and pinpoints the possible gaps. We use
a search to settle what happens with the last two calls.

### How to break a 30

Take the first circuit in the hand proof. To avoid ringing that
30, at least one of the following must happen.

* There is a **plain** after the six starting `6324175` or `2613475`.
* There is an **F** after the six starting `6324175`, `2613475` or
  `1245367`.

As an independent check of this claim, forbid those three Fs and
suppose that one of the first three bobs is replaced by P or F.
Each of these six trials leads to a contradiction just by making
forced choices. The fourth and fifth calls would then have to
include a plain. The
[program](../../python/break_thirties.py) checks the six deductions
before running any search.

The twelve even renamings preserving these 120 starts take the
first circuit to the twelve different circuits. The three possible
F positions are disjoint from one circuit to the next. Since at
most one F is available, **at least eleven of the twelve circuits
need a plain in one of the two indicated places**.

### The 6,512 tests

1. If all twelve have such a plain, pick one per circuit.
   There are `2^12 = 4,096` choices. Under the twelve renamings
   these give **368** different tests. We still allow an F anywhere.
2. If a circuit has neither of the two plains, rename it into
   the first circuit. Try each of the three F positions. Each
   other circuit must have a plain in one of its two indicated
   places, giving **`3 × 2^11 = 6,144`** tests. We do not have
   to forbid additional plains.

The tests can overlap. We need to cover every possibility, and
every test must fail. Using a renaming here amounts to trying one
question whose answer gives the answer to another. We never require
the answers to have that symmetry.

Each test has 12,600 yes-or-no variables. There are 2,520 possible
even starts. For each we record whether we use it, whether we leave
it by P, B or F, and one extra flag to limit the number of Fs.
The flag is set if an F has already been used in a fixed ordering
of the rows. Once set it rules out any further F.

There are 46,822 common clauses and twelve extra requirements
per test. The common clauses fix the 120 starts, select one
start at every back four, match both ends of every six, limit
the Fs and forbid the 504 short circuits. To express a condition
that just one of several choices must be made, require at least
one and forbid every pair.

Every test is inconsistent. We solved them once using CaDiCaL
through Python and repeated them with a separate run producing
LRAT derivations. In the second run a
[small checker](../../cpp/check_lrat.cpp) read each derivation.
For every new clause it assumes the opposite and follows a list
of earlier clauses. Each must force a literal until a contradiction
is reached. Deriving the empty clause proves that there is no
solution. The [records](../../data/break-thirties.tsv.xz) contain
the input hashes, multiplicities and sizes of those derivations.
To check the exclusions afresh regenerate the derivations or rerun
the solver.

## What this says about an unknown peal

Suppose a peal keeps the sixty common starts. Its 120 starts with
the 7th in sixths must give **a new list**, outside all 22.
By [the earlier calculations](repeat-starts.md), those 120 must
change under every nonidentity renaming, and the peal must have
a new count table. The 720 other starts do not enter the
symmetry test.

A true 5,039 keeping the sixty must also use a list outside these
22. The earlier classification of lists with a symmetry requires
complete legal round blocks. It cannot automatically be applied
if the gap is a singleton which has no legal repair. The exclusion
of the 22 specific lists here includes that possibility.

The question of a peal without the sixty is still open.

## Repeat the checks

The [download](../../downloads/two-thirties.zip) gives the three
programs, the examples, all the test records and instructions for
repeating the two solver runs. Run from the extracted directory
with Python 3.10 or newer and assertions enabled.

~~~sh
python3 -B python/two_thirties.py
python3 -B python/paired_thirties.py
python3 -B python/break_thirties.py
~~~

The first repeats the hand checks and the five forced-choice
cases. The second looks at the incoming calls as well. The
third checks the division into 6,512 cases and the
hash of every problem. Use the following to write one case out
as a DIMACS file, or repeat every exclusion using
[python-sat](https://pysathq.github.io/).

~~~sh
python3 -B python/break_thirties.py --cnf P000000000000 one.cnf
python3 -B python/break_thirties.py --pysat cadical195
~~~

For a fresh proof check, build the two C++ programs as described
in the ZIP and run

~~~sh
python3 -B python/break_thirties.py --lrat ./solve_lrat ./check_lrat
~~~

For either solver option add `--only P000000000000` to repeat
just the first case. The full proof check takes longer. It
streams the derivations to the checker without saving them.
