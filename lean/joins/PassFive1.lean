module
public import JoinTree
public import JoinInstances
import ThreeRead
meta import JoinTree
meta import JoinInstances
open Ringing.Join

set_option maxHeartbeats 5000000

public theorem Ringing.Join.passFive1 : Closed five [277] := by
  apply closeBy _ _ (readGuide "five1.h")
  native_decide
