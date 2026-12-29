module
public import ThreeTests
meta import ThreeTests
meta import ThreeMachine
meta import ThreeInput
meta import ThreeTables

/-! The finite checks use native execution, as do the search jobs. -/
namespace Ringing.Three

public theorem small_checks : TinyChecks where
  rows := by native_decide
  labels := by native_decide
  vertices := by native_decide
  order := by native_decide
  suffix := by native_decide
  joint := by native_decide
  cover := by native_decide
  size := by native_decide
  verified := by native_decide

#print axioms small_checks

end Ringing.Three
