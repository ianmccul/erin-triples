module
public import JoinData

@[expose] public section
/-!
One or several round blocks. The number of blocks, the arrows and the
rows are all recorded. The calls need not agree between different blocks.
-/
set_option autoImplicit false
namespace Ringing.Join
open Three

/-- Each component is a round block of more than k sixes. -/
inductive Collection (k : Nat) : Nat → Trail → List Row → Prop
  | empty : Collection k 0 [] []
  | add {r : Row} {w : List Six} {n : Nat} {t : Trail} {xs : List Row} :
      Even r → Erin w → finish r w = r → k < w.length → Collection k n t xs →
      Collection k (n+1) (trail r w ++ t) (rows r w ++ xs)

variable {r : Row} {w : List Six} {n k : Nat} {t u : Trail} {xs ys : List Row}

/-- The condition of being true is supplied separately. -/
structure Portion (t : Trail) (xs : List Row) : Prop where
  circuit : Circuit t
  even : ∀ a ∈ src t, Even a
  member : ∀ a ∈ src t, a ∈ xs
  rotated : ∀ a ∈ xs, rotateFront a ∈ xs
  apart : ∀ a ∈ src t, rotateFront a ∉ src t
  hit : ∀ a ∈ xs, Even a →
    a ∈ src t ∨ rotateFront a ∈ src t ∨ rotateFront (rotateFront a) ∈ src t

theorem one_portion (er : Even r) (s : Erin w) (h : finish r w = r)
    (nd : (rows r w).Nodup) : Portion (trail r w) (rows r w) where
  circuit := ⟨distinct nd,returns h,fun _ _ x => only_steps s x⟩
  even := fun _ h => walk_even er h
  member := fun _ h => start_row h
  rotated := rotate_part r w
  apart := separate er.1 nd
  hit := fun _ h e => rotations_cover er e h

theorem Portion.combine (p : Portion t xs) (q : Portion u ys)
    (disj : ∀ a ∈ xs, ∀ b ∈ ys, a ≠ b) : Portion (t ++ u) (xs ++ ys) where
  circuit := by
    constructor
    · rw [src_app,List.nodup_append]
      exact ⟨p.circuit.once,q.circuit.once,fun a ha b hb =>
        disj _ (p.member a ha) _ (q.member b hb)⟩
    · rw [src_app,dst_app]
      exact p.circuit.round.append q.circuit.round
    · intro a b h
      exact (List.mem_append.mp h).elim (p.circuit.slow a b) (q.circuit.slow a b)
  even := by
    intro a h
    rw [src_app] at h
    exact (List.mem_append.mp h).elim (p.even a) (q.even a)
  member := by
    intro a h
    rw [src_app,List.mem_append] at h
    exact List.mem_append.mpr (h.imp (p.member a) (q.member a))
  rotated := by
    intro a h
    exact List.mem_append.mpr ((List.mem_append.mp h).imp (p.rotated a) (q.rotated a))
  apart := by
    intro a ha hb
    rw [src_app,List.mem_append] at ha hb
    rcases ha with x | x <;> rcases hb with y | y
    · exact p.apart _ x y
    · exact disj _ (p.rotated a (p.member _ x)) _ (q.member _ y) rfl
    · exact disj _ (p.member _ y) _ (q.rotated a (q.member _ x)) rfl
    · exact q.apart _ x y
  hit := by
    intro a h e
    simp only [src_app,List.mem_append]
    rcases List.mem_append.mp h with h | h
    · have z := p.hit _ h e
      grind
    · have z := q.hit _ h e
      grind

theorem Portion.cover (p : Portion t xs) (h : AllRows xs) : Cover t := by
  refine ⟨p.circuit,p.even,?_⟩
  intro a ea
  have x := p.hit a ((h.full _).mpr ea.1) ea
  have l := p.apart a
  have m := p.apart (rotateFront a)
  have z := p.apart (rotateFront (rotateFront a))
  simp only [front3] at z
  simp only [Three.One,live,decide_eq_true_eq,decide_eq_false_iff_not]
  grind

theorem Collection.count (c : Collection k n t xs) (nd : xs.Nodup) :
    Portion t xs ∧ blocks t = odd n := by
  induction c with
  | empty =>
    exact ⟨⟨⟨List.nodup_nil,List.Perm.nil,by simp⟩,by simp [src],by simp [src],
      by simp,by simp [src],by simp⟩,rfl⟩
  | @add r w n t xs e s finish long _ ih =>
    obtain ⟨dl,dr,disj⟩ := List.nodup_append.mp nd
    have p := one_portion e s finish dl
    have ⟨q,sign⟩ := ih dr
    refine ⟨p.combine q disj,?_⟩
    have nz : w ≠ [] := by intro z; simp [z] at long
    rw [blocks_app p.circuit.round q.circuit.round,
      one_block (distinct dl) finish nz,sign,odd,Bool.true_xor]

theorem single_block (e : Even r) (s : Erin w) (h : finish r w = r)
    (long : k < w.length) : Collection k 1 (trail r w) (rows r w) := by
  simpa using Collection.add e s h long Collection.empty

