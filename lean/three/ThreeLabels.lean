module
public import ThreeTests

@[expose] public section
/-! Interpret the row numbers and the twelve choices of numbering. -/
set_option autoImplicit false
namespace Ringing.Three

structure LabelFacts (h : Nat) (r : Row) : Prop where
  small : label h r < 840
  representative : together (vertex h (label h r)) r = true
  same : label h (turn r) = label h r
  same2 : label h (turn (turn r)) = label h r
  p : (arc h (label h r)).p = label h (plain r)
  b : (arc h (label h r)).b = label h (bob r)
  altB : (arc h (label h r)).altB = label h (beforeP (bob r))
  altP : (arc h (label h r)).altP = label h (beforeB (plain r))
  deltaP : phase (plain r) = (phase r + (arc h (label h r)).delta) % 3
  deltaB : phase (bob r) = (phase r + (arc h (label h r)).delta) % 3

variable {h i j : Nat} {r : Row}

theorem mark (tc : TinyChecks) (hh : h < 12) (er : Even r) : LabelFacts h r := by
  have ht := checked_rows tc.labels r
  simp only [labelTest, er, decide_true, Bool.not_true, Bool.false_or] at ht
  have p := List.all_eq_true.mp ht h (List.mem_range.mpr hh)
  simp only [labelled, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at p
  rcases p with ⟨⟨⟨⟨⟨⟨⟨⟨⟨a,b⟩,c⟩,d⟩,e⟩,f⟩,g⟩,k⟩,m⟩,n⟩
  exact ⟨a,b,c,d,e,f,g,k,m,n⟩

theorem vertex_ok (tc : TinyChecks) (hh : h < 12) (hi : i < 840) :
    Even (vertex h i) ∧ label h (vertex h i) = i := by
  have p := List.all_eq_true.mp (List.all_eq_true.mp tc.vertices h (List.mem_range.mpr hh))
    i (List.mem_range.mpr hi)
  simpa only [Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] using p

theorem row_ok (tc : TinyChecks) (vr : Valid r) :
    (sign r = 1 ∨ sign (rename (pos swapBlocks) r) = 1) ∧
    (sign r ≠ 1 ∨ phase (turn r) = (phase r + 1) % 3) := by
  have ht := checked_rows tc.rows r
  unfold Valid at vr
  simpa only [rowTest, vr, decide_true, Bool.not_true, Bool.false_or, Bool.and_eq_true,
    Bool.or_eq_true, beq_iff_eq, bne_iff_ne] using ht

theorem make_candidate {w : List Six} (tc : TinyChecks) (slow : Erin w)
    (ex : Exact 3 standard3 r w) : Nonempty Candidate := by
  rcases (row_ok tc ex.start).1 with even | odd
  · exact ⟨r,w,⟨ex.start, even⟩,slow,ex⟩
  · have v : Valid swapBlocks := by unfold Valid; decide
    have commute : ∀ b, pos swapBlocks (standard3 b) = gen (pos swapBlocks b) := by decide
    have vs := valid_relabel ex.start (pos_injective v)
    refine ⟨rename (pos swapBlocks) r,w,⟨vs,odd⟩,slow,vs,?_,?_,?_⟩
    · rw [finish_rename, ex.endPart]
      simp only [rename,commute]
    · rw [finish_rename, ex.round]
    · rw [rows_rename]
      exact relabel_extent ex.extent v

namespace Candidate
variable (C : Candidate)

def pick (h : Nat) : Pick := fun i => i < 840 && live C.t (vertex h i)

theorem off (h : Nat) (i : Nat) (hi : 840 ≤ i) : C.pick h i = false := by
  simp [pick,show ¬i < 840 by omega]

theorem mark_live (tc : TinyChecks) (hh : h < 12) (er : Even r) :
    C.pick h (label h r) = live C.t r := by
  have facts := mark tc hh er
  apply Bool.eq_iff_iff.mpr
  simp only [pick, facts.small, decide_true, Bool.true_and, live_iff]
  exact C.invariant facts.representative

theorem mark_iff (tc : TinyChecks) (hh : h < 12) (er : Even r) :
    C.pick h (label h r) = true ↔ r ∈ src C.t := by
  rw [C.mark_live tc hh er,live_iff]

theorem one (tc : TinyChecks) (hh : h < 12) (hj : j < 280) :
    One (C.pick h (3*j)) (C.pick h (3*j+1)) (C.pick h (3*j+2)) := by
  have p := List.all_eq_true.mp (List.all_eq_true.mp tc.order h (List.mem_range.mpr hh))
    j (List.mem_range.mpr hj)
  simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq, beq_iff_eq] at p
  obtain ⟨⟨e1,e2⟩,a⟩ := p
  obtain ⟨e0,l0⟩ := vertex_ok tc hh (show 3*j < 840 by omega)
  have u := C.rotations e0
  rw [← C.mark_live tc hh e0, ← C.mark_live tc hh e1, ← C.mark_live tc hh e2, l0] at u
  rcases a with ⟨l1,l2⟩ | ⟨l1,l2⟩
  · rw [l1,l2] at u
    exact u
  · rw [l1,l2] at u
    exact u.swap

theorem triple (tc : TinyChecks) (hh : h < 12) : Triple (C.pick h) := by
  intro j hj
  have u := C.one tc hh hj
  unfold One at u
  grind

theorem same_label (tc : TinyChecks) (hh : h < 12) {a b : Row}
    (eb : Even b) (hab : together a b = true) : label h a = label h b := by
  rcases together_iff.mp hab with rfl | rfl | rfl
  · rfl
  · exact (mark tc hh eb).same
  · exact (mark tc hh eb).same2

theorem label_perm (tc : TinyChecks) (hh : h < 12) :
    (C.part.map (label h)).Perm (selected (C.pick h)) := by
  have nd : (C.part.map (label h)).Nodup := by
    apply List.pairwise_map.mpr
    apply List.Pairwise.imp_of_mem _ C.once
    intro a b ha hb ne eq
    have A := (mark tc hh (C.even a (C.part_mem _ ha))).representative
    have B := (mark tc hh (C.even b (C.part_mem _ hb))).representative
    rw [eq] at A
    exact ne (C.unique ha hb (same_orbit A B))
  apply (List.perm_ext_iff_of_nodup nd (List.nodup_range.sublist List.filter_sublist)).mpr
  intro i
  simp only [List.mem_map, List.mem_filter, List.mem_range]
  constructor
  · rintro ⟨a,ha,rfl⟩
    have p := C.part_mem a ha
    have er := C.even a p
    exact ⟨(mark tc hh er).small,(C.mark_iff tc hh er).mpr p⟩
  · rintro ⟨hi,hs⟩
    have hv : vertex h i ∈ src C.t := by
      simpa only [pick,hi,decide_true,Bool.true_and,live_iff] using hs
    obtain ⟨b,hb,eq⟩ := (C.member _).mp hv
    have e := same_label tc hh (C.even _ (C.part_mem _ hb)) eq
    exact ⟨b,hb,e.symm.trans (vertex_ok tc hh hi).2⟩

end Candidate
end Ringing.Three
