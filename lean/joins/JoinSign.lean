module
public import ThreeJoints

@[expose] public section
/-!
Block parity on a trail, computed using only its list of pairs.
We do not assume parity invariance under a change of calls.
-/
set_option autoImplicit false
namespace Ringing.Join
open Three

/-- A total order on the rows, including rows with repeated entries. -/
def code (r : Row) : Nat :=
  (((((r.a.val*7+r.b.val)*7+r.c.val)*7+r.d.val)*7+r.e.val)*7+r.f.val)*7+r.g.val

private theorem last_digit {k l : Nat} {i j : Bell} :
    k*7+i.val = l*7+j.val ↔ k=l ∧ i=j := by
  rcases Nat.lt_trichotomy k l with h|h|h
  · have : k*7+i.val < l*7 := by omega
    omega
  · subst l
    simp [Fin.val_inj]
  · have : l*7+j.val < k*7 := by omega
    omega

theorem code_eq {r s : Row} (e : code r = code s) : r = s := by
  rcases r with ⟨a,b,c,d,e,f,g⟩
  rcases s with ⟨A,B,C,D,E,F,G⟩
  simp only [code,last_digit,Fin.val_inj] at e
  simp only [Row.mk.injEq]
  exact ⟨e.1.1.1.1.1.1,e.1.1.1.1.1.2,e.1.1.1.1.2,e.1.1.1.2,e.1.1.2,e.1.2,e.2⟩

def lower (a : Nat) : List Nat → Bool
  | [] => false
  | b :: l => decide (b < a) ^^ lower a l

def inversions : List Nat → Bool
  | [] => false
  | a :: l => lower a l ^^ inversions l

def inv (l : List Row) := inversions (l.map code)
def before (r : Row) (l : List Row) := lower (code r) (l.map code)

@[simp] theorem inv_nil : inv [] = false := rfl
theorem inv_cons (a : Row) (l : List Row) :
    inv (a::l) = (before a l ^^ inv l) := rfl
@[simp] theorem before_nil (a : Row) : before a [] = false := rfl
theorem before_cons (a b : Row) (l : List Row) :
    before a (b::l) = (decide (code b < code a) ^^ before a l) := rfl

theorem before_perm (a : Row) {l m : List Row} (h : l.Perm m) :
    before a l = before a m := by
  induction h with
  | nil => rfl
  | cons _ _ ih => rw [before_cons, before_cons, ih]
  | swap => rw [before_cons, before_cons, before_cons, before_cons, Bool.xor_left_comm]
  | trans _ _ ih jh => exact ih.trans jh

