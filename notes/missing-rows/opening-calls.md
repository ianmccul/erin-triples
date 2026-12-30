# Which 38 were left out?

At the **fifth calling position**, a bob means Weeks's set and a plain
means the other set. It is change 25, counting the first plain as
position 1. This works within the **2,670,882 callings** at Weeks's
counts and omissions and the same number with the letters read in
reverse order. All start with a plain and finish `3.1.3`.
There may be other families.

| Calling position | Change | Weeks's 38 absent | Other 38 absent |
| ---: | ---: | --- | --- |
| 5 | 25 | Bob | Plain |
| 7 | 37 | Bob | Plain |
| 10 | 55 | Plain | Bob |
| 825 | 4,945 | Bob | Plain |
| 828 | 4,963 | Plain | Bob |
| 830 | 4,975 | Plain | Bob |

**These are the only single positions that work.** Each other
position can have the same letter in callings with the two different
sets of missing rows.

If we can choose **both** callings, [moving 46 bobs](../../pdf/move46.pdf)
suffices and is best within these families. See the [comparison](move46.md)
for the six pairs at this distance.

The [1,362 rows before calls](../repetition/both-ways.md) in Weeks, the printed
393 and their reverses give another test. Keeping to those rows,
in any order, forces membership of one of these two families.

For [the first seven courses of Weeks](../../pdf/course-prefix.pdf) there is a
stronger conclusion. Even allowing other families, **every** true
finish has Weeks's missing rows. The [calculation](../5002/course-prefix.md)
counts all 21,218 such finishes.

## A different calling as well as a different set

Here are three alternatives. Each recovers **36 of the 38** rows
omitted by [Richard Weeks](https://complib.org/composition/124721).
Each has the usual start and finish. None is the original named
in its row read backwards or from another starting point. The
omissions themselves are still the [set given by reversal](different-5002.md).

| Reference | New calling | Bobs kept in place | Bobs moved | Distinct courses | Grid |
| --- | --- | ---: | ---: | ---: | --- |
| Printed 393 | [Second compact 393](../../callings/5002-second-393.txt) | 174 | 219 | 31 | [TSV](../../data/5002-second-393.tsv) |
| Printed 393 | [Fewest moves](../../callings/5002-other-393.txt) | 198 | 195 | 52 | [TSV](../../data/5002-other-393.tsv) |
| Weeks's 468 | [Fewest moves](../../callings/5002-other-468.txt) | 299 | 169 | 25 | [TSV](../../data/5002-other-468.tsv) |

At 393 bobs the fewest different course callings is 31. In the
direction with the other 38 missing, exactly two attain that minimum.
The first is the [simple reverse](../../callings/5002-reversed.txt) of the printed
393. The second takes the same first 423 letters and differs at
letter 424. Each uses the same number of bobs as the printed 393.

Count a course as a string of 14 calls. Count the final short course
of eight calls as one more type. Across both directions and all
the numbers of bobs in this search, the **fewest types is 13**.
Just one calling does it. It has 462 bobs and can be
[put together from two five-part blocks](../../pdf/splice-5002.pdf#page=4).
The [course table](../../data/course-choices.tsv) gives the minimum and the
number attaining it at each bob count in each direction.

## Why the test works

Start with [the reduction to 512 possible sets of starts](../overview/weeks-5002.md#precisely-what-is-minimal).
At each of nine groups of four sixes there are two settings. At
each of twenty complete Q-sets a plain or a bob may be used. For
the moment, put **every** arc allowed by any of these choices on
one diagram. A path may not repeat a class of six rows.

Beginning with the short group, go forward seven calls or trace
the last seven calls backwards. Even allowing choices on the
diagram that might conflict later, the possible strings are

~~~text
Forward        PBPBBBB   PPPBBBB
Other way      PBBBPBP   PBBBPPP   PPPBPBP
~~~

This already proves the tests at positions 5 and 7. To go up to
14 letters insist on keeping a consistent choice whenever a group
of four is visited twice in the same passage. Only two first courses
and nine last courses read backwards survive. Position 10 is plain
in both first courses and bobbed in all nine of the others. The
tests near the end follow by reversing.

There are fifteen possible pairs of courses. Of the eighteen pairs,
three would start `PPPB` from **both** ends. Ringing those four
letters forwards reaches `7654213`. Starting at the finish and
going back `313` then `731313` three times reaches it too. This
would repeat a row. The [witnesses](../../data/opening-calls.txt) supply a
whole calling for each of the other fifteen pairs and one extra
example. In each position outside the table, the sixteen examples
and their reverses have a letter in common there. Thus no further
position can always distinguish the omissions.

## How many calls must be changed?

Compare letters at the same positions, counting one difference for
each changed calling position. With equal totals of bobs, one bob moved
changes two calling positions. The following minima are over all callings
in the indicated direction at the stated counts and omissions.
Exclude the reference itself. Each minimum is attained once.

| Reference | Missing rows | Fewest changed calling positions | Bobs in that calling | Fewest changed calling positions at the same number of bobs |
| --- | --- | ---: | ---: | ---: |
| Printed 393 | Weeks | 133 | 396 | 138 |
| Printed 393 | Other | 287 | 426 | 390 |
| Weeks's 468 | Weeks | 79 | 465 | 112 |
| Weeks's 468 | Other | 270 | 450 | 338 |

The [separate search near the two printed callings](../other-designs/letter-distance.md)
allows **arbitrary** joint counts and omissions.

## Reproduction

With Python 3.10 or later run the first command for the short test
and a check of the examples. Use the C++17 program for the full
enumeration. It also works backwards from each 5,002 to find the
[lengths of the two parent blocks](../5002/join-limits.md).

~~~sh
python3 -B python/opening_calls.py
build=$(mktemp -d)
g++ -std=c++17 -O3 cpp/opening_calls.cpp -o "$build/openings"
python3 -B python/opening_calls.py "$build/openings"
~~~

After choosing the settings of the nine groups, shorten the paths
to the 60 sources of complete Q-sets. Ten pairs of Q-sets are
known, in each of which at least one must be bobbed to avoid an
isolated 192. Try the three possibilities in each pair. Retain
exactly the choices which visit all 60 sources in one circuit,
checking also for isolated paths off the 60. Expand each survivor
and compare its 834 letters and their reverse to the two references.
The witness codes give the nine settings and ten digits in the
order used by [the Python checker](../../python/opening_calls.py). Digits
1, 2 and 3 bob the first Q-set of a pair, the second or both.
