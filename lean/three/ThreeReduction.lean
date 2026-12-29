module
public import ThreeCircuit
public import ThreeFits

@[expose] public section
/-!
This file joins the ringing argument to the finite computation.
It is intentionally independent of any actual computation result.
The two hypotheses are the small finite checks and the successful
branch proofs.
-/
set_option autoImplicit false
namespace Ringing.Three

theorem setting {x : Pick} (tri : Triple x) (l : List Nat)
    (short : ∀ i ∈ l, i < 280) :
    ∃ s ∈ settings l, ∀ i ∈ s, x i = true := by
  induction l with
  | nil => exact ⟨[],by simp [settings],by simp⟩
  | cons j l ih =>
    obtain ⟨s,hs,p⟩ := ih (fun i h => short _ (List.mem_cons_of_mem _ h))
    obtain h | h | h := tri j (short j List.mem_cons_self)
    · exact ⟨3*j::s,List.mem_flatMap.mpr ⟨s,hs,by simp⟩,by simpa [h] using p⟩
    · exact ⟨(3*j+1)::s,List.mem_flatMap.mpr ⟨s,hs,by simp⟩,by simpa [h] using p⟩
    · exact ⟨(3*j+2)::s,List.mem_flatMap.mpr ⟨s,hs,by simp⟩,by simpa [h] using p⟩

theorem Candidate.model (C : Candidate) (tc : TinyChecks) {h : Nat} (hh : h < 12) :
    Model (C.pick h) :=
  ⟨tc.verified,C.fits tc hh,C.off h,C.triple tc hh,C.survives tc hh⟩

theorem Candidate.covered (C : Candidate) (tc : TinyChecks) :
    ∃ x, Model x ∧ ∃ z ∈ roots, ∀ i ∈ z, Literal x i := by
  have small : ∀ i ∈ sixSlots, i < 280 := by simp [sixSlots]
  obtain ⟨s,hs,hits⟩ := setting (C.triple tc (h := 0) (by decide)) sixSlots small
  obtain ⟨h,h0,hz⟩ := List.any_eq_true.mp (List.all_eq_true.mp tc.cover s hs)
  obtain ⟨z,z0,hits'⟩ := List.any_eq_true.mp hz
  have hh := List.mem_range.mp h0
  refine ⟨C.pick h,C.model tc hh,z,z0,?_⟩
  intro i hi
  have check := List.all_eq_true.mp hits' i hi
  simp only [Bool.and_eq_true,decide_eq_true_eq,List.contains_iff_mem] at check
  obtain ⟨small_i,covered⟩ := check
  obtain ⟨e,p⟩ := vertex_ok tc hh small_i
  have started := (C.mark_iff tc (h := 0) (by decide) e).mp (hits _ covered)
  have actual := (C.mark_iff tc hh e).mpr started
  rw [p] at actual
  exact (literal_iff small_i true).mpr actual

theorem noThree (tc : TinyChecks) (done : ClosedList roots) {r : Row} {w : List Six}
    (slow : Erin w) (ex : Exact 3 standard3 r w) : False := by
  obtain ⟨C⟩ := make_candidate tc slow ex
  obtain ⟨x,hx,z,hz,chosen⟩ := C.covered tc
  exact done z hz x hx chosen

/-- Every nontrivial exact repeat of a plain-and-bob Erin Triples
extent reduces to the checked finite conditions. -/
theorem reduction (tc : TinyChecks) (done : ClosedList roots)
    (n : Nat) (r : Row) (w : List Six) (hn : 1 < n) (slow : Erin w) :
    ¬ RepeatedExtent n r w := by
  intro ex
  obtain ⟨_,u,h⟩ := standard_case n r w hn slow ex
  exact noThree tc done slow h

#print axioms reduction
end Ringing.Three
