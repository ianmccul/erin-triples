module
public import JoinSign

@[expose] public section
/-!
Two partial matchings with the same sources and the same targets
differ by disjoint three-cycles. In particular the parity of a cover
depends only on its six starts, even without any symmetry.
-/
set_option autoImplicit false
namespace Ringing.Join
open Three

theorem src_app (a b : Trail) : src (a ++ b) = src a ++ src b := List.map_append
theorem dst_app (a b : Trail) : dst (a ++ b) = dst a ++ dst b := List.map_append

private theorem regroup (a b c d e f : Bool) :
    (((a ^^ b) ^^ c) ^^ ((d ^^ e) ^^ f)) = ((a ^^ d) ^^ (b ^^ e) ^^ (c ^^ f)) := by
  decide +revert

theorem bit_app (t u : Trail) :
    bit (t ++ u) = (bit t ^^ bit u ^^ (across (src t) (src u) ^^ across (dst t) (dst u))) := by
  simp only [bit,src_app,dst_app,inv_append]
  exact regroup _ _ _ _ _ _

theorem blocks_app {t u : Trail} (a : (src t).Perm (dst t)) (b : (src u).Perm (dst u)) :
    blocks (t ++ u) = (blocks t ^^ blocks u) := by
  simp only [blocks,bit_app,List.length_append,odd_add,across_perm a b,Bool.xor_self,
    Bool.false_xor,Bool.xor_assoc,Bool.xor_left_comm,Bool.xor_comm]

structure Matching (t : Trail) : Prop where
  once : (src t).Nodup
  twice : (dst t).Nodup
  valid : ∀ a ∈ src t, Valid a
  step : ∀ a b, (a,b) ∈ t → b = plain a ∨ b = bob a

theorem matching_of_circuit {t : Trail} (q : Circuit t) (v : ∀ a ∈ src t, Valid a) :
    Matching t := ⟨q.once,q.round.nodup q.once,v,q.slow⟩

variable {t u : Trail} {a b : Row}

theorem Matching.out (m : Matching t) {c : Row} (x : (a,b) ∈ t) (y : (a,c) ∈ t) : b = c :=
  (Prod.mk.inj (unique_image (f := Prod.fst) m.once x y rfl)).2

theorem Matching.endAt (_m : Matching t) (x : (a,b) ∈ t) : b ∈ dst t :=
  List.mem_map.mpr ⟨_,x,rfl⟩

theorem Matching.rest {v w : Trail} (m : Matching t) (p : t.Perm (v++w)) :
    Matching w where
  once := (List.nodup_append.mp (List.map_append (l₁ := v) (l₂ := w) (f := Prod.fst) ▸ (p.map Prod.fst).nodup m.once)).2.1
  twice := (List.nodup_append.mp (List.map_append (l₁ := v) (l₂ := w) (f := Prod.snd) ▸ (p.map Prod.snd).nodup m.twice)).2.1
  valid := fun a h => m.valid a ((p.map Prod.fst).mem_iff.mpr (by
    change a ∈ src (v++w)
    rw [src_app]
    exact List.mem_append_right _ h))
  step := fun a b h => m.step _ _ (p.mem_iff.mpr (List.mem_append_right _ h))

structure Same (t u : Trail) : Prop where
  l : Matching t
  r : Matching u
  start : (src t).Perm (src u)
  stop : (dst t).Perm (dst u)

theorem Same.rev (h : Same t u) : Same u t :=
  ⟨h.r,h.l,h.start.symm,h.stop.symm⟩

theorem Same.remove {v w s l : Trail} (h : Same t u)
    (e : t.Perm (v++s)) (f : u.Perm (w++l))
    (p : (src v).Perm (src w)) (q : (dst v).Perm (dst w)) :
    Same s l := by
  have A : (src (v++s)).Perm (src (w++l)) :=
    (e.map Prod.fst).symm.trans (h.start.trans (f.map Prod.fst))
  have D : (dst (v++s)).Perm (dst (w++l)) :=
    (e.map Prod.snd).symm.trans (h.stop.trans (f.map Prod.snd))
  rw [src_app,src_app] at A
  rw [dst_app,dst_app] at D
  exact ⟨h.l.rest e,h.r.rest f,
    (List.perm_append_left_iff _).mp (A.trans (p.symm.append_right _)),
    (List.perm_append_left_iff _).mp (D.trans (q.symm.append_right _))⟩

theorem Same.restore {v w s l : Trail} (h : Same t u)
    (e : t.Perm (v++s)) (f : u.Perm (w++l))
    (p : (src v).Perm (src w)) (q : (dst v).Perm (dst w))
    (front : bit v = bit w) (back : bit s = bit l) : bit t = bit u := by
  have k := h.remove e f p q
  rw [bit_perm e h.l.once h.l.twice,bit_perm f h.r.once h.r.twice,bit_app,bit_app,front,back,
    across_perm p k.start,across_perm q k.stop]

/-- Once one plain becomes a bob the next one must do so too. -/
theorem Same.force (m : Same t u) {x : Row}
    (p : (x,plain x) ∈ t) (q : (x,bob x) ∈ u) :
    (other x,plain (other x)) ∈ t ∧ (other x,bob (other x)) ∈ u := by
  have hx := m.l.valid x (step_src p)
  obtain ⟨⟨d,y⟩,hd,hdy⟩ := List.mem_map.mp (m.stop.mem_iff.mpr (m.r.endAt q))
  change y = bob x at hdy
  subst y
  have hd' : d = other x := by
    rcases m.l.step _ _ hd with z | z
    · exact (congrArg beforeP z).symm
    · have eq : x = d := congrArg beforeB z
      subst d
      exact False.elim (dest_diff hx (m.l.out p hd))
  subst d
  refine ⟨hd,?_⟩
  obtain ⟨y,hy⟩ := from_src (m.start.mem_iff.mp (step_src hd))
  rcases m.r.step _ _ hy with rfl | rfl
  · have e : x = other x :=
      (Prod.mk.inj (unique_image (f := Prod.snd) m.r.twice q hy rfl)).1
    exact False.elim (dest_diff hx (congrArg plain e))
  · exact hy

