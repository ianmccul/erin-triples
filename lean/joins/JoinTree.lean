module
public import JoinData

@[expose] public section
/-! Each job excludes a branch of the search with the given extra
starts selected. The unused variables are fixed by b.pad. -/
set_option autoImplicit false
namespace Ringing.Join
open Three

structure Witness (b : Board) (x : Pick) : Prop where
  verified : validTable b.tbl.db b.tbl.grid = true
  fits : Fits b.tbl.grid x b.tbl.init
  outside : ∀ i, 840 ≤ i → x i = false
  triple : Triple x
  alive : b.excludes x = false
  padding : ∀ i ∈ b.pad, Literal x i

def Closed (b : Board) (seed : List Nat) : Prop :=
  ∀ x, Witness b x → (∀ i ∈ seed, Literal x i) → False

def tested (b : Board) (seed : List Nat) (advice : String) : Bool :=
  check b.tbl.db (terminal b.tbl.grid b.excludes) b.tbl.init (b.pad ++ seed) advice

theorem closeBy (b : Board) (seed : List Nat) (advice : String)
    (pass : tested b seed advice = true) : Closed b seed := by
  intro x hx hs
  have hm := machine_sound b.excludes hx.verified hx.outside hx.triple hx.alive
  have hl : ∀ i ∈ b.pad ++ seed, Literal x i := by
    intro i hi
    exact (List.mem_append.mp hi).elim (hx.padding i) (hs i)
  have no := check_sound hm hx.fits hl advice
  exact Bool.noConfusion (pass.symm.trans no)

theorem join (b : Board) (j : Nat) (lt : j < 280)
    (p : Closed b [3*j]) (q : Closed b [3*j+1])
    (r : Closed b [3*j+2]) : Closed b [] := by
  intro x hx _
  have use (i : Nat) (hi : i < 840) (pos : x i = true)
      (f : Closed b [i]) : False := by
    apply f x hx
    intro v hv
    have e := List.mem_singleton.mp hv
    subst v
    exact (literal_iff hi true).mpr pos
  rcases hx.triple j lt with h | h | h
  · exact use _ (by omega) h p
  · exact use _ (by omega) h q
  · exact use _ (by omega) h r

end Ringing.Join
