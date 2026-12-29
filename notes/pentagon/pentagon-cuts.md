# How many singles break all twenty passages?

[350 bobs and 40 singles](../../callings/5040-350-forty-singles.txt) ·
[354 bobs and 40 singles](../../callings/5040-354-forty-singles.txt) ·
[Four examples](../../data/pentagon-cuts.tsv) · [Check the proof](../../python/pentagon_cuts.py)

Take the sixes of the [392](../../callings/5040-392-two-singles.txt). It is possible
to keep **all 840 sixes**, join them into a true 5,040 with 354 bobs
and 40 singles, and lose every occurrence of `PBBBBPBPBPBBBBP`.
Both peals have 394 calls. Changing just four of the 840 sixes allows
350 bobs and 40 singles, **390 calls**.

Here is the precise scope. Use ordinary Erin, with P, B and `567` singles,
and a single round block. Read every six from its even end. From
`abcdefg` enter `abcd` in one list and `caeb` in a second. This
second order is what a plain or bob would bring up after the six.
Require **both** lists of counts to be those of [kind 6](../overview/count-patterns.md),
allowing one common relabelling or reversal. Reading the sixes this way
keeps track of the design even when singles reverse long stretches
of the calling.

* With $s$ singles there are exactly $s/2$ cuts **inside** the twenty
  passages, each a missing link between consecutive sixes, ignoring
  direction. More than one cut can fall in a single passage.
* **Two singles always leave nineteen intact.** In particular this
  holds for all [10,023,942 two-single peals](../../two-singles.md) on the
  34 known tables. Four singles can also leave nineteen, as can six.
* At least **40 singles** are needed to break all twenty passages.
  With exactly 40 and all twenty broken, **350 bobs is the minimum**
  on these counts. Keeping the precise sixes of the 392 raises the
  minimum to **354**. These minima apply to the stated problem of
  breaking every passage.

The [Complib comparison](pentagon-census.md) shows why it matters
which design we use. Some other peals lack even the sixteen sixes
needed for one of these passages.

## Find the break in the 392

Number rows from zero at rounds. In the [392](../../peal-392.pdf), read
backwards from change 3,953 to 3,900, then backwards from change
4,091 to 4,050. The two pieces give 54 and 42 rows.

| First row | Last row | Sixes |
|---|---|---:|
| `5274316` | `1234765` | 9 |
| `2143756` | `4725136` | 7 |

A bob between the two pieces would give the whole passage. The
ninth letter is missing. The [checker](../../python/pentagon_census.py) compares
all 96 rows and locates the breaks in the public examples too.

## Why a pair of singles makes one cut

There are 840 even six ends, one per ordered back four. As in the
[fixed-count calculation](qsets.md#the-small-calculation-on-the-starts),
group them by the front three in cyclic order. For example `123`,
`231` and `312` form one group. For each of the four possible bells
in fourths, the counts say how to distribute the three front orders
among the three back fours, allowing for repetitions. Try every
distribution and keep the ones giving the second list of counts.
Of the 70 groups, 40 now have one choice and 30 have two.

Every call exchanges places 1 and 2, 3 and 4. So we can work on
the **pair** of fronts `abcd` and `badc` in isolation. Take the ends
supplied there by each possible combination of the relevant groups.
Pair the first unpaired end with each available partner by P, B
or S in turn. Continue until all are paired or a partner is missing.
Discard any choice of a group that has no possible partners at some
pair of fronts and repeat.

This leaves ten independent choices between two alternatives. In
each of the $2^{10}$ settings there are 800 compulsory sixes and 40
others. Even pooling all 880 candidates, the fifteen letters run
for sixteen sixes from exactly twenty starts. The 320 sixes of these
runs are all compulsory. There are 300 internal links to check.

Across every setting and every local pairing, 480 links are compulsory.
If an option closes a separate circuit using just these links and
itself, it cannot occur in a peal. This excludes 40 options, each
closing a separate 30. It leaves 320 nonempty pairs of fronts with
their calls determined once the sixes are chosen, and forty pairs of
fronts where the calls can vary.

Each passage has two of the forty to itself. One has two choices,
the other five. Here are the choices for the ten passages which
can be cut at 1, 6 and 9. For the other ten read the numbers from
the opposite end, replacing $j$ by $16-j$.

| Pair of fronts | Bobs | Singles | Missing letters |
|:--|--:|--:|:--|
| First | 2 | 0 | None |
| First | 1 | 2 | 9 |
| Second | 0 | 0 | None |
| Second | 3 | 0 | None |
| Second | 0 | 2 | 1 |
| Second | 0 | 2 | 6 |
| Second | 0 | 4 | 1 and 6 |

No pairing elsewhere cuts a passage or involves a single. This proves
the count of cuts. Since the word is a palindrome, reversing a whole
passage costs nothing. The [four examples](../../data/pentagon-cuts.tsv) include
one with four singles and two cuts in the same passage, and one with
six singles and three cuts in the same passage.

## Why 350 bobs suffice and fewer fail

With forty singles and no passage intact each passage must be cut
exactly once. For its two pairs of fronts together the four choices
in the table cost **1, 2, 2 or 4 bobs**. Start with the cheapest
choice in each. This generally leaves separate round blocks.

Trying the 1,024 settings of the sixes gives a cheapest total of
$340+6k$ bobs in $\binom{10}{k}$ settings, for $0\le k\le 10$.
Only the first eleven settings can start below 350.

| Settings | Cheapest bobs | Blocks at that price | Bobs needed |
|---:|---:|:---|---:|
| 1 | 340 | Ten 60s and ten 444s | At least 350 |
| 10 | 346 | Eight 60s, eight 444s and two 504s | At least 354 |

Every separate 60 must lose a link. For each passage, compare its
three dearer choices with the cheapest. **Each can touch at most one
of the 60s.** This is a check on $11\times20\times3=660$ local
changes. Since each costs at least one extra bob, the last column
follows. The 392's sixes have the second pattern. Both lower bounds
are attained by the callings above.

## Repeat the check

~~~sh
python3 -B python/pentagon_cuts.py
~~~

The program derives the two lists from the 392, enumerates the local
pairings including those with more than two singles, then checks the
bounds and rings all four examples row by row. It uses Python 3.10
or later with assertions enabled. No downloaded rows are needed.
