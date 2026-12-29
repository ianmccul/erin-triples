# Weighting the starting row and the next five calls

Give each of the 2,520 even rows its own table of 32 binary
weights, one for each possible word of five calls. At each chosen
start look up its row and the next five calls, beginning with
the call at that six. Read round the block when necessary. Sum all
the weights modulo two. We allow different tables at every row.

**Result.** On the known [mixed covers](mixed-lattice.md), every
such sum that is constant follows from the following list.

1. The linear flow equations and the identities obtained by
   summing over either end of a word.
2. The absence of `BBBBB` at each individual start.
3. The [leader test](../exact-parts/comparison-order.md). The number of starts
   led by the smallest of the front four is even.
4. The [four linear word equations](../block-parity/call-words.md#what-the-counts-mean).
   These use the same weights at **all** starting rows.

The same list works if we exclude just pure bob blocks and allow
separate plain courses. In particular allowing arbitrary dependence
on the bells in these tests buys only one global parity equation
in addition to the ones visible from the calling and the exclusions
of five consecutive bobs.

The word equations and the leader condition have been checked on
the 34 known count patterns. It is open whether all mixed covers
satisfy them. **Any** linear test of the indicated type that holds
for every mixed cover must follow from the list. That limitation
uses only a small number of explicit examples. No census assumption
is needed for it.

## Coordinates for consecutive calls

For a path of length $j$ use its first row and the word of $j$
calls to specify it. A physical path in this calculation can be
written down even if it could never be part of a true cover.
Its incidence is the bit saying that the path occurs in the cover.
At length zero use the selected-start bits $X_r$.

At length one keep the outgoing bob bits $Y_r$. The outgoing
plain bit is $X_r+Y_r$. The [flow equations](../exact-parts/comparison-order.md#proofs-by-binary-elimination)
leave 1,771 independent binary coordinates for differences. For
each length $j\ge2$, fix the inner path of length $j-2$. Extend
by one step at each end. There is a two-by-two table of incidences
according as the first step is a plain or a bob and the last step
is a plain or a bob. Its row and column sums are the incidences at
length $j-1$, already known.

Thus, for each inner path, keep just the entry with **both outer
calls bobs**. This works with arbitrary signed or binary formal
incidences. The four margins have equal grand totals by the earlier
equations, and the other three entries now follow uniquely. A given
first bob and inner path determine the first row by the inverse bob.
So for each word beginning and ending with a bob there are 2,520
coordinates. The entire list of words through length five is
exactly the [16-word list](../block-parity/call-words.md#reducing-the-data-to-16-coordinates),
now counted separately at each row.

For maximum length $j\ge1$ the formal affine dimension is therefore

$$
                   1771+2520(2^{j-1}-1).
$$

At length five this is 39,571. The absence of `BBBBB` removes 2,520
of the last coordinates. The leader condition removes one degree
of freedom among the original 1,771. The four word equations are
independent even when projected onto the other words of lengths two
through five. This gives the upper bound 37,046 on the dimension of
the known mixed examples. With shorter words the equality of the
`PPP` and `BBB` parities first applies at length three.

## Attainment

[The rank checker](../../python/word_windows.py) takes differences of explicit
mixed covers from the [pinned data](../../README.md#reproduction).
The 25 sample rows specify a kind followed by settings of its
switch bits, in the order of [the switch checker](../../python/check_kinds.py),
first switch least significant. For a single setting take its
difference from setting zero of kind 1. For two or four settings
take their XOR. The checker reads every step, checks the call and
next row, and excludes both sorts of pure blocks on each example.

Adjoin all even relabellings of the differences. One can do this
without listing the full group. Insert each sample into a binary
echelon basis. Whenever a vector increases the rank put its two
images under $(123)$ and $(1234567)$ on a queue for insertion.
When the queue is empty the span contains the images of each
independent vector. Thus it contains every even relabelling. Every
vector inserted was obtained from the samples by these operations.

| Longest word | Formal dimension | Dimension attained by mixed covers |
| ---: | ---: | ---: |
| 1 | 1,771 | 1,770 |
| 2 | 4,291 | 4,290 |
| 3 | 9,331 | 9,329 |
| 4 | 19,411 | 19,409 |
| 5 | 39,571 | 37,046 |

All five upper bounds are met. Taking the annihilator of this
span proves the stated list of constant tests. Nonlinear combinations
such as the [four-bit test](../block-parity/call-words.md) are outside the calculation.

## Reproduce

Use Python 3.10 or later, standard library only. The run at length
five needs several hundred megabytes for the binary matrix.

~~~sh
python3 -B python/word_windows.py "$data" --calls 3
python3 -B python/word_windows.py "$data"
~~~
