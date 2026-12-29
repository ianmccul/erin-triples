module
public import WideSeeds
public import WideChecked
public import WideCertified
public import ReflectionChecked

@[expose] public section
/-! No odd collection of round blocks, even with very short
components, admits a reflection of the starts. -/
set_option autoImplicit false
namespace Ringing.Mirror
open Join Three

theorem reflection_free {g : Name} (i : Function.Injective g) : Forbidden g := by
  refine reduce allowed_names name_types ?_ ?_ i
  · intro k n t xs c e hn p
    obtain ⟨portion,eq⟩ := c.count e.once
    have bit := one_swap (portion.cover e) Wide.good.complete Wide.singleFree Wide.singleNone p
    exact Bool.noConfusion (bit.symm.trans (eq.trans hn))
  · intro k n t xs c e hn
    exact Wide.no_triple_reflection Wide.good Wide.addressed allRoots c e hn

theorem no_reflected_starts {g : Name} {r : Row} {w : List Six}
    (v : Valid r) (e : Erin w) (h : finish r w = r) (ext : AllRows (rows r w))
    (i : Function.Injective g) : ¬ Reversible g (trail r w) :=
  Mirror.from_any_row (fun _ hg => reflection_free hg) v e h ext i

#print axioms no_reflected_starts
end Ringing.Mirror
