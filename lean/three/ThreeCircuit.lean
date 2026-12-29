module
public import ThreeLabels

@[expose] public section
/-!
Two independent necessary tests at a leaf of the search. The phase
difference from beginning to end of a part telescopes. A proper cut
closed under all possible steps contradicts the round block.
-/
set_option autoImplicit false
namespace Ringing.Three

theorem equal_sums {a b : List Nat} (eq : a.Perm b) : a.sum = b.sum := by
  induction eq with
  | nil => rfl
  | cons u _ ih => simp only [List.sum_cons,ih]
  | swap => simp only [List.sum_cons]; omega
  | trans _ _ ih jh => exact ih.trans jh

variable {r : Row} {w : List Six} {h : Nat}

theorem telescope (tc : TinyChecks) (hh : h < 12) (er : Even r) (slow : Erin w) :
    phase (finish r w) % 3 =
    (phase r + ((starts r w).map fun a => (arc h (label h a)).delta).sum) % 3 := by
  induction w generalizing r with
  | nil => simp [finish,walk_nil]
  | cons s w ih =>
    have step : phase (nextRow r s) = (phase r + (arc h (label h r)).delta) % 3 := by
      have k := slow s List.mem_cons_self
      rcases s with ⟨a,b⟩
      change a = Kind.slow at k
      subst a
      cases b
      · exact (mark tc hh er).deltaP
      · exact (mark tc hh er).deltaB
    rw [finish, walk_cons, List.map_cons, List.sum_cons, ih (even_next er s)
        (fun u hu => slow u (List.mem_cons_of_mem s hu)), step]
    omega

/-- Propagate a property around an arbitrary walk. If it holds at
the beginning it holds throughout. If it holds anywhere it holds
at the finish. -/
theorem follow (f : Row → Prop)
    (step : ∀ a b, (a,b) ∈ trail r w → f a → f b) :
    (f r → f (finish r w) ∧ ∀ a ∈ starts r w, f a) ∧
    (∀ a ∈ starts r w, f a → f (finish r w)) := by
  induction w generalizing r with
  | nil => simp [finish,walk_nil]
  | cons s w ih =>
    rw [trail] at step
    obtain ⟨first,last⟩ := ih (r := nextRow r s)
      (fun a b h => step a b (List.mem_cons_of_mem _ h))
    have go (p : f r) := first (step _ _ List.mem_cons_self p)
    rw [finish, walk_cons]
    constructor
    · intro fr
      refine ⟨(go fr).1, ?_⟩
      intro a ha
      rcases List.mem_cons.mp ha with rfl | ha
      · exact fr
      · exact (go fr).2 a ha
    · intro a ha fa
      rcases List.mem_cons.mp ha with rfl | ha
      · exact (go fa).1
      · exact last a ha fa

namespace Candidate
variable (C : Candidate)

theorem shift (tc : TinyChecks) (hh : h < 12) : displacement h (C.pick h) = 1 := by
  have endPart : finish C.r C.w = turn C.r := C.ex.endPart
  have change := (row_ok tc C.er.1).2.resolve_left (fun ne => ne C.er.2)
  have s := telescope tc hh C.er C.slow
  rw [endPart,change] at s
  have eq := equal_sums ((C.label_perm tc hh).map (fun i => (arc h i).delta))
  rw [List.map_map] at eq
  unfold displacement
  rw [← eq]
  simp only [Function.comp_def,part]
  omega

