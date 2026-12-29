module
public import ThreeWalk

@[expose] public section
/-! Why each suffix contributes exactly one start. -/
set_option autoImplicit false
namespace Ringing.Three

def One (x y z : Bool) : Prop :=
  (x = true ∧ y = false ∧ z = false) ∨
  (x = false ∧ y = true ∧ z = false) ∨
  (x = false ∧ y = false ∧ z = true)

theorem One.swap {a b c : Bool} (h : One a b c) : One a c b := by
  unfold One at *
  grind

def live (t : Trail) (r : Row) : Bool := decide (r ∈ src t)
@[simp] theorem live_iff (t : Trail) (r : Row) : live t r = true ↔ r ∈ src t := by
  simp [live]

theorem front3 (r : Row) : rotateFront (rotateFront (rotateFront r)) = r := rfl

theorem front_ne {r : Row} (v : Valid r) : rotateFront r ≠ r := by
  intro h
  have eq : r.b = r.a := congrArg Row.a h
  simp [Valid, Row.entries, eq] at v

theorem rotations_in_six {r a : Row} {s : Six} (er : Even r)
    (ea : Even a) (ha : a ∈ sixRows r s) :
    a = r ∨ rotateFront a = r ∨ rotateFront (rotateFront a) = r := by
  let b := change (change r (x s)) (y s)
  let d := change (change b (x s)) (y s)
  have eb : Even b :=
    ⟨change_valid (change_valid er.1 _) _, (keeps er.1 _ _).trans er.2⟩
  have ed : Even d :=
    ⟨change_valid (change_valid eb.1 _) _, (keeps eb.1 _ _).trans eb.2⟩
  have nope (u : Row) (e : Even u) : a ≠ change u (x s) := by
    intro h
    exact change_sign e.1 _ (h ▸ ea.2.trans e.2.symm)
  change a ∈ [r, change r (x s), b, change b (x s), d, change d (x s)] at ha
  simp only [List.mem_cons, List.not_mem_nil, or_false, nope _ er, nope _ eb, nope _ ed,
    false_or] at ha
  rcases ha with e | e | e
  · exact Or.inl e
  · rw [e]
    rcases s with ⟨k,c⟩
    cases k
    · exact Or.inr (Or.inr rfl)
    · exact Or.inr (Or.inl rfl)
  · rw [e]
    rcases s with ⟨k,c⟩
    cases k
    · exact Or.inr (Or.inl rfl)
    · exact Or.inr (Or.inr rfl)

theorem rotations_cover {r a : Row} {w : List Six} (er : Even r)
    (ea : Even a) (ha : a ∈ rows r w) :
    a ∈ starts r w ∨ rotateFront a ∈ starts r w ∨ rotateFront (rotateFront a) ∈ starts r w := by
  induction w generalizing r with
  | nil => simp [rows] at ha
  | cons s w ih =>
    rw [rows, List.mem_append] at ha
    simp only [walk_cons, List.mem_cons]
    rcases ha with h | h
    · have aux := rotations_in_six er ea h
      grind
    · have aux := ih (even_next er s) h
      grind

theorem separate {r : Row} {w : List Six} (v : Valid r)
    (nd : (rows r w).Nodup) (a : Row) (ha : a ∈ starts r w) :
    rotateFront a ∉ starts r w := by
  induction w generalizing r with
  | nil => simp [walk_nil] at ha
  | cons s w ih =>
    rw [walk_cons, List.mem_cons] at ha ⊢
    rw [rows, List.nodup_append] at nd
    have first : r ∈ sixRows r s := by simp [sixRows]
    intro hb
    rcases ha with rfl | ha <;> rcases hb with hb | hb
    · exact front_ne v hb
    · exact nd.2.2 _ (rotate_six _ _ _ first) _ (start_row hb) rfl
    · exact nd.2.2 _ first _ (rotate_part _ _ _ (start_row ha)) hb.symm
    · exact ih (next_valid v s) nd.2.1 ha hb

theorem front_one {r : Row} {w : List Six} (er : Even r)
    (e : AllRows (rows r w)) {a : Row} (ea : Even a) :
    One (live (trail r w) a) (live (trail r w) (rotateFront a))
        (live (trail r w) (rotateFront (rotateFront a))) := by
  have p := rotations_cover er ea ((e.full _).mpr ea.1)
  have q := separate er.1 e.once a
  have z := separate er.1 e.once (rotateFront a)
  have u := separate er.1 e.once (rotateFront (rotateFront a))
  simp only [front3] at u
  simp only [One,live,decide_eq_true_eq,decide_eq_false_iff_not]
  unfold starts at p q z u
  grind

end Ringing.Three
