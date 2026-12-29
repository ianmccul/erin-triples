# A quadratic rule using only singleton-plain names

Let $E$ be the set of four-letter names of [singleton plains](singleton-plains.md).
For every cover with any of the [known lists](singleton-sets.md), the
following rule gives the parity of the number of round blocks. By the
recovery theorem that statement allows any cover realizing such a list.
The rule is unproved on other lists.

Take these 15 names.

~~~text
1235 1245 2315 2341 2351 2354 2356 2357
2435 2457 2536 3456 3574 3576 4357
~~~

Pair each with 1234. Form all images of these **unordered** pairs by
the following two operations.

* Apply the same even relabelling of the bells to both names.
* Read each name $abcd$ as $badc$ and then interchange labels 1 and 2.
  This implements reading the blocks backwards.

Take the union as a set, removing duplicates. It consists of 58,800
unordered pairs. **Count those pairs for which both names occur in
$E$.** The result is odd exactly when the number of blocks is odd on
the tested families.

This test needs neither a prior identification of the family nor any
of the rotations, counts or calls. Its cost is in the number of pairs.
The [heptagon calculation](../block-parity/heptagon.md) gives a much more direct
connection with the non-existence question.

## Scope and optimality

Work over $\mathbb F_2$. Require the coefficients of a polynomial in
the 840 membership bits of $E$ to be invariant under the operations
above. Squares can be folded into the linear terms. The action is
transitive on names and has 100 orbits on unordered pairs of distinct
names. This leaves 102 coefficients including a constant and one
coefficient for $|E|\bmod2$.

The formula above is the **unique** such formula using the fewest
pair orbits on the known lists. There are 15, even if both the constant
and the linear term are free. Neither is needed by the minimum.
Requiring invariance under odd relabellings *without* reversal as well
makes this system inconsistent.

Here optimality concerns the number of orbits of pairs. It does not
concern the total number of individual pairs, or rules with coefficients
which depend on a known family.

## Verification

Normalize a pair by sending either of its two names to 1234. There
are six allowed transformations for each choice of the first name.
The lexicographically least of the twelve resulting second names
identifies the orbit. The orbit sizes provide a check.

| Size | 420 | 840 | 1,260 | 1,680 | 2,520 | 5,040 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Orbits | 5 | 5 | 4 | 2 | 34 | 50 |

For fixed counts, use the [independent components](singleton-sets.md#computing-the-bounds)
of starting-row choices. Different components change disjoint sets of
names. Thus a list is obtained from the reference list by adding
one change vector per component modulo two.

For each count pattern impose the following linear equations on the
102 coefficients.

1. Match the reference sign.
2. For each other setting of one component, match the change of sign.
3. For every pair of changes in distinct components, match the mixed
   difference. For the pair count the mixed term is the number modulo
   two of pairs with one member in each change. The mixed term of the
   actual sign is zero on these components, checked using the quadratic
   formula in the [starting rows](../block-parity/local-sign.md#why-the-formula-is-quadratic).

These tests suffice for every combination since both functions have
degree at most two in the indicators of component settings. No
three-component difference remains. Invariance then takes care of every
labelling and both directions.

The 34 patterns give 12,120 equations of rank 78. Binary elimination
leaves 24 free coefficients. Enumerating all $2^{24}=16,777,216$
solutions by Gray code gives the unique minimum above. The existence of
many other solutions illustrates why these data alone cannot prove
which rule would work on a new family.

## Reproduce

Use [singleton_sign.py](../../python/singleton_sign.py) with the
[pinned data](../block-parity/local-sign.md#reproduce). The option `--minimum` includes
the full enumeration of solutions. Without that option the formula,
rank and additional symmetry obstruction are still checked.

~~~sh
python3 -B python/singleton_sign.py "$data" --minimum
~~~
