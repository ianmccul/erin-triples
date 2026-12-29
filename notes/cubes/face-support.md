# How many front cubes must have a nonzero face sum?

An odd cover needs **at least fourteen** of the 70 front cubes to have
a nonzero [face sum](face-parity.md#the-square-faces). This is a
necessary condition for a peal. More generally, if fewer than fourteen
cubes have nonzero face sums, the integer joint counts must be of
kind 4, up to relabelling and reversal. These are exhaustive finite
calculations. There is no hypothesis of symmetry or proximity to a
known pattern.

Each front cube is indexed by a cyclic order of three bells. Fixing
one of the twelve sixes at that cube amounts to choosing a nonzero
binary colour with two bits on the corresponding edge. At a corner
take the sum of the three incident colours. Add the four corner sums
on a square face. Opposite faces give the same answer, leaving three
two-bit answers per cube. Call the cube active if at least one of
those six bits is nonzero.

## Two separate calculations

First allow formal binary joint parities. Subtract one at every joint
to make the [equations](face-rank.md) homogeneous. This does not
change the face sums. The map from the 231 free bits to the 420 face
bits has rank 204. A basis for the orthogonal complement of the image
gives a parity check with 216 rows. A vector of 420 bits is a possible
system of face sums at this stage exactly when it is in the kernel of
that check.

For a proposed support of $j$ active cubes, keep the $6j$ corresponding
columns. Every dependency among these columns gives a system of face
sums supported there. Test all combinations of a basis of dependencies,
discarding those that vanish on any of the $j$ cubes.

| Active cubes | Orbits of supports tested | Orbits of nonzero systems | Labelled nonzero systems |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 0 |
| 2 | 5 | 0 | 0 |
| 3 | 24 | 0 | 0 |
| 4 | 240 | 0 | 0 |
| 5 | 2,564 | 0 | 0 |
| 6 | 26,613 | 1 | 105 |
| 7 | 239,501 | 0 | 0 |
| 8 | 1,878,221 | 2 | 420 |
| 9 | 12,916,231 | 0 | 0 |
| 10 | 78,745,809 | 8 | 4,221 |
| 11 | 429,412,342 | 0 | 0 |
| 12 | 2,111,078,900 | 42 | 56,035 |
| 13 | 9,418,215,039 | 5 | 12,600 |

Second, for each of the 58 resulting orbits, solve the linear
equations for one vector of joint parities giving those face sums.
Adding the [27-dimensional kernel](face-rank.md#exactly-27-dimensions-with-zero-face-sums)
gives the full list. Test each orbit under the stabilizer of the
specified face sums. The [integer search](../starts/joint-parity.md#testing-a-complete-vector-of-parities)
allows all integer counts having the indicated parities and checks
every singleton constraint. No candidate gives a cover.

| Quantity | Total for the 58 tests |
| --- | ---: |
| Joint parity vectors before the stabilizer reduction | 7,784,628,224 |
| Orbits tested | 1,955,387,980 |
| Nodes in the integer search | 20,668,627,090 |

Restoring all labels, the 58 tests exclude $73{,}381\cdot 2^{27}$
or **9,849,031,098,368** joint parity vectors. They require no example
data. The [zero case](face-parity.md#when-the-face-sums-vanish) uses a
known solution to identify the only surviving count pattern and a
[fixed-count proof](../block-parity/paired-certificate.md) that it gives even parity.

## How the orbits are checked

Use all even relabellings and all odd relabellings with reversal.
Number the 70 cubes lexicographically by their least rotations.
The action on these numbers is transitive. The support test keeps
the lexicographically least increasing tuple in each orbit.

* A prefix of a least tuple must itself be least. A smaller image
  of the prefix, after adjoining the other images and sorting, would
  give a smaller tuple. Thus we can extend least tuples one element
  at a time, starting at zero.
* For each ordered pair of distinct points precompute the least
  possible image of the second when the first goes to zero. Store
  the permutations attaining that minimum. A candidate with second
  element $a$ fails if any pair gives a smaller minimum. This can
  now happen only for a pair involving the new point.
* To improve on the remaining tuples a permutation must tie on
  both of the first two points. Test every such permutation using
  the stored lists. Count the ties on the entire tuple to get the
  stabilizer order $h$. At each size the sum of $5040/h$ is checked
  against $\binom{70}{j}$.

The column basis is updated as cubes are added. Each pivot records
which original columns produced it. A new column reducing to zero
therefore supplies a dependency with its own new final index. These
dependencies are independent and span the nullspace.

Several systems on a single support can still be equivalent.
[face_support.py](../../python/face_support.py) identifies them by acting on the
joint parity vectors modulo the face kernel. It checks every group
image, verifies that the stabilizer of a system is no larger than its
support stabilizer and retains one representative for the integer test.

## Reproduction

Use Python 3.10 or later and C++20 with assertions enabled. The first
Python command takes just a small part of the support calculation.
The second runs the full test. The job count applies to the support
enumeration. To divide the integer search use `--cases` with a subset
of the numbers 101 to 158.

~~~sh
g++ -std=c++20 -O3 -march=native cpp/face_support.cpp -o /tmp/erin-support
g++ -std=c++20 -O3 -march=native cpp/parity_search.cpp -o /tmp/erin-faces
python3 -B python/face_support.py /tmp/erin-support --limit 8
python3 -B python/face_support.py /tmp/erin-support --limit 13 --jobs 4 --solver /tmp/erin-faces
~~~

The [support enumerator](../../cpp/face_support.cpp) and the [integer
solver](../../cpp/parity_search.cpp) share no code. The Python driver supplies
the action, the parity check and the verification of the two outputs.
