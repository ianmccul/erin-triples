import Repeated
import TwoParts

/-!
The two hand arguments exclude every number of exact repeats
divisible by 2, 5 or 7. The statement for 3 uses a separate computer
search and is deliberately outside these theorems.
-/
namespace Ringing

theorem group_repeats (w : List Six) (a b : Nat) :
    repeatPart w (a*b) = repeatPart (repeatPart w a) b := by
  have add : ∀ m n, repeatPart w (m+n) = repeatPart w m ++ repeatPart w n := by
    intro m n
    induction m with
    | zero => simp [repeatPart]
    | succ m ih =>
      rw [Nat.succ_add]
      simp only [repeatPart, ih, List.append_assoc]
  induction b with
  | zero => simp [repeatPart]
  | succ b ih =>
    rw [Nat.mul_succ, Nat.add_comm, add, ih]
    rfl

theorem all_slow {w : List Six} (slow : Erin w) (n : Nat) : Erin (repeatPart w n) := by
  induction n with
  | zero => simp [Erin, repeatPart]
  | succ n ih =>
    intro s hs
    rw [repeatPart, List.mem_append] at hs
    exact hs.elim (slow s) (ih s)

theorem RepeatedExtent.group {n a b : Nat} {r : Row} {w : List Six}
    (ex : RepeatedExtent n r w) (h : n = a*b) : RepeatedExtent b r (repeatPart w a) := by
  have he := ex.extent
  have hr := ex.round
  rw [h, group_repeats] at he hr
  exact ⟨ex.start, hr, he⟩

/-- For any list of plain and bob sixes, repeating the same list of
calls and slow/quick choices five or seven times (or a multiple of
either) cannot give one true round extent. -/
theorem noFiveOrSevenFactor (r : Row) (w : List Six) (n : Nat)
    (h : 5 ∣ n ∨ 7 ∣ n) : ¬ RepeatedExtent n r w := by
  intro ex
  rcases h with ⟨a,ha⟩ | ⟨b,hb⟩
  · exact noFiveRepeats _ _ (ex.group (ha.trans (Nat.mul_comm _ _)))
  · exact noSevenRepeats _ _ (ex.group (hb.trans (Nat.mul_comm _ _)))

/-- Erin only. The calling is a list of slow sixes, each ending in
a plain or a bob. There is no assumption about its part end. -/
theorem noErinFactors (r : Row) (w : List Six) (n : Nat) (slow : Erin w)
    (h : 2 ∣ n ∨ 5 ∣ n ∨ 7 ∣ n) : ¬ RepeatedExtent n r w := by
  intro ex
  rcases h with ⟨a,ha⟩ | h
  · exact noTwoRepeats _ _ (all_slow slow a) (ex.group (ha.trans (Nat.mul_comm _ _)))
  · exact noFiveOrSevenFactor _ _ _ h ex

#print axioms noFiveOrSevenFactor
#print axioms noErinFactors
end Ringing
