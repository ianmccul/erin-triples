module
public import JoinProof
public import Collection
public import ThreeReduction

@[expose] public section
/-!
Use the same suffix and joint tables as the proof for exact repeats.
Here we assume only that the starts are invariant. There are 12 ways
of numbering the reduced problem. Each has its own inverse table.
-/
set_option autoImplicit false
namespace Ringing.Triplet
open Three Join

def sheet (h : Nat) : Board := Spec.prepare {
  g := gen
  period := 3
  count := 280
  reps := ((List.range 840).map (vertex h)).toArray
  sites := ((List.range 280).map (jointAt h)).toArray
  sys := table
}

def sheets := (List.range 12).map sheet

def approved (b : Board) := b.labelTest && b.tripleTest && b.initialTest && b.jointsTest &&
  (List.range 840).all fun i => decide (Even (b.row i)) && b.idOf (b.row i) == i

def seedsCovered := (settings sixSlots).all fun s =>
  sheets.any fun b => roots.any fun z =>
    z.all fun i => i < 840 && s.contains ((sheet 0).idOf (b.row i))

structure Checked : Prop where
  complete : allTest = true
  labels : sheets.all approved = true
  cover : seedsCovered = true
  size : table.init.size = 560
  verified : validTable table.db table.grid = true

/-- A source which has no legal way of taking a plain must take a
bob. At a double joint both destinations can be present. In that
case also check whether the other source can supply the bob target. -/
def forcedB (b : Board) (x : Pick) : Nat → Row → Bool
  | 0, _ => true
  | n+1,r => (!x (b.idOf (plain r)) || (x (b.idOf (bob r)) && !x (b.idOf (other r)))) &&
      forcedB b x n (bob r)

def shortB (b : Board) (x : Pick) := (List.range 840).any fun i =>
  let r := b.row i
  x i && forcedB b x 5 r

def out (b : Board) (x : Pick) :=
  shortB b x || Spec.Index.checkEven (b.propose x)

def reject (x : Pick) := sheets.all (fun b => out b x)

structure Model (x : Pick) : Prop where
  verified : validTable table.db table.grid = true
  fits : Fits table.grid x table.init
  outside : ∀ i, 840 ≤ i → x i = false
  triple : Triple x
  alive : reject x = false

def Closed (seed : List Nat) : Prop :=
  ∀ x, Model x → (∀ i ∈ seed, Literal x i) → False

def tested (seed : List Nat) (advice : String) : Bool :=
  check table.db (terminal table.grid reject) table.init seed advice

theorem closeBy (seed : List Nat) (advice : String)
    (pass : tested seed advice = true) : Closed seed := by
  intro x hx hs
  have hm := machine_sound reject hx.verified hx.outside hx.triple hx.alive
  have no := check_sound hm hx.fits hs advice
  exact Bool.noConfusion (pass.symm.trans no)

theorem join (seed : List Nat) (j : Nat) (lt : j < 280)
    (a : Closed (seed ++ [3*j])) (b : Closed (seed ++ [3*j+1]))
    (c : Closed (seed ++ [3*j+2])) : Closed seed := by
  intro x hx hs
  have use (i : Nat) (hi : i < 840) (pos : x i = true)
      (f : Closed (seed ++ [i])) : False := by
    apply f x hx
    intro v hv
    rcases List.mem_append.mp hv with m | m
    · exact hs v m
    · have e := List.mem_singleton.mp m
      subst v
      exact (literal_iff hi true).mpr pos
  rcases hx.triple j lt with h | h | h
  · exact use _ (by omega) h a
  · exact use _ (by omega) h b
  · exact use _ (by omega) h c

def ClosedList (seeds : List (List Nat)) : Prop := ∀ s ∈ seeds, Closed s

theorem close_nil : ClosedList [] := by simp [ClosedList]

theorem close_cons {s : List Nat} {ss : List (List Nat)}
    (one : Closed s) (rest : ClosedList ss) : ClosedList (s::ss) := by
  intro z hz
  rcases List.mem_cons.mp hz with h | h
  · exact h.symm ▸ one
  · exact rest z h

end Ringing.Triplet
