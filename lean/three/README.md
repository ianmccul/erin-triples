# The last possible exact repeat of Erin Triples

Read [Why three parts fail](../../pdf/three-parts.pdf) first. It gives a
three-page account for ringers, with one of the forced 216s written out.
Here are three ways to check the argument, depending on how much
computation you want to repeat.

The question concerns **one** true round block of 5,040 changes, using
only slow sixes, plains and bobs. Cut it at a six boundary. Can its list
of calls consist of the same shorter list repeated two or more times?
The question of a 5,040 with no exact repeat remains open.

## 1. Ring out the short blocks

From the top of the unpacked project, use Python 3.10 or later, with
assertions enabled. Both commands use just the standard library.

~~~sh
python3 -B lean/three/short_check.py
python3 -B lean/three/catalogue.py inputs
~~~

The first check takes seconds. It regenerates all even rows and works
out the effect of each call from the place notation. Its data file
[settings.xz](settings.xz) contains 15,228 lines of 280 digits each.
The digits 0, 1, 2 choose the even starts in increasing order for each
last four. Of three last fours related by the part end $(123)(456)$,
keep the lowest, then sort those 280 last fours in increasing order.

These are representatives after fixing six particular choices up to
symmetry. Two representatives can still be related by relabelling.
The program takes **all** images and counts distinct results. It checks
that all 90,816 sets obey the local matching rule at every joint. Then
it tests for zero gain, a forced 30 and a forced 216 in that order.

| First test that succeeds | Gain 0 | Gain 1 | Gain 2 | Total |
| --- | ---: | ---: | ---: | ---: |
| Gain vanishes | 34,140 | | | 34,140 |
| Five bobs come round | | 27,570 | 27,570 | 55,140 |
| `BBBPPPBBBPBP` repeated three times comes round | | 768 | 768 | 1,536 |

A forced 30 is five bobs from any row. To see why the other test works,
ring the twelve calls from rounds. Three repetitions first bring the
row back to rounds. Relabelling gives the same return time from every
row. The search for the word is made on the sets of three starts related
by the part end. Forced arrows at any one apply to all three. Line
8,802 gives the worked example in the note.

The second command checks the input for both longer calculations.
It reconstructs every local matching by trying the plain and bob arrows.
It checks all 280 tables, taking account of positions in the same six,
and all 729 settings of the six initial choices. The 76 representatives
cover them all. A change of numbering preserves all the arrows or
reverses all of them. The program checks this directly.

These quick checks establish what happens to the listed choices.
To establish completeness, use either calculation below.

## 2. Recover the catalogue from the rules

Use Python 3.10 or later and `g++` with C++20 support. Start in the
directory containing the folder `lean`. This is a substantial search,
taking hours. Choose the number of workers to suit the machine.

~~~sh
src="$PWD/lean/three"
work=$(mktemp -d)
cd "$work"
python3 -Bu "$src/catalogue.py" run --discard -j 2
~~~

[guide.cpp](guide.cpp) proposes a sequence of questions. A separate
program, [replay.cpp](replay.cpp), checks every answer, tries all
three branches at each split and writes out all the complete settings.
It keeps the current information at a joint as a six-digit number
in base three. Each digit means undecided, present or absent. It
builds a table of all $3^6$ such states directly from the local rules.
Every answer at a terminal node must specify one start in every six.

The final comparison sorts the 15,228 outputs and checks them byte
for byte against the decompressed catalogue. The `--discard` option
removes each newly generated file of hints as soon as it has been
checked. The answers remain in `answers/`. To continue after an
interruption, repeat the command in the same directory with `--resume`.
Use a fresh directory whenever the sources change.

## 3. Check the complete theorem in Lean

The theorem in [ThreeComplete.lean](ThreeComplete.lean) is

~~~lean
theorem Ringing.noErinParts (n : Nat) (r : Row) (w : List Six)
    (hn : 1 < n) (slow : Erin w) : ¬ RepeatedExtent n r w
~~~

The definitions are in [Rows.lean](../Rows.lean) and
[PartEnds.lean](../PartEnds.lean). The starting row is arbitrary.
`RepeatedExtent` requires all valid rows exactly once and a return
to the starting row after the last change. No part end is provided by
the user. The theorem allows every number of parts above one.

### What needs to be trusted

The [reduction](ThreeReduction.lean) is a Lean proof with two explicit
hypotheses, `TinyChecks` and `ClosedList roots`. Its axiom list contains
just `propext`, `Classical.choice` and `Quot.sound`. It includes the
earlier hand proofs and the [reduction to two moving triples](../Remaining.lean).

