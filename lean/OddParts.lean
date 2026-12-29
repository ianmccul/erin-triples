import SixTotals

/-!
The clock can be read from the back three. Modulo p, the sums of
the moving labels in the front four and back three are negatives.
So are their counts. The two averages agree, and neither denominator
vanishes. This file uses the back three directly.

To add a change of clock over all *rows* we use an antisymmetric
integer representative of twice the change. There is no division
by the number of parts in arithmetic modulo that same number.
-/
namespace Ringing

abbrev Clock := Bell → Bell → Bell → Int

/-- An ordered numbering sends the moving bells to 0,...,p-1 and
the fixed bells to the remaining labels. -/
def turn (p : Nat) (i : Bell) : Bell :=
  if i.val < p then ⟨((i.val+1) % p) % 7, by omega⟩ else i

def Cycle (p : Nat) (g : Bell → Bell) : Prop :=
  ∃ number : Bell → Bell, Function.Injective number ∧
    ∀ b, number (g b) = turn p (number b)

def moving5 (a : Bell) : Nat := if a.val < 5 then 1 else 0
def label5 (a : Bell) : Int := if a.val < 5 then (a.val : Int) else 0

/-- Inverses of 1,2,3 modulo 5 are 1,3,2. -/
def clock5 (a b c : Bell) : Int :=
  let n := moving5 a + moving5 b + moving5 c
  (label5 a + label5 b + label5 c) * (if n = 1 then 1 else if n = 2 then 3 else 2)

/-- The inverse of 3 modulo 7 is 5. -/
def clock7 (a b c : Bell) : Int := ((a.val : Int) + b.val + c.val) * 5

def Symmetric (m : Clock) : Prop :=
  ∀ a b c, m a b c = m c a b ∧ m a b c = m a c b

def Advances (p : Nat) (g : Bell → Bell) (m : Clock) : Prop :=
  ∀ a b c, a ≠ b → a ≠ c → b ≠ c →
    m (g a) (g b) (g c) % (p : Int) = (m a b c + 1) % (p : Int)

-- Small finite checks on three bells. The ordinary kernel checks each proof.
set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
theorem five_clock : Symmetric clock5 ∧ Advances 5 (turn 5) clock5 := by
  unfold Symmetric Advances
  decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
theorem seven_clock : Symmetric clock7 ∧ Advances 7 (turn 7) clock7 := by
  unfold Symmetric Advances
  decide +kernel

theorem number_clock {p : Nat} {g : Bell → Bell} {m : Clock} (c : Cycle p g)
    (h : Symmetric m ∧ Advances p (turn p) m) :
    ∃ k : Clock, Symmetric k ∧ Advances p g k := by
  obtain ⟨n, inj, step⟩ := c
  refine ⟨fun a b d => m (n a) (n b) (n d), fun a b d => h.1 (n a) (n b) (n d), ?_⟩
  intro a b d hab had hbd
  simp only [step]
  exact h.2 _ _ _ (fun e => hab (inj e)) (fun e => had (inj e)) (fun e => hbd (inj e))

def reading (m : Clock) (r : Row) : Int := m r.e r.f r.g

def diff (p : Nat) (m : Clock) : Increment := fun d e f g =>
  (m d f g - m e f g) % (p : Int) - (m e f g - m d f g) % (p : Int)

/-- The same two clock readings are interchanged. Swap the last pair
too, so that the mate has the same row parity. -/
def mate (r : Row) : Row := ⟨r.a, r.b, r.c, r.e, r.d, r.g, r.f⟩

theorem mate_valid (r : Row) (hv : Valid r) : Valid (mate r) := by
  simp [Valid, Row.entries, mate] at *
  grind

theorem mate_sign {r : Row} (hv : Valid r) : sign (mate r) = sign r := by
  simp [Valid, Row.entries] at hv
  have hde := lt_swap (show r.d ≠ r.e by grind)
  have hfg := lt_swap (show r.f ≠ r.g by grind)
  simp only [mate, sign, pairs]
  omega

theorem opposite {m : Clock} (sym : Symmetric m) (p : Nat) (i : Int)
    (r : Row) (hv : Valid r) :
    score (diff p m) i (mate r) = -score (diff p m) i r := by
  unfold score
  rw [mate_sign hv]
  split
  · simp only [stepValue, mate, diff, (sym r.e r.g r.f).2, (sym r.d r.g r.f).2]
    omega
  · omega

