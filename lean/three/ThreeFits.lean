module
public import ThreeLabels

@[expose] public section
/-! Every selected set coming from the ringing satisfies the
suffix and joint constraints, in every numbering. -/
set_option autoImplicit false
namespace Ringing.Three

def TrueWord (x : Pick) (w : Word) := ∀ v ∈ w, Literal x v

theorem threeWord_true {x : Pick} {j : Nat} (hj : j < 280)
    (one : One (x (3*j)) (x (3*j+1)) (x (3*j+2))) :
    ∃ n < 3, TrueWord x (threeWord j n) := by
  have h0 : 3*j < 840 := by omega
  have h1 : 3*j+1 < 840 := by omega
  have h2 : 3*j+2 < 840 := by omega
  rcases one with a | a | a
  · refine ⟨0,by decide,?_⟩
    simpa [TrueWord, threeWord, literal_iff h0, literal_iff h1, literal_iff h2] using a
  · refine ⟨1,by decide,?_⟩
    simpa [TrueWord, threeWord, literal_iff h0, literal_iff h1, literal_iff h2] using a
  · refine ⟨2,by decide,?_⟩
    simpa [TrueWord, threeWord, literal_iff h0, literal_iff h1, literal_iff h2] using a

namespace Candidate
variable (C : Candidate) {h j : Nat}

theorem suffix_word (tc : TinyChecks) (hh : h < 12) (hj : j < 280) :
    ∃ n < 3, TrueWord (C.pick h) (threeWord j n) :=
  threeWord_true hj (C.one tc hh hj)

theorem fits_suffix (tc : TinyChecks) (hh : h < 12) (hj : j < 280) :
    FitsAt table.grid (C.pick h) j (at0 table.init j) := by
  obtain ⟨n,hn,p⟩ := C.suffix_word tc hh hj
  have clause := List.all_eq_true.mp (List.all_eq_true.mp tc.suffix j
    (List.mem_range.mpr hj)) n (List.mem_range.mpr hn)
  exact ⟨_,List.contains_iff_mem.mp clause,p⟩

theorem fits_given (tc : TinyChecks) (hh : h < 12) {w : Word} {k : Nat}
    (p : TrueWord (C.pick h) w) (ok : accounted w k = true) :
    FitsAt table.grid (C.pick h) k (at0 table.init k) := by
  rcases Bool.or_eq_true _ _ |>.mp ok with ok | no
  · obtain ⟨z,hz,sub⟩ := List.any_eq_true.mp ok
    exact ⟨z,hz,fun v hv => p v (List.contains_iff_mem.mp (List.all_eq_true.mp sub v hv))⟩
  · obtain ⟨j,hj,clash⟩ := List.any_eq_true.mp no
    obtain ⟨n,hn,word⟩ := C.suffix_word tc hh (List.mem_range.mp hj)
    have contra := List.all_eq_true.mp clash n (List.mem_range.mpr hn)
    obtain ⟨v,hv,opposite⟩ := List.any_eq_true.mp contra
    exact False.elim (no_flip (word v hv) (p _ (List.contains_iff_mem.mp opposite)))

theorem true_word (tc : TinyChecks) (hh : h < 12) (rs : List Row)
    (good : ∀ r ∈ rs, Even r) :
    TrueWord (C.pick h) (asWord h rs (rs.map (live C.t))) := by
  induction rs with
  | nil => simp [TrueWord,asWord]
  | cons r rs ih =>
    have er := good _ List.mem_cons_self
    have hi := (mark tc hh er).small
    have here := (literal_iff hi _).mpr (C.mark_live tc hh er)
    intro v hv
    change v ∈ lit (label h r) (live C.t r) ::
      asWord h rs (rs.map (live C.t)) at hv
    rcases List.mem_cons.mp hv with rfl | hv
    · exact here
    · exact ih (fun a ha => good a (List.mem_cons_of_mem r ha)) v hv

theorem fits_joint (tc : TinyChecks) (hh : h < 12) (hj : j < 280) :
    FitsAt table.grid (C.pick h) (280+j) (at0 table.init (280+j)) := by
  have z := List.all_eq_true.mp (List.all_eq_true.mp tc.joint h (List.mem_range.mpr hh))
    j (List.mem_range.mpr hj)
  obtain ⟨a,b⟩ := Bool.and_eq_true _ _ |>.mp z
  have good := C.true_word tc hh (sites (jointAt h j))
    (fun r hr => of_decide_eq_true (List.all_eq_true.mp a r hr))
  exact C.fits_given tc hh good (List.all_eq_true.mp b _
    (C.circuit.legal C.valid (jointAt h j)))

theorem fits (tc : TinyChecks) (hh : h < 12) :
    Fits table.grid (C.pick h) table.init := by
  refine ⟨tc.size, ?_⟩
  intro k hk
  by_cases small : k < 280
  · exact C.fits_suffix tc hh small
  · have eq : k = 280 + (k-280) := by omega
    have proof := C.fits_joint tc hh (show k-280 < 280 by omega)
    rw [← eq] at proof
    exact proof

end Candidate
end Ringing.Three
