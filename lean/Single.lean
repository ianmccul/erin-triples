import OddParts
import PartEnds

/-! A separate check of the response to the question about singles.
A 567 single is intentionally absent from the Call datatype. -/
namespace Ringing

/-- Five internal changes of a slow six. -/
def internal (r : Row) : Row := ⟨r.a,r.c,r.b,r.e,r.d,r.g,r.f⟩

/-- 567 fixes the back three and exchanges 1/2 and 3/4. -/
def single (r : Row) : Row := ⟨r.b,r.a,r.d,r.c,r.e,r.f,r.g⟩

def afterSingle (r : Row) := single (internal r)

theorem internal_changes (r : Row) :
    change (change (change (change (change r .three) .one) .three) .one) .three =
    internal r := by rfl

theorem just_reversed (r : Row) (c : Call) :
    sixRows (internal r) ⟨.slow,c⟩ = (sixRows r ⟨.slow,c⟩).reverse := by rfl

def front (r : Row) := [r.a,r.b,r.c,r.d]

theorem same_front (r : Row) (c : Call) :
    front (afterSingle r) = front (nextRow r ⟨.slow,c⟩) := by cases c <;> rfl

theorem single_switches {r : Row} (hv : Valid r) : sign (afterSingle r) ≠ sign r := by
  let s : Six := ⟨.slow,.bob⟩
  have h := next_sign hv s
  have v := next_valid hv s
  let t := nextRow r s
  have neq : t.f ≠ t.g := by
    change Valid t at v
    simp [Valid, Row.entries] at v
    grind
  have hfg := lt_swap neq
  change sign ⟨t.a,t.b,t.c,t.d,t.e,t.g,t.f⟩ ≠ sign r
  rw [← h]
  change sign ⟨t.a,t.b,t.c,t.d,t.e,t.g,t.f⟩ ≠ sign t
  simp only [sign, pairs]
  omega

theorem paired (r : Row) (p : Nat) (m : Clock) :
    stepValue (diff p m) (nextRow r ⟨.slow,.bob⟩) =
    -stepValue (diff p m) (internal (afterSingle r)) := by
  simp only [stepValue, diff, nextRow, internal, afterSingle, single, x, y, z, change]
  omega

theorem reinforced (r : Row) (p : Nat) (m : Clock) (sym : Symmetric m) :
    stepValue (diff p m) (nextRow r ⟨.slow,.bob⟩) = stepValue (diff p m) (afterSingle r) := by
  simp only [stepValue, diff, nextRow, internal, afterSingle, single, x, y, z, change]
  rw [(sym r.d r.g r.f).2, (sym r.b r.g r.f).2]

-- Numeric example in the printed explanation, converting to bell names 1,...,7.
def printed (r : Row) := r.entries.map (fun b => b.val+1)

theorem example_rows :
    printed (internal rounds) = [1,3,2,5,4,7,6] ∧
    printed (nextRow rounds ⟨.slow,.bob⟩) = [3,1,5,2,4,6,7] ∧
    printed (afterSingle rounds) = [3,1,5,2,4,7,6] ∧
    printed (internal (afterSingle rounds)) = [3,5,1,4,2,6,7] ∧
    printed (internal (nextRow rounds ⟨.slow,.bob⟩)) = [3,5,1,4,2,7,6] := by
  decide +kernel

#print axioms single_switches
#print axioms paired
#print axioms reinforced
end Ringing