theorem compare_ne {a b : Row} (ne : a ≠ b) :
    decide (code a < code b) = !decide (code b < code a) := by
  have d : code a ≠ code b := fun e => ne (code_eq e)
  apply Bool.eq_iff_iff.mpr
  simp only [Bool.not_eq_true', decide_eq_true_eq, decide_eq_false_iff_not]
  omega

theorem inv_swap {a b : Row} (ne : a ≠ b) (l : List Row) :
    inv (a::b::l) = !inv (b::a::l) := by
  simp only [inv_cons, before_cons, compare_ne ne]
  rw [Bool.not_xor, Bool.not_xor, Bool.not_not]
  simp only [Bool.xor_assoc,Bool.xor_left_comm,Bool.xor_comm]

def across : List Row → List Row → Bool
  | [], _ => false
  | a::l, m => before a m ^^ across l m

theorem before_append (a : Row) (l m : List Row) :
    before a (l++m) = (before a l ^^ before a m) := by
  induction l with
  | nil => simp
  | cons b l ih => simp only [List.cons_append,before_cons,ih,Bool.xor_assoc]

theorem inv_append (l m : List Row) :
    inv (l++m) = ((inv l ^^ inv m) ^^ across l m) := by
  induction l with
  | nil => simp [across]
  | cons a l ih =>
    simp only [List.cons_append,inv_cons,before_append,across,ih,
      Bool.xor_assoc,Bool.xor_left_comm,Bool.xor_comm]

theorem across_perm {l m r s : List Row} (h : l.Perm m) (k : r.Perm s) :
    across l r = across m s := by
  have right (u : List Row) : across u r = across u s := by
    induction u with
    | nil => rfl
    | cons a u ih => rw [across,across,before_perm a k,ih]
  rw [right]
  clear right k
  induction h with
  | nil => rfl
  | cons _ _ ih => rw [across,across,ih]
  | swap => rw [across,across,across,across,Bool.xor_left_comm]
  | trans _ _ ih jh => exact ih.trans jh

def odd : Nat → Bool
  | 0 => false
  | n+1 => !odd n

theorem odd_add (n m : Nat) : odd (n+m) = (odd n ^^ odd m) := by
  induction m with
  | zero => simp [odd]
  | succ m ih => rw [Nat.add_succ, odd, odd, ih, Bool.xor_not]

theorem rotate (a : Row) {l : List Row} (h : a ∉ l) :
    (inv (a::l) ^^ inv (l++[a])) = odd l.length := by
  induction l with
  | nil => rfl
  | cons b l ih =>
    simp only [List.mem_cons,not_or] at h
    have use := ih h.2
    simp only [inv_cons] at use
    simp only [inv_cons,before_cons,List.cons_append,List.length_cons,odd,before_append,
      before_nil,Bool.xor_false,compare_ne h.1,← use]
    generalize decide (code b < code a) = x
    generalize before a l = y
    generalize before b l = z
    generalize inv l = w
    generalize inv (l++[a]) = v
    clear use ih h a b l
    decide +revert

/-- The sign bit of an arrow list, including partial matchings. -/
def bit (t : Trail) := inv (src t) ^^ inv (dst t)

/-- A cycle on m elements has sign bit m-1 modulo two.
Adding the parity of the length gives the block parity. -/
def blocks (t : Trail) := bit t ^^ odd t.length

theorem bit_perm {t u : Trail} (h : t.Perm u)
    (p : (src t).Nodup) (q : (dst t).Nodup) : bit t = bit u := by
  induction h with
  | nil => rfl
  | @cons a t u e ih =>
    simp only [src,dst,List.map_cons,List.nodup_cons] at p q
    have use := ih p.2 q.2
    unfold bit src dst at *
    simp only [List.map_cons,inv_cons,before_perm a.1 (e.map Prod.fst),
      before_perm a.2 (e.map Prod.snd)]
    rw [Bool.xor_assoc, Bool.xor_left_comm (inv _), ← Bool.xor_assoc, use]
    simp only [Bool.xor_assoc,Bool.xor_left_comm]
  | @swap a b t =>
    simp only [src,dst,List.map_cons,List.nodup_cons,List.mem_cons,not_or] at p q
    simp only [bit,src,dst,List.map_cons]
    rw [inv_swap p.1.1,inv_swap q.1.1,Bool.not_xor,Bool.xor_not,Bool.not_not]
  | trans e _ ih jh =>
    exact (ih p q).trans (jh ((e.map Prod.fst).nodup p) ((e.map Prod.snd).nodup q))

theorem one_block {r : Row} {w : List Six} (p : (starts r w).Nodup)
    (hr : finish r w = r) (h : w ≠ []) : blocks (trail r w) = true := by
  cases w with
  | nil => contradiction
  | cons s w =>
    have endRow := tail_identity r (s::w)
    rw [hr,walk_cons,List.cons_append,List.cons.injEq] at endRow
    rw [walk_cons,List.nodup_cons] at p
    change ((inv (r::starts (nextRow r s) w) ^^ inv (dst (trail r (s::w)))) ^^
      odd (trail r (s::w)).length) = true
    rw [← endRow.2,rotate r p.1,trail,List.length_cons,odd]
    simp [starts,src]

end Ringing.Join
