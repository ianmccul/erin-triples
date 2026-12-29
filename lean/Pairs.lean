import PartEnds

/-!
Integer count behind the two-part proof. We need divisibility, so
no 5,040-term sum needs to be evaluated. For any specified pair of
places, hold the bells in them fixed. Two independent exchanges among
the remaining places show the number of rows is a multiple of four.
-/
namespace Ringing

def matchTwo (x y a b : Bell) : Int :=
  if (x = a ∧ y = b) ∨ (x = b ∧ y = a) then 1 else 0

/-- An unordered pair at front/5, 4/5, 4/7 or 5/7. Positions in the
code (unlike this comment) are numbered from 0. -/
def flips (x y : Bell) : Increment := fun d e f g =>
  (if (x = e ∧ y ≠ d ∧ y ≠ e ∧ y ≠ f ∧ y ≠ g) ∨
      (y = e ∧ x ≠ d ∧ x ≠ e ∧ x ≠ f ∧ x ≠ g) then 1 else 0) +
  matchTwo x y d e + matchTwo x y d g + matchTwo x y e g

theorem total_add (a b : Row → Int) (l : List Row) :
    total (fun r => a r + b r) l = total a l + total b l := by
  induction l with
  | nil => simp [total]
  | cons r rs ih => simp only [total, ih]; omega

theorem total_congr (a b : Row → Int) (l : List Row) (h : ∀ r ∈ l, a r = b r) :
    total a l = total b l := by
  induction l with
  | nil => rfl
  | cons r rs ih =>
    rw [total, total, h r (by simp), ih (fun t ht => h t (List.mem_cons_of_mem _ ht))]

theorem total_comp {l : List Row} (h : AllRows l) (f : Row → Row)
    (hi : ∀ r, f (f r) = r) (hv : ∀ r, Valid r → Valid (f r)) (a : Row → Int) :
    total (fun r => a (f r)) l = total a l := by
  have perm := total_perm (h.involution f hi hv) a
  have eq : ∀ zs, total a (List.map f zs) = total (fun r => a (f r)) zs := by
    intro zs
    induction zs with
    | nil => rfl
    | cons z zs ih => simp only [List.map_cons, total, ih]
  exact (eq l).symm.trans perm

def sw12 (r : Row) : Row := ⟨r.b,r.a,r.c,r.d,r.e,r.f,r.g⟩
def sw34 (r : Row) : Row := ⟨r.a,r.b,r.d,r.c,r.e,r.f,r.g⟩

theorem sw12_valid (r : Row) (h : Valid r) : Valid (sw12 r) := by
  simp [Valid, Row.entries, sw12] at *
  grind

theorem sw34_valid (r : Row) (h : Valid r) : Valid (sw34 r) := by
  simp [Valid, Row.entries, sw34] at *
  grind

theorem sw12_sign {r : Row} (h : Valid r) : sign (sw12 r) ≠ sign r := by
  simp [Valid, Row.entries] at h
  have hab := lt_swap (show r.a ≠ r.b by grind)
  simp only [sign, pairs, sw12]
  omega

/-- Swapping the first pair exchanges the two signs while preserving
the ordered last four. -/
theorem double_score {l : List Row} (h : AllRows l) (f : Increment) (s : Row) :
    total (stepValue f) l = 2 * total (score f (sign s)) l := by
  let a := score f (sign s)
  have sum : total (stepValue f) l = total (fun r => a r + a (sw12 r)) l := by
    apply total_congr
    intro r hr
    have diff := sw12_sign ((h.full _).mp hr)
    have eq : stepValue f (sw12 r) = stepValue f r := rfl
    simp only [a, score, eq]
    unfold sign at *
    split <;> split <;> omega
  have p := total_comp h sw12 (fun _ => rfl) sw12_valid a
  rw [sum, total_add a (fun r => a (sw12 r)), p]
  change total a l + total a l = 2 * total a l
  omega

theorem same_twice {l : List Row} (h : AllRows l) (a b : Row → Int)
    (f : Row → Row) (hi : ∀ r, f (f r) = r) (hv : ∀ r, Valid r → Valid (f r))
    (he : ∀ r, Valid r → a r = b r + b (f r)) : total a l = 2 * total b l := by
  have eq : total a l = total (fun r => b r + b (f r)) l := by
    apply total_congr
    exact fun r hr => he r ((h.full r).mp hr)
  rw [eq, total_add b (fun r => b (f r)), total_comp h f hi hv]
  omega

