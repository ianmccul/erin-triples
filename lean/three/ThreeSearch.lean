module
public import Std

@[expose] public section

/-!
A proof checker for the tree on 280 triples. The file of hints
specifies possible questions, never the answers. A zero result means
the checker failed. A positive result is the next byte to read.

The correctness proof in this file is independent of the choice of
branch, the number of hints and the algorithm which wrote them.
-/
set_option autoImplicit false
namespace Ringing.Three

abbrev Vec := Array Nat
abbrev Pick := Nat → Bool
@[inline] def at0 (v : Vec) (i : Nat) := v.getD i 0
@[inline] def write (v : Vec) (i n : Nat) := v.setIfInBounds i n

/-- Positive literals are 0 to 839. Add 840 for a negative literal. -/
def Literal (x : Pick) (v : Nat) : Prop :=
  v < 1680 ∧ (if v < 840 then x v = true else x (v-840) = false)

def Triple (x : Pick) : Prop := ∀ j, j < 280 →
  x (3*j) = true ∨ x (3*j+1) = true ∨ x (3*j+2) = true

/-- A transition contains an 8-bit new state and zero or more
11-bit positive integers coding the additional literals plus one. -/
def extend (bits : Nat) (todo : List Nat) : List Nat :=
  match bits with
  | 0 => todo
  | n+1 =>
    let u := (n+1) >>> 11
    have : u < n + 1 := by simp only [u, Nat.shiftRight_eq_div_pow]; omega
    extend u ((((n+1) &&& 2047)-1)::todo)
termination_by bits

@[inline] def more (n : Nat) (l : List Nat) :=
  if n < 256 then l else extend (n >>> 8) l

@[inline] def slot (db : Vec) (v r : Nat) := at0 db (v*6+r)
@[inline] def action (db a : Vec) (v r : Nat) :=
  at0 db (at0 db (v*6+r+1) + at0 a (slot db v r))

@[inline] def nextState (db a : Vec) (v u z w : Nat) :=
  write (write (write a (slot db v 0) (u &&& 255))
          (slot db v 2) (z &&& 255)) (slot db v 4) (w &&& 255)

/-- A literal affects one suffix and two joints. Running out of
propagation fuel simply leaves a weaker state. -/
def settle (db : Vec) : Nat → Vec → List Nat → Vec
  | 0, a, _ => a
  | _+1, a, [] => a
  | fuel+1, a, v::vs =>
    let u := action db a v 0
    let z := action db a v 2
    let w := action db a v 4
    if u == 0 || z == 0 || w == 0 then #[] else
    settle db fuel (nextState db a v u z w) (more u (more z (more w vs)))

@[inline] def force (db a : Vec) (v : Nat) := settle db 5000 a [v]
@[inline] def cmd (h : ByteArray) (i : Nat) : Nat :=
    (h[i]!).toNat + (h[i+1]!).toNat * 126 - 127

/-- The only permissible shortcuts are a failed positive trial
and a checked terminal test. At a branch try all three rotations. -/
def walk (db : Vec) (terminal : Vec → Bool) (h : ByteArray) : Nat → Vec → Nat → Nat
  | 0, _, _ => 0
  | n+1, a, i =>
    if a.isEmpty then i else
    if h.size ≤ i + 1 then 0 else
    let t := cmd h i
    if t < 840 then
      if (force db a t).isEmpty then
        walk db terminal h n (force db a (t+840)) (i+2)
      else 0
    else if 1120 ≤ t ∧ t < 1400 then
      let r := 3 * (t - 1120)
      let k := walk db terminal h n (force db a r) (i+2)
      if k == 0 then 0 else
      let l := walk db terminal h n (force db a (r+1)) k
      if l == 0 then 0 else
      walk db terminal h n (force db a (r+2)) l
    else if t == 1400 && terminal a then i+2 else 0

