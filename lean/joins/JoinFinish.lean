module
public import JoinProof
public import Collection
public import JoinChecked
public import PassSeven
public import PassFive0
public import PassFive1
public import PassFive2

@[expose] public section
/-! An odd number of substantial round blocks cannot have an
order-five or order-seven symmetry even at the level of six starts. -/
set_option autoImplicit false
namespace Ringing.Join
open Three

theorem passFive : Closed five [] :=
  join five 92 (by decide) passFive0 passFive1 passFive2

variable {n k : Nat} {t : Trail} {xs : List Row}

theorem no_odd (c : Cover t) (h : blocks t = true) (p : ¬ PlainCourse t) :
    ¬Stable fiveMap t ∧ ¬Stable sevenMap t := by
  constructor
  · intro g
    exact (Case.mk five_good list_complete c g).impossible passFive h p
  · intro g
    exact (Case.mk seven_good list_complete c g).impossible passSeven h p

theorem no_odd_collection (c : Collection k n t xs) (e : AllRows xs)
    (large : 7 ≤ k) (hn : odd n = true) :
    ¬Stable fiveMap t ∧ ¬Stable sevenMap t := by
  obtain ⟨p,q⟩ := c.count e.once
  exact no_odd (p.cover e) (q.trans hn) ((c.no_small p.circuit).no_course large)

theorem no_odd_peal {r : Row} {w : List Six} (start : Even r)
    (erin : Erin w) (round : finish r w = r) (extent : AllRows (rows r w)) :
    ¬Stable fiveMap (trail r w) ∧ ¬Stable sevenMap (trail r w) :=
  no_odd_collection (peal start erin round extent) extent (by decide) rfl

#print axioms Same.parity
#print axioms Collection.count
#print axioms Case.impossible
#print axioms no_odd_collection
#print axioms no_odd_peal

end Ringing.Join
