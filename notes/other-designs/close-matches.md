# How many changes of names almost preserve a 5,002?

A single round 5,002 which has **six or more** close matches
other than the identity has Richard Weeks's design in one direction
or the other. Consequently **any other single-block design can have
at most five**. This is an exhaustive result under a symmetry
condition. The unrestricted question stays open.

Two cases need only **one** comparison. If either a seven-cycle
or a [five-cycle](../starts/five-cycle.md) of the bells changes at most
twelve marks, that forces Weeks's design or its reverse for a
single round 5,002.

Count the first four bells just before each decision and mark an
order if its count is odd. Use the usual start at rounds and finish
with `3.1.3`. A close match means that a permutation of the names
changes at most twelve of the 840 marks. An odd permutation must
be accompanied by reading backwards, transforming `abcd` to `badc`
before renaming. Compare the marks directly, without renaming
the new start to rounds.

Richard Weeks's design, which includes all our 393s, has nineteen
such matches. The next nearest image changes at least 210 marks.
[The twelve-mark test](near-actions.md) gives the actual six pairs
of discrepancies for one exchange of names and a hand proof that
no exact match is possible.

## Counting which marks could move

The three sheets in that proof give 770 equations, 280 for each
of the first two sheets and 210 on the last sheet. Work modulo two.
Write $v$ for the marks, $L$ for the operation of toggling the
boxes and $b$ for the required pattern on the sheets. The equation
$Lv=b$ is necessary for the given list of omissions. Under a change
of names $g$, write $b_g$ for the transformed sheet pattern. Then
the set $d_g$ of changed marks must satisfy

$$
 d_g=v+gv,\qquad Ld_g=b+b_g.
$$

On every cycle of orders under $g$, an even number of the marks
must change. As one goes round that cycle one must return to the
starting state.

