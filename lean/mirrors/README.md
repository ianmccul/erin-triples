# Reversing the starts

[NoMirrors.lean](NoMirrors.lean) rules out a symmetry of the starts
of a bobs-only 5,040 even when we read it backwards. The result allows
the calls at corresponding points to differ. It accompanies the
[forward result](../joins/README.md) and the
[explanation for ringers](../../notes/round-blocks/joining.md#if-we-read-the-ringing-backwards).

The five internal changes of an ordinary six send $abcdefg$ to
$acbedgf$. Thus a reversal followed by a change of bell names $g$
acts on the set of starts by
$R(abcdefg)=g(acbedgf)$. The theorem
`Ringing.Mirror.no_reflected_starts` has the following assumptions.

* The given row is valid and the list consists of Erin sixes.
* The ringing returns to that row and visits every row exactly once
  before its last change.
* The renaming is one-to-one.

It concludes that the set of starts is **not** invariant under $R$.
The first row need not be rounds.

## The proof

1. [ReflectionTypes](ReflectionTypes.lean) and
   [ReflectionChecked](ReflectionChecked.lean) reduce the renamings
   to two cases. With the six starts even a reversing name must be
   odd. Take a power of order two. A forward involution is dealt
   with by the [comparison argument](../joins/Exchange.lean). For
   the remaining possibilities we need one or three interchanges.
2. [Mirrored](Mirrored.lean), [Reversed](Reversed.lean) and
   [Axes](Axes.lean) prove the sign argument. If no fixed joint
   is used, take a matching on one joint from each reflected pair
   and copy it backwards to the partner. With either zero or 24
   fixed starts the resulting matching has even sign. All matchings
   on those starts have the same sign by [QSets](../joins/QSets.lean).
   One interchange has no fixed joint.
3. For $(23)(45)(67)$ the fixed joints need testing. There are
   432 orbits of classes of six rows. Choose one of three starts on
   each. The 24 starts fixed by reflection are forced. There are
   432 orbits of joints as well. Keep a local choice whenever there
   can be a legal matching. [WideData](WideData.lean),
   [WideChecked](WideChecked.lean) and [WideFits](WideFits.lean) show
   that the tables include the choice made by every proposed example.
   At a complete assignment either no fixed joint is used or the
   checker must verify an even matching of the actual starts.
4. Choose starts on twelve of the suffix orbits. There are
   $3^{12}=531,441$ such assignments. The 24 even renamings commuting
   with the reflection reduce them to 22,329 representatives.
   [WideCoverage](WideCoverage.lean) and [WideCertified](WideCertified.lean)
   check each of the 531,441 addresses, the renaming and its effect.
   An incorrect reduction could not prove the result.
5. The three-way search from [the three-part proof](../three/README.md)
   is instantiated with the new sizes and closing test. Every hint
   from C++ is checked in Lean. The 22,329 representatives are proved
   in 698 batches. `WideSeeds` combines their statements and
   `NoMirrors` deduces the result for the ringing.

The argument excludes any **odd** number of complementary round
blocks with reflected starts in the even convention. There is no
minimum block length here. The sharper result of
[at least twenty blocks for the triple interchange](../../notes/round-blocks/mirror-blocks.md)
is a separate calculation.

## Reproduction

Use the same Lean toolchain as the other proofs, Python 3.10 or
later and a C++20 compiler on Linux. Ensure `lean`, `leanc`,
`leanchecker` and `g++` are on the path and keep assertions enabled.
Start from the project root. In an extracted copy use the directory
containing `lean`. Use a separate empty build directory. A full run
keeps several gigabytes of hints as well as the compiled proof files.

~~~sh
src="$PWD/lean/mirrors"
work=$(mktemp -d)
cd "$work"
python3 -Bu "$src/work.py" run -j 2
~~~

For a shorter test include `--groups 0` to check just the first
batch and the supporting results. The last two modules are then
omitted. To continue a partial run with the same sources and toolchain
use `run --resume -j 2`. A full run checks each named module with
`leanchecker` and writes the full axiom list to `NoMirrors.log`.
An additional replay of the final theorem and its dependencies can
be made in the build directory with the following command.

~~~sh
LEAN_PATH="$PWD" LEAN_NUM_THREADS=1 leanchecker -v --fresh NoMirrors
~~~

Like the other finite proofs this uses `native_decide`, so the
trusted base includes compilation and execution of the Lean decision
procedures. The final axiom list has the three ordinary Lean axioms
and 715 native computation axioms, 698 of them for the search
batches. Replaying the proof terms does not rerun the native computations.
The C++ guide is never linked into the Lean checker.

## Counting instead of testing parity

[recount.cpp](recount.cpp) uses a separate implementation of the
propagation rules. It reads the proposed splits, follows every branch
and counts the complete assignments. Its Python driver supplies the
multiplicities of the initial choices. To reuse the hints, in the
full build directory run

~~~sh
python3 -Bu "$src/recount.py" build
python3 -Bu "$src/recount.py" replay -j 2
python3 -Bu "$src/recount.py" totals
~~~

For the count alone without Lean, use `python3 -Bu "$src/recount.py"
run -j 2 --discard` in a fresh empty directory. The last flag discards
new hints after use. There are 1,048,705 solutions before the initial
multiplicities are applied. In the labelled count there are
1,048,704 with no fixed joint in use and six with 24 fixed arrows,
giving **1,048,710** sets of starts. These totals are an independent
check on the finite search. The Lean theorem does not take the
counts as assumptions.
