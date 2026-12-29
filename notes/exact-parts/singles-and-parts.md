# Which way round the six?

[Illustrated explanation, four pages](../../pdf/which-way-round.pdf) ·
[Source for the illustrations](../../tex/which-way-round.tex)

A single does exactly what Simon Gay says at the six-end. **The
problem is the direction in which the following six is rung.** His
observation about starting with separate round blocks is also correct.
Those need a separate argument.

## Watch bells 2 and 4

Start at a six boundary. From rounds, `3.1.3.1.3` takes us to
`1325476`. Call a bob, or try a single instead. Here are the next
six rows in each case. Read down, watching the fourth and fifth places.

| | After a bob (5) | After a single (567) |
| --- | :---: | :---: |
| Next six starts | `3152 467` | `3152 476` |
| 3 | `1354 276` | `1354 267` |
| 1 | `1532 467` | `1532 476` |
| 3 | `5134 276` | `5134 267` |
| 1 | `5312 467` | `5312 476` |
| 3 | `3514 276` | `3514 267` |

Both times **2 goes out of the front four and 4 comes in**. The next
call keeps the same four bells in front. Now read the right-hand
column upwards. It is still `3.1.3.1.3`, through exactly the same
six rows. This time **4 goes out and 2 comes in**.

Why would we read it upwards? Count the swaps of neighbouring bells
from rounds. A plain or bob gives 18 swaps in a whole six, a single
17. Starting even, plains and bobs keep all the six starts even. If
necessary we can relabel at the outset to make the first one even.
A single changes the parity of subsequent starts until the next single.

Take both sixes from an even entry. The first now reads down from
`3152467`. The second reads up from `3514267`. Their last four bells
are **2467** and **4267**. That exchange of fourths and fifths is
exactly what makes a pair cancel. Ringing one from an odd entry
turns the cancellation into reinforcement. The two columns are
alternative continuations. The argument never requires them to come
one after the other.

## Why a part must score both one and zero

Take an exact five-part. Give the moving bells the numbers 0 to 4
in the order they move at the part end. Think of a clock on which
one step after 4 brings us back to 0. Ignore the two fixed bells.

At every six start, average the numbered bells in the first four
places on this clock. For example, 0, 1 and 3 add to 4. Their average
is 3, because three lots of 3 make 9 and that reads 4 on the clock.
There are always two, three or four numbered bells in front. For any
of those counts the average has a unique answer.

* **The part end says one.** Every numbered bell advances one step.
  The average therefore advances by one. Adding up the changes of
  average in the first part must give one, since each intermediate
  reading cancels with the next starting reading.
* **The sixes say zero.** The three even entries of a six have the
  same last four bells. Call these `defg`. If the other bells are
  `abc` in any order, the front four change from `abcd` to `abce`.
  The six named `edfg` has the opposite effect. This works even
  when one of `d` and `e` is an unnumbered bell.

Why can we pair them when we have rung only a fifth of the extent?
The part end groups the 840 sixes into 168 families of five. There
are only two fixed bells, so a nontrivial power of the part end
cannot fix four ordered bells. The first part takes one member of
each family. Taking two from a family would repeat rows on later
parts.

Every member of a family gives exactly the same change of average.
The part end adds one at **both** ends of the step. Swapping fourths
and fifths commutes with relabelling, so the families themselves
pair up. Even if a family were its own partner its contribution would
be zero, the only mark equal to its own negative. Hence the total
for the part is zero. It cannot also be one.

Seven parts work the same way on a seven-mark clock. The quick six
of Stedman also exchanges the same two bells across the boundary.
[Claude's version](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/exact-parts.md)
gets the cancellation by reversing the numbering of the moving bells.
Exchanging fourths and fifths makes the role of an even entry visible.
The [two-part argument and the three-part case](../../pdf/which-way-round.pdf#page=4) use
different reasoning.

## Try it on two peals with singles

The [row checker](../../python/singles_check.py) uses the public rows from Complib,
checks every change, every part end and every row, then does the sum
twice on one part. One calculation takes every six from an even entry.
The other takes it as rung. The first column of numbers counts all
the sixes of a part, including those at which no call is made.

| Nigel J Newton's Erin Triples | Sixes | Singles | Odd starts | Sum from even entries | Sum as rung |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Op. 13 in five parts](https://complib.org/composition/23770) | 168 | 36 | 80 | 0 | 1 |
| [Op. 7 in seven parts](https://complib.org/composition/23769) | 120 | 18 | 79 | 0 | 1 |

For instance, in the five-part, taking the even entries would give
24 zero steps and 36 steps of each other size. In the actual calling
the frequencies of steps 0 to 4 are 24, 37, 37, 35, 35. The sum
is $37+2(37)+3(35)+4(35)=356$, one step past a multiple of five.
The check starts the first six just after the first six-end change
from rounds, with the last six running back to that point.

## A part that comes round

Here the average **ought** to return to its original value. That
removes the contradiction. There are two further questions.

**Can we begin with five 1,008s or seven 720s which are copies under
one cyclic relabelling and cover the extent?** Imagine laying the
copies on top of one another. The result is one circuit visiting every
family of sixes once. The search of
[Haythorpe and Johnson, pp. 8–11](https://arxiv.org/pdf/1702.02623#page=8)
allows a part to finish at its own start. Their Table 1 reports no
circuit for Erin5 or Erin7. They did find four for Sted5. See also
[Andrew Johnson's explanation](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2017-October/026685.html).

**What if we allow more than one circuit in the reduced plan, then
join by Q-sets?** Fix only the starts, allowing the calls to break
the symmetry. The [direct enumeration](../../cpp/start_symmetry.cpp) and
[block checker](../../python/round_parts.py) give the following counts for a
specified permutation of the bells. No catalogue of possible peals
is assumed.

| Part end | Sets of starts | Block parity | Separate plain courses forced |
| --- | ---: | :---: | ---: |
| Five-cycle | 792 | Even | 0 |
| Five-cycle | 1 | Even | 60 |
| Seven-cycle | 32 | Even | 0 |
| Seven-cycle | 2 | Even | 24 |
| Seven-cycle | 2 | Odd | 3 |

At any joint try the matchings of the selected starts to their
successors. There is just one unless all three are present. Then
we have all plains or all bobs. Changing between them cycles three
destinations, equivalent to two swaps. Each swap joins two circuits
or splits one in two. The parity of the number of circuits survives
every Q-set switch, even if the switches are made in just one part.

The only odd cases each have three plain courses all of whose links
are compulsory. Each is a closed circuit of 42 changes. Thus none
of these plans can become a single peal. This reasoning applies to
joins that preserve the chosen starts. **The unrestricted question
remains open.**

## Check the calculations

Python 3.10 or later and C++20 suffice. Keep assertions on. Only the
first command downloads anything. The search for five parts takes
longer than the one for seven.

~~~sh
python3 -B python/singles_check.py
python3 -B python/check_parts.py
g++ -std=c++20 -O3 -march=native -DERIN_PROBES=24 cpp/start_symmetry.cpp -o /tmp/erin-starts
python3 -B python/round_parts.py /tmp/erin-starts
~~~

For offline use, save the public rows for
[23770](https://api.complib.org/composition/23770/rows) and
[23769](https://api.complib.org/composition/23769/rows) in a directory,
as `23770.json` and `23769.json`, and use `singles_check.py --rows DIR`.
The [Lean proof and its scope](../../lean/README.md) are separate from
the numerical experiments and the search for round blocks. This
independent formalisation covers two, five and seven repeats, every
multiple of those numbers and the example with a single. The
three-part exclusion remains a separate computational result.
