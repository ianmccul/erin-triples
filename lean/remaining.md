# Why one three-part case is enough

[The hand proofs](README.md) exclude a number of parts divisible
by two, five or seven. This [additional Lean proof](Remaining.lean)
takes the next step. The [hand proofs package](../downloads/hand-proofs.zip)
contains the original nine Lean modules distributed on 28 December.

**Imagine any exact repeat in a bobs-only extent of Erin Triples.**
Follow one bell from part end to part end. Its least return time
cannot exceed seven, and it divides the number of parts. That rules
out two, four, five, six and seven as return times. Every bell must
therefore come back in either one or three parts.

So the composition comes round after three parts at the latest.
It cannot come round early, since that would repeat the initial
row. The only possible number of parts above one is **three**.

Now suppose the part end moves just three bells. Call them 1, 2
and 3 in their travelling order. The extent has to contain the row
`1234567`. The corresponding row a part later is `2314567`.

Here is the snag. Turning the front three of any row one place
round gives another row **in the same six**. It happens twice as
we look through the three rows of the same parity. So `2314567`
must already be in the part containing `1234567`. The next part
would repeat it. This works wherever the first row falls in a
six, and we can count the first part as following the last.

That leaves two triples going round and one bell fixed. Choose the
names of the bells to put the part end in the form `(123)(456)`.
The first row may now be **any valid row**. Prescribing both this
labelling and a start from rounds would need further justification.

## The exact boundary of the proof

The last theorem in [Remaining.lean](Remaining.lean) is

~~~lean
theorem standard_case (n : Nat) (r : Row) (w : List Six) (hn : 1 < n)
    (slow : Erin w) (ex : RepeatedExtent n r w) :
    n = 3 ∧ ∃ u, Exact 3 standard3 u w
~~~

The conclusion preserves the word `w`. Only the bell names have
changed. The function `standard3` sends the seven labels to
`1,2,0,4,5,3,6` in the zero-based numbering used by the program.
The proof uses the same `AllRows`, `Erin` and `RepeatedExtent`
definitions as the two hand proofs.

The [enumeration of starts](../notes/exact-parts/start-symmetry.md#the-three-part-case)
is a separate calculation for this relabelling. It allows even starts.
For this particular permutation the two moving triples can be
interchanged by the odd permutation `(14)(25)(36)`. It commutes with
the part end, so either parity of first row is covered by the calculation.
The calculation rules out a single circuit. The formal theorem above
does not assume that calculation. [Why three parts fail](../pdf/three-parts.pdf)
describes the last test. A [further development](three/README.md)
connects this theorem to a checked search.

With Lean 4.37.1 and `leanchecker` on the path, run the following
from the top of the project.

~~~sh
sh lean/check-remaining.sh
~~~

This compiles and replays the nine modules in the original package and
the new one. The [original check log](../data/which-way-round-checks.txt)
identifies the distributed version by its checksum.
