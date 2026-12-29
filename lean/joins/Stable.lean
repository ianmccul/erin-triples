module
public import NormalForms

@[expose] public section
/-! Transfer the assertions about the standard permutations to
arbitrarily named bells. Only the four standard cases and the two
finite checks from NormalForms are hypotheses. -/
set_option autoImplicit false
namespace Ringing.Join
open Three

variable {f g h : Name} {n k : Nat} {a r : Row} {w : List Six} {xs : List Row} {t : Trail}

def relabel (f : Name) (t : Trail) : Trail := t.map (fun z => (rename f z.1, rename f z.2))

theorem relabel_src (f : Name) (t : Trail) : src (relabel f t) = (src t).map (rename f) := by
  simp only [src,relabel,List.map_map,Function.comp_def]

theorem relabel_trail (f : Name) (r : Row) (w : List Six) :
    relabel f (trail r w) = trail (rename f r) w := by
  induction w generalizing r with
  | nil => rfl
  | cons s w ih =>
    rw [trail,trail,next_rename]
    exact congrArg (List.cons _) (ih _)

theorem rename_comp (f g : Name) (r : Row) : rename f (rename g r) = rename (f ∘ g) r := rfl

theorem rename_one (i : Function.Injective f) : Function.Injective (rename f) := by
  rintro ⟨a,b,c,d,e,m,n⟩ ⟨A,B,C,D,E,M,N⟩ z
  simp only [rename,Row.mk.injEq] at *
  exact ⟨i z.1,i z.2.1,i z.2.2.1,i z.2.2.2.1,i z.2.2.2.2.1,
    i z.2.2.2.2.2.1,i z.2.2.2.2.2.2⟩

theorem Renaming.onto (p : Renaming f) : ∀ a, ∃ r, rename f r = a := by
  have range (b : Bell) : ∃ i, f i = b := by
    have ok := valid_relabel (show Valid rounds by unfold Valid; decide) p.inj
    have h := bell_pos ok b
    rw [bell_rename] at h
    exact ⟨_,h⟩
  intro a
  obtain ⟨i,hi⟩ := range a.a
  obtain ⟨j,hj⟩ := range a.b
  obtain ⟨m,hm⟩ := range a.c
  obtain ⟨u,hu⟩ := range a.d
  obtain ⟨v,hv⟩ := range a.e
  obtain ⟨z,hz⟩ := range a.f
  obtain ⟨l,hl⟩ := range a.g
  exact ⟨⟨i,j,m,u,v,z,l⟩,by simp only [rename,hi,hj,hm,hu,hv,hz,hl]⟩

theorem Stable.transport (s : Stable g t) (inj : Function.Injective f)
    (onto : ∀ a, ∃ r, rename f r = a) (rel : ∀ b, f (g b) = h (f b)) :
    Stable h (relabel f t) := by
  intro u
  obtain ⟨r,rfl⟩ := onto u
  have mem (a : Row) : rename f a ∈ src (relabel f t) ↔ a ∈ src t := by
    rw [relabel_src,List.mem_map]
    exact ⟨fun ⟨_,h,e⟩ => rename_one inj e ▸ h,fun h => ⟨_,h,rfl⟩⟩
  have eq : rename h (rename f r) = rename f (rename g r) := by
    simp only [rename,rel]
  rw [eq,mem,mem]
  exact s r

theorem Stable.powered (s : Stable g t) (n : Nat) : Stable (power g n) t := by
  intro a
  induction n with
  | zero => rfl
  | succ n ih => exact ih.trans (s (rename (power g n) a))

theorem Collection.relabelled (c : Collection k n t xs) (p : Renaming f) :
    Collection k n (relabel f t) (xs.map (rename f)) := by
  induction c with
  | empty => exact .empty
  | @add r w n t xs e s d l _ ih =>
    have ap : relabel f (trail r w ++ t) = relabel f (trail r w) ++ relabel f t :=
      List.map_append
    rw [ap,List.map_append,relabel_trail,← rows_rename]
    exact .add (p.keeps _ e) s (by rw [finish_rename,d]) l ih

theorem link_iff : links g f h = true ↔ ∀ a, f (g a) = h (f a) := by
  simp only [links,List.all_eq_true,List.mem_finRange,beq_iff_eq,true_implies]

theorem no_front (c : Cover t) : ¬ Stable front t := by
  intro s
  have p := c.rotates rounds (by decide)
  have q : live t rounds = live t (rotateFront rounds) := by
    apply Bool.eq_iff_iff.mpr
    rw [live_iff,live_iff]
    exact s rounds
  have z : live t (rotateFront rounds) = live t (rotateFront (rotateFront rounds)) := by
    apply Bool.eq_iff_iff.mpr
    rw [live_iff,live_iff]
    exact s (rotateFront rounds)
  unfold Three.One at p
  grind

