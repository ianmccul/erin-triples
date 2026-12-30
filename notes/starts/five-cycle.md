# Five bells going round and two standing still

In a complete cover of Erin Triples with plains and bobs only,
count the ordered front four at every six start. Mark an order if
it occurs an odd number of times. A change of names could preserve
those marks even if it exchanged an empty entry with a double one,
or a single entry with a triple one.

**If a five-cycle preserves the marks, it preserves all the counts.**
For a specified five-cycle just **16** labelled tables of counts can
occur. Every one requires an even number of round blocks. So the
marks of a peal cannot have this symmetry, even with no symmetry
assumed in the sixes or the calling.

There is a related test for **5,002**. Start with a calling position at
rounds and finish with `3.1.3`. Use the front four just before each
calling position. If a five-cycle changes **at most twelve marks**, a true
single round block has Weeks's counts and omissions, in one direction
or the other. No assumption is made about a list of known designs.

These are exhaustive computational results. The two searches use
the same reduction, by looking at each of the two fixed bells in turn.
[The order-six calculation](orbit-sections.md) completes the bound
of four symmetries for the marks of any bobs-only peal.

## Looking at one fixed bell

Use the cycle $(34567)$. There are 70 [front cubes](joint-parity.md#testing-a-complete-vector-of-parities).
A cube specifies three bells at the front in a cyclic order. For
example `123` includes `231` and `312`, but not `132`. Each cube has
twelve possible back fours. For each back four we must select one
of the three starting rows. The 24 counts at the two ends of the
cube are supplied by these twelve choices.

The [linear equations on marks](parity-symmetry.md#testing-symmetry-of-the-840-bits)
leave 47 independent bits when the given five-cycle fixes the marks.
There would be $2^{47}$ assignments to try. Instead keep only the
cubes with 1 at the front, in any of the three places.

| Cubes retained | Cubes | Independent bits visible | Bits still free |
|---|---:|---:|---:|
| Containing 1 | 30 | 30 | 17 |
| Containing 2 | 30 | 30 | 17 |
| Containing 1 or 2 | 50 | 43 | 4 |

These ranks are obtained by restricting a basis to the indicated
cubes and eliminating modulo two. The fact that there are 30 cubes
and 30 bits in the first line is a coincidence.

For each of the $2^{30}$ assignments, list the possible choices on
each retained cube. When a joint connects two of those cubes, its
counts from opposite ends must agree. If they are both one, the
pairing must be legal. Drop all tests involving an outside cube.
A failure even with this freedom excludes all $2^{17}$ completions.

## Why the same test works for 5,002

The [twelve-mark calculation](../other-designs/close-matches.md#counting-which-marks-could-move)
leaves only the following two lists of omitted back fours for a close
five-cycle, up to the allowed renamings and reversal. The labels
are read from even rows immediately before the calls.

| List | Back fours omitted | Candidate five-cycles |
|---|---|---:|
| W | `1726 2467 3126 4265 5326 7546` | 504 |
| M | `1324 2547 3724 5246 6124 7654` | 4 |

For W the twelve discrepancies or fewer are exactly those caused by
moving the six [corrections](../other-designs/close-matches.md#why-a-group-appears).
Toggle these six marks. The corrected marks satisfy the full linear
equations and have the symmetry. We need only a **necessary** test on
the corrected marks. They need not come from a full cover.

As [checked here](../../python/paired_actions.py), away from one cube we can put
back the starts on the six missing back fours. The only new singleton
pairing away from that cube which could be forbidden goes from
`7415326` to `1734265`. Omit the damaged cube and relax the test on
that link, carrying both exceptions along when we change names.

For M the four cycles are the nonidentity powers of $(13756)$, fixing
2 and 4. Toggle `3127`, `3162` and `3167`. The corrected marks now
have the symmetry. They need not satisfy all the full equations.
Relabel so that 4 and 2 play the roles of 1 and 2. The following two
facts are verified by `exceptional` in [five_join.py](../../python/five_join.py).

* The corrected assignments form a translate of the same
  47-dimensional space. We can choose the translation vector to
  vanish on all 50 cubes containing either fixed bell. This is
  checked by elimination. The vector has weight 25 outside them.
* In the original names, on the cubes containing 4 or 2, only the
  cube `123` can be affected by the omissions, the short group or
  the three toggles. No other cube there needs an exception.

Thus both lists are covered by the following relaxed test. Drop one
of the 30 cubes containing the chosen bell. For that choice, allow
**all** 24 possible exceptional links simultaneously. If the actual
damaged cube is outside the 30 we can drop an extra one. The program
checks that every placement of the exceptions is covered. There are
six orbits of five choices for the dropped cube. For a complete
cover this test merely drops some unnecessary constraints.

On the remaining joints propagate forced counts and forbidden
singletons. Branch on small or large counts when necessary, meaning
whether the count is 0 or 1 as opposed to 2 or 3. Leave any residual
choice between singleton pairings for later. Reaching the limit of
4,096 search nodes for a trial also counts as passing it. Only a
contradiction eliminates a trial.

## Putting the two fixed bells together

There are four actions on the first set of 30 bits coming from
permutations fixing 1 and 2 separately and normalizing the cyclic
group, modulo the cycle itself. As throughout, odd changes of name
include reading backwards. Try one representative under those four
actions. Exchanging 1 and 2 with reversal gives the other set of
30 bits, so we can use the very same list of survivors.

| Step | Number |
|---|---:|
| Assignments on one section | 1,073,741,824 |
| Representatives tested | 268,451,968 |
| Representatives passing the relaxed test | 52,917 |
| Passing assignments after restoring the four actions | 210,763 |
| Compatible ordered pairs, one for each fixed bell | 2,516,385 |
| Assignments on all 70 cubes still to test | 40,262,160 |

Given one assignment, the 17 invisible bits can vary. Their effect
on the other section has rank 13. Two passing assignments are
compatible exactly when their difference, after exchanging 1 and 2
on a lift of the first, lies in this 13-dimensional image. This
can be checked by grouping equal remainders after elimination.
Each compatible pair therefore has $2^{17-13}=16$ completions.

## The final test

Restore the actual integer counts, starts and matching conditions on
all 70 cubes. For 5,002 put back the actual omissions and short group.
The earlier relaxation plays no part in accepting a solution. Whenever
a solution is found, exclude its **whole integer table** and try again.
This leaves no second table at the same marks and short site.

* **Complete cover.** The eight actions, now including exchange of
  the two fixed bells, leave 5,127,188 representatives. Nine survive.
  Their images give the same 16 labelled tables as the independent
  [calculation with integer symmetry](count-sections.md#what-the-16-answers-permit).
  The latter also checks every choice of starts at those tables.
* **W.** The 504 cycles generate 126 groups. Use the [shared
  failure test](../other-designs/close-matches.md#sharing-a-failed-test-among-several-placements)
  first on 50 cubes and then on all 70. There are 129,529 exact
  trials left. They give twenty successes counting the choice of
  group, or fifteen distinct tables in this direction. Only Weeks's
  table admits a [single round block](../other-designs/near-mixtures.md#from-counts-to-blocks).
* **M.** Try **all** 40,262,160 completions with the translated
  assignments and the original constraints for M. None works.

## Reproduction

Use [the pinned catalogue](../../README.md#reproduction) as `"$data"`,
Python 3.10 or later and a C++20 compiler supporting `__uint128_t`.
Keep assertions on. Use empty output directories for fresh searches.

~~~sh
python3 -B python/near_actions.py make input5 --w-classes 82
python3 -B python/paired_actions.py input5 matrices5 82 --one-bell
python3 -B python/five_join.py prepare input5 matrices5
g++ -O3 -std=c++20 -march=native cpp/five_sections.cpp -o project5
g++ -O3 -std=c++20 -march=native cpp/five_join.cpp -o join5
~~~

The first stage is the largest search. To run it in full use

~~~sh
python3 -B python/run_five.py matrices5/82.dat ranges5 --solver ./project5
python3 -B python/run_five.py matrices5/82.dat ranges5 --merge keep5
~~~

To start at the end of that stage instead, decompress
[the 52,917 passing representatives](../../data/five-cycle.xz) with
`xz -dc data/five-cycle.xz >keep5`. Both ways give SHA-256
`becd1ff1ed27569eabbb61ce00c74d41cb632e0630f0299135445202e2b8746f`
for `keep5`. A saved list permits checking what follows from it.
To check completeness of the list, repeat the first stage.

~~~sh
python3 -B python/five_join.py count keep5
python3 -B python/five_join.py run keep5 matrices5 out5 --full --solver ./join5
python3 -B python/five_join.py merge keep5 short5.log out5/*.done --data "$data"
python3 -B python/near_actions.py audit input5 short5.log --w-classes 82
~~~

Both searches accept `--workers n` or `--slice i n`, numbering
slices from zero. For a quick positive control, replace `keep5`
with the file produced by `python3 -B python/five_join.py control sample5 --data "$data"`
and use another output directory. Those ten representatives suffice
to recover all the successful examples. A run with the control file
only checks the examples.
