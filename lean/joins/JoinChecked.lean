module
public import JoinInstances
meta import JoinInstances
meta import JoinData
meta import ThreeTests
meta import ThreeMachine

/-! The small checks below are independent of the search. -/
namespace Ringing.Join

public theorem list_complete : allTest = true := by native_decide

public theorem five_good : five.Good where
  small := by native_decide
  labels := by native_decide
  triples := by native_decide
  initial := by native_decide
  joints := by native_decide
  size := by native_decide
  verified := by native_decide

public theorem seven_good : seven.Good where
  small := by native_decide
  labels := by native_decide
  triples := by native_decide
  initial := by native_decide
  joints := by native_decide
  size := by native_decide
  verified := by native_decide

end Ringing.Join
