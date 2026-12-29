module
public import ThreeMachine

@[expose] public section

/-!
Build the compressed data used by `settle`, directly from the small
incidence list. The correctness proof checks the result of building
the data, so the choice of state numbering is immaterial.
-/
set_option autoImplicit false
namespace Ringing.Three

structure Table where
  grid : Grid
  db   : Vec
  init : Vec

structure Template where
  patterns : List Nat
  states   : List Nat
  moves    : List (List (Nat × List Nat))

/-- Set bit i if the predicate holds on the i-th entry. -/
def maskOf {α : Type} (l : List α) (p : α → Bool) : Nat :=
  l.zipIdx.foldl (fun n t => if p t.1 then n + (1 <<< t.2) else n) 0

/-- Enumerate the subsets obtained by fixing some of the bits. -/
def makeTemplate (width mask : Nat) : Template := Id.run do
  let pat := (List.range (1 <<< width)).filter mask.testBit
  let mut flags : List Nat := []
  let mut states : List Nat := [(1 <<< pat.length)-1]
  for j in [:width] do
    let yes := maskOf pat (fun z => z.testBit j)
    let no := maskOf pat (fun z => !(z.testBit j))
    flags := flags ++ [yes, no]
    states := (states.flatMap fun s => [s, s &&& yes, s &&& no]).eraseDups
  states := states.mergeSort
  let moves := flags.zipIdx.map fun ⟨f,i⟩ =>
    states.map fun a =>
      let b := a &&& f
      let push := if b == 0 then [] else
        flags.zipIdx.filterMap fun ⟨m,j⟩ =>
          if j != i && (b &&& m) == b && (a &&& m) != a then some j else none
      (states.idxOf b, push)
  return ⟨pat, states, moves⟩

def makeCell (vs : List Nat) (t : Template) : Cell :=
  let words := t.patterns.map fun z => vs.zipIdx.map fun ⟨v,j⟩ => lit v (z.testBit j)
  let indexed := words.zipIdx
  (t.states.map fun s => indexed.filterMap fun ⟨w,j⟩ =>
    if s.testBit j then some w else none).toArray

/-- Entries for each literal contain three pairs of indices, each
pointing to the constraint number and the transition table for it. -/
def makeTable (joints : List (Nat × List Nat)) : Table := Id.run do
  let mut grid : Grid := #[]
  let mut db := Array.replicate (1680*6) 0
  let mut init := #[]
  let mut pos := Array.replicate 1680 0
  let suffixes := (List.range 280).map fun j => (22, [3*j,3*j+1,3*j+2])
  let cs := suffixes ++ joints
  let cache := (cs.map fun ⟨mask,vs⟩ => (vs.length,mask)).eraseDups.map
    fun k => (k, makeTemplate k.1 k.2)
  for ((mask,vs),k) in cs.zipIdx do
    let t := (cache.lookup (vs.length,mask)).getD ⟨[], [], []⟩
    grid := grid.push (makeCell vs t)
    init := init.push (t.states.length-1)
    let lits := vs.flatMap fun v => [v, v+840]
    for (v,moves) in lits.zip t.moves do
      let d := at0 pos v
      pos := write pos v (d+2)
      db := write db (6*v+d) k
      db := write db (6*v+d+1) db.size
      for (s,extra) in moves do
        let mut code := s
        for (e,j) in extra.zipIdx do
          code := code + ((lits.getD e 0 + 1) <<< (8+11*j))
        db := db.push code
  return ⟨grid, db, init⟩

end Ringing.Three
