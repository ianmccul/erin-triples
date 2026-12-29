module
public import JoinTree

@[expose] public section
/-! The link between a symmetric cover on actual rows and the finite
checks. We never assume that the calls respect the symmetry. -/
set_option autoImplicit false
namespace Ringing.Join
open Three

variable {b : Board} {t : Trail} {r : Row} {j : Nat}

theorem constant_on_cycle {g : Bell → Bell} (stable : Stable g t)
    {a : Row} {n : Nat} (h : a ∈ cycles g r n) : a ∈ src t ↔ r ∈ src t := by
  induction n generalizing r with
  | zero => simp [cycles] at h
  | succ n ih =>
    rcases List.mem_cons.mp h with rfl | h
    · rfl
    · exact (ih h).trans (stable r).symm

structure Case (b : Board) (t : Trail) : Prop where
  ok : b.Good
  exhaustive : allTest = true
  cover : Cover t
  stable : Stable b.spec.g t

namespace Case

def pick (b : Board) (t : Trail) : Pick := fun i =>
  if i < 3*b.n then live t (b.row i) else i < 840 && i % 3 == 0

variable (c : Case b t)
include c

theorem off (i : Nat) (h : 840 ≤ i) : pick b t i = false := by
  have := c.ok.small
  simp [pick, show ¬i < 3*b.n by omega, show ¬i < 840 by omega]

theorem marked (e : Even r) :
    b.idOf r < 840 ∧ pick b t (b.idOf r) = live t r := by
  have z := checked_rows c.ok.labels r
  simp only [e, decide_true, Bool.not_true, Bool.false_or,
    Bool.and_eq_true, decide_eq_true_eq, List.contains_iff_mem] at z
  have := c.ok.small
  refine ⟨by omega, Bool.eq_iff_iff.mpr ?_⟩
  simp only [pick, z.1, ite_true, live_iff]
  exact constant_on_cycle c.stable z.2

theorem mark_iff (e : Even r) : pick b t (b.idOf r) = true ↔ r ∈ src t := by
  rw [(c.marked e).2, live_iff]

theorem one (hj : j < 280) :
    One (pick b t (3*j)) (pick b t (3*j+1)) (pick b t (3*j+2)) := by
  by_cases lt : j < b.n
  · have p := List.all_eq_true.mp c.ok.triples j (List.mem_range.mpr lt)
    simp only [Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq, beq_iff_eq] at p
    obtain ⟨⟨⟨⟨e0,e1⟩,e2⟩,l0⟩,a⟩ := p
    have u := c.cover.rotates _ e0
    rw [← (c.marked e0).2, ← (c.marked e1).2, ← (c.marked e2).2, l0] at u
    rcases a with ⟨l1,l2⟩ | ⟨l1,l2⟩
    · rw [l1,l2] at u
      exact u
    · rw [l1,l2] at u
      exact u.swap
  · left
    simp only [pick, ite_eq_right (show ¬3*j < 3*b.n by omega),
      ite_eq_right (show ¬3*j+1 < 3*b.n by omega), ite_eq_right (show ¬3*j+2 < 3*b.n by omega),
      Bool.and_eq_true, Bool.and_eq_false_imp, decide_eq_true_eq, beq_iff_eq, beq_eq_false_iff_ne]
    omega

theorem triple : Triple (pick b t) := by
  intro j hj
  have u := c.one hj
  unfold Three.One at u
  grind

omit c in
theorem padding (b : Board) (t : Trail) : ∀ i ∈ b.pad, Literal (pick b t) i := by
  intro i hi
  obtain ⟨j,hj,h⟩ := List.mem_filterMap.mp hi
  have small := List.mem_range.mp hj
  split at h
  · have e := Option.some.inj h
    subst i
    have pos : pick b t (3*j) = true := by
      simp [pick, show ¬3*j < 3*b.n by omega, show 3*j < 840 by omega]
    exact (literal_iff (by omega : 3*j < 840) true).mpr pos
  · contradiction

theorem fits_suffix (hj : j < 280) :
    FitsAt b.tbl.grid (pick b t) j (at0 b.tbl.init j) := by
  obtain ⟨n,hn,p⟩ := threeWord_true hj (c.one hj)
  have clause := List.all_eq_true.mp (List.all_eq_true.mp c.ok.initial j
    (List.mem_range.mpr hj)) n (List.mem_range.mpr hn)
  exact ⟨_,List.contains_iff_mem.mp clause,p⟩

theorem fits_given {w : Word} {k : Nat} (p : TrueWord (pick b t) w)
    (ok : b.accepts w k = true) : FitsAt b.tbl.grid (pick b t) k (at0 b.tbl.init k) := by
  rcases Bool.or_eq_true _ _ |>.mp ok with ok | no
  · obtain ⟨z,hz,sub⟩ := List.any_eq_true.mp ok
    exact ⟨z,hz,fun v hv => p v (List.contains_iff_mem.mp (List.all_eq_true.mp sub v hv))⟩
  · obtain ⟨j,hj,clash⟩ := List.any_eq_true.mp no
    obtain ⟨n,hn,word⟩ := threeWord_true (List.mem_range.mp hj) (c.one (List.mem_range.mp hj))
    have contra := List.all_eq_true.mp clash n (List.mem_range.mpr hn)
    obtain ⟨v,hv,opposite⟩ := List.any_eq_true.mp contra
    exact False.elim (no_flip (word v hv) (p _ (List.contains_iff_mem.mp opposite)))

