import OddParts
import PartEnds

namespace Ringing

theorem cycle_number {g : Bell → Bell} {t : Row} (h : Valid t) {n : Nat}
    (step : ∀ i, g (bell t i) = bell t (turn n i)) : Cycle n g := by
  refine ⟨pos t, pos_injective h, ?_⟩
  intro b
  have s := step (pos t b)
  rw [bell_pos h] at s
  rw [s, pos_bell h]

theorem cycle5_aux {g : Bell → Bell} (ord : ∀ x, g (g (g (g (g x)))) = x)
    (a b c d e : Bell) (ne : b ≠ a)
    (ha : g a = b) (hb : g b = c) (hc : g c = d) (hd : g d = e) (he : g e = a) :
    Cycle 5 g := by
  have nodup : [a,b,c,d,e].Nodup := by simp; grind
  obtain ⟨f,hf⟩ := spare (l := [a,b,c,d,e]) (by simp)
  obtain ⟨k,hk⟩ := spare (l := [f,a,b,c,d,e]) (by simp)
  let t : Row := ⟨a,b,c,d,e,f,k⟩
  have v : Valid t := by
    simp [t, Valid, Row.entries] at nodup hf hk ⊢
    grind
  have inj : Function.Injective g := by
    intro u v eq
    have u5 := ord u
    have v5 := ord v
    rw [eq, v5] at u5
    exact u5.symm
  have rest : ∀ x, x = f ∨ x = k → g x = f ∨ g x = k := by
    intro x hx
    have m := valid_mem v (g x)
    simp [t, Row.entries] at m
    have ni : ∀ u w, g u = g w → u = w := fun _ _ eq => inj eq
    simp at hf hk
    grind
  have rf := rest f (Or.inl rfl)
  have rk := rest k (Or.inr rfl)
  have o := ord f
  have p := ord k
  have s : g f = f ∧ g k = k := by grind
  apply cycle_number v
  intro i
  rcases cases7 i with rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact ha
  · exact hb
  · exact hc
  · exact hd
  · exact he
  · exact s.1
  · exact s.2

theorem cycle7_aux {g : Bell → Bell} (a b c d e f k : Bell) (ne : b ≠ a)
    (ha : g a = b) (hb : g b = c) (hc : g c = d) (hd : g d = e)
    (he : g e = f) (hf : g f = k) (hk : g k = a) : Cycle 7 g := by
  let t : Row := ⟨a,b,c,d,e,f,k⟩
  have v : Valid t := by
    simp [t, Valid, Row.entries]
    grind
  apply cycle_number v
  intro i
  rcases cases7 i with rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact ha
  · exact hb
  · exact hc
  · exact hd
  · exact he
  · exact hf
  · exact hk

/-- No five repeats. There is no assumption about a permutation of labels. -/
theorem noFiveRepeats (r : Row) (w : List Six) : ¬ RepeatedExtent 5 r w := by
  intro ex
  obtain ⟨g, h⟩ := ex.part
  obtain ⟨a, ha⟩ := h.moves
  have c : Cycle 5 g :=
    cycle5_aux (g := g) h.period a (g a) (g (g a)) (g (g (g a)))
      (g (g (g (g a)))) ha rfl rfl rfl rfl (h.period a)
  exact noFive c h

/-- No seven repeats. There is no assumption about a permutation of labels. -/
theorem noSevenRepeats (r : Row) (w : List Six) : ¬ RepeatedExtent 7 r w := by
  intro ex
  obtain ⟨g, h⟩ := ex.part
  obtain ⟨a, ha⟩ := h.moves
  have c : Cycle 7 g :=
    cycle7_aux (g := g) a (g a) (power g 2 a) (power g 3 a) (power g 4 a)
      (power g 5 a) (power g 6 a) ha rfl rfl rfl rfl rfl rfl (h.period a)
  exact noSeven c h

#print axioms noFiveRepeats
#print axioms noSevenRepeats
end Ringing
