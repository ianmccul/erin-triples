module
public import TripleBoard
meta import TripleBoard
meta import JoinData
meta import ThreeMachine
meta import ThreeInput
meta import ThreeTests

namespace Ringing.Triplet

public theorem verified : Checked where
  complete := by native_decide
  labels := by native_decide
  cover := by native_decide
  size := by native_decide
  verified := by native_decide

end Ringing.Triplet