theorem true_word (rs : List Row) (good : ∀ r ∈ rs, Even r) :
    TrueWord (pick b t) (b.wordOf rs (rs.map (live t))) := by
  induction rs with
  | nil => simp [TrueWord,Spec.Index.wordOf]
  | cons r rs ih =>
    have h := c.marked (good _ List.mem_cons_self)
    have here := (literal_iff h.1 _).mpr h.2
    intro v hv
    change v ∈ lit (b.idOf r) (live t r) :: b.wordOf rs (rs.map (live t)) at hv
    rcases List.mem_cons.mp hv with rfl | hv
    · exact here
    · exact ih (fun a ha => good a (List.mem_cons_of_mem r ha)) v hv

theorem fits_joint (hj : j < 280) :
    FitsAt b.tbl.grid (pick b t) (280+j) (at0 b.tbl.init (280+j)) := by
  have z := List.all_eq_true.mp c.ok.joints j (List.mem_range.mpr hj)
  split at z
  · obtain ⟨a,d⟩ := Bool.and_eq_true _ _ |>.mp z
    have good := c.true_word (Three.sites (b.joint j))
      (fun r hr => of_decide_eq_true (List.all_eq_true.mp a r hr))
    exact c.fits_given good (List.all_eq_true.mp d _
      (c.cover.circuit.legal (fun r h => (c.cover.even r h).1) (b.joint j)))
  · exact ⟨[],List.contains_iff_mem.mp z,by simp⟩

theorem fits : Fits b.tbl.grid (pick b t) b.tbl.init := by
  refine ⟨c.ok.size, ?_⟩
  intro k hk
  by_cases small : k < 280
  · exact c.fits_suffix small
  · have eq : k = 280 + (k-280) := by omega
    have proof := c.fits_joint (show k-280 < 280 by omega)
    rw [← eq] at proof
    exact proof
theorem force {n : Nat} (e : Even r) (h : b.forced (pick b t) n r = true) :
    consecutive t n r := by
  induction n generalizing r with
  | zero => trivial
  | succ n ih =>
    simp only [Spec.Index.forced, Bool.and_eq_true, Bool.not_eq_true'] at h
    obtain ⟨⟨pr,nb⟩,rest⟩ := h
    obtain ⟨a,ha⟩ := from_src ((c.mark_iff e).mp pr)
    refine ⟨?_,ih (even_next e ⟨.slow,.plain⟩) rest⟩
    rcases c.cover.circuit.slow _ _ ha with p | q
    · exact p ▸ ha
    · subst a
      have u := c.cover.circuit.step_dst ha
      have v := (c.mark_iff (c.cover.even _ u)).mpr u
      exact Bool.noConfusion (nb.symm.trans v)

theorem proposals :
    (src t).Perm (src (b.propose (pick b t))) := by
  have ha := c.exhaustive
  simp only [allTest,Bool.and_eq_true,decide_eq_true_eq] at ha
  obtain ⟨⟨nd,ev⟩,all⟩ := ha
  have p : src (b.propose (pick b t)) = b.startsOf (pick b t) := by
    simp [src,Spec.Index.propose, Function.comp_def]
  rw [p]
  unfold Spec.Index.startsOf
  have distinct : (allStarts.filter (fun r => pick b t (b.idOf r))).Nodup :=
    List.filter_sublist.nodup nd
  apply (List.perm_ext_iff_of_nodup c.cover.circuit.once distinct).mpr
  intro r
  rw [List.mem_filter]
  constructor
  · intro h
    have hr := c.cover.even _ h
    have mem := checked_rows all r
    simp only [hr,decide_true,Bool.not_true,Bool.false_or,List.contains_iff_mem] at mem
    exact ⟨mem,(c.mark_iff hr).mpr h⟩
  · rintro ⟨h,sel⟩
    exact (c.mark_iff (of_decide_eq_true (List.all_eq_true.mp ev _ h))).mp sel

theorem parity (h : Spec.Index.checkEven (b.propose (pick b t)) = true) :
    blocks t = false := by
  simp only [Spec.Index.checkEven,Bool.and_eq_true,Bool.not_eq_true',decide_eq_true_eq] at h
  have p := c.proposals
  have m := matching_of_circuit c.cover.circuit (fun a ha => (c.cover.even a ha).1)
  have q : Matching (b.propose (pick b t)) := by
    have nd := p.nodup m.once
    refine ⟨nd,h.2.nodup nd,fun a ha => m.valid a (p.mem_iff.mpr ha),?_⟩
    intro a d hd
    obtain ⟨r,_,e⟩ := List.mem_map.mp hd
    cases e
    unfold Spec.Index.after
    split <;> simp
  have same : Same t (b.propose (pick b t)) :=
    ⟨m,q,p,c.cover.circuit.round.symm.trans (p.trans h.2)⟩
  exact same.parity.trans h.1

theorem survivor (oddBlocks : blocks t = true) (long : ¬ PlainCourse t) :
    b.excludes (pick b t) = false := by
  apply Bool.eq_false_iff.mpr
  intro test
  rcases Bool.or_eq_true _ _ |>.mp test with h | h
  · obtain ⟨r,_,eq⟩ := List.any_eq_true.mp h
    obtain ⟨e,f⟩ := Bool.and_eq_true _ _ |>.mp eq
    exact long ⟨r,c.force (of_decide_eq_true e) f⟩
  · exact Bool.noConfusion (oddBlocks.symm.trans (c.parity h))

theorem impossible (closed : Closed b []) (oddBlocks : blocks t = true)
    (long : ¬ PlainCourse t) : False := by
  exact closed (pick b t)
    ⟨c.ok.verified,c.fits,c.off,c.triple,c.survivor oddBlocks long,padding b t⟩ (by simp)

end Case
end Ringing.Join