theorem starts_length (r : Row) (w : List Six) : (starts r w).length = w.length := by
  induction w generalizing r with
  | nil => rfl
  | cons a w ih => simp [walk_cons, ih]

/-- A small closed set cannot meet one of the long blocks. -/
def NoSmall (k : Nat) (t : Trail) : Prop :=
  ∀ z : List Row, z.length ≤ k → (∀ a ∈ z, ∃ b ∈ z, (a,b) ∈ t) → ∀ a ∈ z, a ∉ src t

theorem Collection.piece {a : Row} (c : Collection k n t xs) (ha : a ∈ src t) :
    ∃ r w, finish r w = r ∧ k < w.length ∧ a ∈ starts r w ∧ (trail r w).Sublist t := by
  induction c with
  | empty => simp [src] at ha
  | @add r w n t xs _ _ h l _ ih =>
    rw [src_app,List.mem_append] at ha
    rcases ha with p | p
    · exact ⟨r,w,h,l,p,List.sublist_append_left _ _⟩
    · obtain ⟨u,v,d,e,f,g⟩ := ih p
      exact ⟨u,v,d,e,f,g.trans (List.sublist_append_right _ _)⟩

theorem Collection.no_small (c : Collection k n t xs) (e : Circuit t) : NoSmall k t := by
  intro z small stays a ha live_a
  obtain ⟨r,w,h,long,mem,sub⟩ := c.piece live_a
  have step (u v : Row) (p : (u,v) ∈ trail r w) (hu : u ∈ z) : v ∈ z := by
    obtain ⟨b,hb,q⟩ := stays _ hu
    exact (e.out q (sub.subset p)) ▸ hb
  have f := follow (fun y => y ∈ z) step
  have hr := f.2 a mem ha
  rw [h] at hr
  have subset : starts r w ⊆ z := fun b hb => (f.1 hr).2 b hb
  have nd : (starts r w).Nodup := by
    exact e.once.sublist (sub.map Prod.fst)
  have le := nd.length_le_of_subset subset
  rw [starts_length] at le
  omega

/-- The seven starts of the plain course. -/
theorem NoSmall.no_course (h : NoSmall k t) (seven : 7 ≤ k) : ¬PlainCourse t := by
  rintro ⟨a,p⟩
  let b := plain a
  let d := plain b
  let e := plain d
  let f := plain e
  let g := plain f
  let i := plain g
  have l : (a,b) ∈ t ∧ (b,d) ∈ t ∧ (d,e) ∈ t ∧ (e,f) ∈ t ∧ (f,g) ∈ t ∧
      (g,i) ∈ t ∧ (i,a) ∈ t ∧ True := p
  rcases l with ⟨ab,bd,de,ef,fg,gi,ia,_⟩
  have all : ∀ r ∈ [a,b,d,e,f,g,i], ∃ s ∈ [a,b,d,e,f,g,i], (r,s) ∈ t := by
    intro r hr
    simp only [List.mem_cons,List.not_mem_nil,or_false] at hr
    rcases hr with rfl | rfl | rfl | rfl | rfl | rfl | rfl
    · exact ⟨b,by simp,ab⟩
    · exact ⟨d,by simp,bd⟩
    · exact ⟨e,by simp,de⟩
    · exact ⟨f,by simp,ef⟩
    · exact ⟨g,by simp,fg⟩
    · exact ⟨i,by simp,gi⟩
    · exact ⟨a,by simp,ia⟩
  exact h [a,b,d,e,f,g,i] seven all a (by simp) (step_src ab)

/-- Eight different suffixes suffice to distinguish an extent from
one course. We don't need the full count of 840. -/
def suffix4 (r : Row) := (r.d,r.e,r.f,r.g)

def examples := [1234567,1234675,1234756,1235476,1235647,1235764,1236457,1236574].map decimal

theorem Cover.long (c : Cover t) : 7 < (src t).length := by
  have ev : examples.all (fun r => decide (Even r)) = true := by decide
  have nd : (examples.map suffix4).Nodup := by decide
  have incl : examples.map suffix4 ⊆ (src t).map suffix4 := by
    intro u hu
    obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hu
    have x := c.rotates a (of_decide_eq_true (List.all_eq_true.mp ev _ ha))
    apply List.mem_map.mpr
    rcases x with l | l | l
    · exact ⟨a,(live_iff _ _).mp l.1,rfl⟩
    · exact ⟨rotateFront a,(live_iff _ _).mp l.2.1,rfl⟩
    · exact ⟨rotateFront (rotateFront a),(live_iff _ _).mp l.2.2,rfl⟩
  have size := nd.length_le_of_subset incl
  rw [List.length_map,List.length_map] at size
  exact size

theorem peal (start : Even r) (erin : Erin w) (round : finish r w = r)
    (extent : AllRows (rows r w)) : Collection 7 1 (trail r w) (rows r w) := by
  have cover := (one_portion start erin round extent.once).cover extent
  have m : 7 < (starts r w).length := cover.long
  rw [starts_length] at m
  exact single_block start erin round m

end Ringing.Join
