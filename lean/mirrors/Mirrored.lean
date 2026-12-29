module
public import Stable

@[expose] public section
/-!
The sign of a matching after reversing the direction of the ringing.
First count the transpositions in the reversal itself. Then exchange
the destinations in each pair of arcs.
-/
set_option autoImplicit false
namespace Ringing.Mirror
open Three Join

def fixes (f : Row → Row) (l : List Row) := l.filter fun a => f a == a

/-- A permutation made of transpositions and fixed points. -/
structure Action (f : Row → Row) (l : List Row) : Prop where
  invol : ∀ a, f (f a) = a
  once : l.Nodup
  stable : ∀ a, a ∈ l ↔ f a ∈ l

variable {f : Row → Row} {l m : List Row}

theorem Action.perm (h : Action f l) : l.Perm (l.map f) := by
  apply (List.perm_ext_iff_of_nodup h.once (nodup_map f h.invol h.once)).mpr
  intro a
  constructor
  · exact fun p => List.mem_map.mpr ⟨_,(h.stable a).mp p,h.invol a⟩
  · intro p
    obtain ⟨b,hb,rfl⟩ := List.mem_map.mp p
    exact (h.stable b).mp hb

theorem Action.reorder (h : Action f l) (p : l.Perm m) : Action f m :=
  ⟨h.invol,p.nodup h.once,fun a => p.mem_iff.symm.trans ((h.stable a).trans p.mem_iff)⟩

theorem Action.rest (h : Action f (l ++ m)) (small : ∀ a, a ∈ l ↔ f a ∈ l) : Action f m := by
  have ⟨_,p,d⟩ := List.nodup_append.mp h.once
  have step (a : Row) (q : a ∈ m) : f a ∈ m := by
    rcases List.mem_append.mp ((h.stable a).mp (List.mem_append_right _ q)) with e|e
    · exact False.elim (d _ ((small a).mpr e) _ q rfl)
    · exact e
  exact ⟨h.invol,p,fun a => ⟨step a,fun q => h.invol a ▸ step _ q⟩⟩

theorem Action.sign_move (h : Action f l) (p : l.Perm m) :
    (inv l ^^ inv (l.map f)) = (inv m ^^ inv (m.map f)) := by
  let pair (a : Row) := (a,f a)
  have x (u : List Row) : src (u.map pair) = u := by simp [src,pair,Function.comp_def]
  have y (u : List Row) : dst (u.map pair) = u.map f := by simp [dst,pair,Function.comp_def]
  have z := bit_perm (p.map pair) (by rw [x];exact h.once)
    (by rw [y];exact h.perm.nodup h.once)
  simpa only [bit,x,y] using z

theorem Action.count (h : Action f l) :
    ∃ n, l.length = (fixes f l).length + 2*n ∧ (inv l ^^ inv (l.map f)) = odd n := by
  induction l using WellFounded.induction (measure (List.length (α := Row))).wf with
  | h l ih =>
    cases l with
    | nil => exact ⟨0,rfl,rfl⟩
    | cons a l =>
      by_cases fix : f a = a
      · have rest : Action f l := h.rest (l := [a]) (by
          intro b
          simp only [List.mem_singleton]
          exact ⟨fun z => z ▸ fix, fun k => by rw [← h.invol b,k,fix]⟩)
        obtain ⟨n,len,sign⟩ := ih l (by change l.length < (a::l).length;simp) rest
        refine ⟨n,?_,?_⟩
        · unfold fixes at *
          simp [fix,len]
          omega
        · rw [List.map_cons,fix,inv_cons,inv_cons,before_perm a rest.perm]
          rw [Bool.xor_assoc,Bool.xor_left_comm (inv l),← Bool.xor_assoc,
            Bool.xor_self,Bool.false_xor,sign]
      · have mem := (h.stable a).mp List.mem_cons_self
        have b := (List.mem_cons.mp mem).resolve_left fix
        obtain ⟨u,v,rfl⟩ := List.append_of_mem b
        have p : (a::(u ++ f a :: v)).Perm (a :: f a :: (u ++ v)) :=
          List.Perm.cons a List.perm_middle
        have shifted := h.reorder p
        have rest : Action f (u ++ v) := shifted.rest (l := [a,f a]) (by
          intro z
          simp only [List.mem_cons,List.not_mem_nil,or_false]
          have P := h.invol z
          have Q := h.invol a
          grind)
        obtain ⟨n,len,sign⟩ := ih (u ++ v) (by
          change (u++v).length < (a::(u++f a::v)).length
          simp; omega) rest
        have fn : f (f a) ≠ f a := by rw [h.invol];exact Ne.symm fix
        have size := (p.filter (fun r => f r == r)).length_eq
        change (fixes f _).length = _ at size
        simp only [List.filter_cons,beq_iff_eq,fix,fn,ite_false] at size
        refine ⟨n+1,?_,?_⟩
        · rw [p.length_eq,size]
          change (a::f a::(u++v)).length = (fixes f (u++v)).length + 2*(n+1)
          simp only [List.length_cons]
          omega
        · rw [h.sign_move p,List.map_cons,List.map_cons,h.invol]
          change (inv ([a,f a] ++ (u++v)) ^^ inv ([f a,a] ++ (u++v).map f)) = odd (n+1)
          rw [inv_append,inv_append [f a,a],across_perm (List.Perm.swap _ _ []) rest.perm,inv_swap fix [],
            odd,← sign]
          generalize inv [a,f a] = i
          generalize inv (u ++ v) = j
          generalize inv ((u ++ v).map f) = k
          generalize across [f a,a] ((u ++ v).map f) = b
          cases i <;> cases j <;> cases k <;> cases b <;> rfl

end Ringing.Mirror
