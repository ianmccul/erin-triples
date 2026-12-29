module
public import JoinInstances
public import Exchange

@[expose] public section
/-! The short list of cases covers every permutation of the seven
bells. Conjugations are by even renamings so the convention on the
start of each six is preserved. -/
set_option autoImplicit false
namespace Ringing.Join
open Three

abbrev Name := Bell → Bell

def front : Name := perm (decimal 2314567)

/-- This is just a small set of generators for testing coverage.
The check below does not assume that they generate all of A7. -/
def generators := [7312645,2314675,6357214,3627451].map decimal

def preserves := generators.all fun r =>
  decide (r.entries.Nodup) && allRowsCheck (fun a => !decide (Even a) || decide (Even (rename (pos r) a)))

/-- Cache the seven values of a composite naming. -/
def tabulate (f : Name) : Name := bell (rename f rounds)

def names : Nat → List Row
  | 0 => [rounds]
  | n+1 => rounds :: generators.flatMap fun r => (names n).map (rename (pos r))

def atMostSix := (names 6).map bell

def involPower (g : Name) (n : Nat) : Bool :=
  let f := power g n
  decide (∀ b, f (f b) = b) && decide (∃ b, f b ≠ b)

def links (g h p : Name) := (List.finRange 7).all fun a => h (g a) == p (h a)

def reaches (g h : Name) := links g h front || links g h gen || links g h fiveMap ||
  links g h sevenMap || links (power g 3) h sevenMap

def accounted (r : Row) := !decide (r.entries.Nodup) || r == rounds ||
  (List.range 7).any (involPower (bell r)) || atMostSix.any (reaches (bell r))

def covered := allRowsCheck accounted

structure Renaming (f : Name) : Prop where
  inj : Function.Injective f
  all : ∀ xs, AllRows xs → AllRows (xs.map (rename f))
  keeps : ∀ a, Even a → Even (rename f a)

theorem tabulated (f : Name) : tabulate f = f := by
  funext i
  have e : ∀ b, bell rounds b = b := by decide
  rw [tabulate,bell_rename,e]

theorem Renaming.identity : Renaming id where
  inj := fun _ _ h => h
  all := by
    have e : rename id = id := by funext r; rfl
    intro xs h
    simpa [e] using h
  keeps := fun _ h => h

theorem Renaming.comp {f g : Name} (p : Renaming f) (q : Renaming g) :
    Renaming (f ∘ g) where
  inj := p.inj.comp q.inj
  all := by
    intro xs h
    have z := p.all _ (q.all _ h)
    rw [List.map_map] at z
    exact z
  keeps := fun a h => p.keeps _ (q.keeps a h)

theorem allowed_row (ok : preserves = true) {n : Nat} {h : Row}
    (m : h ∈ names n) : Renaming (bell h) := by
  have start : Renaming (bell rounds) := by
    have e : bell rounds = id := funext (show ∀ i, bell rounds i = i by decide)
    rw [e]
    exact .identity
  induction n generalizing h with
  | zero =>
    obtain rfl := List.mem_singleton.mp m
    exact start
  | succ n ih =>
    rcases List.mem_cons.mp m with rfl | z
    · exact start
    obtain ⟨r,hr,l⟩ := List.mem_flatMap.mp z
    obtain ⟨f,hf,rfl⟩ := List.mem_map.mp l
    have eq : bell (rename (pos r) f) = (pos r ∘ bell f) := funext (bell_rename f _)
    rw [eq]
    obtain ⟨v,test⟩ := Bool.and_eq_true _ _ |>.mp (List.all_eq_true.mp ok r hr)
    have real := of_decide_eq_true v
    refine Renaming.comp ⟨pos_injective real,fun _ e => relabel_extent e real,?_⟩ (ih hf)
    intro a e
    have u := checked_rows test a
    simpa only [e,decide_true,Bool.not_true,Bool.false_or,decide_eq_true_eq] using u

theorem allowed (ok : preserves = true) {h : Name}
    (m : h ∈ atMostSix) : Renaming h := by
  obtain ⟨r,hr,rfl⟩ := List.mem_map.mp m
  exact allowed_row ok hr

end Ringing.Join
