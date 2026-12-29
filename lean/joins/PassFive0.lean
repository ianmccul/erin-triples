module
public import JoinTree
public import JoinInstances
import ThreeRead
meta import JoinTree
meta import JoinInstances
open Ringing.Join

set_option maxHeartbeats 5000000

public theorem Ringing.Join.passFive0 : Closed five [276] := by
  apply closeBy _ _ (readGuide "five0.h")
  native_decide