def Absent (g : Name) := ∀ {n k : Nat} {t : Trail} {xs : List Row},
  Collection k n t xs → AllRows xs → 7 ≤ k → odd n = true → ¬ Stable g t

theorem classify (ok : preserves = true) (all : covered = true)
    (a3 : Absent gen) (a5 : Absent fiveMap) (a7 : Absent sevenMap)
    (inj : Function.Injective g) (moves : ∃ b, g b ≠ b) : Absent g := by
  intro n k t xs c e big hn s
  have v := valid_relabel (show Valid rounds by unfold Valid; decide) inj
  have complete := checked_rows all (rename g rounds)
  have fn : bell (rename g rounds) = g := tabulated g
  unfold Valid at v
  simp only [accounted,v,decide_true,Bool.not_true,Bool.false_or,Bool.or_eq_true,
    beq_iff_eq,fn] at complete
  rcases complete with (rfl'|p)|q
  · obtain ⟨b,hb⟩ := moves
    apply hb
    rw [← fn,rfl']
    exact (show ∀ i, bell rounds i = i by decide) b
  · obtain ⟨m,_,z⟩ := List.any_eq_true.mp p
    simp only [involPower,Bool.and_eq_true,decide_eq_true_eq] at z
    exact no_involution c e hn z.1 z.2 (s.powered m)
  obtain ⟨f,hf,u⟩ := List.any_eq_true.mp q
  have good := allowed ok hf
  have d := c.relabelled good
  have extent := good.all _ e
  have transfer {p h : Name} (st : Stable p t) (m : links p f h = true) :
      Stable h (relabel f t) :=
    st.transport good.inj good.onto (link_iff.mp m)
  simp only [reaches,Bool.or_eq_true] at u
  rcases u with (((one|three)|five)|seven)|cube
  · exact no_front ((d.count extent.once).1.cover extent) (transfer s one)
  · exact a3 d extent big hn (transfer s three)
  · exact a5 d extent big hn (transfer s five)
  · exact a7 d extent big hn (transfer s seven)
  · exact a7 d extent big hn (transfer (s.powered 3) cube)

#print axioms classify
end Ringing.Join

@[expose] public section
namespace Ringing.Join
open Three

/-- For a peal we can start from any valid row. Renaming it to
rounds preserves all the calls and conjugates the alleged symmetry. -/
theorem from_any_row (ans : ∀ f, Function.Injective f → (∃ b, f b ≠ b) → Absent f)
    {g : Name} {r : Row} {w : List Six} (v : Valid r)
    (e : Erin w) (h : finish r w = r) (ext : AllRows (rows r w))
    (i : Function.Injective g) (m : ∃ a, g a ≠ a) : ¬Stable g (trail r w) := by
  intro s
  let f : Name := fun b => pos r (g (bell r b))
  have hv := pos_injective v
  have inj : Function.Injective f := by
    intro a b q
    have u := congrArg (pos r) (i (hv q))
    simpa only [pos_bell v] using u
  have moves : ∃ b, f b ≠ b := by
    obtain ⟨a,ha⟩ := m
    refine ⟨pos r a,?_⟩
    simp only [f,bell_pos v]
    exact fun z => ha (hv z)
  have onto (a : Row) : ∃ z, rename (pos r) z = a :=
    ⟨rename (bell r) a, by simp only [rename,pos_bell v]⟩
  have z : Stable f (relabel (pos r) (trail r w)) :=
    s.transport hv onto (fun b => by simp only [f,bell_pos v])
  have ex := relabel_extent ext v
  rw [← rows_rename] at ex
  have endRow : finish (rename (pos r) r) w = rename (pos r) r := by rw [finish_rename,h]
  have first : rename (pos r) r = rounds := by
    have a : pos r r.a = 0 := pos_bell v 0
    have b : pos r r.b = 1 := pos_bell v 1
    have c : pos r r.c = 2 := pos_bell v 2
    have d : pos r r.d = 3 := pos_bell v 3
    have l : pos r r.e = 4 := pos_bell v 4
    have p : pos r r.f = 5 := pos_bell v 5
    have q : pos r r.g = 6 := pos_bell v 6
    simp only [rename,rounds,a,b,c,d,l,p,q]
  rw [relabel_trail] at z
  have er : Even (rename (pos r) r) := first.symm ▸ (show Even rounds by decide)
  exact ans f inj moves (peal er e endRow ex) ex (by decide) rfl z

#print axioms from_any_row
end Ringing.Join
