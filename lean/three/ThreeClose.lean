module
public import ThreeGraph

@[expose] public section
/-! The statement of each job, and the rule for joining three jobs. -/
set_option autoImplicit false
namespace Ringing.Three

structure Model (x : Pick) : Prop where
  verified : validTable table.db table.grid = true
  fits : Fits table.grid x table.init
  outside : ∀ i, 840 ≤ i → x i = false
  triple : Triple x
  alive : bad x = false

def Closed (seed : List Nat) : Prop :=
  ∀ x, Model x → (∀ i ∈ seed, Literal x i) → False

def tested (seed : List Nat) (advice : String) : Bool :=
  check table.db (terminal table.grid bad) table.init seed advice

theorem closeBy (seed : List Nat) (advice : String)
    (pass : tested seed advice = true) : Closed seed := by
  intro x hx hs
  have hm := machine_sound bad hx.verified hx.outside hx.triple hx.alive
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

end Ringing.Three
