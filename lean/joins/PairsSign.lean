module
public import Collection

@[expose] public section
/-!
To compare signs on paired rows, put each pair next to one another.
Interchanging two whole pairs is even. Reversing one pair is odd.
There is no search or finite table in this part of the argument.
-/
set_option autoImplicit false
namespace Ringing.Join

def twins (f : Row → Row) (l : List Row) := l.flatMap fun a => [a,f a]

variable {f : Row → Row} {l m : List Row}

theorem twins_cons (a : Row) : twins f (a::l) = a :: f a :: twins f l := rfl

theorem twins_perm (p : l.Perm m) : (twins f l).Perm (twins f m) :=
  p.flatMap_right _

theorem twins_split (l : List Row) : (twins f l).Perm (l ++ l.map f) := by
  induction l with
  | nil => exact .nil
  | cons a l ih =>
    rw [twins_cons,List.cons_append,List.map_cons]
    exact ih.cons (f a) |>.trans List.perm_middle.symm |>.cons a

theorem pairs_across (a b c d : Row)
    (ac : a ≠ c) (ad : a ≠ d) (bc : b ≠ c) (bd : b ≠ d) :
    across [a,b] [c,d] = across [c,d] [a,b] := by
  simp only [across, before_cons, before_nil,compare_ne ac,compare_ne ad,compare_ne bc,
    compare_ne bd,Bool.xor_false,Bool.not_xor,Bool.xor_not,Bool.not_not]
  simp only [Bool.xor_assoc,Bool.xor_left_comm]

theorem inv_twins_perm (p : l.Perm m) (nd : (twins f l).Nodup) :
    inv (twins f l) = inv (twins f m) := by
  induction p with
  | nil => rfl
  | @cons a l m p ih =>
    have tail := (List.nodup_cons.mp (List.nodup_cons.mp nd).2).2
    change inv ([a,f a] ++ twins f l) = inv ([a,f a] ++ twins f m)
    rw [inv_append,inv_append, ih tail,across_perm (.refl _) (twins_perm p)]
  | @swap a b l =>
    change inv (([b,f b] ++ [a,f a]) ++ twins f l) =
      inv (([a,f a] ++ [b,f b]) ++ twins f l)
    have pm : ([b,f b] ++ [a,f a]).Perm ([a,f a] ++ [b,f b]) := List.perm_append_comm
    have d : ([b,f b] ++ [a,f a]).Nodup := (List.nodup_append.mp
        (show (([b,f b] ++ [a,f a]) ++ twins f l).Nodup from nd)).1
    have ne := (List.nodup_append.mp d).2.2
    have z := pairs_across b (f b) a (f a)
      (ne _ (by simp) _ (by simp)) (ne _ (by simp) _ (by simp))
      (ne _ (by simp) _ (by simp)) (ne _ (by simp) _ (by simp))
    rw [inv_append,inv_append ([a,f a] ++ _),across_perm pm (.refl _),
      inv_append,inv_append,z,Bool.xor_comm (inv [b,f b])]
  | trans p _ ih jh => exact (ih nd).trans (jh ((twins_perm p).nodup nd))

/-- Keep one member of each two-element orbit. -/
theorem pairs_filter (invol : ∀ a, f (f a) = a) (nd : l.Nodup)
    (closed : ∀ a, a ∈ l ↔ f a ∈ l) (p : Row → Bool)
    (opposite : ∀ a ∈ l, p (f a) = !p a) : (twins f (l.filter p)).Perm l := by
  have left : (l.filter p).Nodup := List.filter_sublist.nodup nd
  have right : (l.filter (fun a => !p a)).Nodup := List.filter_sublist.nodup nd
  have perm : ((l.filter p).map f).Perm (l.filter (fun a => !p a)) := by
    apply (List.perm_ext_iff_of_nodup (nodup_map f invol left) right).mpr
    intro a
    simp only [List.mem_map,List.mem_filter]
    constructor
    · rintro ⟨b,⟨hb,yes⟩,rfl⟩
      exact ⟨(closed _).mp hb,by rw [opposite _ hb,yes];rfl⟩
    · rintro ⟨ha,no⟩
      exact ⟨f a,⟨(closed _).mp ha,by rw [opposite _ ha,no]⟩,invol a⟩
  exact (twins_split _).trans ((List.Perm.append_left _ perm).trans
    (List.filter_append_perm p l))

