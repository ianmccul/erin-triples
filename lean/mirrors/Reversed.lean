module
public import Mirrored

@[expose] public section
/-! A reflection with no occupied fixed joint pairs all the arrows.
The sign after reflection is then determined by the fixed starts. -/
set_option autoImplicit false
namespace Ringing.Mirror
open Three Join

variable {f : Row → Row} {t : Trail} {a b : Row}

def reflected (f : Row → Row) (u : Trail) : Trail :=
  u.flatMap fun z => [z,(f z.2,f z.1)]

theorem paired_perm (invf : ∀ a, f (f a) = a) (u : Trail) :
    (dst (reflected f u)).Perm ((src (reflected f u)).map f) := by
  induction u with
  | nil => exact .nil
  | cons z u ih =>
    change (z.2::f z.1::dst (reflected f u)).Perm
      (f z.1::f (f z.2)::(src (reflected f u)).map f)
    rw [invf]
    exact (List.Perm.swap _ _ _).trans ((ih.cons _).cons _)

theorem paired_inv (invf : ∀ a, f (f a) = a) (u : Trail)
    (nd : (dst (reflected f u)).Nodup) :
    inv (dst (reflected f u)) = (inv ((src (reflected f u)).map f) ^^ odd u.length) := by
  induction u with
  | nil => rfl
  | cons z u ih =>
    have dis := List.nodup_cons.mp (show (z.2::f z.1::dst (reflected f u)).Nodup from nd)
    have ne : z.2 ≠ f z.1 := fun h => dis.1 (List.mem_cons.mpr (Or.inl h))
    have p := paired_perm invf u
    have use := ih (List.nodup_cons.mp dis.2).2
    change inv (z.2::f z.1::dst (reflected f u)) =
      (inv (f z.1::f (f z.2)::(src (reflected f u)).map f) ^^ odd (u.length+1))
    rw [invf,odd,inv_swap ne,inv_cons,inv_cons,before_perm _ (p.cons z.2),before_perm _ p,
      use,inv_cons,inv_cons]
    simp only [Bool.xor_assoc,Bool.xor_not]

theorem paired_sources (f : Row → Row) (u : Trail) :
    (src (reflected f u)).Perm (src u ++ (dst u).map f) := by
  induction u with
  | nil => exact .nil
  | cons z u ih =>
    change (z.1::f z.2::src (reflected f u)).Perm (z.1::(src u ++ f z.2::(dst u).map f))
    exact (ih.cons _ |>.trans List.perm_middle.symm).cons _

theorem pairs_length (f : Row → Row) (u : Trail) : (reflected f u).length = 2*u.length := by
  induction u with
  | nil => rfl
  | cons z u ih =>
    change (reflected f u).length + 1 + 1 = 2*(u.length+1)
    omega

theorem paired_sign (u : Trail) (h : Action f (src (reflected f u)))
    (div : ∃ d, (fixes f (src (reflected f u))).length = 4*d) :
    blocks (reflected f u) = false := by
  have nd := (paired_perm h.invol u).symm.nodup (h.perm.nodup h.once)
  obtain ⟨n,len,s⟩ := h.count
  obtain ⟨k,hk⟩ := div
  rw [hk,src,List.length_map,pairs_length] at len
  have total : u.length = n+(k+k) := by omega
  have a : odd (reflected f u).length = false := by
    rw [pairs_length,Nat.two_mul,odd_add,Bool.xor_self]
  rw [blocks,bit,a,Bool.xor_false,paired_inv h.invol u nd,← Bool.xor_assoc,s,total,
    odd_add,odd_add,Bool.xor_self,Bool.xor_false,Bool.xor_self]

def Left (f : Row → Row) (r : Row) := decide (clockKey (plain r) < clockKey (f r))

structure Reflection (f : Row → Row) (t : Trail) : Prop where
  sym : Action f (src t)
  cover : Cover t
  step : ∀ a b, (a,b) ∈ t → (f a = plain (f b) ∨ f a = bob (f b))
  used : ∀ a ∈ src t, clockKey (plain a) ≠ clockKey (f a)

def half (f : Row → Row) (t : Trail) := t.filter fun z => Left f z.1

theorem same_front (h : b = plain a ∨ b = bob a) : clockKey b = clockKey (plain a) := by
  rcases h with rfl|rfl <;> rfl

theorem Reflection.opposite (r : Reflection f t) (h : (a,b) ∈ t) :
    Left f a = !Left f (f b) := by
  have p := same_front (r.cover.circuit.slow _ _ h)
  have q := same_front (r.step _ _ h)
  have ne := r.used _ (step_src h)
  unfold Left
  rw [r.sym.invol,← q,p]
  apply Bool.eq_iff_iff.mpr
  simp
  omega

theorem Reflection.rest (r : Reflection f t) :
    (dst (half f t)).map f |>.Perm ((src t).filter (fun a => !Left f a)) := by
  have e : (dst (half f t)).map f = ((dst t).map f).filter (fun a => !Left f a) := by
    simp only [dst,half,List.filter_map,List.map_map]
    congr 1
    apply List.filter_congr
    rintro ⟨a,b⟩ h
    exact r.opposite h
  rw [e]
  exact ((r.cover.circuit.round.symm.map f).trans r.sym.perm.symm).filter _

theorem Reflection.starts (r : Reflection f t) :
    (src (reflected f (half f t))).Perm (src t) := by
  have e : src (half f t) = (src t).filter (Left f) := by
    simp only [src,half,List.filter_map,Function.comp_def]
  have p := paired_sources f (half f t)
  rw [e] at p
  exact p.trans ((List.Perm.append_left _ r.rest).trans (List.filter_append_perm _ _))

theorem Reflection.matching (r : Reflection f t) : Same (reflected f (half f t)) t := by
  have srcp := r.starts
  have dstp := (paired_perm r.sym.invol (half f t)).trans
    ((srcp.map f).trans (r.sym.perm.symm.trans r.cover.circuit.round))
  have m := matching_of_circuit r.cover.circuit (fun _ h => (r.cover.even _ h).1)
  refine ⟨⟨srcp.symm.nodup m.once,dstp.symm.nodup m.twice,
    fun a ha => m.valid a (srcp.mem_iff.mp ha),?_⟩,m,srcp,dstp⟩
  intro a b h
  obtain ⟨⟨u,v⟩,p,z⟩ := List.mem_flatMap.mp h
  have old := (List.mem_filter.mp p).1
  simp only [List.mem_cons,List.not_mem_nil,or_false,Prod.mk.injEq] at z
  rcases z with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact m.step _ _ old
  · exact r.step _ _ old

theorem Reflection.even (r : Reflection f t) (d : ∃ k, (fixes f (src t)).length = 4*k) :
    blocks t = false := by
  rw [← r.matching.parity]
  apply paired_sign _ (r.sym.reorder r.starts.symm)
  obtain ⟨k,h⟩ := d
  exact ⟨k,(r.starts.filter _).length_eq.trans h⟩

#print axioms Reflection.even
end Ringing.Mirror
