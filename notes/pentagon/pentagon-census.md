# Where does Wren’s pentagon turn up on Complib?

[Wren’s original observation](https://lists.ringingworld.co.uk/pipermail/ringing-theory/2026-December/027367.html) ·
[Every entry](../../data/pentagon-census.tsv) · [Where the passages start](../../data/pentagon-positions.tsv) ·
[Recheck the rows](../../python/pentagon_census.py)

**The known round 5,002s and open 5,039s share the design. The
5,040s with singles include several other designs.** In the public
Complib search of 29 December 2026, 80 of the 89 entries titled
*5040 Erin Triples* used only ordinary Erin sixes, plains, bobs and
`567` singles. Of these, **15** had the
sixes for Wren’s twenty passages. A further **45** had a pentagonal
symmetry in the counts. The other **20** had neither.

[Philip Saddleton’s 5,040 with 346 bobs and ten singles](https://complib.org/composition/161968)
is a useful counterexample. There are never four bobs in a row, even
across rounds. Wren’s passage needs four twice. There is also a way
to rule out the pentagon without looking at the calling.

## Three questions to ask

1. **Is the passage actually rung?** Look for `PBBBBPBPBPBBBBP`.
   Ring `3.1.3.1.3` before each letter and once more at the end.
   P makes sevenths and B makes fifths. That gives 16 sixes, 96
   rows in all. Count passages across rounds as well.
2. **Are all the sixes there?** Find the [twenty starting rows](twenty-open.md#two-sets-of-ten)
   identified by Wren. Try all changes of bell names, using the same
   renaming for all twenty. Require all 320 sixes, in either direction,
   even if the joins between them have changed. This asks nothing
   about the order in which the sixes occur.
3. **Do the counts have the symmetry?** Read every six from its even
   end and count the first four bells in order. Count them at the
   other end too, keeping a separate table. Ask whether the same five
   bells can be turned and reflected, fixing the other two, without
   changing either table. These ten relabellings form $D_5$.

A **single** can reverse the direction of the next stretch of sixes.
The fifteen letters read the same backwards. From `abcdefg` the last
row of the passage is `dcbafeg`. For instance, from `1236547` we
reach `6321457`. Taking the other end of all twenty passages changes
the order `12634` to `16423`, stepping round the diagonals. The
pentagon and pentagram have exactly the same ten symmetries.

There are 252 different sets of twenty after allowing for this
reversal. Choose five bells, put them in one of twelve circular
orders up to reflection and use the order of the two outsiders that
makes the starting rows even. The checker compares this construction
with all 5,040 relabellings. It also tests all 126 dihedral groups,
since the star and its rim specify the same group.

## Why Saddleton’s ten singles give a different answer

In [161968](https://complib.org/composition/161968) the first four
bells at the even ends give **192 orders occurring twice**, 456 once
and 192 never. None occurs three times. A five-cycle moves every
ordered four since it fixes only two bells. The 192 doubles would
therefore have to come in fives. **Five does not divide 192.**
The argument survives reversal, since the odd ends give the same
frequencies. Even the best attempt to find a *single* Wren passage
by collecting its sixes gets only 12 of the required 16.

Compare [Andrew Johnson’s 420 bobs and ten singles](https://complib.org/composition/23088).
There are all twenty groups of sixteen, with fifteen of the passages
intact. The number of singles alone tells us very little.

[Joseph Parker’s 1909 peal](https://complib.org/composition/10817)
is different again. Its counts admit six pentagons, and on each
there are [twenty particular full Q-sets](twenty-fronts.md#parkers-alternative).
Yet none of the fifteen-letter passages occurs. At best 14 of
the 16 sixes of one are present.

## How far the ordinary peals agree

These are the groups of **even** relabellings preserving both tables.
They need not preserve the sixes, the calling or the order of the
rows. The entries are counted by Complib ID. Rotations, reversals and
different arrangements can therefore count separately.

| Group | Order | Copies of $D_5$ | Entries | With all 320 sixes |
|---|---:|---:|---:|---:|
| $D_5$ | 10 | 1 | 27 | 15 |
| Affine group on five letters | 20 | 1 | 4 | 0 |
| $A_5$ | 60 | 6 | 29 | 0 |
| $A_4$ | 12 | 0 | 10 | 0 |
| $S_4$ | 24 | 0 | 8 | 0 |
| Group of order 21 on seven letters | 21 | 0 | 2 | 0 |
| **Total** | | | **80** | **15** |

For example [Newton’s seven-part](https://complib.org/composition/23769)
belongs to the last line. Every one of the 80 has substantial symmetry
in the counts. This is an observation about a collection of compositions.
There is no assumption that every possible peal must have such symmetry.

The fifteen have exactly the [counts of kind 6](../overview/count-patterns.md)
after renaming or reversing. In the other 65 there are no intact
passages. Three of those 65 have the sixes of a few passages, at
most two on the same pentagon.

| Ordinary singles | Intact out of twenty | Entries on this design | Example |
|---:|---:|---:|---|
| 2 | 19 | 7 | [Johnson 66636](https://complib.org/composition/66636) |
| 10 | 15 | 5 | [Saddleton 160771](https://complib.org/composition/160771) |
| 18 | 11 | 2 | [Johnson 25633](https://complib.org/composition/25633) |
| 20 | 10 | 1 | [Ovenden 104934](https://complib.org/composition/104934) |

In these fifteen examples every pair of singles costs one intact
passage. [How many can be broken?](pentagon-cuts.md) proves the
bound for this design, gives the exact answer for two singles and
shows how several cuts can fall in the same passage.

## The other nine entries

Of the 89 entries with the exact title *5040 Erin Triples*, nine
use other changes. **Seven of those nine have all 320 sixes.** This
brings the total to **22 out of 89**. The other 67 never ring the
fifteen letters.

| Change found in the rows | Intact passages | Complib |
|---|---:|---|
| Two calls making `12567` | 20 | [65019](https://complib.org/composition/65019), [124151](https://complib.org/composition/124151), [124366](https://complib.org/composition/124366), [159500](https://complib.org/composition/159500) |
| Two calls making `12567` | 18 | [159417](https://complib.org/composition/159417) |
| One jump | 20 | [Weeks 87549](https://complib.org/composition/87549) |
| Four altered sixes | 20 | [Saddleton 159452](https://complib.org/composition/159452) |
| Mixed or altered sixes | 0 | [Newton 31190](https://complib.org/composition/31190), [Holroyd 157653](https://complib.org/composition/157653) |

Exactly **six** of the 89 ring the full word twenty times. Five
ring them all the same way. In 159452 ten passages have even starts
as rung and ten have odd starts. The twenty line up on turning
ten of them round. Two further entries with qualifications in their
titles, [117429](https://complib.org/composition/117429) and
[154148](https://complib.org/composition/154148), use other sixes
and have no such passage.

## Bobs only

* **5,002.** All [2,670,882 round callings at Weeks’s counts and omissions](../missing-rows/shared-passages.md)
  have all twenty, including [Weeks’s 468](https://complib.org/composition/124721)
  and the [393 after Weeks](https://complib.org/composition/175562).
  The same twenty starting rows occur in both. Only one passage
  keeps its [place in the calling](../../data/pentagon-positions.tsv),
  beginning at `4261357` after seven changes. The 38 omissions
  themselves have no nontrivial relabelling symmetry.
* **5,039.** The [97,374,548 open callings counted](twenty-open.md)
  have all 320 sixes. In 48,549,436 the twenty passages are intact.
  In 48,825,112 a join breaks one. The possibility of a different
  design is still open.
* **5,070.** [Saddleton](https://complib.org/composition/35002)
  and [Ovenden](https://complib.org/composition/165714) both keep all
  twenty intact. Each contains an [open 5,039](../two-extents/saddleton-pair.md#earlier-open-extents).
  The extra five sixes break the symmetry of the whole table.
* **10,080.** [Saddleton](https://complib.org/composition/44142)
  rings each passage twice. [Pullin](https://complib.org/composition/63805)
  never rings one. His 1,680 sixes nevertheless supply the sixes for
  **six different twenties**. They overlap. There are 60 possible
  passages, each belonging to two of the six pentagons. This says
  which sixes are available. It does not assert that they can all
  be joined into the stated passages at once.

## Check the figures

Use Python 3.10 or later, with assertions enabled. The first command
checks the geometry and local examples. The optional second command
uses the public search and row files. Pass `--rescan` if the list has
changed. The program makes no network requests.

~~~sh
python3 -B python/pentagon_census.py
python3 -B python/pentagon_census.py FOLDER
~~~

Save the pages of the [public search](https://api.complib.org/composition/search?title=Erin%20Triples&stage=7&page=1)
as `c1.json`, `c2.json` and so on. There were 329 entries on 14
pages. Take lengths of 4,900 and above, omitting two spliced entries
and one Erin Minimus title. That leaves 97 entries with method ID
27984. Put their row files alongside the pages, for example
[161968rows.json](https://api.complib.org/composition/161968/rows).
The [table](../../data/pentagon-census.tsv) lists all the IDs. The checker reads
the changes from adjacent rows, finds the six boundaries and checks
the number of different rows in every entry.

In the [positions](../../data/pentagon-positions.tsv), count from zero at the
initial rounds. The rim is for the twenty read from even ends. The
two outside bells play the roles of 5 and 7 respectively in Wren’s
names. `Odd` means the passage was rung starting at its other end.
Missing joins in a 5,040 are numbered 1 to 15 from the even end.
A position is given only for an intact passage.

In the census the two counts at the ends of each six may differ.
For their comparison the odd front `abcd` is written `badc`, a
fixed permutation of places that commutes with all bell renamings.
The group check tries all 2,520 even relabellings. It recognises
$A_4$ and $S_4$ by their faithful actions on the four subgroups of
order three, and $A_5$ on five triples of commuting involutions.
For groups of orders 20 and 21 it numbers the moving bells along
a five- or seven-cycle and checks the resulting maps $x\mapsto ax+b$.
The slopes are respectively $1,2,3,4$ modulo five and $1,2,4$ modulo
seven. Dashes in the symmetry columns indicate an incomplete or
altered six body, for which the comparison is omitted.
