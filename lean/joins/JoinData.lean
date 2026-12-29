module
public import ThreeFits
public import ThreeCircuit
public import QSets

@[expose] public section
/-!
A problem is specified by a renaming, a numbering and a list of
permitted joint patterns. This code defines the finite tests. The
proof does not trust the construction of the numbering or the tables.
-/
set_option autoImplicit false
namespace Ringing.Join
open Three

/-- Read a row immediately before a six. -/
def allStarts : List Row :=
  (List.range 840).flatMap fun i =>
    let a := vertex 0 i
    [a,Three.turn a,Three.turn (Three.turn a)]

def allTest : Bool :=
  decide allStarts.Nodup && (allStarts.all fun r => decide (Even r)) &&
  allRowsCheck (fun r => !decide (Even r) || allStarts.contains r)

def cycles (g : Bell → Bell) (r : Row) : Nat → List Row
  | 0 => []
  | n+1 => r :: cycles g (rename g r) n

structure Spec where
  g : Bell → Bell
  period : Nat
  count : Nat
  reps : Array Row
  sites : Array Row
  sys : Table

/-- One source and its target may acquire the same number.
In that case this number has only one joint constraint, so repeat its
suffix test in the unused position in the table. -/
def complete (joints : List (Nat × List Nat)) : Table := Id.run do
  let t := makeTable joints
  let mut d := t.db
  for v in [:1680] do
    for j in [2,4] do
      let i := 6*v+j
      if at0 d (i+1) == 0 then
        d := write d i (at0 d (6*v))
        d := write d (i+1) (at0 d (6*v+1))
  return ⟨t.grid,d,t.init⟩

namespace Spec
def rep (s : Spec) (i : Nat) := s.reps.getD i (decimal 0)

def build (s : Spec) : Vec := Id.run do
  let mut v := Array.replicate (7^6) 840
  for i in [:3*s.count] do
    for r in cycles s.g (s.rep i) s.period do
      v := write v (index r) i
  return v

/-- Cache the inverse numbering for a given instance. -/
structure Index where
  spec : Spec
  ids : Vec

def prepare (s : Spec) : Index := ⟨s, s.build⟩
end Spec

abbrev Board := Spec.Index

namespace Spec.Index
variable (b : Board)

def idOf (r : Row) := b.ids.getD (index r) 840
def row (i : Nat) := b.spec.rep i
def joint (j : Nat) := b.spec.sites.getD j (decimal 0)
def n := b.spec.count
def tbl := b.spec.sys

/-- All choices for the unused positions are fixed in the seeds. -/
def pad := (List.range 280).filterMap fun j => if b.n ≤ j then some (3*j) else none

def init (k : Nat) := opts b.tbl.grid k (at0 b.tbl.init k)
def wordOf (rs : List Row) (vs : List Bool) :=
  List.zipWith (fun r x => lit (b.idOf r) x) rs vs

def labelTest := allRowsCheck fun r => !decide (Even r) ||
  (b.idOf r < 3*b.n &&
    (cycles b.spec.g r b.spec.period).contains (b.row (b.idOf r)))

def tripleTest := (List.range b.n).all fun j =>
  let r := b.row (3*j)
  let i := b.idOf (rotateFront r)
  let k := b.idOf (rotateFront (rotateFront r))
  decide (Even r) && decide (Even (rotateFront r)) &&
  decide (Even (rotateFront (rotateFront r))) && b.idOf r == 3*j &&
   ((i == 3*j+1 && k == 3*j+2) || (i == 3*j+2 && k == 3*j+1))

def initialTest := (List.range 280).all fun j => (List.range 3).all fun n =>
  (b.init j).contains (threeWord j n)

def accepts (w : Word) (k : Nat) :=
  (b.init k).any (fun z => z.all w.contains) ||
  (List.range 280).any (clashes w)

def jointsTest := (List.range 280).all fun j =>
  if j < b.n then
    let rs := Three.sites (b.joint j)
    rs.all (fun r => decide (Even r)) &&
    localBits.all fun v => b.accepts (b.wordOf rs v) (280+j)
  else (b.init (280+j)).contains []

structure Good : Prop where
  small : b.n ≤ 280
  labels : b.labelTest = true
  triples : b.tripleTest = true
  initial : b.initialTest = true
  joints : b.jointsTest = true
  size : b.tbl.init.size = 560
  verified : validTable b.tbl.db b.tbl.grid = true

def startsOf (x : Pick) := allStarts.filter (fun r => x (b.idOf r))

/-- Prefer a plain if both destinations are available and the
alternative can be supplied by a different source. The proposed
permutation will be checked independently. -/
def after (x : Pick) (r : Row) :=
  if x (b.idOf (plain r)) && (!x (b.idOf (bob r)) || x (b.idOf (other r))) then
    plain r
  else bob r

def propose (x : Pick) : Trail := (b.startsOf x).map (fun r => (r,b.after x r))

/-- To certify a separate plain course, check the absence of the
other target at each of its seven starts. -/
def forced (x : Pick) : Nat → Row → Bool
  | 0, _ => true
  | n+1,r => x (b.idOf r) && !x (b.idOf (bob r)) && forced x n (plain r)

def detects (x : Pick) := (b.startsOf x).any fun r =>
  decide (Even r) && b.forced x 7 r

def checkEven (t : Trail) := !blocks t && decide ((src t).Perm (dst t))

def excludes (x : Pick) := b.detects x || checkEven (b.propose x)
end Spec.Index

/-- A cover can have any number of separate circuits. -/
structure Cover (t : Trail) : Prop where
  circuit : Circuit t
  even : ∀ r ∈ src t, Even r
  rotates : ∀ r, Even r →
    One (live t r) (live t (rotateFront r)) (live t (rotateFront (rotateFront r)))

def Stable (g : Bell → Bell) (t : Trail) : Prop :=
  ∀ a : Row, a ∈ src t ↔ rename g a ∈ src t

def consecutive (t : Trail) : Nat → Row → Prop
  | 0, _ => True
  | n+1, r => (r,plain r) ∈ t ∧ consecutive t n (plain r)

def PlainCourse (t : Trail) := ∃ r, consecutive t 7 r

def BadCover (t : Trail) := Cover t ∧ blocks t = true ∧ ¬PlainCourse t

end Ringing.Join
