module
public import ThreeInput
public import Rows

@[expose] public section
/-!
At a complete assignment we use two necessary conditions.

1. Each six contributes the same displacement whichever call was
   made. Around one part the total must be 1 modulo 3.
2. The starts must lie in a single circuit. To disprove this it
   suffices to exhibit a nonempty proper subset closed under every
   possible next step. A step can be impossible if it leaves another
   selected target with no incoming edge.

The checks use twelve ways to number the same physical rows. Each
numbering must separately rule out the given assignment. This avoids
assuming that a symmetry of the constraints preserves the test.
-/
set_option autoImplicit false
namespace Ringing.Three

def digit (n k : Nat) : Bell := ⟨((n / 10^k) % 10 - 1) % 7, by omega⟩

def decimal (n : Nat) : Row :=
  ⟨digit n 6, digit n 5, digit n 4, digit n 3, digit n 2, digit n 1, digit n 0⟩

def perm (r : Row) (i : Bell) : Bell :=
  if i = 0 then r.a else if i = 1 then r.b else if i = 2 then r.c else
  if i = 3 then r.d else if i = 4 then r.e else if i = 5 then r.f else r.g

def gen : Bell → Bell := perm ⟨1,2,0,4,5,3,6⟩
def turn (r : Row) := rename gen r
def back (r : Row) : Row := ⟨r.a,r.c,r.b,r.e,r.d,r.g,r.f⟩

def act (l : Vec) (h : Nat) (r : Row) : Row :=
  rename (perm (decimal (at0 l h))) (if h < 6 then r else back r)

def vertex (h i : Nat) := act maps h (decimal (at0 labelRows i))

/-- For a valid row the seventh entry is determined by the first six. -/
def index (r : Row) :=
  ((((r.a.val*7 + r.b.val)*7 + r.c.val)*7 + r.d.val)*7 + r.e.val)*7 + r.f.val

def numbersOfRows : Vec := Id.run do
  let mut z := Array.replicate (7^6) 840
  for i in [:840] do
    let r := decimal (at0 labelRows i)
    z := write z (index r) i
    z := write z (index (turn r)) i
    z := write z (index (turn (turn r))) i
  return z

def label (h : Nat) (r : Row) : Nat := at0 numbersOfRows (index (act inverses h r))

def plain (r : Row) := nextRow r ⟨.slow, .plain⟩
def bob (r : Row) := nextRow r ⟨.slow, .bob⟩
def beforeP (r : Row) : Row := ⟨r.b,r.d,r.a,r.f,r.c,r.g,r.e⟩
def beforeB (r : Row) : Row := ⟨r.b,r.d,r.a,r.e,r.c,r.f,r.g⟩

def clockKey (r : Row) := ((r.a.val*7 + r.b.val)*7 + r.c.val)*7 + r.d.val
def phase (r : Row) : Nat :=
  let a := clockKey r
  let b := clockKey (turn r)
  let c := clockKey (turn (turn r))
  if a ≤ b ∧ a ≤ c then 0 else if b ≤ c then 2 else 1

structure Arc where
  delta : Nat
  p : Nat
  b : Nat
  altB : Nat
  altP : Nat
  deriving Inhabited

def edges (h : Nat) (r : Row) : Arc :=
  ⟨(phase (plain r) + 3 - phase r) % 3,
   label h (plain r), label h (bob r),
   label h (beforeP (bob r)), label h (beforeB (plain r))⟩

def graphData : Array (Array Arc) :=
  ((List.range 12).map fun h =>
    ((List.range 840).map fun i => edges h (vertex h i)).toArray).toArray

def arc (h i : Nat) := (graphData.getD h #[]).getD i default

def selected (x : Pick) := (List.range 840).filter x

def displacement (h : Nat) (x : Pick) :=
  ((selected x).map fun i => (arc h i).delta).sum % 3

def possibleP (x : Pick) (e : Arc) := x e.p && (!x e.b || x e.altB)
def possibleB (x : Pick) (e : Arc) := x e.b && (!x e.p || x e.altP)

/-- A heuristic constructs a cut. We only use the checked properties
of the result, so exhaustion of search fuel cannot cause a false proof. -/
def findCut (h : Nat) (x : Pick) : Nat → List Nat → Vec → Vec
  | 0, _, seen => seen
  | _+1, [], seen => seen
  | fuel+1, i::todo, seen =>
    if at0 seen i == 1 then findCut h x fuel todo seen else
    let e := arc h i
    let q := if possibleP x e then e.p :: todo else todo
    let s := if possibleB x e then e.b :: q else q
    findCut h x fuel s (write seen i 1)

def inside (z : Vec) (i : Nat) : Bool := at0 z i == 1

def closed (h : Nat) (x : Pick) (z : Vec) : Bool :=
  let xs := selected x
  xs.any (inside z) &&
  xs.any (fun i => !inside z i) &&
  xs.all (fun i =>
    let e := arc h i
    !inside z i ||
    ((!possibleP x e || inside z e.p) && (!possibleB x e || inside z e.b)))

def blocked (h : Nat) (x : Pick) : Bool :=
  displacement h x == 0 ||
  closed h x (findCut h x 2000 [(selected x).headD 0] (Array.replicate 840 0))

def bad (x : Pick) : Bool := (List.range 12).all fun h => blocked h x

end Ringing.Three
