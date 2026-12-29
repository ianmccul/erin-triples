module
public import WideData

@[expose] public section
/-!
Any hypothetical odd cover with the triple reflection gives an
assignment that passes every local check. At a terminal assignment
we use either the sign of an explicit matching, or the fact that a
reflection without occupied fixed joints has even sign.
-/
set_option autoImplicit false
namespace Ringing.Wide
open Join Mirror
open Three (Trail src dst Even live live_iff sites checked_rows plain bob clockKey)

variable {t : Trail} {a : Row} {i j : Nat}

theorem label (ok : SoundInput) (e : Even a) :
    idOf a < 1296 ∧ (row (idOf a) = a ∨ row (idOf a) = axis a) ∧
    (clockKey (plain a) ≠ clockKey (axis a) ∨ idOf a ∈ suspects) := by
  have q := checked_rows ok.labels a
  simp only [e,decide_true,Bool.not_true,Bool.false_or,Bool.and_eq_true,
    Bool.or_eq_true,decide_eq_true_eq,List.contains_iff_mem,beq_iff_eq,bne_iff_ne] at q
  exact ⟨q.1.1,q.1.2,q.2⟩

theorem vertex (ok : SoundInput) (hi : i < 1296) :
    Even (row i) ∧ idOf (row i) = i := by
  simpa only [Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] using
    List.all_eq_true.mp ok.back i (List.mem_range.mpr hi)

def TrueWord (x : Pick) (w : Word) := ∀ v ∈ w, Literal x v

theorem word_true {x : Pick} (hj : j < 432)
    (one : Three.One (x (3*j)) (x (3*j+1)) (x (3*j+2))) :
    ∃ n < 3, TrueWord x (word j n) := by
  have h0 : 3*j < 1296 := by omega
  have h1 : 3*j+1 < 1296 := by omega
  have h2 : 3*j+2 < 1296 := by omega
  rcases one with a | a | a
  · refine ⟨0,by decide,?_⟩
    simpa [TrueWord,word,literal_iff h0,literal_iff h1,literal_iff h2] using a
  · refine ⟨1,by decide,?_⟩
    simpa [TrueWord,word,literal_iff h0,literal_iff h1,literal_iff h2] using a
  · refine ⟨2,by decide,?_⟩
    simpa [TrueWord,word,literal_iff h0,literal_iff h1,literal_iff h2] using a

structure Example (t : Trail) : Prop where
  ok : SoundInput
  cover : Cover t
  rev : Reversible Mirror.triple t
  odd : blocks t = true

def take (t : Trail) : Pick := fun i => i < 1296 && live t (row i)

namespace Example
variable (p : Example t)
include p

theorem marked (e : Even a) : take t (idOf a) = live t a := by
  obtain ⟨small,h,_⟩ := label p.ok e
  apply Bool.eq_iff_iff.mpr
  simp only [take,small,decide_true,Bool.true_and,live_iff]
  rcases h with l|l
  · rw [l]
  · rw [l]; exact (p.rev a).symm

theorem mark_iff (e : Even a) : take t (idOf a) = true ↔ a ∈ src t := by
  rw [p.marked e,live_iff]

