import SixTotals

/-! Derive the part end from an arbitrary repeated list of sixes. -/
namespace Ringing

def rounds : Row := ⟨0,1,2,3,4,5,6⟩

theorem complete : ∀ b : Bell, b ∈ rounds.entries := by decide

theorem valid_mem {r : Row} (h : Valid r) (b : Bell) : b ∈ r.entries := by
  apply Classical.byContradiction
  intro hn
  have hs : b :: r.entries ⊆ rounds.entries := fun {x} _ => complete x
  have m := (List.nodup_cons.mpr ⟨hn,h⟩).length_le_of_subset hs
  exact (by decide : ¬8 ≤ 7) m

theorem spare {l : List Bell} (h : l.length < 7) : ∃ b : Bell, b ∉ l := by
  apply Classical.byContradiction
  intro hn
  have hs : rounds.entries ⊆ l := by
    intro b _
    apply Classical.byContradiction
    intro hb
    exact hn ⟨b,hb⟩
  have m := (show rounds.entries.Nodup by decide).length_le_of_subset hs
  exact (Nat.not_le_of_lt h) m

/-- A position is numbered from 0 here. -/
def bell (r : Row) (i : Bell) : Bell :=
  if i = 0 then r.a else if i = 1 then r.b else if i = 2 then r.c else
  if i = 3 then r.d else if i = 4 then r.e else if i = 5 then r.f else r.g

def pos (r : Row) (a : Bell) : Bell :=
  if a = r.a then 0 else if a = r.b then 1 else if a = r.c then 2 else
  if a = r.d then 3 else if a = r.e then 4 else if a = r.f then 5 else 6

theorem cases7 (i : Bell) :
    i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 := by
  revert i
  decide

theorem pos_bell {r : Row} (hv : Valid r) (i : Bell) : pos r (bell r i) = i := by
  simp [Valid, Row.entries] at hv
  rcases cases7 i with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
    simp [bell, pos] <;> grind

theorem bell_pos {r : Row} (hv : Valid r) (b : Bell) : bell r (pos r b) = b := by
  have h := valid_mem hv b
  simp [Row.entries] at h
  unfold pos
  split <;> simp [bell] <;> grind

theorem bell_rename (r : Row) (g : Bell → Bell) (i : Bell) :
    bell (rename g r) i = g (bell r i) := by
  rcases cases7 i with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem row_ext {r s : Row} (h : ∀ i, bell r i = bell s i) : r = s := by
  have a : r.a = s.a := h 0
  have b : r.b = s.b := h 1
  have c : r.c = s.c := h 2
  have d : r.d = s.d := h 3
  have e : r.e = s.e := h 4
  have f : r.f = s.f := h 5
  have g : r.g = s.g := h 6
  cases r; cases s
  simp_all

theorem pos_injective {r : Row} (h : Valid r) : Function.Injective (pos r) := by
  intro a b he
  rw [← bell_pos h a, ← bell_pos h b, he]

theorem part_end {r : Row} (h : Valid r) (t : Row) : ∃ g, t = rename g r := by
  refine ⟨fun a => bell t (pos r a), row_ext ?_⟩
  intro i
  rw [bell_rename, pos_bell h]

theorem rows_append (r : Row) (u v : List Six) :
    rows r (u ++ v) = rows r u ++ rows (finish r u) v := by
  induction u generalizing r with
  | nil => simp [rows, finish]
  | cons a u ih => simp only [List.cons_append, rows, ih, List.append_assoc, finish]

theorem finish_append (r : Row) (u v : List Six) :
    finish r (u ++ v) = finish (finish r u) v := by
  induction u generalizing r with
  | nil => rfl
  | cons a u ih => simp only [List.cons_append, finish, ih]

def power (g : Bell → Bell) : Nat → Bell → Bell
  | 0, b => b
  | n+1, b => g (power g n b)

theorem finish_power {r : Row} {g : Bell → Bell} {w : List Six}
    (h : finish r w = rename g r) (n : Nat) :
    finish r (repeatPart w n) = rename (power g n) r := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [repeatPart, finish_append, h, finish_rename, ih]
    rfl

theorem Exact.period {n : Nat} {r : Row} {g : Bell → Bell} {w : List Six}
    (ex : Exact n g r w) (b : Bell) : power g n b = b := by
  have h := ex.round
  rw [finish_power ex.endPart] at h
  have e := congrArg (fun s => bell s (pos r b)) h
  simp only [bell_rename, bell_pos ex.start] at e
  exact e

theorem Exact.moves {n : Nat} {r : Row} {g : Bell → Bell} {w : List Six}
    (ex : Exact (n+2) g r w) : ∃ a, g a ≠ a := by
  apply Classical.byContradiction
  intro hn
  have he : rename g r = r := by
    apply row_ext
    intro i
    rw [bell_rename]
    apply Classical.byContradiction
    intro hb
    exact hn ⟨_,hb⟩
  have full := ex.extent
  have hx := full.once
  have h := (full.full r).mpr ex.start
  cases w with
  | nil =>
    have empty : ∀ k, repeatPart [] k = [] := by
      intro k; induction k <;> simp_all [repeatPart]
    simp [empty, rows] at h
  | cons s w =>
    have start_mem : r ∈ rows r (s :: w) := by simp [rows, sixRows]
    rw [repeatPart, rows_append, ex.endPart, he, repeatPart, rows_append] at hx
    exact (List.nodup_append.mp hx).2.2 r start_mem r
      (List.mem_append.mpr (Or.inl start_mem)) rfl

/-- The problem statement needs no prescribed relabelling or order. -/
structure RepeatedExtent (n : Nat) (r : Row) (w : List Six) : Prop where
  start : Valid r
  round : finish r (repeatPart w n) = r
  extent : AllRows (rows r (repeatPart w n))

theorem RepeatedExtent.part {n : Nat} {r : Row} {w : List Six}
    (ex : RepeatedExtent n r w) : ∃ g, Exact n g r w := by
  obtain ⟨g, endPart⟩ := part_end ex.start (finish r w)
  exact ⟨g, ex.start, endPart, ex.round, ex.extent⟩

end Ringing
