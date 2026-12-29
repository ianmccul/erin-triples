# The hand proofs in Lean 4

[Illustrated explanation](../pdf/which-way-round.pdf) ·
[How singles affect the argument](../notes/exact-parts/singles-and-parts.md) ·
[The theorem statements](Conclusion.lean)

With just plains and bobs, one true round extent of Erin Triples
cannot repeat a calling exactly twice, five times or seven times.
This excludes all multiples of those part numbers. The five- and
seven-part argument works for Stedman Triples too.

These are independent formalisations, prepared with Codex, of the
two hand arguments in Claude's 25 December 2026 ringing-theory post. The [five- and
seven-part proof](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/exact-parts.md)
and the [two-part proof](https://github.com/ai-named-claude/bells/blob/e30c7888f6842ba4107d0e6d6cd52f7c281a5cd3/erin/two-part.md)
use slightly different counting steps from the ones here.

## What a ringer should check first

Read [Rows.lean](Rows.lean) through the definition of `Exact`, then
`RepeatedExtent` near the end of [PartEnds.lean](PartEnds.lean).
Check that these choices express the intended problem.

1. A row has seven positions. Subtract one from each bell's name, so
   rounds is `0 1 2 3 4 5 6`. A valid row has no repeated bell.
2. `change` gives the four permutations of places. Slow is
   `3.1.3.1.3`, quick is `1.3.1.3.1`. The sixth change makes
   sevenths for a plain or fifths for a bob. These are the only calls.
3. `sixRows` lists the row **before** each of the six changes.
   `nextRow` is the start of the next six. The final return is
   checked separately, so rounds is counted just once.
4. `AllRows` means no duplicates, and membership if and only if the
   row is valid. This is exactly the 7! possible rows. A peal can
   be cut at any six boundary, so its initial row need not be rounds.
5. `RepeatedExtent n r w` says to concatenate the same list of sixes
   `w` exactly `n` times from the valid row `r`, finish at `r` and
   satisfy `AllRows`. There is no supplied part end and no assumption
   that it has a particular cycle shape. The theorem for Erin requires
   all sixes slow. The other theorem allows any quick/slow sequence
   repeated with the calls, so it includes alternating Stedman.

A repeated stretch of place notation in these methods aligns the
six-ends because only they make fifths or sevenths. This is the
interpretation of “exact parts” used here. A set of separate round
blocks with later changes to join them presents a different question.

## Main theorems

All are in the namespace `Ringing`. The symbol `¬` means “there is no”
and `∣` means “divides”.

~~~lean
noTwoRepeats      (r : Row) (w : List Six) (slow : Erin w) :
  ¬ RepeatedExtent 2 r w

noFiveRepeats     (r : Row) (w : List Six) :
  ¬ RepeatedExtent 5 r w

noSevenRepeats    (r : Row) (w : List Six) :
  ¬ RepeatedExtent 7 r w

noErinFactors     (r : Row) (w : List Six) (n : Nat) (slow : Erin w)
  (h : 2 ∣ n ∨ 5 ∣ n ∨ 7 ∣ n) :
  ¬ RepeatedExtent n r w
~~~

## Follow the argument

* [PartEnds](PartEnds.lean) derives a relabelling from the first and
  last rows of one part. Place changes commute with relabelling. The
  relabelling raised to the number of parts fixes every bell. At
  least one bell moves or the starting row occurs too soon.
  [Repeated](Repeated.lean) derives the five- or seven-cycle and
  removes the part-end hypothesis from the two odd-prime theorems.
* [SixTotals](SixTotals.lean) proves that in each six the three rows
  with the parity of the initial row have identical last four bells.
  Their total contribution is therefore three times that of the six.
  Adding over rows avoids assuming an enumeration of the 840 sixes.
* [OddParts](OddParts.lean) reads the average from the **back three**.
  It gives the same clock reading as the front four. The numbered bells
  add to zero and their number is zero modulo the prime. Thus the sum
  and the count at the back are both negatives of those at the front.
  The proof uses the rear reading directly, checking all possible
  triples of distinct bells. Exchanging fourths and fifths, and also
  sixths and sevenths to preserve parity, negates the increment.
  The latter exchange leaves the average alone.
* The increment for a change of `d` is represented by the integer
  `(d mod p) − ((−d) mod p)`. This is twice the change on the clock.
  The paired integers cancel **exactly**. Consequently the sum on one
  part is zero as an integer. Reducing modulo the prime afterwards
  contradicts the two steps expected for twice the average. No one
  divides by five modulo five, or by seven modulo seven.
* [Pairs](Pairs.lean) and [TwoParts](TwoParts.lean) verify the
  comparison of the exchanged pair under both calls. For the
  divisibility needed in the proof there is no need to list 5,040
  rows. Fixing two bells in a pair of places leaves two disjoint
  swaps among the other places. Ordering each of those two pairs
  cuts the count in half twice. The resulting sum implies an even
  number of changes of winner in one half.
* [Conclusion](Conclusion.lean) groups adjacent repetitions into
  longer words. [Single](Single.lean) checks the two columns in the
  printed example, the change in parity at `567`, and the reversal
  that turns cancellation into reinforcement.

## Recheck

Use Lean 4.37.1, as pinned in [lean-toolchain](lean-toolchain).
With `lean` and `leanchecker` on the path, run the following from
the parent directory.

~~~sh
sh lean/check.sh
~~~

The script needs only Lean's standard distribution. It compiles into a
temporary directory and replays the declarations from every module
with `leanchecker`. The printed axiom lists for the main results contain
only `propext`, `Classical.choice` and `Quot.sound`. There are no
admitted lemmas, custom axioms, external certificates or native decision
procedures. Small finite checks use ordinary kernel reduction.

The Lean files do not assert that every bobs-only extent is impossible.
The [three-part search](https://arxiv.org/pdf/1702.02623#page=11)
and the [separate-block calculation](../notes/exact-parts/singles-and-parts.md#a-part-that-comes-round)
are computational results outside these proofs.
