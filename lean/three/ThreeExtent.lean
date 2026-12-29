module
public import ThreeJoints

@[expose] public section
/-! The three renamed parts. The starts in the first part contain
one representative of every selected orbit. -/
set_option autoImplicit false
namespace Ringing.Three

def together (a b : Row) : Bool :=
  a == b || a == turn b || a == turn (turn b)

theorem together_iff {a b : Row} : together a b = true ↔
    a = b ∨ a = turn b ∨ a = turn (turn b) := by
  simp [together, or_assoc]

theorem turn3 (r : Row) : turn (turn (turn r)) = r := by
  have h : ∀ i, gen (gen (gen i)) = i := by decide
  simp only [turn,rename,h]

theorem same_orbit {a b c : Row} (p : together a b = true) (q : together a c = true) :
    together b c = true := by
  rw [together_iff] at *
  rcases p with rfl | rfl | rfl <;> rcases q with q | q | q
  · exact Or.inl q
  · exact Or.inr (Or.inl q)
  · exact Or.inr (Or.inr q)
  all_goals
    have u := congrArg turn q
    have v := congrArg turn u
    simp only [turn3] at u v
    first | exact Or.inl u | exact Or.inr (Or.inl u) | exact Or.inr (Or.inr u) |
      exact Or.inl v | exact Or.inr (Or.inl v) | exact Or.inr (Or.inr v)

structure Candidate where
  r : Row
  w : List Six
  er : Even r
  slow : Erin w
  ex : Exact 3 gen r w

namespace Candidate
variable (C : Candidate)

def all := repeatPart C.w 3
def t := trail C.r C.all
def part := starts C.r C.w
theorem whole : AllRows (rows C.r C.all) := C.ex.extent
theorem full_slow : Erin C.all := by
  intro s hs
  apply C.slow s
  simp [all,repeatPart] at hs
  exact hs

theorem circuit : Circuit C.t where
  once := distinct C.whole.once
  round := returns C.ex.round
  slow := fun _ _ => only_steps C.full_slow

theorem even (a : Row) (h : a ∈ src C.t) : Even a := walk_even C.er h

theorem valid (a : Row) (h : a ∈ src C.t) : Valid a := (C.even a h).1

theorem rotations {a : Row} (ea : Even a) :
    One (live C.t a) (live C.t (rotateFront a)) (live C.t (rotateFront (rotateFront a))) :=
  front_one C.er C.whole ea

theorem parts : src C.t =
    C.part ++ (C.part.map turn ++ (C.part.map turn).map turn) := by
  change starts C.r (repeatPart C.w 3) = _
  rw [repeatPart, repeatPart, repeatPart, repeatPart, List.append_nil,
      walk_append, C.ex.endPart, walk_append, finish_rename, C.ex.endPart,
      walk_rename, walk_rename, walk_rename]
  rfl

theorem member (a : Row) : a ∈ src C.t ↔ ∃ b ∈ C.part, together a b = true := by
  rw [C.parts, List.mem_append, List.mem_append]
  constructor
  · rintro (ha | ha | ha)
    · exact ⟨a,ha,together_iff.mpr (Or.inl rfl)⟩
    · obtain ⟨b,hb,rfl⟩ := List.mem_map.mp ha
      exact ⟨b,hb,together_iff.mpr (Or.inr (Or.inl rfl))⟩
    · obtain ⟨b,hb,rfl⟩ := List.mem_map.mp ha
      obtain ⟨d,hd,rfl⟩ := List.mem_map.mp hb
      exact ⟨d,hd,together_iff.mpr (Or.inr (Or.inr rfl))⟩
  · rintro ⟨b,hb,h⟩
    rcases together_iff.mp h with rfl | rfl | rfl
    · exact Or.inl hb
    · exact Or.inr (Or.inl (List.mem_map.mpr ⟨_,hb,rfl⟩))
    · exact Or.inr (Or.inr (List.mem_map.mpr ⟨_,List.mem_map.mpr ⟨_,hb,rfl⟩,rfl⟩))

theorem part_mem (a : Row) (ha : a ∈ C.part) : a ∈ src C.t :=
  (C.member a).mpr ⟨a,ha,together_iff.mpr (Or.inl rfl)⟩

theorem invariant {a b : Row} (h : together a b = true) :
    a ∈ src C.t ↔ b ∈ src C.t := by
  rw [C.member, C.member]
  constructor
  · rintro ⟨d,hd,p⟩
    exact ⟨d,hd,same_orbit h p⟩
  · rintro ⟨d,hd,p⟩
    have r : together a a = true := together_iff.mpr (Or.inl rfl)
    exact ⟨d,hd,same_orbit (same_orbit h r) p⟩

theorem once : C.part.Nodup := by
  have h := C.circuit.once
  rw [C.parts] at h
  exact (List.nodup_append.mp h).1

theorem unique {a b : Row} (ha : a ∈ C.part) (hb : b ∈ C.part)
    (h : together a b = true) : a = b := by
  have p := C.circuit.once
  rw [C.parts, List.nodup_append] at p
  rcases together_iff.mp h with h | h | h
  · exact h
  · exact False.elim (p.2.2 a ha _ (List.mem_append.mpr (Or.inl
      (List.mem_map.mpr ⟨b,hb,rfl⟩))) h)
  · exact False.elim (p.2.2 a ha _ (List.mem_append.mpr (Or.inr
      (List.mem_map.mpr ⟨_,List.mem_map.mpr ⟨b,hb,rfl⟩,rfl⟩))) h)

end Candidate

end Ringing.Three
