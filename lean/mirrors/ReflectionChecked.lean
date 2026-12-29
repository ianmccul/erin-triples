module
public import ReflectionTypes
meta import ReflectionTypes
meta import NormalForms

namespace Ringing.Mirror

public theorem name_types : coversAll = true := by native_decide
public theorem allowed_names : Join.preserves = true := by native_decide

#print axioms name_types
end Ringing.Mirror
