module
public import JoinTree
public import JoinInstances
import ThreeRead
meta import JoinTree
meta import JoinInstances
open Ringing.Join

set_option maxHeartbeats 5000000

public theorem Ringing.Join.passFive2 : Closed five [278] := by
  apply closeBy _ _ (readGuide "five2.h")
  native_decide
