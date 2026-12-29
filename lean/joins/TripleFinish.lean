module
public import TripleProof
import TripleChecked
import TripleSeeds

@[expose] public section
namespace Ringing.Triplet
open Three Join

theorem no_odd_collection {n k : Nat} {t : Trail} {xs : List Row}
    (c : Collection k n t xs) (e : AllRows xs) (large : 5 ≤ k)
    (hn : odd n = true) : ¬Stable gen t :=
  no_triplet verified tripleSeeds c e large hn

theorem no_odd_peal {r : Row} {w : List Six} (start : Even r)
    (erin : Erin w) (round : finish r w = r) (extent : AllRows (rows r w)) :
    ¬Stable gen (trail r w) :=
  no_odd_collection (peal start erin round extent) extent (by decide) rfl

#print axioms no_odd_peal

end Ringing.Triplet
