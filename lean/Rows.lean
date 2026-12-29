import Std

/-!
A row is read left to right. Bell labels are 0 to 6. Validity means
seven distinct labels. We list the row BEFORE each change, so the
final return to the starting row is not counted twice.
-/
namespace Ringing

abbrev Bell := Fin 7

structure Row where
  a : Bell
  b : Bell
  c : Bell
  d : Bell
  e : Bell
  f : Bell
  g : Bell
  deriving DecidableEq, Repr

def Row.entries (r : Row) := [r.a, r.b, r.c, r.d, r.e, r.f, r.g]
def Valid (r : Row) : Prop := r.entries.Nodup

def rename (g : Bell → Bell) (r : Row) : Row :=
  ⟨g r.a, g r.b, g r.c, g r.d, g r.e, g r.f, g r.g⟩

/-- Every possible row exactly once. -/
structure AllRows (xs : List Row) : Prop where
  once : xs.Nodup
  full : ∀ r : Row, r ∈ xs ↔ Valid r

inductive Place where | one | three | five | seven
  deriving DecidableEq, Repr
open Place

/-- Fix the indicated place and swap adjacent pairs elsewhere. -/
def change (r : Row) : Place → Row
  | one   => ⟨r.a, r.c, r.b, r.e, r.d, r.g, r.f⟩
  | three => ⟨r.b, r.a, r.c, r.e, r.d, r.g, r.f⟩
  | five  => ⟨r.b, r.a, r.d, r.c, r.e, r.g, r.f⟩
  | seven => ⟨r.b, r.a, r.d, r.c, r.f, r.e, r.g⟩

inductive Kind where | slow | quick
  deriving DecidableEq, Repr
inductive Call where | plain | bob
  deriving DecidableEq, Repr
structure Six where
  kind : Kind
  call : Call
  deriving DecidableEq, Repr

def x (s : Six) := match s.kind with | .slow => three | .quick => one
def y (s : Six) := match s.kind with | .slow => one | .quick => three
def z (s : Six) := match s.call with | .plain => seven | .bob => five

/-- Slow 31313 or quick 13131, then 7 (plain) or 5 (bob). -/
def sixRows (r : Row) (s : Six) : List Row :=
  let a := change r (x s)
  let b := change a (y s)
  let c := change b (x s)
  let d := change c (y s)
  let e := change d (x s)
  [r, a, b, c, d, e]

def nextRow (r : Row) (s : Six) : Row :=
  let a := change r (x s)
  let b := change a (y s)
  let c := change b (x s)
  let d := change c (y s)
  let e := change d (x s)
  change e (z s)

def rows (r : Row) : List Six → List Row
  | [] => []
  | s :: w => sixRows r s ++ rows (nextRow r s) w

def finish (r : Row) : List Six → Row
  | [] => r
  | s :: w => finish (nextRow r s) w

def repeatPart (w : List Six) : Nat → List Six
  | 0 => []
  | n+1 => w ++ repeatPart w n

/-- Start at any six boundary. All-slow gives Erin. The odd-prime
theorem will even allow an arbitrary mixture of slow and quick. -/
def Erin (w : List Six) : Prop := ∀ s ∈ w, s.kind = Kind.slow

structure Exact (n : Nat) (g : Bell → Bell) (r : Row) (w : List Six) : Prop where
  start : Valid r
  endPart : finish r w = rename g r
  round : finish r (repeatPart w n) = r
  extent : AllRows (rows r (repeatPart w n))

theorem change_valid {r : Row} (h : Valid r) (p : Place) : Valid (change r p) := by
  cases p <;> simp [change, Valid, Row.entries] at * <;> grind

def ltBit (i j : Bell) : Int := if i < j then 1 else 0

/-- Count increasing pairs. An odd permutation toggles the parity
of this count just as it toggles inversion parity. -/
def pairs (r : Row) : Int :=
  ltBit r.a r.b + ltBit r.a r.c + ltBit r.a r.d + ltBit r.a r.e +
  ltBit r.a r.f + ltBit r.a r.g + ltBit r.b r.c + ltBit r.b r.d +
  ltBit r.b r.e + ltBit r.b r.f + ltBit r.b r.g + ltBit r.c r.d +
  ltBit r.c r.e + ltBit r.c r.f + ltBit r.c r.g + ltBit r.d r.e +
  ltBit r.d r.f + ltBit r.d r.g + ltBit r.e r.f + ltBit r.e r.g + ltBit r.f r.g

def sign (r : Row) : Int := pairs r % 2

theorem lt_swap {i j : Bell} (hne : i ≠ j) : ltBit i j + ltBit j i = 1 := by
  revert i j
  decide

theorem change_sign {r : Row} (h : Valid r) (p : Place) :
    sign (change r p) ≠ sign r := by
  simp [Valid, Row.entries] at h
  have hab := lt_swap (show r.a ≠ r.b by grind)
  have hbc := lt_swap (show r.b ≠ r.c by grind)
  have hcd := lt_swap (show r.c ≠ r.d by grind)
  have hde := lt_swap (show r.d ≠ r.e by grind)
  have hef := lt_swap (show r.e ≠ r.f by grind)
  have hfg := lt_swap (show r.f ≠ r.g by grind)
  cases p <;> simp only [change, sign, pairs] <;> omega

end Ringing