/-- The properties of the propagation table and terminal test needed
by the proof. All of them will be established for the actual problem. -/
structure Sound (db : Vec) (terminal : Vec → Bool) (x : Pick) (ok : Vec → Prop) : Prop where
  triple : Triple x
  nonempty : ∀ {a}, ok a → a.isEmpty = false
  alive : ∀ {a}, ok a → terminal a = false
  step : ∀ {a v vs}, ok a → Literal x v → (∀ y ∈ vs, Literal x y) →
    let u := action db a v 0
    let z := action db a v 2
    let w := action db a v 4
    (u == 0 || z == 0 || w == 0) = false ∧
      ok (nextState db a v u z w) ∧
      ∀ y ∈ more u (more z (more w vs)), Literal x y

variable {db : Vec} {terminal : Vec → Bool} {x : Pick} {ok : Vec → Prop}

theorem settle_ok (h : Sound db terminal x ok) (fuel : Nat) {a : Vec} {vs : List Nat}
    (ha : ok a) (hv : ∀ y ∈ vs, Literal x y) : ok (settle db fuel a vs) := by
  induction fuel generalizing a vs with
  | zero => exact ha
  | succ n ih =>
    cases vs with
    | nil => exact ha
    | cons v vs =>
      obtain ⟨ne, next, rest⟩ := h.step (vs := vs) ha (hv v (by simp))
        (fun y hy => hv y (by simp [hy]))
      simp only [settle, ne, Bool.false_eq_true, ↓reduceIte]
      exact ih next rest

theorem force_ok (h : Sound db terminal x ok) {a : Vec} {v : Nat}
    (ha : ok a) (hv : Literal x v) : ok (force db a v) := by
  exact settle_ok h _ ha (by simpa using hv)

theorem force_true (h : Sound db terminal x ok) {a : Vec} {v : Nat}
    (ha : ok a) (lt : v < 840) (hv : x v = true) : ok (force db a v) :=
  force_ok h ha ⟨by omega, by simp [lt, hv]⟩

theorem force_false (h : Sound db terminal x ok) {a : Vec} {v : Nat}
    (ha : ok a) (lt : v < 840) (hv : x v = false) : ok (force db a (v+840)) :=
  force_ok h ha ⟨by omega, by simp [show ¬v + 840 < 840 by omega, hv]⟩

/-- If a model survives in the input, *every* hint stream fails. -/
theorem walk_sound (h : Sound db terminal x ok) (b : ByteArray) (fuel : Nat)
    (a : Vec) (i : Nat) (ha : ok a) : walk db terminal b fuel a i = 0 := by
  induction fuel generalizing a i with
  | zero => rfl
  | succ n ih =>
    rw [walk]
    simp only [h.nonempty ha, Bool.false_eq_true, ↓reduceIte]
    split
    · rfl
    by_cases lt : cmd b i < 840
    · rw [ite_eq_left lt]
      cases hx : x (cmd b i) with
      | false =>
        split
        · exact ih _ _ (force_false h ha lt hx)
        · rfl
      | true => simp [h.nonempty (force_true h ha lt hx)]
    rw [ite_eq_right lt]
    split
    · rename_i bounds
      have small : cmd b i - 1120 < 280 := by omega
      rcases h.triple _ small with h₀ | h₁ | h₂
      · have r := ih _ (i+2) (force_true h ha (by omega) h₀)
        simp only [r, beq_self_eq_true, ↓reduceIte]
      · split
        · rfl
        · simp only [ih _ _ (force_true h ha (by omega) h₁), beq_self_eq_true, ↓reduceIte]
      · split
        · rfl
        split
        · rfl
        · exact ih _ _ (force_true h ha (by omega) h₂)
    · simp [h.alive ha]

def check (db : Vec) (terminal : Vec → Bool) (init : Vec)
    (seed : List Nat) (advice : String) : Bool :=
  let b := ("!" ++ advice).toUTF8
  let a := settle db 5000 init seed
  walk db terminal b 2048 a 1 == b.size && 0 < b.size

theorem check_sound (h : Sound db terminal x ok) {init : Vec} {seed : List Nat}
    (hi : ok init) (hg : ∀ y ∈ seed, Literal x y) (advice : String) :
    check db terminal init seed advice = false := by
  have ha := settle_ok h 5000 hi hg
  simp only [check, walk_sound h _ _ _ 1 ha]
  generalize ("!" ++ advice).toUTF8.size = n
  cases n <;> simp

end Ringing.Three