Group the [192 lists](near-extent.md#5002) by the twelve even
permutations fixing the first three bells and allow the short start
to move on its front triple. For each of the sixteen representatives
and each nonidentity $g$, enumerate the supports of up to twelve
changed marks. Pick a box still to change and try each of the marks
that could change it. In each subsequent branch exclude the earlier
choices for this box to avoid repeats. A mark touches one box on
each of the first two sheets and two on the third. The numbers of
outstanding boxes therefore give lower bounds on the number of
changes still needed.

There is no nonempty support of size at most twelve with $Ld=0$.
To check this, rename one member to the first order by an even
permutation and try all ways of supplying up to eleven more.
In particular, reaching the required sheet pattern leaves no
untried nonempty addition of this size. The full search for
$b+b_g$ gives **at most one** possibility per list and permutation,
after checking the cycles.

| Changed marks | 4 | 6 | 8 | 10 | 12 |
| --- | ---: | ---: | ---: | ---: | ---: |
| List and permutation pairs | 8 | 60 | 60 | 256 | 9,838 |

## Why a group appears

With either of the two lists equivalent to Weeks's up to reversal
and renaming, the answer for every $g$ is $J+gJ$. Here $J$
is the six corrections, in the labelling used for Weeks,

~~~text
3152   3127   5341   1734   7415   4573
~~~

Indeed these six toggles give the sheet totals for a full cover.
Consequently the actual close matches, including the identity, are
**exactly the symmetries of $v+J$**. This argument requires no
assumption that adding the six tallies produces a ringable full cover.
[Examples A and B](../5002/other-designs.md) show why that matters.

For the other seven pairs of lists the numbers of candidate matches
including the identity are 1, 3, 3, 6, 8, 10 and 48. Only the last
three can reach seven. For the lists
`1324 2546 3624 5247 6754 7124` and
`1324 2547 3724 5246 6124 7654` the 48 and the 10 form groups.
Directly testing all products gives $d_{gh}=d_g+g d_h$. Thus the
actual matches form a subgroup here too. If $g,h$ are actual
matches, the discrepancy for $gh$ is just the one on the short list.
For the eight candidates with `1324 2547 3124 5246 6724 7654`,
we test each possible selection of six of the seven nonidentity
permutations.

A seven-cycle occurs among the candidates only at the Weeks lists.
There the group property means that its powers give seven matches
including the identity. This proves the reduction to the general test.

## Testing the candidates

For the Weeks lists take, up to conjugacy, each subgroup minimal
under inclusion among subgroups of order at least seven.
Try every conjugate. In the 48- and 10-element cases enumerate the
minimal subgroups directly within those groups. For each subgroup impose
$Lv=b$ and $v+gv=d_g$ on its generators. Over the two-element
field this is ordinary elimination with an optional constant term.
The 48-element case has no consistent system at this threshold.
The 10-element case gives one system with 31 free bits.
For the 8-element list each of the seven direct selections leaves
three free bits.

At each solution of the binary equations, try the actual integer
counts. A cyclic triple of front bells has twelve possible suffixes,
one for each directed edge on its four remaining bells. At an ordinary
suffix choose one of the three rotations. Record its contributions
at both ends and retain just the choices consistent with the marks.
Delete the omitted suffixes. At the short start record the entry
and departure separately. All eleven possible short starts on
the Weeks list are covered.

At each joint impose equality of the counts from the two ends.
If both are one, exclude the forbidden pairing. These rules are
sufficient for one or more blocks. Propagate forced choices, then
branch whenever necessary. A fast preliminary test can forget some
cubes and all constraints touching them. Only a contradiction then
rules out the case. After one success, exclude that whole integer
count vector and test again. In this run there was never a second
answer at the same marks, missing list and short start.

| Required matches including identity | Systems tested at fixed groups | Binary solutions tried | Successful placements | Different tables in one direction |
| ---: | ---: | ---: | ---: | ---: |
| 13 | 2,816 | 2,369,280,240 | 87 | 53 |
| 12 | 2,998 | 29,337,354,240 | 113 | 64 |
| 9 | 2,719 | 308,982,431,744 | 113 | 64 |
| 7 | 3,866 | 45,758,130,028,600 | 262 | 64 |

Only subgroups minimal at the stated threshold are tested, so the
number of systems can go down when a threshold is relaxed. A table
can satisfy the condition for more than one group. The 64
tables give 128 with reversals. They all occur in the sample of
160. The [earlier block test](near-mixtures.md#from-counts-to-blocks)
and the [two new minima](../5002/other-designs.md#why-32-and-30-are-exact)
leave only Weeks's design in the chosen direction. The test never
specified the ordinary starts or calls of any of these examples.

## Sharing a failed test among several placements

The larger runs use a shortcut. Relabel the subgroup to one example
of its type. At a proposed corrected pattern $v+J$ the six additions
would supply six entries and six departures. Beyond the front triple
`123` the two lists of added starts agree. Put those added starts back.
At the joints away from that triple the counts now agree at both ends.
Every previous permitted pairing still works. A newly added pairing
causes no problem at a joint of size two or three. If there is just
one entry and one departure, the sole possible forbidden new pairing
away from `123` is `7415326` to `1734265`.

So drop one front triple and allow one exception to the forbidden
pairs. Any actual answer must pass. Trying this for several different
positions of these exceptions is often cheap. If a check fails, trace
back the exclusions that caused the failure. Keep every triple and
every forbidden pair used. If there were two branches, combine the
records for both. The proof still works if we drop a triple outside
the record and allow an exceptional pairing outside it. Because the
corrected marks are invariant under the subgroup, just one such
placement within its orbit suffices. A search stopped early counts
as inconclusive and never rules anything out.

Changes of name normalizing the subgroup permute the binary fields.
We need the preliminary test at just one representative of each such
orbit. For the surviving cases we undo the change of names and use
the exact test with the omissions in their actual places. One class
was run both ways. The direct and shared tests each covered
2,013,265,920 fields and neither found an answer there.

## Checking the calculation

The small search and the comparison with the known sample use
the standard library of Python. The unrestricted choice of starts
at each proposed table is tested in C++20 with assertions enabled.
The larger run can take many hours. The driver accepts `--workers`
or `--slice i n` for a partition into $n$ runs numbered from zero.

~~~sh
python3 -B python/near_actions.py small
python3 -B python/near_actions.py --cut 13 make inputs13
g++ -O3 -std=c++20 -march=native cpp/near_actions.cpp -o direct
python3 -B python/run_actions.py ./direct inputs13 out13
python3 -B python/near_actions.py --cut 13 audit inputs13 out13/*.log
python3 -B python/near_actions.py --cut 12 make inputs12
python3 -B python/run_paired.py inputs12 inputs13 reused12.log {40..47} --reuse out13/*.log
python3 -B python/paired_actions.py inputs12 pairs12 {48..61}
g++ -O3 -std=c++20 -march=native cpp/paired_actions.cpp -o pairs
python3 -B python/run_paired.py inputs12 pairs12 out12 {48..61} --solver ./pairs
python3 -B python/run_paired.py inputs12 pairs12 out12 {48..61} --merge fresh12.log
python3 -B python/near_actions.py --cut 12 audit inputs12 reused12.log fresh12.log
~~~

To reproduce the test at seven directly with no earlier runs,
use Bash's range notation below. Classes 49 through 73 give
the 3,858 systems on the Weeks list, class 110 the remaining group,
and the seven direct tests have tag 108. They can be run separately.
The use of a million-field interval in the seven-cycle test changes
only how its work is divided into pieces.

~~~sh
python3 -B python/near_actions.py --cut 7 make inputs7
python3 -B python/paired_actions.py inputs7 pairs7 {49..73} 110
python3 -B python/run_paired.py inputs7 pairs7 out7 {49..72} 110 --solver ./pairs
python3 -B python/run_paired.py inputs7 pairs7 out7 73 --limit 20 --solver ./pairs
python3 -B python/run_paired.py inputs7 pairs7 out7 {49..72} 110 --merge first7.log
python3 -B python/run_paired.py inputs7 pairs7 out7 73 --limit 20 --merge last7.log
python3 -B python/run_actions.py ./direct inputs7 eight7 --first 108 --last 108
python3 -B python/near_actions.py --cut 7 audit inputs7 first7.log last7.log eight7/*.log
~~~

We reused the identical binary systems already covered at the
higher thresholds. The seven-cycle part alone checked
$120\times2^{33}$ placements, finding fifteen hits. The audit
checks identity of the inputs for reused runs and checks every
positive answer. These are finite computer searches, with no
independent formal certificate of every failed branch.

[Generation and audit](../../python/near_actions.py) · [Local search](../../cpp/near_actions.cpp) ·
[Batch driver](../../python/run_actions.py). The audit regenerates every system,
reconstructs the starts for every successful case, checks the rows
and compares the result with the qualifying examples in the sample.
