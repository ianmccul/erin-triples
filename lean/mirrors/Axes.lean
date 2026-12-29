module
public import Reversed

@[expose] public section
/-! Reverse the five internal changes of every six and then rename.
One transposition leaves nothing fixed. Three transpositions fix
24 starts. We have to test the use of the fixed joints separately. -/
set_option autoImplicit false
namespace Ringing.Mirror
open Three Join

def single : Name := perm (decimal 2134567)
def triple : Name := perm (decimal 1325476)
def reflect (g : Name) (a : Row) := rename g (back a)
def axis := reflect triple

def Reversible (g : Name) (t : Trail) := ∀ a, a ∈ src t ↔ reflect g a ∈ src t

variable {g : Name} {t : Trail} {a b : Row}

theorem refl_twice (inv : ∀ b, g (g b) = b) (a : Row) :
    reflect g (reflect g a) = a := by simp only [reflect,back,rename,inv]

theorem reflects_step (g : Name) (p : b = plain a ∨ b = bob a) :
    reflect g a = plain (reflect g b) ∨ reflect g a = bob (reflect g b) := by
  rcases p with rfl|rfl
  · exact .inl rfl
  · exact .inr rfl

theorem fixed_start (rev : Reversible g t) (c : Cover t) (v : Even a)
    (p : reflect g a = a) : a ∈ src t := by
  have q : reflect g (rotateFront a) = rotateFront (rotateFront a) := by
    exact congrArg (fun b => rotateFront (rotateFront b)) p
  have z := c.rotates a v
  have eq := rev (rotateFront a)
  rw [q] at eq
  simp only [Three.One,live,decide_eq_true_eq,decide_eq_false_iff_not] at z
  grind

theorem all_fixed (rev : Reversible g t) (c : Cover t) (ok : allTest = true) :
    (fixes (reflect g) (src t)).Perm (fixes (reflect g) allStarts) := by
  simp only [allTest,Bool.and_eq_true,decide_eq_true_eq] at ok
  obtain ⟨⟨nd,ev⟩,all⟩ := ok
  unfold fixes
  refine (List.perm_ext_iff_of_nodup (List.filter_sublist.nodup c.circuit.once)
    (List.filter_sublist.nodup nd)).mpr ?_
  intro a
  simp only [List.mem_filter,beq_iff_eq]
  constructor
  · rintro ⟨ha,h⟩
    have v := c.even _ ha
    have mem := checked_rows all a
    simp only [v,decide_true,Bool.not_true,Bool.false_or,List.contains_iff_mem] at mem
    exact ⟨mem,h⟩
  · rintro ⟨ha,h⟩
    exact ⟨fixed_start rev c (of_decide_eq_true (List.all_eq_true.mp ev _ ha)) h,h⟩

theorem sign (rev : Reversible g t) (c : Cover t) (ok : allTest = true)
    (inv : ∀ b, g (g b) = b) (k : Nat)
    (count : (fixes (reflect g) allStarts).length = 4*k)
    (avoids : ∀ a ∈ src t, clockKey (plain a) ≠ clockKey (reflect g a)) :
    blocks t = false := by
  have v : Reflection (reflect g) t :=
    ⟨⟨refl_twice inv,c.circuit.once,rev⟩,c,fun a b h =>
      reflects_step _ (c.circuit.slow a b h),avoids⟩
  exact v.even ⟨k,(all_fixed rev c ok).length_eq.trans count⟩

def freeCheck := allRowsCheck (fun r => !decide (Even r) ||
  clockKey (plain r) != clockKey (reflect single r))

theorem one_swap (c : Cover t) (ok : allTest = true) (free : freeCheck = true)
    (count : (fixes (reflect single) allStarts).length = 0)
    (rev : Reversible single t) : blocks t = false := by
  apply sign rev c ok (by decide) 0 count
  intro a ha
  have p := checked_rows free a
  simpa only [c.even _ ha,decide_true,Bool.not_true,Bool.false_or,bne_iff_ne] using p

theorem active (c : Cover t) (ok : allTest = true)
    (count : (fixes axis allStarts).length = 24)
    (rev : Reversible triple t) (odd : blocks t = true) :
    ∃ a ∈ src t, clockKey (plain a) = clockKey (axis a) := by
  apply Classical.byContradiction
  intro h
  have even := sign rev c ok (by decide) 6 count
    (fun a ha h' => h ⟨a,ha,h'⟩)
  exact Bool.noConfusion (odd.symm.trans even)

#print axioms active
end Ringing.Mirror
