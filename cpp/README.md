# C++ search programs

[Erin Triples](../README.md) · [Python checks](../python/README.md) · [Lean proofs](../lean/README.md)

Each search has its own entry point. Use C++20, keep assertions enabled
and run the commands from the repository root. The Python programs
usually prepare the input and check the result. For example, to repeat
the [count on the table of the 392](../two-singles.md), run

~~~sh
work=$(mktemp -d)
g++ -O3 -std=c++20 cpp/count_peals.cpp -o "$work/peals"
python3 -B python/count_peals.py --solver "$work/peals"
~~~

Other starting points are [the two-block enumeration](../notes/overview/two-blocks.md),
[the 5,002 count](../notes/overview/weeks-5002.md#reproduce)
and [the tests on six starts](../notes/starts/README.md).
The larger searches have separate run and audit steps. No single
build of every source file is required.

[Rules using two places](../notes/pentagon/position-rules.md#repeat-the-calculation)
uses [position_rules.cpp](position_rules.cpp) to list the choices left
after forced turns and [start_symmetry.cpp](start_symmetry.cpp) to
check the remaining sixes.

[Name two bells and see where they are](../notes/pentagon/repeat-starts.md#reproduction)
uses [repeat_starts.cpp](repeat_starts.cpp), including the same solver
with its main program switched off.

[Two thirties for a marked bell](../notes/pentagon/two-thirties.md#repeat-the-checks)
uses [solve_lrat.cpp](solve_lrat.cpp) with the CaDiCaL library to
generate proofs. [check_lrat.cpp](check_lrat.cpp) reads a proof
as it is produced and checks it independently. Build instructions
are in the [download](../downloads/two-thirties.zip).
