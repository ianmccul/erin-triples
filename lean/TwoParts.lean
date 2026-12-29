import Pairs

/-! Claude's comparison of two places for Erin (slow sixes only). -/
namespace Ringing

-- Zero-based places. The order in ringing notation is 3 1 2 4 5 6 7,
-- except that 5 beats 7. The back three form a directed triangle.
def rank (i : Bell) : Nat :=
  if i = 2 then 0 else if i = 0 then 1 else if i = 1 then 2 else i.val

def beats (i j : Bell) : Int :=
  if i = 4 ∧ j = 6 then 1 else if i = 6 ∧ j = 4 then 0 else
  if rank i > rank j then 1 else 0

def placeAfter (c : Call) (i : Bell) : Bell :=
  if i = 0 then 1 else if i = 1 then 3 else if i = 2 then 0 else
  if i = 4 then 2 else
  match c with
  | .plain => if i = 3 then 5 else if i = 5 then 6 else 4
  | .bob => i + (if i = 3 then 1 else 0)

theorem after_slow (r : Row) (c : Call) (i : Bell) :
    bell (nextRow r ⟨.slow,c⟩) (placeAfter c i) = bell r i := by
  cases c <;> rcases cases7 i with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem pos_slow {r : Row} (hv : Valid r) (c : Call) (x : Bell) :
    pos (nextRow r ⟨.slow,c⟩) x = placeAfter c (pos r x) := by
  have h := pos_bell (next_valid hv ⟨.slow,c⟩) (placeAfter c (pos r x))
  rw [after_slow, bell_pos hv] at h
  exact h

theorem comparison : ∀ i j : Bell, i ≠ j → beats j i + beats i j = 1 ∧
    (beats (placeAfter .plain i) (placeAfter .plain j) - beats i j) % 2 =
       flips i j 3 4 5 6 % 2 ∧
    (beats (placeAfter .bob i) (placeAfter .bob j) - beats i j) % 2 =
       flips i j 3 4 5 6 % 2 := by decide +kernel

theorem flips_map {g : Bell → Bell} (hg : Function.Injective g)
    (x y d e f k : Bell) :
    flips (g x) (g y) (g d) (g e) (g f) (g k) = flips x y d e f k := by
  have h : ∀ u v, g u = g v ↔ u = v := fun _ _ => ⟨fun he => hg he, congrArg g⟩
  simp [flips, matchTwo, h]

theorem flips_pos {r : Row} (hv : Valid r) (x y : Bell) :
    stepValue (flips x y) r = flips (pos r x) (pos r y) 3 4 5 6 := by
  have d : pos r r.d = 3 := pos_bell hv 3
  have e : pos r r.e = 4 := pos_bell hv 4
  have f : pos r r.f = 5 := pos_bell hv 5
  have k : pos r r.g = 6 := pos_bell hv 6
  unfold stepValue
  rw [← flips_map (pos_injective hv), d, e, f, k]

theorem flips_exchange (x y d e f k : Bell) :
    flips y x d e f k = flips x y d e f k := by
  simp only [flips, matchTwo]
  grind

def winner (x y : Bell) (r : Row) := beats (pos r x) (pos r y)

theorem from_start {r : Row} (hv : Valid r) {x y : Bell} (ne : x ≠ y)
    (c : Call) : (winner x y (nextRow r ⟨.slow,c⟩) - winner x y r) % 2 =
     stepValue (flips x y) r % 2 := by
  have h := comparison (pos r x) (pos r y) (fun e => ne (pos_injective hv e))
  unfold winner
  rw [pos_slow hv, pos_slow hv, flips_pos hv]
  cases c
  · exact h.2.1
  · exact h.2.2

theorem one_half {x y : Bell} (ne : x ≠ y) {r : Row} (hv : Valid r)
    {w : List Six} (slow : Erin w) :
    sumSteps (flips x y) r w % 2 = (winner x y (finish r w) - winner x y r) % 2 := by
  induction w generalizing r with
  | nil => simp [sumSteps, finish]
  | cons s w ih =>
    have a := slow s (by simp)
    have b := ih (next_valid hv s) (fun t ht => slow t (List.mem_cons_of_mem _ ht))
    have h : (winner x y (nextRow r s) - winner x y r) % 2 = stepValue (flips x y) r % 2 := by
      rcases s with ⟨k,c⟩
      change k = Kind.slow at a
      subst k
      exact from_start hv ne c
    rw [sumSteps, finish]
    omega

theorem pos_moved {r : Row} {g : Bell → Bell} (hr : Valid r) (hg : Valid (rename g r))
    (x : Bell) : pos (rename g r) (g x) = pos r x := by
  have h := pos_bell hg (pos r x)
  rw [bell_rename, bell_pos hr] at h
  exact h

theorem noTwoRepeats (r : Row) (w : List Six) (slow : Erin w) : ¬ RepeatedExtent 2 r w := by
  intro ex
  obtain ⟨g, h⟩ := ex.part
  obtain ⟨x, hx⟩ := h.moves
  let y := g x
  have hy : g y = x := h.period x
  have ne : x ≠ y := Ne.symm hx
  have inv : ∀ a, g (g a) = a := h.period
  have inj : Function.Injective g := by
    intro a b k
    have eq := congrArg g k
    rw [inv, inv] at eq
    exact eq
  have same : Unchanged g (flips x y) := by
    intro t _
    have eq := flips_map inj y x t.d t.e t.f t.g
    rw [hy, flips_exchange x y t.d t.e t.f t.g] at eq
    exact eq
  have total_flips := double_score ex.extent (flips x y) r
  rw [rows_total (flips x y) _ ex.start rfl,
      sumSteps_repeat same ex.start h.endPart] at total_flips
  obtain ⟨n, hn⟩ := multiple_four ex.extent x y
  have even : sumSteps (flips x y) r w % 2 = 0 := by omega
  have exchange := one_half ne ex.start slow
  rw [h.endPart] at exchange
  have hv := finish_valid ex.start w
  rw [h.endPart] at hv
  have px := pos_moved ex.start hv x
  have py := pos_moved ex.start hv y
  rw [hy] at py
  change pos (rename g r) y = _ at px
  unfold winner at exchange
  rw [py, px] at exchange
  have wins := (comparison (pos r x) (pos r y) (fun e => ne (pos_injective ex.start e))).1
  omega

#print axioms noTwoRepeats
end Ringing