theorem actualP (tc : TinyChecks) (hh : h < 12) (p : (r,plain r) ∈ C.t) :
    possibleP (C.pick h) (arc h (label h r)) = true := by
  have er := C.even _ (step_src p)
  have z := mark tc hh er
  have eb : Even (bob r) := even_next er _
  have ep := C.circuit.step_dst p
  simp only [possibleP,z.p,z.b,z.altB,Bool.and_eq_true,Bool.or_eq_true,Bool.not_eq_true']
  refine ⟨(C.mark_iff tc hh (C.even _ ep)).mpr ep,?_⟩
  cases hb : C.pick h (label h (bob r)) with
  | false => exact Or.inl rfl
  | true =>
    have a := C.circuit.otherP er.1 p ((C.mark_iff tc hh eb).mp hb)
    exact Or.inr ((C.mark_iff tc hh (C.even _ a)).mpr a)

theorem actualB (tc : TinyChecks) (hh : h < 12) (b : (r,bob r) ∈ C.t) :
    possibleB (C.pick h) (arc h (label h r)) = true := by
  have er := C.even _ (step_src b)
  have z := mark tc hh er
  have ep : Even (plain r) := even_next er _
  have eb := C.circuit.step_dst b
  simp only [possibleB,z.p,z.b,z.altP,Bool.and_eq_true,Bool.or_eq_true,Bool.not_eq_true']
  refine ⟨(C.mark_iff tc hh (C.even _ eb)).mpr eb,?_⟩
  cases hp : C.pick h (label h (plain r)) with
  | false => exact Or.inl rfl
  | true =>
    have a := C.circuit.otherB er.1 b ((C.mark_iff tc hh ep).mp hp)
    exact Or.inr ((C.mark_iff tc hh (C.even _ a)).mpr a)

theorem selected_label (tc : TinyChecks) (hh : h < 12) (ha : r ∈ src C.t) :
    label h r ∈ selected (C.pick h) := by
  have er := C.even r ha
  exact List.mem_filter.mpr ⟨List.mem_range.mpr (mark tc hh er).small,
    (C.mark_iff tc hh er).mpr ha⟩

theorem unlabel {i : Nat} (hi : i ∈ selected (C.pick h)) :
    vertex h i ∈ src C.t := by
  have p := (List.mem_filter.mp hi).2
  exact (live_iff _ _).mp ((Bool.and_eq_true _ _).mp p).2

theorem no_cut (tc : TinyChecks) (hh : h < 12) (z : Vec) :
    closed h (C.pick h) z = false := by
  apply Bool.eq_false_iff.mpr
  intro closedSet
  simp only [closed,Bool.and_eq_true,List.any_eq_true,List.all_eq_true,
    Bool.or_eq_true,Bool.not_eq_true'] at closedSet
  obtain ⟨⟨⟨i,hi,yes⟩,⟨j,hj,no⟩⟩,ok⟩ := closedSet
  let f := fun a => inside z (label h a) = true
  have stays : ∀ a b, (a,b) ∈ C.t → f a → f b := by
    intro a b step fa
    have ha := step_src step
    have info := mark tc hh (C.even a ha)
    have both := (ok _ (C.selected_label tc hh ha)).resolve_left (by
      unfold f at fa
      simp [fa])
    rcases C.circuit.slow _ _ step with rfl | rfl
    · have out := both.1.resolve_left (by simp [C.actualP tc hh step])
      rw [info.p] at out
      exact out
    · have out := both.2.resolve_left (by simp [C.actualB tc hh step])
      rw [info.b] at out
      exact out
  have eqi := (vertex_ok tc hh (List.mem_range.mp (List.mem_filter.mp hi).1)).2
  have eqj := (vertex_ok tc hh (List.mem_range.mp (List.mem_filter.mp hj).1)).2
  have fi : f (vertex h i) := by simp only [f,eqi,yes]
  have both := follow (r := C.r) (w := C.all) f stays
  have last := both.2 _ (C.unlabel hi) fi
  have round : finish C.r C.all = C.r := C.ex.round
  rw [round] at last
  have fj := (both.1 last).2 _ (C.unlabel hj)
  simp only [f,eqj,no,Bool.false_eq_true] at fj

theorem survives (tc : TinyChecks) (hh : h < 12) : bad (C.pick h) = false := by
  apply Bool.eq_false_iff.mpr
  intro fail
  have aux := List.all_eq_true.mp fail h (List.mem_range.mpr hh)
  simp [blocked,C.no_cut tc hh,C.shift tc hh] at aux

end Candidate
end Ringing.Three
