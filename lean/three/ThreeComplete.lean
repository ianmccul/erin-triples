module
public import ThreeReduction
import ThreeChecked
import AllSeeds

namespace Ringing

/-- An extent in a single round block, made entirely of plain
and bob sixes of Erin Triples, cannot have nontrivial exact parts.
The start may be any valid six boundary. -/
public theorem noErinParts (n : Nat) (r : Row) (w : List Six)
    (hn : 1 < n) (slow : Erin w) : ¬ RepeatedExtent n r w :=
  Three.reduction Three.small_checks allSeeds n r w hn slow

#print axioms noErinParts

end Ringing