theorem cancels {m : Clock} (sym : Symmetric m) (p : Nat) (i : Int)
    {l : List Row} (all : AllRows l) : total (score (diff p m) i) l = 0 := by
  let w := score (diff p m) i
  have t : ∀ a : List Row, (∀ r ∈ a, Valid r) → total w (a.map mate) = -total w a := by
    intro a
    induction a with
    | nil => simp [total]
    | cons r rs ih =>
      intro h
      have first : w (mate r) = -w r := opposite sym p i r (h r (by simp))
      have rest := ih (fun x hx => h x (List.mem_cons_of_mem _ hx))
      rw [List.map_cons, total, first, rest, total]
      omega
  have eq := total_perm (all.involution mate (fun _ => rfl) mate_valid) w
  rw [t l (fun r hr => (all.full r).mp hr)] at eq
  change total w l = 0
  omega

end Ringing

namespace Ringing

theorem next_reading {m : Clock} (sym : Symmetric m) (r : Row) (s : Six) :
    reading m (nextRow r s) = m r.d r.f r.g := by
  rcases s with ⟨k, c⟩
  cases k <;> cases c
  · exact (sym r.d r.f r.g).1.symm
  · rfl
  · exact (sym r.d r.f r.g).1.symm
  · rfl

theorem diff_invariant {p : Nat} {g : Bell → Bell} {m : Clock}
    (adv : Advances p g m) : Unchanged g (diff p m) := by
  intro r hv
  simp [Valid, Row.entries] at hv
  have d := adv r.d r.f r.g (by grind) (by grind) (by grind)
  have e := adv r.e r.f r.g (by grind) (by grind) (by grind)
  have sub : ∀ a b u v : Int, a % (p : Int) = (u+1) % (p : Int) →
      b % (p : Int) = (v+1) % (p : Int) → (a-b) % (p : Int) = (u-v) % (p : Int) := by
    intro a b u v ha hb
    rw [Int.sub_emod, ha, hb, ← Int.sub_emod, show u+1-(v+1) = u-v by omega]
  simp only [stepValue, rename, diff, sub _ _ _ _ d e, sub _ _ _ _ e d]

theorem reading_shift {p : Nat} {g : Bell → Bell} {m : Clock}
    (adv : Advances p g m) {r : Row} (hv : Valid r) :
    reading m (rename g r) % (p : Int) = (reading m r + 1) % (p : Int) := by
  simp [Valid, Row.entries] at hv
  exact adv r.e r.f r.g (by grind) (by grind) (by grind)

/-- Adjacent clock readings cancel, leaving only the two ends. -/
theorem telescope {m : Clock} (sym : Symmetric m) (p : Nat) (hp : p = 5 ∨ p = 7)
    (r : Row) (w : List Six) :
    sumSteps (diff p m) r w % (p : Int) =
      (2 * (reading m (finish r w) - reading m r)) % (p : Int) := by
  induction w generalizing r with
  | nil => simp [sumSteps, finish]
  | cons s w ih =>
    have t := ih (nextRow r s)
    rw [next_reading sym] at t
    rw [sumSteps, finish]
    change ((m r.d r.f r.g - m r.e r.f r.g) % (p : Int) -
            (m r.e r.f r.g - m r.d r.f r.g) % (p : Int) +
            sumSteps (diff p m) (nextRow r s) w) % (p : Int) =
            (2 * (reading m (finish (nextRow r s) w) - m r.e r.f r.g)) % (p : Int)
    rcases hp with rfl | rfl <;> omega

theorem noClockPart {p : Nat} {g : Bell → Bell} {r : Row} {w : List Six}
    {m : Clock} (hp : p = 5 ∨ p = 7) (sym : Symmetric m) (adv : Advances p g m)
    (ex : Exact p g r w) : False := by
  have h := cancels sym p (sign r) ex.extent
  rw [rows_total _ _ ex.start rfl,
      sumSteps_repeat (diff_invariant adv) ex.start ex.endPart] at h
  have t := telescope sym p hp r w
  rw [ex.endPart] at t
  have k := reading_shift adv ex.start
  rcases hp with rfl | rfl <;> omega

/-- No exact five-part bobs-only extent, even with arbitrary quick/slow choices. -/
theorem noFive {g : Bell → Bell} {r : Row} {w : List Six} (h : Cycle 5 g) :
    ¬ Exact 5 g r w := by
  obtain ⟨_, s, a⟩ := number_clock h five_clock
  exact noClockPart (Or.inl rfl) s a

/-- No exact seven-part bobs-only extent, even with arbitrary quick/slow choices. -/
theorem noSeven {g : Bell → Bell} {r : Row} {w : List Six} (h : Cycle 7 g) :
    ¬ Exact 7 g r w := by
  obtain ⟨_, s, a⟩ := number_clock h seven_clock
  exact noClockPart (Or.inr rfl) s a

#print axioms noFive
#print axioms noSeven
end Ringing
