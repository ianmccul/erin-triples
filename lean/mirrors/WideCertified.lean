module
public import WideCoverage
meta import WideCoverage

namespace Ringing.Wide

public theorem addressed : Coverage where
  allowed := by native_decide
  full := by native_decide

#print axioms addressed
end Ringing.Wide