theorem last_pair {l : List Row} (h : AllRows l) (x y : Bell) :
    ∃ n : Int, total (fun r => matchTwo x y r.e r.g) l = 4 * n := by
  let a := fun r : Row => matchTwo x y r.e r.g
  let b := fun r : Row => if r.a < r.b then a r else 0
  let c := fun r : Row => if r.c < r.d then b r else 0
  have half : total a l = 2 * total b l := by
    apply same_twice h a b sw12 (fun _ => rfl) sw12_valid
    intro r hv
    simp [Valid, Row.entries] at hv
    have ne : r.a ≠ r.b := by grind
    have eq : a (sw12 r) = a r := rfl
    simp only [b, eq]
    simp only [sw12]
    grind
  have quarter : total b l = 2 * total c l := by
    apply same_twice h b c sw34 (fun _ => rfl) sw34_valid
    intro r hv
    simp [Valid, Row.entries] at hv
    have ne : r.c ≠ r.d := by grind
    have eq : b (sw34 r) = b r := rfl
    simp only [c, eq]
    simp only [sw34]
    grind
  exact ⟨total c l, by change total a l = 4 * total c l; omega⟩

end Ringing

namespace Ringing

theorem six_matches {r : Row} (hv : Valid r) (x y : Bell) :
    stepValue (flips x y) r =
    matchTwo x y r.e r.a + matchTwo x y r.e r.b + matchTwo x y r.e r.c +
    matchTwo x y r.e r.d + matchTwo x y r.d r.g + matchTwo x y r.e r.g := by
  have a := valid_mem hv x
  have b := valid_mem hv y
  simp [Valid, Row.entries] at a b hv
  simp only [stepValue, flips, matchTwo]
  grind

theorem multiple_four {l : List Row} (h : AllRows l) (x y : Bell) :
    ∃ n : Int, total (stepValue (flips x y)) l = 24 * n := by
  let M := matchTwo x y
  let f := fun r : Row => M r.e r.g
  have a : total (fun r => M r.e r.a) l = total f l :=
    total_comp h (fun r => ⟨r.g,r.b,r.c,r.d,r.e,r.f,r.a⟩) (fun _ => rfl)
      (by intro r hv; simp [Valid, Row.entries] at *; grind) f
  have b : total (fun r => M r.e r.b) l = total f l :=
    total_comp h (fun r => ⟨r.a,r.g,r.c,r.d,r.e,r.f,r.b⟩) (fun _ => rfl)
      (by intro r hv; simp [Valid, Row.entries] at *; grind) f
  have c : total (fun r => M r.e r.c) l = total f l :=
    total_comp h (fun r => ⟨r.a,r.b,r.g,r.d,r.e,r.f,r.c⟩) (fun _ => rfl)
      (by intro r hv; simp [Valid, Row.entries] at *; grind) f
  have d : total (fun r => M r.e r.d) l = total f l :=
    total_comp h (fun r => ⟨r.a,r.b,r.c,r.g,r.e,r.f,r.d⟩) (fun _ => rfl)
      (by intro r hv; simp [Valid, Row.entries] at *; grind) f
  have e : total (fun r => M r.d r.g) l = total f l :=
    total_comp h (fun r => ⟨r.a,r.b,r.c,r.e,r.d,r.f,r.g⟩) (fun _ => rfl)
      (by intro r hv; simp [Valid, Row.entries] at *; grind) f
  have step : total (stepValue (flips x y)) l =
      total (fun r => M r.e r.a + M r.e r.b + M r.e r.c + M r.e r.d +
                      M r.d r.g + M r.e r.g) l := by
    exact total_congr _ _ _ (fun r hr => six_matches ((h.full r).mp hr) x y)
  obtain ⟨n, hn⟩ := last_pair h x y
  change total f l = 4 * n at hn
  refine ⟨n, ?_⟩
  rw [step]
  simp only [total_add, a, b, c, d, e]
  change total f l + total f l + total f l + total f l + total f l + total f l = _
  omega

end Ringing
