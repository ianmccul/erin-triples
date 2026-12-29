module
public import JoinTree
public import JoinInstances
import ThreeRead
meta import JoinTree
meta import JoinInstances
open Ringing.Join

set_option maxHeartbeats 5000000

public theorem Ringing.Join.passSeven : Closed seven [] := by
  apply closeBy _ _ (readGuide "seven.h")
  native_decide
