# Which pairs join to make a 5,002?

Every one of the **2,670,882** single round blocks at
[Weeks's counts and omissions](../overview/weeks-5002.md) can be split into
two true round blocks which together cover all 5,040 rows.
The split is unique in the direction of the [four possible joins](splice-5002.md).
Conversely, applying those joins to the [known pairs](../overview/two-blocks.md)
gives exactly these 5,002s. Read the resulting 834 letters backwards
to get [the other missing set](../missing-rows/different-5002.md).

The question here is how much we can ring if we keep **one continuous
stretch of each original block** and just change the two calls that
take us from one block to the other. All the parent blocks are made
of complete sixes. A change of bell names or reading everything
backwards makes no difference. We allow both directions and start
wherever necessary.

[Print examples](../../pdf/splice-5002.pdf) · [Four callings and checks](../../downloads/splice-5002.zip) ·
[Breakdown by the length of A](../../data/split-choices.tsv)

## From the 5,002 back to the two blocks

First choose the usual direction, in which the short group ends
at rounds. In every one of the [512 settings of the starts](../overview/weeks-5002.md#precisely-what-is-minimal)
the following two links are fixed. Neither is on a complete Q-set.
Neither changes in any of the nine independent exchanges.

| Group starts | Before call | Call | Next start |
| --- | --- | --- | --- |
| `1376425` | `1734652` | Bob | `7143625` |
| `2537164` | `2351746` | Plain | `3215476` |

So every one-block calling has the form $X$ `B` $Y$ `P`, with the
two displayed calls singled out. Close A with $X$ `PBBPB` from
rounds and B with `BPP` $Y$ from `2351746`. For the complete blocks
the internal `3.1.3.1.3` follows every letter including the last.
[The two restored stretches](splice-5002.md#recovering-the-old-blocks-from-a-5002)
use exactly the missing rows.

Count the starts immediately after each call. In replacing the two
links we lose `3215476` and add the following seven starts.

~~~text
1325476  1372456  3215764  3514276  4751362  5437162  7143562
~~~

Thus the change in the table of first-four counts is independent
of the calling. The restored pattern is kind 6, as a direct comparison
with the 393 shows. The other line in the four-case table ending in
a plain would require a call from `1734526`. Its group would have
to start at `1375462`, absent in all 512 settings. The two cases
ending in a bob have different omissions. This proves uniqueness
in this direction. Reversing the letters and naming the end of
the short group rounds gives whole missing classes with even-row
suffixes `1472 2547 3172 4675 5267 6372`. Neither of the two lists
in the four-case test agrees with that list. So there is no second
split by turning the 5,002 round.

As examples, the 40 minimum callings at 393 bobs come from just
three lengths of A. There are four with A of length 1,470, four
at 3,630 and 32 at 4,860. In this convention A is always the
side losing 26 rows. It need not be the longer side.

## From pairs to the longest join

There are **1,883,065 inequivalent pairs** at the known full
counts. Each has a join of at least 4,890 changes. The longest is
5,002 for 807,876 of them. All the other lengths in this table
are maxima for the **specified pair of callings**.

| Longest join | Rows lost | Pairs |
| ---: | ---: | ---: |
| 5,002 | 38 | 807,876 |
| 4,994 | 46 | 370,368 |
| 4,990 | 50 | 32 |
| 4,966 | 74 | 390,308 |
| 4,948 | 92 | 12,717 |
| 4,934 | 106 | 144,100 |
| 4,916 | 124 | 8,820 |
| 4,912 | 128 | 10,844 |
| 4,908 | 132 | 113,330 |
| 4,890 | 150 | 24,670 |

The search gives **2,670,882** marked joins of length 5,002, up to
the same equivalence. Every one uses the last line of the four-case
table, in the direction where the short group is entered at its
third row in A. Each 5,002 of the prescribed family already gives
one such marked join, and the joined word is recovered by naming the
end of the short group rounds. This proves the converse by counting.
For an additional check, the counts obtained independently in the
two directions agree for each of the **613** possible lengths of A,
including minimum and maximum bobs and number at the minimum.

The shorter of the two parent lengths has 312 possible values in the
census. For four lengths **no pair** in the census gives a 5,002.
These are 192, 312, 324 and 558. Each of the other 308 lengths has
at least one successful pair.

## Fix the rows, allow any calling on each side

The divisions here are the [67,743 divisions](../round-blocks/row-partitions.md)
seen at the known counts. For [both sides at least 720](../round-blocks/row-partitions.md#unequal-blocks)
the check covers all ways of ringing each given side, even allowing
the joint counts to change.

| Divisions included | Number | All pairs work | Some but not all | No pair works |
| --- | ---: | ---: | ---: | ---: |
| Whole census, known counts | 67,743 | 67,314 | 97 | 332 |
| Both sides at least 720 | 67,690 | 67,271 | 94 | 325 |
| Both sides 2,520 | 787 | 781 | 0 | 6 |

With at least 720 changes on each side, **420,791 of the 425,401
inequivalent pairs** can be joined to give a 5,002. They account for
1,931,698 of the 2,670,882 marked joins.

On 324 of the 332 exceptions the longest join is 4,994, on seven
it is 4,990 and on one it is 4,966. The last division splits
2,406 and 2,634 and has only one pair of callings.

For equal halves a second program starts with the rows alone.
It solves each side independently. It then checks the four
possible words at the cuts and separately tries the actual
crossings. Of 1,809 inequivalent pairs, 1,793 work. Each of the
six exceptional divisions stops at 4,994. Replaying all 10,471
different joined words checked their omissions and counts.
The fewest bobs is **405**, attained seven ways.

## How the search works

Each vertex of an original circuit represents one complete six.
Its last row is the source of a plain or bob. Change the letter
and look up the destination in the two old circuits. The new
entry can be at offset 0, 2 or 4 of an old six, by row parity.
This calculation uses individual rows and makes no assumption
about the length or the omitted rows.

There is at most one shortened group in any round block here.
Reverse the ringing if necessary so that it begins part way through
an old group, with a whole group at the other crossing. This is
possible because the internal changes of the shortened group have
to start and end with thirds. A two-row group could be the middle
two of an old six only if that **entire retained stretch** were
two rows long. This would lose at least 178 rows, since every old
block here has length at least 180. The search finds a loss of at
most 150 on every pair. Both sides therefore contain whole sixes.
Their pre-call rows must have the same parity. This forces the two
passages to be read in compatible directions.

Number the groups cyclically. Suppose we leave A at group $i$ and
enter B at the start of group $z$. Leave B at $j$ and enter A at
offset $h$ in group $t$. If the lengths in sixes are $m$ and $n$,
the number of rows lost is exactly

$$
6\big((t-i-1)\bmod m\big)+h+6\big((z-j-1)\bmod n\big).
$$

Try both orders and both directions. For each exit from A go
backwards from the predecessor of $z$ in B. Once the loss in B
alone exceeds both the best known loss and 38, no remaining exit
can improve the result or give a new 5,002. A full-length join
might be visited more than once. For a 5,002 the unique short
group specifies both the direction and the side at which to start
this count.

Use the [same symmetry weights](../round-blocks/row-partitions.md#counting-the-divisions)
as for the parent pairs. A marked cut of length 5,002 has trivial
stabilizer. An element preserving the mark fixes the direction,
the short group and the row at its end, hence all the names. This
explains why counting the pairs uses a fixed-point weight whereas
counting these joins just divides by the order of the group.

## Reproduction

Use the [pinned `kinds60.txt`](../../README.md#reproduction) as `"$data"`,
Python 3.10 or later and a C++20 compiler. Keep assertions enabled.

~~~sh
build=$(mktemp -d)
g++ -std=c++20 -O3 cpp/row_partitions.cpp -o "$build/parts"
python3 -B python/row_partitions.py "$data" "$build/parts" --save "$build/records"
g++ -std=c++20 -O3 -DENUMERATE_JOINS cpp/row_partitions.cpp -o "$build/joins"
python3 -B python/join_limits.py "$data" | "$build/joins" >"$build/results"
python3 -B python/join_limits.py "$data" --check "$build/results" --records "$build/records"
python3 -B python/half_splices.py "$data" "$build/records" --replay
g++ -std=c++17 -O3 cpp/opening_calls.cpp -o "$build/back"
python3 -B python/opening_calls.py "$build/back"
~~~

The last two commands independently reproduce the split counts from
the [5,002s](../missing-rows/opening-calls.md). The main search is in
[join_limits.hpp](../../cpp/join_limits.hpp). Its first eight columns repeat
the original record. The remaining five give least and greatest
loss at the longest join, number of successful pairs on the given
division, number of inequivalent successful pairs, and number of
inequivalent marked 5,002s. The separate `size` lines count by the
length of A.