def rem2 (z : Int) := decide (z % 2 = 1)

theorem rem2_add (a b : Int) : rem2 (a+b) = (rem2 a ^^ rem2 b) := by
  unfold rem2
  by_cases h : a % 2 = 1 <;> by_cases k : b % 2 = 1 <;>
    simp only [h,k,decide_true,decide_false] <;>
    apply Bool.eq_iff_iff.mpr <;> simp <;> omega

def positive (w : Row → Int) (a : Row) := rem2 (w a)

theorem opposed {a b : Row} {w : Row → Int} (e : w b + w a = 1) :
    positive w b = !positive w a := by
  simp only [positive,rem2]
  apply Bool.eq_iff_iff.mpr
  simp
  omega

/-- Normalize each adjacent pair by putting the member with even
weight first. Each reversal accounts for one unit in the sign. -/
theorem normalize (invol : ∀ a, f (f a) = a) (w : Row → Int)
    (flip : ∀ a ∈ l, w (f a) + w a = 1) :
    let u := twins f ((twins f l).filter fun a => !positive w a)
    (twins f l).Perm u ∧ inv (twins f l) = (inv u ^^ rem2 (total w l)) := by
  induction l with
  | nil => exact ⟨.nil,rfl⟩
  | cons a l ih =>
    have h := flip a List.mem_cons_self
    have c := opposed h
    have ne : a ≠ f a := by intro e; rw [← e] at h; omega
    obtain ⟨p,q⟩ := ih (fun b hb => flip _ (List.mem_cons_of_mem _ hb))
    dsimp only
    rw [twins_cons,List.filter_cons,List.filter_cons,c,Bool.not_not]
    rw [total,rem2_add]
    cases d : positive w a
    · have no : rem2 (w a) = false := d
      simp only [Bool.not_false,ite_true,Bool.false_eq_true,ite_false,no,Bool.false_xor,twins_cons]
      refine ⟨(p.cons _).cons _,?_⟩
      rw [inv_cons,inv_cons,before_perm a (p.cons (f a)),before_perm (f a) p,q,
        inv_cons,inv_cons,Bool.xor_assoc,Bool.xor_assoc]
    · have yes : rem2 (w a) = true := d
      simp only [Bool.not_true,Bool.false_eq_true,ite_false,ite_true,yes,Bool.true_xor,twins_cons,
        invol]
      refine ⟨(List.Perm.swap _ _ _).trans ((p.cons _).cons _),?_⟩
      rw [inv_swap ne,inv_cons,inv_cons,before_perm (f a) (p.cons a),before_perm a p,q,
        inv_cons,inv_cons,Bool.xor_assoc,Bool.xor_assoc]
      simp only [Bool.xor_not]

theorem twins_sign (invol : ∀ a, f (f a) = a) (w : Row → Int)
    (p : (twins f l).Perm (twins f m)) (nd : (twins f l).Nodup)
    (flip : ∀ a ∈ twins f l, w (f a) + w a = 1) :
    (inv (twins f l) ^^ inv (twins f m)) = (rem2 (total w l) ^^ rem2 (total w m)) := by
  have incl (u : List Row) (a : Row) (h : a ∈ u) : a ∈ twins f u :=
    List.mem_flatMap.mpr ⟨a,h,by simp⟩
  obtain ⟨pm,r⟩ := normalize (l := l) invol w (fun a h => flip _ (incl l a h))
  obtain ⟨_,s⟩ := normalize (l := m) invol w (fun a h =>
    flip _ (p.mem_iff.mpr (incl m a h)))
  have eq := inv_twins_perm (p.filter (fun a => !positive w a)) (pm.nodup nd)
  rw [r,s,eq,Bool.xor_assoc,Bool.xor_left_comm (rem2 _),← Bool.xor_assoc,
    Bool.xor_self,Bool.false_xor]

end Ringing.Join
