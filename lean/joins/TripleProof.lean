module
public import TripleBoard

@[expose] public section
/-! Transfer the tested exclusions to the starts of an arbitrary cover. -/
set_option autoImplicit false
namespace Ringing.Triplet
open Three Join

variable {b : Board} {t : Trail} {r : Row} {i n k : Nat} {xs : List Row}

theorem sheet0 : sheet 0 ∈ sheets :=
  List.mem_map.mpr ⟨0,List.mem_range.mpr (by decide),rfl⟩

theorem in_sheet (tc : Checked) (hb : b ∈ sheets) (hi : i < 840) :
    Even (b.row i) ∧ b.idOf (b.row i) = i := by
  have p := List.all_eq_true.mp tc.labels b hb
  obtain ⟨_,l⟩ := Bool.and_eq_true _ _ |>.mp p
  simpa only [Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] using
    List.all_eq_true.mp l i (List.mem_range.mpr hi)

theorem good (tc : Checked) (hb : b ∈ sheets) : b.Good := by
  have p := List.all_eq_true.mp tc.labels b hb
  simp only [approved,Bool.and_eq_true] at p
  obtain ⟨⟨⟨⟨l,m⟩,s⟩,j⟩,_⟩ := p
  obtain ⟨h,_,rfl⟩ := List.mem_map.mp hb
  exact ⟨Nat.le_refl 280,l,m,s,j,tc.size,tc.verified⟩

theorem make_case (tc : Checked) (cover : Cover t) (symm : Stable gen t)
    (hb : b ∈ sheets) : Case b t := by
  obtain ⟨h,_,rfl⟩ := List.mem_map.mp hb
  exact ⟨good tc hb,tc.complete,cover,symm⟩

def bobs (t : Trail) : Nat → Row → Prop
  | 0, _ => True
  | n+1,r => (r,bob r) ∈ t ∧ bobs t n (bob r)

theorem short_block (h : NoSmall k t) (small : 5 ≤ k) (p : bobs t 5 r) : False := by
  let a := bob r
  let d := bob a
  let e := bob d
  let f := bob e
  have l : (r,a) ∈ t ∧ (a,d) ∈ t ∧ (d,e) ∈ t ∧ (e,f) ∈ t ∧ (f,r) ∈ t ∧ True := p
  rcases l with ⟨ra,ad,de,ef,fr,_⟩
  have all : ∀ u ∈ [r,a,d,e,f], ∃ v ∈ [r,a,d,e,f], (u,v) ∈ t := by
    intro u hu
    simp only [List.mem_cons,List.not_mem_nil,or_false] at hu
    rcases hu with rfl | rfl | rfl | rfl | rfl
    · exact ⟨a,by simp,ra⟩
    · exact ⟨d,by simp,ad⟩
    · exact ⟨e,by simp,de⟩
    · exact ⟨f,by simp,ef⟩
    · exact ⟨r,by simp,fr⟩
  exact h [r,a,d,e,f] small all r (by simp) (step_src ra)

theorem actual_bobs (c : Case b t) (start : r ∈ src t)
    (z : forcedB b (Case.pick b t) n r = true) : bobs t n r := by
  induction n generalizing r with
  | zero => trivial
  | succ n ih =>
    simp only [forcedB,Bool.and_eq_true,Bool.or_eq_true,Bool.not_eq_true'] at z
    obtain ⟨a,ha⟩ := from_src start
    have used {v} (hv : v ∈ src t) := (c.mark_iff (c.cover.even v hv)).mpr hv
    rcases c.cover.circuit.slow _ _ ha with p|p
    · subst a
      rcases z.1 with impossible | ⟨present,absent⟩
      · exact Bool.noConfusion (impossible.symm.trans (used (c.cover.circuit.step_dst ha)))
      · have real := c.cover.even _ start
        have bob_live := (c.mark_iff (even_next real ⟨.slow,.bob⟩)).mp present
        have other_live := c.cover.circuit.otherP real.1 ha bob_live
        exact Bool.noConfusion (absent.symm.trans (used other_live))
    · subst a
      exact ⟨ha,ih (c.cover.circuit.step_dst ha) z.2⟩

theorem survives (tc : Checked) (hb : b ∈ sheets) (c : Case b t)
    (parity : blocks t = true) (small : 5 ≤ k) (large : NoSmall k t) :
    reject (Case.pick b t) = false := by
  apply Bool.eq_false_iff.mpr
  intro z
  have test := List.all_eq_true.mp z b hb
  rcases Bool.or_eq_true _ _ |>.mp test with short | even
  · obtain ⟨i,hi,ok⟩ := List.any_eq_true.mp short
    obtain ⟨x,y⟩ := Bool.and_eq_true _ _ |>.mp ok
    obtain ⟨e,p⟩ := in_sheet tc hb (List.mem_range.mp hi)
    have chosen := c.mark_iff e
    rw [p] at chosen
    exact short_block large small (actual_bobs c (chosen.mp x) y)
  · exact Bool.noConfusion (parity.symm.trans (c.parity even))

theorem model (tc : Checked) (hb : b ∈ sheets) (c : Case b t)
    (parity : blocks t = true) (small : 5 ≤ k) (large : NoSmall k t) :
    Model (Case.pick b t) := by
  have alive := survives tc hb c parity small large
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp hb
  exact ⟨tc.verified,c.fits,c.off,c.triple,alive⟩

theorem reduction (tc : Checked) (done : ClosedList roots) (cover : Cover t)
    (parity : blocks t = true) (small : 5 ≤ k) (large : NoSmall k t) :
    ¬ Stable gen t := by
  intro symm
  have c := make_case tc cover symm sheet0
  have small6 : ∀ i ∈ sixSlots, i < 280 := by simp [sixSlots]
  obtain ⟨s,hs,hits⟩ := setting c.triple sixSlots small6
  obtain ⟨b,hb,p⟩ := List.any_eq_true.mp (List.all_eq_true.mp tc.cover s hs)
  obtain ⟨z,hz,hits'⟩ := List.any_eq_true.mp p
  have d := make_case tc cover symm hb
  apply done z hz _ (model tc hb d parity small large)
  intro i hi
  have check := List.all_eq_true.mp hits' i hi
  simp only [Bool.and_eq_true,decide_eq_true_eq,List.contains_iff_mem] at check
  obtain ⟨small_i,covered⟩ := check
  obtain ⟨e,q⟩ := in_sheet tc hb small_i
  have started := (c.mark_iff e).mp (hits _ covered)
  have actual := (d.mark_iff e).mpr started
  rw [q] at actual
  exact (literal_iff small_i true).mpr actual

theorem no_triplet (tc : Checked) (done : ClosedList roots) (c : Collection k n t xs)
    (e : AllRows xs) (large : 5 ≤ k) (hn : odd n = true) : ¬ Stable gen t := by
  obtain ⟨p,q⟩ := c.count e.once
  exact reduction tc done (p.cover e) (q.trans hn) large (c.no_small p.circuit)

#print axioms no_triplet
end Ringing.Triplet
