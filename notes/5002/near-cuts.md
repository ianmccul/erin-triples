# The 5,002 that needs three blocks

[Four quarters](../round-blocks/four-quarters.md#a-join-that-drops-exactly-38-rows)
give an unusual way to reach 5,002. Join two of the 1,260s to
make a 2,482. The new calling leaves **exactly the same 38 rows**
unrung as [Richard Weeks's 5,002](https://complib.org/composition/124721).
The other two 1,260s remain separate.

Can we join them too? **At these joint counts, no.** Even allowing
every possible six start and call, the last 2,520 needs two or more
blocks. At another set of counts on precisely these rows the
[393-bob 5,002](../../pdf/5002-393.pdf) is a single round block.

The same minimum of **three blocks** holds for all eight separated
cases from the [search over pairs of count patterns](../other-designs/near-mixtures.md).
The argument only uses the eight sets of omissions and counts. It
does not assume their starts, or any relationship to the examples
which led to the search.

## What is being counted

Start the short group at rounds. Fix the six omitted suffixes and the
840 joint counts. Each distinct choice of even starts and of calls
counts once. Changing where one begins listing a closed block has no
effect. Here the two directions are counted separately. A joint is
named by the first four bells of the next start. Its count is the
number of times that prefix occurs.

In all eight cases the possible arcs separate the 834 groups into
414, including the short one, and 420 ordinary sixes. Thus the
lengths to account for separately are 2,482 and 2,520. Every
choice on one side can be combined with every choice on the other.

### The 2,520

There are 4,096 choices. All have 210 bobs. Exactly 86 give two
blocks and none give one. The least periods refer to the cyclic
words of calls, in the same order as the lengths.

| Lengths in changes | Bobs | Least periods | Choices |
| --- | --- | --- | ---: |
| 162 and 2,358 | 14 and 196 | 27 and 393 | 80 |
| 450 and 2,070 | 55 and 155 | 15 and 69 | 4 |
| 1,260 and 1,260 | 105 each | 42 each | 2 |

### The 2,482

The indices start at zero in [the list of 184 omissions](../../python/near_extent.py).
Each line pairs the two directions. The numbers of choices are for
**one** direction. The final column multiplies the number of
single 2,482s by 86.

| Indices | All choices | One block | Bobs in one block | Three blocks in all |
| --- | ---: | ---: | ---: | ---: |
| 143 and 161 | 2,048 | 4 | 207 | 344 |
| 146 and 176 | 512 | 2 | 204 | 172 |
| 148 and 169 | 2,048 | 15 | 204 | 1,290 |
| 152 and 183 | 2,048 | 17 | 207 | 1,462 |

The [explicit join](../round-blocks/four-quarters.md#a-join-that-drops-exactly-38-rows)
is in case 176. Over all eight cases there are 54,525,952 settings.
Of these 6,536 have three blocks, comprising 2,924 with 414 bobs
and 3,612 with 417. The table also counts the ways to keep the two
other quarters equal by replacing 86 with two.

## Why this counts every possibility

1. Reconstruct the counts from each [witness](../../data/near-counts.txt).
   At a suffix the allowed choices take exactly one start. At each
   joint list all bijections between subsets of the sources and
   targets of the required size using allowed calls. Apply
   [forced choices](../other-designs/near-mixtures.md#from-counts-to-blocks) until
   stable. In these cases no joint count exceeds two. For any legal
   choice of starts the calls are therefore unique.
2. Record an undirected edge between two suffixes whenever they
   are linked by any remaining option. This gives the two components
   of sizes 414 and 420. We still need to check **independence**,
   since a single joint could restrict both components.
3. Regard each possible start as a bit telling whether it is chosen.
   Use the supplied witness as a reference. At any table with two
   live options, the options disagree on **all** its unfixed bits,
   as the [checker](../../python/near_cuts.py) verifies. Such bits must therefore
   change together. Take the transitive closure of those links.
   Every unfixed bit belongs to a group of eight bits on four suffixes.
   Choosing a group means changing four selected starts.
4. Index every table of options by the groups it sees. Join two
   groups if they occur in a common table. Each resulting component
   is a single group or a cluster of five. Try the two or 32 binary
   settings against all its tables. Exactly two settings work in
   each component. One is the reference. All table constraints
   have now been imposed.
5. Check directly that the two settings at each component give
   maps with the same domains and ranges on suffixes. Different
   components have disjoint variable arcs, and each modifies just
   one side of the split. Hence their alternatives really can be
   selected independently. There are 12 choices of a switch on
   the 420 side and nine or eleven on the 414 side. Enumerate each
   side separately, check the actual successor at every start and
   follow the cycles.

The final check uses only standard Python and the witnesses in this
directory. The first command establishes which cases are separated.
The second determines the exact minima and checks the example.

~~~sh
python3 -B python/near_count_check.py
python3 -B python/near_cuts.py
~~~
