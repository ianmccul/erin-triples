import Rows

namespace Ringing

def total (f : Row → Int) : List Row → Int
  | [] => 0
  | r :: rs => f r + total f rs

theorem total_perm {xs ys : List Row} (h : xs.Perm ys) (f : Row → Int) :
    total f xs = total f ys := by
  induction h with
  | nil => rfl
  | cons a _ ih => simp only [total, ih]
  | swap => simp only [total]; omega
  | trans _ _ ih jh => exact ih.trans jh

theorem total_append (f : Row → Int) (xs ys : List Row) :
    total f (xs ++ ys) = total f xs + total f ys := by
  induction xs with
  | nil => simp [total]
  | cons a xs ih => simp only [List.cons_append, total, ih]; omega

theorem nodup_map (f : Row → Row) (h : ∀ r, f (f r) = r) {l : List Row}
    (hn : l.Nodup) : (l.map f).Nodup := by
  induction l with
  | nil => simp
  | cons r rs ih =>
    obtain ⟨h1, h2⟩ := List.nodup_cons.mp hn
    rw [List.map_cons, List.nodup_cons]
    refine ⟨?_, ih h2⟩
    intro hx
    obtain ⟨t, ht, he⟩ := List.mem_map.mp hx
    have eq := congrArg f he
    rw [h, h] at eq
    exact h1 (eq ▸ ht)

theorem AllRows.involution {l : List Row} (e : AllRows l) (f : Row → Row)
    (h : ∀ r, f (f r) = r) (v : ∀ r, Valid r → Valid (f r)) :
    (l.map f).Perm l := by
  apply (List.perm_ext_iff_of_nodup (nodup_map f h e.once) e.once).mpr
  intro r
  constructor
  · intro hx
    obtain ⟨t, ht, rfl⟩ := List.mem_map.mp hx
    exact (e.full _).mpr (v _ ((e.full _).mp ht))
  · intro hx
    exact List.mem_map.mpr ⟨f r, (e.full _).mpr (v _ ((e.full _).mp hx)), h r⟩

theorem keeps {r : Row} (hv : Valid r) (p q : Place) :
    sign (change (change r p) q) = sign r := by
  have h := change_sign hv p
  have k := change_sign (change_valid hv p) q
  unfold sign at *
  omega

theorem next_valid {r : Row} (hv : Valid r) (s : Six) : Valid (nextRow r s) := by
  unfold nextRow
  repeat apply change_valid
  exact hv

theorem next_sign {r : Row} (hv : Valid r) (s : Six) : sign (nextRow r s) = sign r := by
  let a := change (change r (x s)) (y s)
  let b := change (change a (x s)) (y s)
  have va : Valid a := change_valid (change_valid hv _) _
  have vb : Valid b := change_valid (change_valid va _) _
  exact (keeps vb (x s) (z s)).trans ((keeps va (x s) (y s)).trans (keeps hv (x s) (y s)))

theorem finish_valid {r : Row} (hv : Valid r) (w : List Six) : Valid (finish r w) := by
  induction w generalizing r with
  | nil => exact hv
  | cons s _ ih => exact ih (next_valid hv s)

theorem next_rename (g : Bell → Bell) (r : Row) (s : Six) :
    nextRow (rename g r) s = rename g (nextRow r s) := by
  rcases s with ⟨k, c⟩
  cases k <;> cases c <;> rfl

theorem finish_rename (g : Bell → Bell) (r : Row) (w : List Six) :
    finish (rename g r) w = rename g (finish r w) := by
  induction w generalizing r with
  | nil => rfl
  | cons s _ ih => simp only [finish, next_rename, ih]

/-- A signed integer for each possible ordered last four. -/
abbrev Increment := Bell → Bell → Bell → Bell → Int
def stepValue (f : Increment) (r : Row) := f r.d r.e r.f r.g
def score (f : Increment) (i : Int) (r : Row) := if sign r = i then stepValue f r else 0

/-- In each six three rows have the parity of the start. In all
three the last four are identical. -/
theorem six_total (f : Increment) (s : Six) {r : Row} {i : Int}
    (hv : Valid r) (hs : sign r = i) : total (score f i) (sixRows r s) = 3 * stepValue f r := by
  let a := change r (x s)
  let b := change a (y s)
  let c := change b (x s)
  let d := change c (y s)
  let e := change d (x s)
  have vb : Valid b := change_valid (change_valid hv _) _
  have vd : Valid d := change_valid (change_valid vb _) _
  have hb : sign b = i := (keeps hv _ _).trans hs
  have hd : sign d = i := (keeps vb _ _).trans hb
  have ha : sign a ≠ i := hs ▸ change_sign hv (x s)
  have hc : sign c ≠ i := hb ▸ change_sign vb (x s)
  have he : sign e ≠ i := hd ▸ change_sign vd (x s)
  have fb : stepValue f b = stepValue f r := by
    rcases s with ⟨k, t⟩
    cases k <;> rfl
  have fd : stepValue f d = stepValue f r := by
    rcases s with ⟨k, t⟩
    cases k <;> rfl
  change total (score f i) [r,a,b,c,d,e] = _
  simp only [total, score, hs, hb, hd, ha, hc, he, ite_true, ite_false, fb, fd]
  omega

def sumSteps (f : Increment) (r : Row) : List Six → Int
  | [] => 0
  | s :: w => stepValue f r + sumSteps f (nextRow r s) w

theorem rows_total (f : Increment) (w : List Six) {r : Row} {i : Int}
    (hv : Valid r) (hs : sign r = i) : total (score f i) (rows r w) = 3 * sumSteps f r w := by
  induction w generalizing r with
  | nil => simp [rows, total, sumSteps]
  | cons s _ ih =>
    rw [rows, total_append, six_total f s hv hs, sumSteps,
        ih (next_valid hv s) ((next_sign hv s).trans hs)]
    omega

theorem sumSteps_append (f : Increment) (r : Row) (u w : List Six) :
    sumSteps f r (u ++ w) = sumSteps f r u + sumSteps f (finish r u) w := by
  induction u generalizing r with
  | nil => simp [sumSteps, finish]
  | cons s _ ih => simp only [List.cons_append, finish, sumSteps, ih]; omega

def Unchanged (g : Bell → Bell) (f : Increment) : Prop :=
  ∀ r : Row, Valid r → stepValue f (rename g r) = stepValue f r

theorem sumSteps_rename {g : Bell → Bell} {f : Increment} (h : Unchanged g f) {r : Row}
    (hv : Valid r) (w : List Six) : sumSteps f (rename g r) w = sumSteps f r w := by
  induction w generalizing r with
  | nil => rfl
  | cons s _ ih => simp only [sumSteps, h r hv, next_rename, ih (next_valid hv s)]

theorem sumSteps_repeat {g : Bell → Bell} {f : Increment} (h : Unchanged g f)
    {r : Row} {w : List Six} (hv : Valid r) (endPart : finish r w = rename g r) (n : Nat) :
    sumSteps f r (repeatPart w n) = (n : Int) * sumSteps f r w := by
  induction n generalizing r with
  | zero => simp [repeatPart, sumSteps]
  | succ n ih =>
    have hv' := finish_valid hv w
    rw [endPart] at hv'
    have h' : finish (rename g r) w = rename g (rename g r) := by
      rw [finish_rename, endPart]
    rw [repeatPart, sumSteps_append, endPart, ih hv' h', sumSteps_rename h hv,
        Int.natCast_succ, Int.add_mul, Int.one_mul]
    omega

end Ringing
