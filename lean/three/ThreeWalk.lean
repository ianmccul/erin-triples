module
public import Remaining
public import ThreeClose

@[expose] public section
/-!
Extract the directed circuit of starts from a ringing. At this
point the indexing and the search play no part. Every start has
exactly one incoming and one outgoing step, and exactly one of
each valid even row and its front rotations is a start.
-/
set_option autoImplicit false
namespace Ringing.Three

abbrev Trail := List (Row × Row)

def trail (r : Row) : List Six → Trail
  | [] => []
  | s::w => (r,nextRow r s)::trail (nextRow r s) w

def src (t : Trail) := t.map Prod.fst
def dst (t : Trail) := t.map Prod.snd
def starts (r : Row) (w : List Six) := src (trail r w)
def Even (r : Row) := Valid r ∧ sign r = 1

instance (r : Row) : Decidable (Even r) := by
  unfold Even Valid
  infer_instance

theorem walk_nil (r : Row) : starts r [] = [] := rfl

theorem walk_cons (r : Row) (s : Six) (w : List Six) :
    starts r (s::w) = r :: starts (nextRow r s) w := rfl

theorem walk_append (r : Row) (u v : List Six) :
    starts r (u ++ v) = starts r u ++ starts (finish r u) v := by
  induction u generalizing r with
  | nil => rfl
  | cons s u ih => simp only [List.cons_append, walk_cons, finish, ih]

theorem walk_rename (g : Bell → Bell) (r : Row) (w : List Six) :
    starts (rename g r) w = (starts r w).map (rename g) := by
  induction w generalizing r with
  | nil => rfl
  | cons s w ih => rw [walk_cons, next_rename, ih, walk_cons, List.map_cons]

theorem start_row {r a : Row} {w : List Six} (h : a ∈ starts r w) : a ∈ rows r w := by
  induction w generalizing r with
  | nil => simp [walk_nil] at h
  | cons s w ih =>
    rw [walk_cons, List.mem_cons] at h
    rw [rows, List.mem_append]
    exact h.imp (fun ha => by simp [ha,sixRows]) ih

theorem distinct {r : Row} {w : List Six} (h : (rows r w).Nodup) :
    (starts r w).Nodup := by
  induction w generalizing r with
  | nil => exact List.nodup_nil
  | cons s w ih =>
    rw [rows, List.nodup_append] at h
    rw [walk_cons, List.nodup_cons]
    exact ⟨fun m => h.2.2 r (by simp [sixRows]) r (start_row m) rfl, ih h.2.1⟩

theorem even_next {r : Row} (hr : Even r) (s : Six) : Even (nextRow r s) :=
  ⟨next_valid hr.1 _, (next_sign hr.1 _).trans hr.2⟩

theorem walk_even {r a : Row} {w : List Six} (hr : Even r) (h : a ∈ starts r w) :
    Even a := by
  induction w generalizing r with
  | nil => simp [walk_nil] at h
  | cons s w ih =>
    rw [walk_cons, List.mem_cons] at h
    rcases h with rfl | h
    · exact hr
    · exact ih (even_next hr s) h

theorem only_steps {r a b : Row} {w : List Six} (hw : Erin w)
    (h : (a,b) ∈ trail r w) : b = plain a ∨ b = bob a := by
  induction w generalizing r with
  | nil => simp [trail] at h
  | cons s w ih =>
    rw [trail, List.mem_cons] at h
    rcases h with h | h
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj h
      have h := hw s (by simp)
      rcases s with ⟨k,c⟩
      change k = Kind.slow at h
      subst k
      cases c
      · exact Or.inl rfl
      · exact Or.inr rfl
    · exact ih (fun u hu => hw u (by simp [hu])) h

theorem tail_identity (r : Row) (w : List Six) :
    starts r w ++ [finish r w] = r :: dst (trail r w) := by
  induction w generalizing r with
  | nil => rfl
  | cons s w ih => rw [walk_cons, List.cons_append, finish, ih]; rfl

theorem returns {r : Row} {w : List Six} (h : finish r w = r) :
    (src (trail r w)).Perm (dst (trail r w)) := by
  have t := tail_identity r w
  rw [h] at t
  suffices (r :: starts r w).Perm (r :: dst (trail r w)) from this.cons_inv
  rw [← t]
  exact List.perm_append_comm (l₁ := [r])

theorem unique_image {α β : Type} {f : α → β} {a b : α} {xs : List α}
    (h : (xs.map f).Nodup) (ha : a ∈ xs) (hb : b ∈ xs) (eq : f a = f b) : a = b := by
  induction xs with
  | nil => simp at ha
  | cons c xs ih =>
    rw [List.map_cons, List.nodup_cons] at h
    rcases List.mem_cons.mp ha with rfl | ha <;> rcases List.mem_cons.mp hb with h' | hb
    · exact h'.symm
    · exact False.elim (h.1 (List.mem_map.mpr ⟨_,hb,eq.symm⟩))
    · exact False.elim (h.1 (List.mem_map.mpr ⟨_,ha,eq.trans (congrArg f h')⟩))
    · exact ih h.2 ha hb

structure Circuit (t : Trail) : Prop where
  once : (src t).Nodup
  round : (src t).Perm (dst t)
  slow : ∀ a b, (a,b) ∈ t → b = plain a ∨ b = bob a

variable {t : Trail} {a b c : Row}

theorem Circuit.out (e : Circuit t) (ab : (a,b) ∈ t) (ac : (a,c) ∈ t) : b = c :=
  (Prod.mk.inj (unique_image (f := Prod.fst) e.once ab ac rfl)).2

theorem Circuit.incoming (e : Circuit t) (ac : (a,c) ∈ t) (bc : (b,c) ∈ t) : a = b :=
  (Prod.mk.inj (unique_image (f := Prod.snd) (e.round.nodup e.once) ac bc rfl)).1

theorem step_src (ab : (a,b) ∈ t) : a ∈ src t := List.mem_map.mpr ⟨_,ab,rfl⟩

theorem Circuit.step_dst (e : Circuit t) (ab : (a,b) ∈ t) : b ∈ src t :=
  e.round.mem_iff.mpr (List.mem_map.mpr ⟨_,ab,rfl⟩)

theorem from_src (h : a ∈ src t) : ∃ b, (a,b) ∈ t := by
  obtain ⟨⟨d,b⟩,hb,rfl⟩ := List.mem_map.mp h
  exact ⟨b,hb⟩

theorem Circuit.to_src (e : Circuit t) (h : b ∈ src t) : ∃ a, (a,b) ∈ t := by
  obtain ⟨⟨a,d⟩,ha,rfl⟩ := List.mem_map.mp (e.round.mem_iff.mp h)
  exact ⟨a,ha⟩

theorem plain_back (r : Row) : beforeP (plain r) = r := rfl
theorem bob_back (r : Row) : beforeB (bob r) = r := rfl
theorem back_plain (r : Row) : plain (beforeP r) = r := rfl
theorem back_bob (r : Row) : bob (beforeB r) = r := rfl

theorem dest_diff {r : Row} (h : Valid r) : plain r ≠ bob r := by
  intro eq
  have e : r.g = r.d := congrArg Row.e eq
  simp [Valid, Row.entries, e] at h

theorem origin_diff {r : Row} (h : Valid r) : beforeP r ≠ beforeB r := by
  intro eq
  have e : r.f = r.e := congrArg Row.d eq
  simp [Valid, Row.entries, e] at h

end Ringing.Three
