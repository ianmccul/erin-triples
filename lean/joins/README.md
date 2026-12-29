# When the starts repeat but the calling need not

See [the argument for ringers](../../notes/round-blocks/joining.md). An exact repeat
gives a symmetry of the starts. Requiring just that symmetry lets
the corresponding calls differ. This calculation rules out **any**
nonidentity renaming of the bells acting on the set of six starts
of a bobs-only peal of Erin Triples. [Reversal](../mirrors/README.md)
is checked separately.

Read a start immediately before the first of the five internal
changes `3.1.3.1.3`. The sixth change is a plain or a bob. A
`Trail` lists the ordered pairs consisting of a start and its
successor. The predicate `Stable g t` means that the set of sources
is invariant under the bell permutation `g`. It puts no condition
on the arrows between them.

The conclusion [no_stable_starts](NoNames.lean) is about the
ringing itself. Let `r` be any valid row and `w` any list of Erin
sixes. Suppose the list returns to `r` and visits every valid row
exactly once up to the last change. If `g` is one-to-one and
`Stable g (trail r w)` holds, every bell is fixed by `g`.

## What the proof establishes

* [JoinSign](JoinSign.lean) and [QSets](QSets.lean) show that two
  matchings with the same sources and destinations have the same
  sign. They need not cover the extent. At a full joint, changing
  all three calls cycles the destinations.
* [Collection](Collection.lean) connects the cycles of the
  permutation to an actual list of round blocks. Each block has
  more than `k` sixes. The starts are even. The condition `AllRows`
  on the concatenated list makes the blocks true and complementary.
  The sign and the length give the parity of the number of blocks.
* [PairsSign](PairsSign.lean) and [Exchange](Exchange.lean) use
  Claude's comparison of a pair of bells. They exclude a nontrivial
  involution on the starts for **any odd number of blocks**, with no
  restriction on their size. The sign argument and the involution
  proof use no native decision procedures.
* [JoinData](JoinData.lean), [JoinProof](JoinProof.lean) and
  [JoinFinish](JoinFinish.lean) handle orders five and seven. A
  surviving odd cover must contain a complete forced plain course.
  In particular there is no odd collection with every block longer
  than seven sixes in either case.
* [TripleBoard](TripleBoard.lean), [TripleProof](TripleProof.lean)
  and [TripleFinish](TripleFinish.lean) reuse the initial cases and
  the search in [the proof about exact parts](../three/README.md).
  The test at a complete assignment is different. Either five
  successive bobs are forced or a legal matching has even sign.
  The matching is checked on the actual starts. In the first case a
  30 comes round separately. Thus an odd collection in this case
  must have a block of at most five sixes.
* [NormalForms](NormalForms.lean) and [Stable](Stable.lean) take
  powers and change names to cover all the possibilities. Three
  bells cycling with four fixed already fail at a single suffix.
  [NoNames](NoNames.lean) uses the proof for an arbitrary start
  by renaming its first row to rounds.

The proof for an odd collection with all blocks longer than seven
sixes is stronger than the statement for a peal. It does not count
the number of ways of attaining minimum block counts, nor prove
the numbers in the table in [joining.md](../../notes/round-blocks/joining.md).

## Reproduction

Use the toolchain in [lean-toolchain](../lean-toolchain), Python
3.10 or later and `g++` with C++20 support. Make `lean`, `leanc`
and `leanchecker` available in the shell before changing directory.
Use a new empty build directory. These instructions were tested on
x86-64 Linux. There is no Mathlib dependency.

The shorter test of orders five and seven can be run independently.
From the project directory run

~~~sh
src="$PWD/lean/joins"
work=$(mktemp -d)
cd "$work"
python3 -Bu "$src/check.py"
~~~

For the whole forward argument start again from the project
directory. Allow tens of gigabytes for intermediate files and many
CPU hours for 6,120 proofs. Change `-j 2` to suit the machine.

~~~sh
src="$PWD/lean/joins"
work=$(mktemp -d)
cd "$work"
python3 -Bu "$src/triplet.py" run -j 2
python3 -Bu "$src/names.py"
~~~

To continue an interrupted calculation in the same directory with
unchanged sources add `--resume` to the `triplet.py` command. The
shorter check is included in `names.py`. For a partial test
`triplet.py run --roots 0` builds the theory and checks just the
first tree. A partial test does not build the final theorem.

The files of hints contain trial choices and the questions to ask
at a split. Lean verifies each claimed contradiction, tries all
three children of each split, and verifies each terminal test. The
5,040 rows, the three calls used to describe a joint (two legal
and one excluded), and the matching tests come from the ringing
definitions. A list of previous solutions is unnecessary.

## Trust and scope

The proofs reducing these questions to finite checks use the usual
Lean axioms. The finite checks use `native_decide`, which additionally
trusts the Lean compiler, the native toolchain and the execution of
the computation. The scripts replay each named module with
`leanchecker`. It rechecks proof terms and does not rerun the native
decisions. Inspect `NoNames.log` for the full axiom list. The C++
search is used only to suggest hints and is never linked into Lean.
