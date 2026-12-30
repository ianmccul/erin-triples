# Do our 5,002s all miss the same rows?

For a single round block, **one pattern up to bell names, two
actual lists**. This describes the examples found so far. Use the
usual start at rounds with a calling position at change one, and finish
`3.1.3`. Each list contains 38 rows.

* [Weeks's 468](https://complib.org/composition/124721) and the
  [printed 393](../../callings/5002-393.txt) miss the same 38.
* Read the 393's [834 letters backwards](../../callings/5002-reversed.txt).
  This recovers 36 of them. Only **1325476** and **3124567**
  are still missing. Together the two callings ring 5,038 different
  rows.

Exchange 1 with 3, 4 with 5 and 6 with 7, leaving 2 alone. This
takes the whole first list to the second. The two compulsory rows
exchange places. For example `1237546` becomes `3216457`.
[Compare the 38 rows](../../data/5002-missing.tsv).

## Why these are the only two lists equivalent by renaming

The internal changes `3` and `1` divide the rows into classes of
six. Any change of bell names carries these classes to classes.
The 38 missing rows occupy six complete classes and precisely two
rows of another class. The [last three changes](different-5002.md#with-the-usual-start)
force those two to be `1325476` and `3124567`.

A renaming taking one conventional list to another must therefore
fix these two rows individually or interchange them. Fixing even
one row fixes every name. Interchanging the two forces exactly the
exchange above. This also explains why the reverse comparison gives
a sensible test for a new pattern. **A third conventional list
would be different even after arbitrary renaming.**

A third list would also give a new design. The converse need not
hold. The counts of first-four orders might change while the
omissions stay the same. In fact there are fifteen tables in our
sample with Weeks's omissions. Only one can be rung in a single
block.

## If the start can move

Retain the same circular ringing and call a different row rounds.
Move zero to three of the final changes to the front. The four
lists are distinct, and are all renamings of the first. Reversing
the letters gives the same four in reverse order.

| Changes moved | Rows also absent from Weeks | Rows recovered |
| ---: | ---: | ---: |
| 0 | 38 | 0 |
| [1](../../callings/5002-earlier.txt) | 0 | 38 |
| [2](../../callings/5002-two-earlier.txt) | 6 | 32 |
| 3 | 2 | 36 |

[All four lists](../../data/5002-four-lists.tsv) · [How the start moves](../../pdf/different-5002.pdf).

## If several separate blocks are allowed

The [original 156 tables](../other-designs/near-mixtures.md) and
[A, B and their reverses](../5002/other-designs.md) give 22 different lists
with the usual start. These form eleven pairs under the exchange
of bell names. A and B add new count tables but both lists of
omissions had appeared before.

| Rows also absent from Weeks | Lists | Count tables |
| ---: | ---: | ---: |
| 38 | 1 | 15 |
| 8 | 5 | 49 |
| 2 | 16 | 96 |
| **Total** | **22** | **160** |

[All 22 lists, paired](../../data/5002-omission-lists.tsv) ·
[Check the figures](../../python/missing_families.py). The column for a single
block refers to the count tables in this sample. The
[balance equations](../other-designs/near-extent.md) leave 184 candidate lists,
or 92 pairs. Whether any other pair can occur in one round block
is open.
