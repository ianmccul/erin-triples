module
public import ThreeExtent

@[expose] public section
/-!
Small finite checks linking the ringing to the search. These are
separate from the branch proofs. In particular we verify that all
actual choices occur in the initial grid. Extra choices would be
harmless.
-/
set_option autoImplicit false
namespace Ringing.Three

def allRowsCheck (f : Row → Bool) : Bool :=
  let bells := List.finRange 7
  bells.all fun a => bells.all fun b => bells.all fun c => bells.all fun d =>
  bells.all fun e => bells.all fun u => bells.all fun v => f ⟨a,b,c,d,e,u,v⟩

theorem checked_rows {f : Row → Bool} (p : allRowsCheck f = true) (r : Row) :
    f r = true := by
  rcases r with ⟨a,b,c,d,e,u,v⟩
  simp only [allRowsCheck,List.all_eq_true] at p
  exact p a (List.mem_finRange _) b (List.mem_finRange _) c (List.mem_finRange _)
    d (List.mem_finRange _) e (List.mem_finRange _) u (List.mem_finRange _)
    v (List.mem_finRange _)

def swapBlocks : Row := ⟨3,4,5,0,1,2,6⟩

def rowTest (r : Row) : Bool :=
  !decide r.entries.Nodup ||
   ((sign r == 1 || sign (rename (pos swapBlocks) r) == 1) &&
    (sign r != 1 || phase (turn r) == (phase r + 1) % 3))

def labelled (h : Nat) (r : Row) : Bool :=
  let i := label h r
  let e := arc h i
  i < 840 && together (vertex h i) r &&
  label h (turn r) == i && label h (turn (turn r)) == i &&
  e.p == label h (plain r) && e.b == label h (bob r) &&
  e.altB == label h (beforeP (bob r)) && e.altP == label h (beforeB (plain r)) &&
  phase (plain r) == (phase r + e.delta) % 3 &&
  phase (bob r) == (phase r + e.delta) % 3

def labelTest (r : Row) : Bool :=
  !decide (Even r) || (List.range 12).all fun h => labelled h r

def vertexTest : Bool := (List.range 12).all fun h => (List.range 840).all fun i =>
  decide (Even (vertex h i)) && label h (vertex h i) == i

def orderTest : Bool := (List.range 12).all fun h => (List.range 280).all fun j =>
  let r := vertex h (3*j)
  let i := label h (rotateFront r)
  let k := label h (rotateFront (rotateFront r))
  decide (Even (rotateFront r)) && decide (Even (rotateFront (rotateFront r))) &&
   ((i == 3*j+1 && k == 3*j+2) || (i == 3*j+2 && k == 3*j+1))

def threeWord (j n : Nat) : Word :=
  [lit (3*j) (n == 0), lit (3*j+1) (n == 1), lit (3*j+2) (n == 2)]

def initial (k : Nat) := opts table.grid k (at0 table.init k)

def suffixTest := (List.range 280).all fun j => (List.range 3).all fun n =>
  (initial j).contains (threeWord j n)

def jointAt (h j : Nat) : Row :=
  let r := decimal (at0 jointRows j)
  act maps h (if h < 6 then r else forbidden r)

def asWord (h : Nat) (rs : List Row) (bits : List Bool) :=
  List.zipWith (fun r b => lit (label h r) b) rs bits

/-- A local pattern can be left out if every way of selecting a
start at some suffix contradicts a literal of the pattern. -/
def clashes (w : Word) (j : Nat) : Bool :=
  (List.range 3).all fun n => (threeWord j n).any fun v => w.contains (flip v)

def accounted (w : Word) (k : Nat) : Bool :=
  (initial k).any (fun z => z.all w.contains) ||
  (List.range 280).any (clashes w)

def jointTest := (List.range 12).all fun h => (List.range 280).all fun j =>
  let rs := sites (jointAt h j)
  rs.all (fun r => decide (Even r)) &&
  localBits.all fun b => accounted (asWord h rs b) (280+j)

def settings : List Nat → List (List Nat)
  | [] => [[]]
  | j::l => (settings l).flatMap fun s => [3*j::s, (3*j+1)::s, (3*j+2)::s]

def sixSlots : List Nat := [42,45,61,66,82,85]

def coverTest := (settings sixSlots).all fun s =>
  (List.range 12).any fun h => roots.any fun z =>
    z.all fun i => i < 840 && s.contains (label 0 (vertex h i))

structure TinyChecks : Prop where
  rows : allRowsCheck rowTest = true
  labels : allRowsCheck labelTest = true
  vertices : vertexTest = true
  order : orderTest = true
  suffix : suffixTest = true
  joint : jointTest = true
  cover : coverTest = true
  size : table.init.size = 560
  verified : validTable table.db table.grid = true

end Ringing.Three
