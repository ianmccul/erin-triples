module
public import Axes
public import WideInput

@[expose] public section
/-!
Larger instance with 432 suffix orbits. At a suffix fixed by the
reflection, label its three starts separately. The reflection
forces one of these labels, recorded in fixed.
-/
set_option autoImplicit false
namespace Ringing.Wide
open Join Mirror
open Three (decimal index Even plain bob clockKey sites localBits allRowsCheck)

def row (i : Nat) := labels.getD i (decimal 0)
def site (i : Nat) := joints.getD i (decimal 0)

def indices : Vec := Id.run do
  let mut v := Array.replicate (7^6) 1296
  for i in [:1296] do
    v := write v (index (axis (row i))) i
  for i in [:1296] do
    v := write v (index (row i)) i
  return v

/-- Reuse the plain-or-bob matching proposal on the 840 unquotiented
starts. It reads just the inverse numbering, no other board data. -/
def actual : Board :=
  ⟨⟨triple,2,432,labels,joints,Three.table⟩,indices⟩

def idOf (r : Row) := actual.idOf r

def labelling := allRowsCheck fun r => !decide (Even r) ||
  (idOf r < 1296 && (row (idOf r) == r || row (idOf r) == axis r) &&
    (clockKey (plain r) != clockKey (axis r) || suspects.contains (idOf r)))

def backCheck := (List.range 1296).all fun i =>
  decide (Even (row i)) && idOf (row i) == i

def fixedCheck := fixed.all fun i =>
  i < 1296 && axis (row i) == row i

def tripleCheck := (List.range 432).all fun j =>
  let r := row (3*j)
  let i := idOf (rotateFront r)
  let k := idOf (rotateFront (rotateFront r))
  decide (Even (rotateFront r)) && decide (Even (rotateFront (rotateFront r))) &&
   ((i == 3*j+1 && k == 3*j+2) || (i == 3*j+2 && k == 3*j+1))

def system : Table := Id.run do
  let t := makeTable tables
  let mut d := t.db
  for v in [:2592] do
    for j in [2,4] do
      let i := 6*v+j
      if at0 d (i+1) == 0 then
        d := write d i (at0 d (6*v))
        d := write d (i+1) (at0 d (6*v+1))
  return ⟨t.grid,d,t.init⟩

def init (k : Nat) := opts system.grid k (at0 system.init k)

def word (j n : Nat) : Word :=
  [lit (3*j) (n == 0),lit (3*j+1) (n == 1),lit (3*j+2) (n == 2)]

def suffixCheck := (List.range 432).all fun j => (List.range 3).all fun n =>
  (init j).contains (word j n)

def wordOf (rs : List Row) (vs : List Bool) :=
  List.zipWith (fun r x => lit (idOf r) x) rs vs

def clashes (w : Word) (j : Nat) : Bool :=
  (List.range 3).all fun n => (word j n).any fun v => w.contains (flip v)

def accepts (w : Word) (k : Nat) :=
  (init k).any (fun z => z.all w.contains) || (List.range 432).any (clashes w)

def jointsCheck := (List.range 432).all fun j =>
  let rs := sites (site j)
  rs.all (fun r => decide (Even r)) &&
  localBits.all fun v => accepts (wordOf rs v) (432+j)

structure SoundInput : Prop where
  complete : allTest = true
  count : (fixes axis allStarts).length = 24
  labels : labelling = true
  back : backCheck = true
  pin : fixedCheck = true
  triples : tripleCheck = true
  initial : suffixCheck = true
  joints : jointsCheck = true
  size : system.init.size = 864
  verified : validTable system.db system.grid = true

/-- Either no fixed joint is used or exhibit an even example. -/
def reject (x : Pick) := !(suspects.any x) || Spec.Index.checkEven (actual.propose x)

structure Witness (x : Pick) : Prop where
  verified : validTable system.db system.grid = true
  fits : Fits system.grid x system.init
  outside : ∀ i, 1296 ≤ i → x i = false
  triple : Triple x
  alive : reject x = false
  pinned : ∀ i ∈ fixed, Literal x i

def Closed (s : List Nat) : Prop := ∀ x, Witness x → (∀ i ∈ s, Literal x i) → False

def tested (s : List Nat) (a : String) : Bool :=
  check system.db (terminal system.grid reject) system.init (fixed++s) a

theorem closeBy (s : List Nat) (a : String) (pass : tested s a = true) : Closed s := by
  intro x hx hs
  have hm := machine_sound reject hx.verified hx.outside hx.triple hx.alive
  have hl : ∀ i ∈ fixed ++ s, Literal x i := by
    intro i hi
    exact (List.mem_append.mp hi).elim (hx.pinned i) (hs i)
  have no := check_sound hm hx.fits hl a
  exact Bool.noConfusion (pass.symm.trans no)

def group (j : Nat) :=
  (List.range batchSize).filterMap fun i => roots[j*batchSize+i]?

def numBatches := (roots.size + batchSize - 1) / batchSize

def groups := (List.range numBatches).map group

def seeds := groups.flatten

def checkAll : List (List Nat) → List String → Bool
  | [], [] => true
  | s::ss, a::as => tested s a && checkAll ss as
  | _, _ => false

def Solved (ss : List (List Nat)) := ∀ s ∈ ss, Closed s

theorem solve (ss : List (List Nat)) (answers : List String) (ok : checkAll ss answers = true) :
    Solved ss := by
  induction ss generalizing answers with
  | nil => simp [Solved]
  | cons s ss ih =>
    cases answers with
    | nil => simp [checkAll] at ok
    | cons a as =>
      obtain ⟨h,t⟩ := Bool.and_eq_true _ _ |>.mp ok
      intro v hv
      rcases List.mem_cons.mp hv with rfl|m
      · exact closeBy _ _ h
      · exact ih as t v m

def Done (l : List Nat) := ∀ j ∈ l, Solved (group j)

theorem start : Done [] := by simp [Done]

theorem add {j : Nat} {l : List Nat} (p : Solved (group j)) (q : Done l) :
    Done (j::l) := by
  intro i hi
  rcases List.mem_cons.mp hi with rfl|m
  · exact p
  · exact q i m

theorem assembled (all : Done (List.range numBatches)) : Solved seeds := by
  intro s hs
  obtain ⟨g,hg,m⟩ := List.mem_flatten.mp hs
  obtain ⟨j,hj,rfl⟩ := List.mem_map.mp hg
  exact all j hj s m

end Ringing.Wide
