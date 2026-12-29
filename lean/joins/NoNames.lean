module
public import Stable
public import JoinFinish
public import NormalChecked
public import TripleFinish

@[expose] public section
/-! No nonidentity renaming of the bells preserves the set of
six starts in a peal, no matter what it does to the calling. -/
set_option autoImplicit false
namespace Ringing.Join
open Three

theorem asymmetric {g : Name} (i : Function.Injective g) (m : ∃ a, g a ≠ a) :
    Absent g := by
  refine classify parity_preserved all_names ?_ ?_ ?_ i m
  · intro n k t xs c e b h
    exact Triplet.no_odd_collection c e (by omega) h
  · intro n k t xs c e b h
    exact (no_odd_collection c e b h).1
  · intro n k t xs c e b h
    exact (no_odd_collection c e b h).2

theorem no_stable_starts {g : Name} {r : Row} {w : List Six}
    (v : Valid r) (e : Erin w) (h : finish r w = r) (ext : AllRows (rows r w))
    (i : Function.Injective g) (s : Stable g (trail r w)) : ∀ b, g b = b := by
  intro b
  apply Classical.byContradiction
  intro ne
  exact from_any_row (fun _ a p => asymmetric a p) v e h ext i ⟨b,ne⟩ s

#print axioms no_stable_starts
end Ringing.Join