The complete proof discharges those hypotheses using `native_decide`.
**This adds trust in the Lean compiler, the native toolchain and the
execution of the checks.** The full list is printed in `ThreeComplete.log`.
The separate `leanchecker` runs check proof terms. They do not rerun
native computations or remove these axioms. There are no admitted
lemmas. No assertion that a C++ search was exhaustive is assumed.

The Lean proof uses neither the catalogue nor the table of counts
above. Its conclusion requires only the impossibility of one circuit.
It does not establish the exact minimum number of separate blocks.

### Commands

Use the [pinned Lean 4.37.1 release](../lean-toolchain), including
`lean`, `leanc` and `leanchecker`, together with Python and `g++`.
The build was tested on x86-64 Linux. No Mathlib or SAT solver is
required. Put all three Lean tools on `PATH` before changing directory.
The script sets `LEAN_PATH` to the build directory.

To check the theory including the small finite tests, start from the
top of the unpacked project and run

~~~sh
src="$PWD/lean/three"
work=$(mktemp -d)
cd "$work"
python3 -Bu "$src/jobs.py" build-checker
python3 -Bu "$src/jobs.py" bridge
~~~

For the full calculation, start again at the top of the unpacked
project. Use a **new, empty** directory on a disk with ample free space.
Allow tens of gigabytes, including space for the hints and for Lean's
private proof terms. The complete check takes many CPU hours.

~~~sh
src="$PWD/lean/three"
work=$(mktemp -d)
cd "$work"
python3 -Bu "$src/jobs.py" run --recheck -j 2
python3 -Bu "$src/jobs.py" stats
~~~

Use `--roots 0` on the `run` command for a smaller trial. This proves
just the first of 76 cases and stops before the final theorem.
Use `--resume` only for an unchanged calculation. For the two ways
of checking the same hints, first use the full Lean command, then
run `python3 -Bu "$src/catalogue.py" replay -j 2` in that build directory.

### How the formal proof fits together

1. [Remaining](../Remaining.lean) shows that any exact repeat would have
   three parts, with part end $(123)(456)$ after renaming bells.
   [ThreeWalk](ThreeWalk.lean), [ThreeFront](ThreeFront.lean) and
   [ThreeExtent](ThreeExtent.lean) work from the actual list of
   sixes. They prove that the starts form a circuit, that exactly
   one rotation is used at each suffix, and that each orbit of
   selected starts is represented exactly once in the first part.
2. [ThreeJoints](ThreeJoints.lean) proves the local matching rule.
   [ThreeLabels](ThreeLabels.lean) and [ThreeFits](ThreeFits.lean)
   show why a genuine extent gives a legal setting in the tables.
   [ThreeCircuit](ThreeCircuit.lean) proves the gain must be one.
   It also shows why no nonempty proper subset of the selected
   starts can be closed under all possible following steps.
3. [ThreeTests](ThreeTests.lean) states the finite checks.
   [ThreeChecked](ThreeChecked.lean) runs them. They cover row
   labels, arrow tables, the initial choices, all allowed local
   matches and the transitions used in propagation. Every possible
   initial assignment has to occur under some numbering. The last
   test on a complete setting is required to succeed in **all
   twelve** numberings. Thus the proof needs no assumption that
   reversing the arrows preserves a chosen test.
4. [ThreeSearch](ThreeSearch.lean) proves that if a model survives,
   **no string of hints can pass**. A claimed failure is tested by
   actually making that trial. A split tries all three rotations.
   [ThreeMachine](ThreeMachine.lean) checks that propagation
   preserves every real solution. At a complete setting,
   [ThreeGraph](ThreeGraph.lean) tests for zero gain or a proper
   closed set. It verifies the latter directly, whatever method was
   used to find it.
5. [ThreeClose](ThreeClose.lean) gives the rule for joining three
   proofs. The 76 trees in [plan.txt](plan.txt) specify 6,120 smaller
   theorems. Each internal node has three children, even if an
   earlier program thought some would be impossible. The script
   generates a Lean proof for every leaf and uses the joining rule
   up to each root. `AllSeeds.lean` checks the identity of the list
   of roots, then supplies every proof to
   [ThreeComplete](ThreeComplete.lean).

The script copies the earlier Lean files into the build directory
with module and visibility declarations added. It compiles the Lean
checking functions to shared libraries using `leanc`. The separately
compiled C++ program writes files of hints. Its code is never linked
into either Lean library.
