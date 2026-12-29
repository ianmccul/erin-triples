module
public import WideFits
public import Address

@[expose] public section
/-!
Normalizing the twelve initial suffixes. The name in the table
takes the small seed to the proposed setting. Its inverse takes
the supposed collection into the case we have excluded. The address
table can be arbitrary. Every use of an address is checked.
-/
set_option autoImplicit false
namespace Ringing.Mirror
open Join Three

variable {f g h : Name} {t : Trail}

theorem Reversible.transport (s : Reversible g t) (inj : Function.Injective f)
    (onto : ∀ a, ∃ r, rename f r = a) (rel : ∀ b, f (g b) = h (f b)) :
    Reversible h (relabel f t) := by
  intro u
  obtain ⟨r,rfl⟩ := onto u
  have mem (a : Row) : rename f a ∈ src (relabel f t) ↔ a ∈ src t := by
    rw [relabel_src,List.mem_map]
    exact ⟨fun ⟨_,m,e⟩ => rename_one inj e ▸ m,fun m => ⟨_,m,rfl⟩⟩
  have eq : reflect h (rename f r) = rename f (reflect g r) := by
    simp only [reflect,back,rename,rel]
  rw [eq,mem,mem]
  exact s r

end Ringing.Mirror

namespace Ringing.Wide
open Join Mirror
open Three (Trail Even src checked_rows allRowsCheck settings)

def allowable (r : Row) :=
  decide r.entries.Nodup && links triple (pos r) triple &&
  allRowsCheck fun a => !decide (Even a) ||
    (decide (Even (rename (pos r) a)) && decide (Even (rename (bell r) a)))

def store := seeds.toArray

def hits (s : List Nat) (r : Row) (z : List Nat) := z.all fun i =>
  i < 1296 && s.contains (idOf (rename (bell r) (row i)))

def reachesSeed (s : List Nat) : Bool :=
  let n := s.foldl (fun a i => 3*a+i%3) 0
  let m := address.getD n 0
  match anchorNames[m%24]?, store[m/24]? with
  | some r, some z => hits s r z
  | _, _ => false

structure Coverage : Prop where
  allowed : anchorNames.all allowable = true
  full : (settings slots).all reachesSeed = true

variable {t : Trail} {k n : Nat} {r : Row} {s z : List Nat} {xs : List Row}

theorem Coverage.select (q : Coverage) (m : s ∈ settings slots) :
    ∃ r ∈ anchorNames, ∃ z ∈ seeds, hits s r z = true := by
  have a := List.all_eq_true.mp q.full s m
  simp only [reachesSeed] at a
  split at a
  · rename_i r z hr hz
    exact ⟨r,List.mem_of_getElem? hr,z,
      List.mem_toArray.mp (Array.mem_iff_getElem?.mpr ⟨_,hz⟩),a⟩
  · contradiction

theorem Coverage.valid (q : Coverage) (hr : r ∈ anchorNames) :
    Valid r ∧ Renaming (pos r) ∧ (∀ b, pos r (triple b) = triple (pos r b)) ∧
    (∀ a, Even a → Even (rename (bell r) a)) := by
  have h := List.all_eq_true.mp q.allowed r hr
  simp only [allowable,Bool.and_eq_true,decide_eq_true_eq,link_iff] at h
  obtain ⟨⟨v,l⟩,p⟩ := h
  have keep (a : Row) (e : Even a) : Even (rename (pos r) a) ∧ Even (rename (bell r) a) := by
    have z := checked_rows p a
    simpa only [e,decide_true,Bool.not_true,Bool.false_or,
      Bool.and_eq_true,decide_eq_true_eq] using z
  exact ⟨v,⟨pos_injective v,fun _ e => relabel_extent e v,fun a e => (keep a e).1⟩,
    l,fun a e => (keep a e).2⟩

theorem setting {x : Pick} (tri : Triple x) (l : List Nat)
    (short : ∀ i ∈ l, i < 432) :
    ∃ s ∈ settings l, ∀ i ∈ s, x i = true := by
  induction l with
  | nil => exact ⟨[],by simp [settings],by simp⟩
  | cons j l ih =>
    obtain ⟨s,hs,p⟩ := ih (fun i h => short _ (List.mem_cons_of_mem _ h))
    obtain h | h | h := tri j (short j List.mem_cons_self)
    · exact ⟨3*j::s,List.mem_flatMap.mpr ⟨s,hs,by simp⟩,by simpa [h] using p⟩
    · exact ⟨(3*j+1)::s,List.mem_flatMap.mpr ⟨s,hs,by simp⟩,by simpa [h] using p⟩
    · exact ⟨(3*j+2)::s,List.mem_flatMap.mpr ⟨s,hs,by simp⟩,by simpa [h] using p⟩


theorem example_of_odd (ok : SoundInput) (c : Collection k n t xs) (e : AllRows xs)
    (p : Reversible triple t) (hn : odd n = true) : Example t := by
  obtain ⟨a,b⟩ := c.count e.once
  exact ⟨ok,a.cover e,p,b.trans hn⟩

theorem no_triple_reflection (ok : SoundInput) (q : Coverage) (done : Solved seeds)
    (c : Collection k n t xs) (e : AllRows xs) (hn : odd n = true) :
    ¬ Reversible triple t := by
  intro p
  have d := example_of_odd ok c e p hn
  have short : ∀ i ∈ slots, i < 432 := by simp [slots]
  obtain ⟨s,hs,sel⟩ := setting d.triple slots short
  obtain ⟨r,hr,z,hz,hit⟩ := q.select hs
  obtain ⟨v,m,comm,keep⟩ := q.valid hr
  have u := example_of_odd ok (c.relabelled m) (m.all _ e)
    (p.transport m.inj m.onto comm) hn
  apply done z hz _ u.witness
  intro i hi
  have test := List.all_eq_true.mp hit i hi
  simp only [Bool.and_eq_true,decide_eq_true_eq,List.contains_iff_mem] at test
  obtain ⟨small,chosen⟩ := test
  obtain ⟨even,lab⟩ := vertex ok small
  have started := (d.mark_iff (keep _ even)).mp (sel _ chosen)
  have used : row i ∈ src (relabel (pos r) t) := by
    rw [relabel_src]
    exact List.mem_map.mpr ⟨_,started,by simp only [rename,pos_bell v]⟩
  have marked := (u.mark_iff even).mpr used
  rw [lab] at marked
  exact (literal_iff small true).mpr marked

#print axioms no_triple_reflection
end Ringing.Wide
