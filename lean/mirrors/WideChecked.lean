module
public import WideData
meta import WideData
meta import WideMachine
meta import JoinData
meta import Mirrored
meta import Axes

namespace Ringing.Wide

public theorem good : SoundInput where
  complete := by native_decide
  count := by native_decide
  labels := by native_decide
  back := by native_decide
  pin := by native_decide
  triples := by native_decide
  initial := by native_decide
  joints := by native_decide
  size := by native_decide
  verified := by native_decide

public theorem singleFree : Mirror.freeCheck = true := by native_decide
public theorem singleNone :
    (Mirror.fixes (Mirror.reflect Mirror.single) Join.allStarts).length = 0 := by native_decide

end Ringing.Wide
