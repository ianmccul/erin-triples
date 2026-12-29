module
public import NormalForms
meta import NormalForms

namespace Ringing.Join

public theorem parity_preserved : preserves = true := by native_decide
public theorem all_names : covered = true := by native_decide

end Ringing.Join