theorem take_three {x : Row} (hx : Valid x) (f : Row → Row)
    (p : (x,f x) ∈ t) (q : (other x,f (other x)) ∈ t)
    (r : (other (other x),f (other (other x))) ∈ t) :
    ∃ l, t.Perm ([(x,f x),(other x,f (other x)),(other (other x),f (other (other x)))] ++ l) := by
  have h₁ : other x ≠ x := fun e => dest_diff hx (congrArg plain e.symm)
  have h₂ : other (other x) ≠ other x := fun e => h₁ (congrArg (fun z => other (other z)) e)
  have h₃ : other (other x) ≠ x := fun e => h₁ (congrArg other e).symm
  have pp := List.perm_cons_erase p
  have qq := List.perm_cons_erase ((List.mem_cons.mp (pp.mem_iff.mp q)).resolve_left
    (fun e => h₁ (congrArg Prod.fst e)))
  have rr := List.perm_cons_erase ((List.mem_cons.mp (qq.mem_iff.mp
    ((List.mem_cons.mp (pp.mem_iff.mp r)).resolve_left
      (fun e => h₃ (congrArg Prod.fst e))))).resolve_left (fun e => h₂ (congrArg Prod.fst e)))
  exact ⟨_,pp.trans (.cons _ (qq.trans (.cons _ rr)))⟩

private theorem cycle3 (x y z : Row) (h : [x,y,z].Nodup) :
    inv [x,y,z] = inv [y,z,x] := by
  have t := rotate x (List.nodup_cons.mp h).1
  simp only [List.cons_append,List.nil_append,List.length_cons,List.length_nil,odd,
    Bool.not_false,Bool.not_true] at t
  exact (show ∀ a b : Bool, (a ^^ b) = false → a = b by decide) _ _ t

def three (x : Row) (f : Row → Row) : Trail :=
  [(x,f x),(other x,f (other x)),(other (other x),f (other (other x)))]

theorem three_bit {x : Row} (h : (dst (three x plain)).Nodup) :
    bit (three x plain) = bit (three x bob) := by
  unfold bit
  exact congrArg (fun y => inv (src (three x plain)) ^^ y)
    (cycle3 (plain x) (bob x) (forbidden x) h)


theorem Same.batch (h : Same t u) {x : Row}
    (p : (x,plain x) ∈ t) (q : (x,bob x) ∈ u)
    (ih : ∀ a b : Trail, a.length < t.length → Same a b → bit a = bit b) :
    bit t = bit u := by
  have hx := h.l.valid _ (step_src p)
  obtain ⟨s,z⟩ := h.force p q
  obtain ⟨s',z'⟩ := h.force s z
  obtain ⟨l,hl⟩ := take_three hx plain p s s'
  obtain ⟨m,hm⟩ := take_three hx bob q z z'
  change t.Perm (three x plain ++ l) at hl
  change u.Perm (three x bob ++ m) at hm
  have a : (src (three x plain)).Perm (src (three x bob)) := .refl _
  have d : (dst (three x plain)).Perm (dst (three x bob)) :=
    List.perm_append_comm (l₁ := [plain x]) (l₂ := [bob x,forbidden x])
  have nd : (dst (three x plain ++ l)).Nodup := (hl.map Prod.snd).nodup h.l.twice
  rw [dst_app] at nd
  apply h.restore hl hm a d (three_bit (List.nodup_append.mp nd).1)
  apply ih _ _ _ (h.remove hl hm a d)
  rw [hl.length_eq,List.length_append]
  simp [three]

theorem Same.sign (h : Same t u) : bit t = bit u := by
  suffices main : ∀ n, ∀ a b : Trail, a.length = n → Same a b → bit a = bit b from
    main _ t u rfl h
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    intro t u eq h
    have len : t.length = u.length := by simpa [src] using h.start.length_eq
    cases t with
    | nil =>
      have : u = [] := List.length_eq_zero_iff.mp len.symm
      rw [this]
    | cons e t =>
      obtain ⟨x,y⟩ := e
      by_cases same : (x,y) ∈ u
      · have q := List.perm_cons_erase same
        have p : ((x,y)::t).Perm ([(x,y)]++t) := .refl _
        change u.Perm ([(x,y)]++_) at q
        have rest := h.remove p q (.refl _) (.refl _)
        exact h.restore p q (.refl _) (.refl _) rfl (ih t.length (by simp at eq; omega)
          _ _ rfl rest)
      · have a : (x,y) ∈ (x,y)::t := List.mem_cons_self
        obtain ⟨z,b⟩ := from_src (h.start.mem_iff.mp (step_src a))
        rcases h.l.step _ _ a with rfl | rfl <;>
          rcases h.r.step _ _ b with rfl | rfl
        · exact False.elim (same b)
        · apply h.batch a b
          exact fun s m lt => ih s.length (by omega) _ _ rfl
        · symm
          apply h.rev.batch b a
          exact fun s m lt => ih s.length (by omega) _ _ rfl
        · exact False.elim (same b)

theorem Same.parity (h : Same t u) : blocks t = blocks u := by
  have len : t.length = u.length := by simpa [src] using h.start.length_eq
  rw [blocks,blocks,h.sign,len]

#print axioms Same.parity
end Ringing.Join