theorem pinned : ∀ i ∈ fixed, Literal (take t) i := by
  intro i hi
  have q := List.all_eq_true.mp p.ok.pin i hi
  simp only [Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at q
  have v := vertex p.ok q.1
  have chosen := (p.mark_iff v.1).mpr (fixed_start p.rev p.cover v.1 q.2)
  rw [v.2] at chosen
  exact (literal_iff q.1 true).mpr chosen

theorem one (hj : j < 432) :
    Three.One (take t (3*j)) (take t (3*j+1)) (take t (3*j+2)) := by
  have u := List.all_eq_true.mp p.ok.triples j (List.mem_range.mpr hj)
  simp only [Bool.and_eq_true,Bool.or_eq_true,decide_eq_true_eq,beq_iff_eq] at u
  obtain ⟨⟨e1,e2⟩,z⟩ := u
  obtain ⟨e0,l0⟩ := vertex p.ok (show 3*j < 1296 by omega)
  have v := p.cover.rotates _ e0
  rw [← p.marked e0,← p.marked e1,← p.marked e2,l0] at v
  rcases z with ⟨l1,l2⟩|⟨l1,l2⟩
  · rw [l1,l2] at v; exact v
  · rw [l1,l2] at v; exact v.swap

theorem triple : Triple (take t) := by
  intro j hj
  have u := p.one hj
  unfold Three.One at u
  grind

theorem fits_suffix (hj : j < 432) :
    FitsAt system.grid (take t) j (at0 system.init j) := by
  obtain ⟨n,hn,q⟩ := word_true hj (p.one hj)
  have z := List.all_eq_true.mp (List.all_eq_true.mp p.ok.initial j
    (List.mem_range.mpr hj)) n (List.mem_range.mpr hn)
  exact ⟨_,List.contains_iff_mem.mp z,q⟩

theorem fits_given {w : Word} {k : Nat} (q : TrueWord (take t) w)
    (ok : accepts w k = true) : FitsAt system.grid (take t) k (at0 system.init k) := by
  rcases Bool.or_eq_true _ _ |>.mp ok with ok | no
  · obtain ⟨z,hz,sub⟩ := List.any_eq_true.mp ok
    exact ⟨z,hz,fun v hv => q v (List.contains_iff_mem.mp (List.all_eq_true.mp sub v hv))⟩
  · obtain ⟨j,hj,clash⟩ := List.any_eq_true.mp no
    obtain ⟨n,hn,a⟩ := word_true (List.mem_range.mp hj) (p.one (List.mem_range.mp hj))
    have contra := List.all_eq_true.mp clash n (List.mem_range.mpr hn)
    obtain ⟨v,hv,opposite⟩ := List.any_eq_true.mp contra
    exact False.elim (no_flip (a v hv) (q _ (List.contains_iff_mem.mp opposite)))

theorem true_word (rs : List Row) (good : ∀ r ∈ rs, Even r) :
    TrueWord (take t) (wordOf rs (rs.map (live t))) := by
  induction rs with
  | nil => simp [TrueWord,wordOf]
  | cons r rs ih =>
    have er := good _ List.mem_cons_self
    have here := (literal_iff (label p.ok er).1 _).mpr (p.marked er)
    intro v hv
    change v ∈ lit (idOf r) (live t r) :: wordOf rs (rs.map (live t)) at hv
    rcases List.mem_cons.mp hv with rfl | hv
    · exact here
    · exact ih (fun a ha => good a (List.mem_cons_of_mem r ha)) v hv

theorem fits_joint (hj : j < 432) :
    FitsAt system.grid (take t) (432+j) (at0 system.init (432+j)) := by
  have z := List.all_eq_true.mp p.ok.joints j (List.mem_range.mpr hj)
  obtain ⟨a,b⟩ := Bool.and_eq_true _ _ |>.mp z
  have good := p.true_word (sites (site j))
    (fun r hr => of_decide_eq_true (List.all_eq_true.mp a r hr))
  exact p.fits_given good (List.all_eq_true.mp b _
    (p.cover.circuit.legal (fun r h => (p.cover.even r h).1) (site j)))

theorem fits : Fits system.grid (take t) system.init := by
  refine ⟨p.ok.size,?_⟩
  intro k hk
  by_cases small : k < 432
  · exact p.fits_suffix small
  · have eq : k = 432 + (k-432) := by omega
    have proof := p.fits_joint (show k-432 < 432 by omega)
    rw [← eq] at proof
    exact proof

theorem proposals :
    (src t).Perm (src (actual.propose (take t))) := by
  have ha := p.ok.complete
  simp only [allTest,Bool.and_eq_true,decide_eq_true_eq] at ha
  obtain ⟨⟨nd,ev⟩,all⟩ := ha
  have pp : src (actual.propose (take t)) = actual.startsOf (take t) := by
    simp [src,Spec.Index.propose, Function.comp_def]
  rw [pp]
  unfold Spec.Index.startsOf
  have distinct : (allStarts.filter (fun r => take t (actual.idOf r))).Nodup :=
    List.filter_sublist.nodup nd
  apply (List.perm_ext_iff_of_nodup p.cover.circuit.once distinct).mpr
  intro r
  rw [List.mem_filter]
  constructor
  · intro h
    have hr := p.cover.even _ h
    have mem := checked_rows all r
    simp only [hr,decide_true,Bool.not_true,Bool.false_or,List.contains_iff_mem] at mem
    exact ⟨mem,(p.mark_iff hr).mpr h⟩
  · rintro ⟨h,sel⟩
    exact (p.mark_iff (of_decide_eq_true (List.all_eq_true.mp ev _ h))).mp sel

theorem parity (h : Spec.Index.checkEven (actual.propose (take t)) = true) :
    blocks t = false := by
  simp only [Spec.Index.checkEven,Bool.and_eq_true,Bool.not_eq_true',decide_eq_true_eq] at h
  have pp := p.proposals
  have m := matching_of_circuit p.cover.circuit (fun a ha => (p.cover.even a ha).1)
  have q : Matching (actual.propose (take t)) := by
    have nd := pp.nodup m.once
    refine ⟨nd,h.2.nodup nd,fun a ha => m.valid a (pp.mem_iff.mpr ha),?_⟩
    intro a d hd
    obtain ⟨r,_,e⟩ := List.mem_map.mp hd
    cases e
    unfold Spec.Index.after
    split <;> simp
  have same : Same t (actual.propose (take t)) :=
    ⟨m,q,pp,p.cover.circuit.round.symm.trans (pp.trans h.2)⟩
  exact same.parity.trans h.1



theorem survivor : reject (take t) = false := by
  obtain ⟨a,ha,q⟩ := Mirror.active p.cover p.ok.complete p.ok.count p.rev p.odd
  have e := p.cover.even a ha
  have sel := (label p.ok e).2.2.resolve_left (fun h => h q)
  have here : suspects.any (take t) = true :=
    List.any_eq_true.mpr ⟨idOf a,sel,(p.mark_iff e).mpr ha⟩
  unfold reject
  rw [here,Bool.not_true,Bool.false_or]
  apply Bool.eq_false_iff.mpr
  intro h
  exact Bool.noConfusion (p.odd.symm.trans (p.parity h))

theorem witness : Witness (take t) := by
  refine ⟨p.ok.verified,p.fits,?_,p.triple,p.survivor,p.pinned⟩
  intro i hi
  simp [take,Nat.not_lt.mpr hi]

end Example
end Ringing.Wide
